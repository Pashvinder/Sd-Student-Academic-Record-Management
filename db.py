import random
import sqlite3
from pathlib import Path
from typing import Any

DB_PATH = Path(__file__).parent / "academic_records.db"

SEMESTER_SUBJECTS: dict[int, list[str]] = {
    1: [
        "Engineering Mathematics I",
        "Programming in C",
        "Engineering Physics",
        "Basic Electrical Engineering",
        "Communication Skills",
    ],
    2: [
        "Engineering Mathematics II",
        "Data Structures",
        "Digital Electronics",
        "Object Oriented Programming",
        "Environmental Science",
    ],
    3: [
        "Discrete Mathematics",
        "Database Management Systems",
        "Computer Organization",
        "Operating Systems",
        "Software Engineering",
    ],
    4: [
        "Design & Analysis of Algorithms",
        "Computer Networks",
        "Theory of Computation",
        "Web Technologies",
        "Microprocessors",
    ],
    5: [
        "Machine Learning",
        "Compiler Design",
        "Software Testing",
        "Cloud Computing",
        "Computer Graphics",
    ],
    6: [
        "Artificial Intelligence",
        "Distributed Systems",
        "Information Security",
        "Big Data Analytics",
        "Mobile App Development",
    ],
    7: [
        "Deep Learning",
        "DevOps & CI/CD",
        "Internet of Things (IoT)",
        "Blockchain Technology",
        "Project Phase I",
    ],
    8: [
        "Natural Language Processing",
        "Quantum Computing",
        "Cyber Forensics",
        "IT Ethics & Management",
        "Major Project",
    ],
}


def get_connection() -> sqlite3.Connection:
    """Return a SQLite connection with foreign keys enabled and row factory set."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def _seed_initial_data(conn: sqlite3.Connection) -> None:
    """Populate 50 sample students and their 5 semester subjects on first DB creation."""
    rng = random.Random(42)
    first_names = [
        "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan",
        "Krishna", "Ishaan", "Ananya", "Diya", "Saanvi", "Aadhya", "Kiara", "Myra",
        "Pari", "Anika", "Navya", "Riya", "Kabir", "Rohan", "Priya", "Sneha",
        "Nikhil", "Pooja", "Rahul", "Neha", "Karan", "Simran", "Tanvi", "Yash",
        "Manav", "Meera", "Dev", "Kriti", "Harsh", "Tanya", "Siddharth", "Isha",
        "Pranav", "Nandini", "Gaurav", "Shruti", "Varun", "Aishwarya", "Deepak", "Swati",
        "Akash", "Sakshi",
    ]
    last_names = [
        "Sharma", "Verma", "Gupta", "Mehta", "Singh", "Patel", "Kumar", "Joshi",
        "Malhotra", "Kapoor", "Nair", "Reddy", "Chauhan", "Bansal", "Agarwal", "Rao",
    ]
    depts = ["CSE", "IT", "ECE", "EEE", "ME", "CE", "BBA", "MBA"]

    for idx in range(50):
        sid = f"231099{idx + 1:04d}"
        fn = first_names[idx % len(first_names)]
        ln = last_names[(idx * 3) % len(last_names)]
        name = f"{fn} {ln}"
        email = f"{fn.lower()}.{ln.lower()}{idx + 1}@chitkara.edu.in"
        dept = depts[idx % len(depts)]
        sem = (idx % 8) + 1
        conn.execute(
            "INSERT INTO students (student_id, name, email, department, semester) VALUES (?, ?, ?, ?, ?);",
            (sid, name, email, dept, sem),
        )
        for subj in SEMESTER_SUBJECTS[sem]:
            score = float(rng.randint(58, 98))
            conn.execute(
                "INSERT INTO marks (student_id, subject, marks_obtained, max_marks) VALUES (?, ?, ?, ?);",
                (sid, subj, score, 100.0),
            )


def init_db() -> None:
    """Initialize the two database tables: students (5 attributes) and marks."""
    is_new_db = not DB_PATH.exists()
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                student_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                department TEXT NOT NULL,
                semester INTEGER NOT NULL
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS marks (
                mark_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                subject TEXT NOT NULL,
                marks_obtained REAL NOT NULL,
                max_marks REAL NOT NULL DEFAULT 100,
                FOREIGN KEY (student_id) REFERENCES students(student_id)
                    ON DELETE CASCADE
                    ON UPDATE CASCADE
            );
            """
        )
        if is_new_db:
            _seed_initial_data(conn)
        conn.commit()


# -------------------- CRUD for Table 1: students --------------------


def add_student(
    student_id: str,
    name: str,
    email: str,
    department: str,
    semester: int,
) -> None:
    """Insert a new student record into the students table."""
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO students (student_id, name, email, department, semester)
            VALUES (?, ?, ?, ?, ?);
            """,
            (student_id.strip(), name.strip(), email.strip(), department.strip(), semester),
        )
        conn.commit()


def get_all_students(search_query: str = "") -> list[dict[str, Any]]:
    """Fetch all students, optionally filtered by ID, name, or department."""
    query = "SELECT student_id, name, email, department, semester FROM students"
    params: tuple[Any, ...] = ()
    if search_query.strip():
        like = f"%{search_query.strip()}%"
        query += " WHERE student_id LIKE ? OR name LIKE ? OR department LIKE ?"
        params = (like, like, like)
    query += " ORDER BY student_id ASC;"

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]


def get_student_by_id(student_id: str) -> dict[str, Any] | None:
    """Fetch a single student by student_id."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT student_id, name, email, department, semester FROM students WHERE student_id = ?;",
            (student_id,),
        ).fetchone()
        return dict(row) if row else None


def update_student(
    student_id: str,
    name: str,
    email: str,
    department: str,
    semester: int,
) -> None:
    """Update an existing student's basic information."""
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE students
            SET name = ?, email = ?, department = ?, semester = ?
            WHERE student_id = ?;
            """,
            (name.strip(), email.strip(), department.strip(), semester, student_id),
        )
        conn.commit()


def delete_student(student_id: str) -> None:
    """Delete a student record (cascades to their marks)."""
    with get_connection() as conn:
        conn.execute("DELETE FROM students WHERE student_id = ?;", (student_id,))
        conn.commit()


# -------------------- CRUD for Table 2: marks --------------------


def add_mark(
    student_id: str,
    subject: str,
    marks_obtained: float,
    max_marks: float = 100.0,
) -> None:
    """Insert a new mark record for a student (marks must be between 0 and 100)."""
    if not (0.0 <= marks_obtained <= 100.0):
        raise ValueError("Marks obtained must be between 0 and 100.")
    if not (1.0 <= max_marks <= 100.0) or marks_obtained > max_marks:
        raise ValueError("Marks obtained cannot exceed Max Marks (up to 100).")
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO marks (student_id, subject, marks_obtained, max_marks)
            VALUES (?, ?, ?, ?);
            """,
            (student_id, subject.strip(), marks_obtained, max_marks),
        )
        conn.commit()


def get_all_marks(student_id: str | None = None) -> list[dict[str, Any]]:
    """Fetch marks joined with student name, optionally filtered by student_id."""
    query = """
        SELECT
            m.mark_id,
            m.student_id,
            s.name AS student_name,
            m.subject,
            m.marks_obtained,
            m.max_marks,
            ROUND((m.marks_obtained * 100.0) / m.max_marks, 2) AS percentage
        FROM marks m
        JOIN students s ON m.student_id = s.student_id
    """
    params: tuple[Any, ...] = ()
    if student_id:
        query += " WHERE m.student_id = ?"
        params = (student_id,)
    query += " ORDER BY m.student_id ASC, m.subject ASC;"

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]


def update_mark(
    mark_id: int,
    student_id: str,
    subject: str,
    marks_obtained: float,
    max_marks: float,
) -> None:
    """Update an existing mark record (marks must be between 0 and 100)."""
    if not (0.0 <= marks_obtained <= 100.0):
        raise ValueError("Marks obtained must be between 0 and 100.")
    if not (1.0 <= max_marks <= 100.0) or marks_obtained > max_marks:
        raise ValueError("Marks obtained cannot exceed Max Marks (up to 100).")
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE marks
            SET student_id = ?, subject = ?, marks_obtained = ?, max_marks = ?
            WHERE mark_id = ?;
            """,
            (student_id, subject.strip(), marks_obtained, max_marks, mark_id),
        )
        conn.commit()


def delete_mark(mark_id: int) -> None:
    """Delete a mark record by mark_id."""
    with get_connection() as conn:
        conn.execute("DELETE FROM marks WHERE mark_id = ?;", (mark_id,))
        conn.commit()


# -------------------- Summary / Analytics --------------------


def get_academic_summary() -> list[dict[str, Any]]:
    """Return aggregated academic performance per student."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT
                s.student_id,
                s.name,
                s.department,
                s.semester,
                COUNT(m.mark_id) AS subjects_count,
                COALESCE(SUM(m.marks_obtained), 0) AS total_obtained,
                COALESCE(SUM(m.max_marks), 0) AS total_max,
                CASE
                    WHEN COALESCE(SUM(m.max_marks), 0) > 0
                    THEN ROUND((SUM(m.marks_obtained) * 100.0) / SUM(m.max_marks), 2)
                    ELSE 0.0
                END AS overall_percentage
            FROM students s
            LEFT JOIN marks m ON s.student_id = m.student_id
            GROUP BY s.student_id, s.name, s.department, s.semester
            ORDER BY s.student_id ASC;
            """
        ).fetchall()
        return [dict(row) for row in rows]


def get_subject_averages() -> list[dict[str, Any]]:
    """Return average percentage per subject."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT
                subject,
                ROUND(AVG((marks_obtained * 100.0) / max_marks), 2) AS avg_percentage,
                COUNT(*) AS entries
            FROM marks
            GROUP BY subject
            ORDER BY avg_percentage DESC;
            """
        ).fetchall()
        return [dict(row) for row in rows]


def get_semester_averages() -> list[dict[str, Any]]:
    """Return average percentage per semester."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT
                'Sem ' || s.semester AS semester_label,
                s.semester,
                ROUND(AVG((m.marks_obtained * 100.0) / m.max_marks), 2) AS avg_percentage
            FROM marks m
            JOIN students s ON m.student_id = s.student_id
            GROUP BY s.semester
            ORDER BY s.semester ASC;
            """
        ).fetchall()
        return [dict(row) for row in rows]


def get_department_counts() -> list[dict[str, Any]]:
    """Return student count per department."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT department, COUNT(*) AS student_count
            FROM students
            GROUP BY department
            ORDER BY student_count DESC;
            """
        ).fetchall()
        return [dict(row) for row in rows]
