import sqlite3
from pathlib import Path
from typing import Any

DB_PATH = Path(__file__).parent / "academic_records.db"


def get_connection() -> sqlite3.Connection:
    """Return a SQLite connection with foreign keys enabled and row factory set."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db() -> None:
    """Initialize the two database tables: students (5 attributes) and marks."""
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
    """Insert a new mark record for a student."""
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
    """Update an existing mark record."""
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
