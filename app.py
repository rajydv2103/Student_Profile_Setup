
import streamlit as st
import sqlite3
import pandas as pd
from datetime import date

# ---------------- DATABASE ----------------

DB_NAME = "student_data.db"

def get_connection():
    return sqlite3.connect(DB_NAME)

def setup_database():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            course TEXT,
            semester TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT,
            subject TEXT,
            total_classes INTEGER,
            attended INTEGER,
            record_date TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT,
            title TEXT,
            subject TEXT,
            due_date TEXT,
            status TEXT
        )
    """)

    conn.commit()
    conn.close()

def save_student(student_id, name, course, semester):
    conn = get_connection()
    conn.execute("""
        INSERT INTO students VALUES (?, ?, ?, ?)
        ON CONFLICT(student_id) DO UPDATE SET
        name=excluded.name,
        course=excluded.course,
        semester=excluded.semester
    """, (student_id, name, course, semester))
    conn.commit()
    conn.close()

def load_student(student_id):
    conn = get_connection()
    result = conn.execute(
        "SELECT * FROM students WHERE student_id=?",
        (student_id,)
    ).fetchone()
    conn.close()
    return result

def setup_student_records(student_id):
    conn = get_connection()
    attendance = pd.read_sql_query(
        "SELECT * FROM attendance WHERE student_id=?",
        conn, params=(student_id,)
    )
    assignments = pd.read_sql_query(
        "SELECT * FROM assignments WHERE student_id=?",
        conn, params=(student_id,)
    )
    conn.close()
    return attendance, assignments

setup_database()

# ---------------- PAGE DESIGN ----------------

st.set_page_config(
    page_title="Raj's Smart Student System",
    page_icon="🎓",
    layout="wide"
)

dark = st.sidebar.toggle("🌙 Dark Mode", value=False)

bg = "#111827" if dark else "#f0f4ff"
color = "#ffffff" if dark else "#172554"

st.markdown(f"""
<style>
.stApp {{
    background-color: {bg};
    color: {color};
}}
[data-testid="stMetric"] {{
    background: {"#1f2937" if dark else "#ffffff"};
    padding: 16px;
    border-radius: 12px;
}}
</style>
""", unsafe_allow_html=True)

st.title("🎓 Smart Student Management System")
st.caption("Academic Performance • Attendance • Assignments • Database")

# ---------------- STUDENT PROFILE ----------------

st.sidebar.header("👤 Student Profile")

name = st.sidebar.text_input("Student Name", "Raj Yadav")
student_id = st.sidebar.text_input("GU ID", "26SSSE3020053")
course = st.sidebar.text_input("Course", "BTech in AI")
semester = st.sidebar.selectbox(
    "Semester",
    [f"Semester {i}" for i in range(1, 9)]
)

if st.sidebar.button("💾 Save Student Profile"):
    if name.strip() and student_id.strip():
        save_student(
            student_id.strip(),
            name.strip(),
            course.strip(),
            semester
        )
        st.sidebar.success("Profile saved permanently!")
    else:
        st.sidebar.error("Name and GU ID are required.")

saved = load_student(student_id.strip()) if student_id.strip() else None

if saved:
    st.sidebar.success("Saved profile found in database.")

# ---------------- NAVIGATION ----------------

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Performance",
    "📅 Attendance",
    "📝 Assignments",
    "📚 Timetable",
    "🗄️ Database"
])

# ---------------- PERFORMANCE ----------------

with tab1:
    st.header("Academic Performance")

    c1, c2, c3 = st.columns(3)

    with c1:
        python = st.number_input("Python Marks", 0, 100, 85)

    with c2:
        ds = st.number_input("Data Science Marks", 0, 100, 78)

    with c3:
        ethics = st.number_input("AI Ethics Marks", 0, 100, 92)

    if st.button("🚀 Generate Performance Report"):
        if not name.strip() or not student_id.strip():
            st.error("Enter valid student details.")
        else:
            marks = {
                "Python": python,
                "Data Science": ds,
                "AI Ethics": ethics
            }

            total = sum(marks.values())
            average = total / 3

            grade = (
                "A+" if average >= 90 else
                "A" if average >= 80 else
                "B" if average >= 70 else
                "C" if average >= 60 else
                "D" if average >= 40 else "F"
            )

            a, b, c = st.columns(3)
            a.metric("Total Marks", f"{total}/300")
            b.metric("Average", f"{average:.2f}%")
            c.metric("Grade", grade)

            if average >= 40:
                st.success("Congratulations! PASS")
            else:
                st.error("FAIL - More practice needed.")

            st.bar_chart(marks)

            st.info(f"Best Subject: {max(marks, key=marks.get)}")
            st.warning(f"Needs Improvement: {min(marks, key=marks.get)}")

            report = pd.DataFrame(
                list(marks.items()),
                columns=["Subject", "Marks"]
            )

            st.download_button(
                "📥 Download Marks Report",
                report.to_csv(index=False),
                "marks_report.csv",
                "text/csv"
            )

# ---------------- ATTENDANCE ----------------

with tab2:
    st.header("📅 Attendance Tracker")

    with st.form("attendance_form"):
        attendance_subject = st.selectbox(
            "Subject",
            ["Python", "Data Science", "AI Ethics", "Mathematics", "Other"]
        )
        total_classes = st.number_input(
            "Total Classes",
            min_value=1,
            value=10
        )
        attended = st.number_input(
            "Classes Attended",
            min_value=0,
            max_value=int(total_classes),
            value=min(8, int(total_classes))
        )
        record_date = st.date_input("Date", date.today())

        save_attendance = st.form_submit_button("Save Attendance")

        if save_attendance:
            if not student_id.strip():
                st.error("Enter GU ID first.")
            else:
                conn = get_connection()
                conn.execute("""
                    INSERT INTO attendance
                    (student_id, subject, total_classes, attended, record_date)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    student_id.strip(),
                    attendance_subject,
                    int(total_classes),
                    int(attended),
                    str(record_date)
                ))
                conn.commit()
                conn.close()
                st.success("Attendance saved permanently!")

    attendance_df, _ = setup_student_records(student_id.strip())

    if not attendance_df.empty:
        st.subheader("Attendance History")
        st.dataframe(attendance_df, use_container_width=True)

        total = int(attendance_df["total_classes"].sum())
        attended_total = int(attendance_df["attended"].sum())
        percentage = attended_total / total * 100 if total else 0

        a, b, c = st.columns(3)
        a.metric("Total Classes", total)
        b.metric("Attended", attended_total)
        c.metric("Attendance", f"{percentage:.2f}%")

        st.progress(int(percentage))

        if percentage >= 75:
            st.success("Attendance is at or above 75%.")
        else:
            st.warning("Attendance is below 75%.")

        st.download_button(
            "📥 Download Attendance",
            attendance_df.to_csv(index=False),
            "attendance.csv",
            "text/csv"
        )
    else:
        st.info("No attendance records found yet.")

# ---------------- ASSIGNMENTS ----------------

with tab3:
    st.header("📝 Assignment Manager")

    with st.form("assignment_form"):
        title = st.text_input("Assignment Title")

        subject = st.selectbox(
            "Assignment Subject",
            ["Python", "Data Science", "AI Ethics", "Mathematics", "Other"]
        )

        due_date = st.date_input("Due Date")
        status = st.selectbox("Status", ["Pending", "Submitted"])

        add_assignment = st.form_submit_button("➕ Save Assignment")

        if add_assignment:
            if not title.strip() or not student_id.strip():
                st.error("Enter assignment title and GU ID.")
            else:
                conn = get_connection()
                conn.execute("""
                    INSERT INTO assignments
                    (student_id, title, subject, due_date, status)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    student_id.strip(),
                    title.strip(),
                    subject,
                    str(due_date),
                    status
                ))
                conn.commit()
                conn.close()
                st.success("Assignment saved permanently!")

    _, assignments_df = setup_student_records(student_id.strip())

    if not assignments_df.empty:
        st.subheader("Your Assignments")
        st.dataframe(assignments_df, use_container_width=True)

        st.download_button(
            "📥 Download Assignments",
            assignments_df.to_csv(index=False),
            "assignments.csv",
            "text/csv"
        )
    else:
        st.info("No assignments found.")

# ---------------- TIMETABLE ----------------

with tab4:
    st.header("📚 Weekly Study Timetable")

    timetable = pd.DataFrame({
        "Day": ["Monday", "Tuesday", "Wednesday",
                "Thursday", "Friday", "Saturday"],
        "9-10 AM": [
            "Python", "Maths", "AI", "Python", "DS", "Revision"
        ],
        "10-11 AM": [
            "Maths", "Python", "DS", "AI Ethics", "Python", "Practice"
        ],
        "5-6 PM": [
            "DSA", "Coding", "Revision", "DSA", "Project", "Revision"
        ]
    })

    edited = st.data_editor(
        timetable,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "📥 Download Timetable",
        edited.to_csv(index=False),
        "timetable.csv",
        "text/csv"
    )

# ---------------- DATABASE ----------------

with tab5:
    st.header("🗄️ Student Database")

    conn = get_connection()

    students_df = pd.read_sql_query(
        "SELECT * FROM students", conn
    )

    conn.close()

    st.subheader("Saved Student Profiles")

    search = st.text_input("🔍 Search by Name or GU ID")

    if not students_df.empty:
        filtered = students_df[
            students_df.astype(str).apply(
                lambda row: row.str.contains(
                    search, case=False
                ).any(),
                axis=1
            )
        ]

        st.dataframe(filtered, use_container_width=True)

        st.metric("Total Saved Students", len(students_df))

        st.download_button(
            "📥 Export Student Database",
            students_df.to_csv(index=False),
            "student_database.csv",
            "text/csv"
        )
    else:
        st.info("Save a student profile to see it here.")

st.divider()
st.caption("Developed by Raj Yadav | BTech in AI | SQLite Database")
