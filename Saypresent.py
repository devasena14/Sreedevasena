import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="Fun Attendance System", layout="wide")

# ---------------- CUSTOM STYLE ----------------
st.markdown("""
<style>
.big-title {
    font-size: 40px;
    font-weight: bold;
    text-align: center;
    color: #ff4b6e;
}
.card {
    background-color: #1e1e1e;
    padding: 20px;
    border-radius: 15px;
}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="big-title">🎉 Smart RFID Attendance 💖</div>', unsafe_allow_html=True)

# ---------------- DATABASE ----------------
conn = sqlite3.connect("attendance.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    rfid TEXT PRIMARY KEY,
    name TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    rfid TEXT,
    name TEXT,
    date TEXT,
    time TEXT
)
""")
conn.commit()

# ---------------- FUNCTIONS ----------------
def add_student(rfid, name):
    try:
        cursor.execute("INSERT INTO students VALUES (?, ?)", (rfid, name))
        conn.commit()
        return "✨ Student added!"
    except:
        return "⚠️ Already exists!"

def mark_attendance(rfid):
    cursor.execute("SELECT name FROM students WHERE rfid=?", (rfid,))
    res = cursor.fetchone()

    if res:
        name = res[0]
        now = datetime.now()
        date = now.strftime("%Y-%m-%d")
        time = now.strftime("%H:%M:%S")

        cursor.execute("SELECT * FROM attendance WHERE rfid=? AND date=?", (rfid, date))
        if cursor.fetchone():
            return f"😅 {name}, already marked today!"

        cursor.execute("INSERT INTO attendance VALUES (?, ?, ?, ?)", (rfid, name, date, time))
        conn.commit()
        return f"🎉 Yay {name}! You're marked present 💖"
    else:
        return "❌ Oops! Unknown RFID"

def get_students():
    return pd.read_sql("SELECT * FROM students", conn)

def get_attendance():
    return pd.read_sql("SELECT * FROM attendance", conn)

# ---------------- TABS ----------------
tab1, tab2, tab3, tab4 = st.tabs(["🏠 Home", "➕ Add", "✅ Mark", "📊 Stats"])

# ---------------- HOME ----------------
with tab1:
    st.subheader("✨ Welcome!")

    students = get_students()
    attendance = get_attendance()

    col1, col2 = st.columns(2)

    col1.metric("👩‍🎓 Students", len(students))
    col2.metric("📅 Today उपस्थित", len(attendance[attendance["date"] == datetime.now().strftime("%Y-%m-%d")]))

    st.info("💡 Tip: Go to 'Mark' tab and scan RFID!")

# ---------------- ADD ----------------
with tab2:
    st.subheader("➕ Add Student")

    rfid = st.text_input("RFID")
    name = st.text_input("Name")

    if st.button("Add 💫"):
        if rfid and name:
            st.success(add_student(rfid, name))
            st.balloons()
        else:
            st.warning("Fill everything 😅")

# ---------------- MARK ----------------
with tab3:
    st.subheader("📍 Mark Attendance")

    rfid = st.text_input("Scan RFID")

    if st.button("Mark 🎯"):
        if rfid:
            msg = mark_attendance(rfid)
            if "🎉" in msg:
                st.success(msg)
                st.balloons()
            elif "😅" in msg:
                st.warning(msg)
            else:
                st.error(msg)

# ---------------- STATS ----------------
with tab4:
    st.subheader("📊 Attendance Insights")

    df = get_attendance()

    if not df.empty:
        st.dataframe(df)

        st.subheader("📈 Trend")
        trend = df.groupby("date").count()["rfid"]
        st.line_chart(trend)

        # Absentees today
        st.subheader("❌ Absentees Today")

        students = get_students()
        present = df[df["date"] == datetime.now().strftime("%Y-%m-%d")]["rfid"]
        absentees = students[~students["rfid"].isin(present)]

        if absentees.empty:
            st.success("🎉 Everyone is present!")
        else:
            st.dataframe(absentees)

    else:
        st.info("No data yet 😴")
