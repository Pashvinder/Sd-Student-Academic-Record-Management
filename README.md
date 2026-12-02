# Student Academic Record Management

A simple web application built **exclusively with Streamlit in Python** and **SQLite** to manage student academic records with full CRUD functionality.

## Database Schema (2 Tables)

1. **`students`** (5 attributes):
   - `student_id` (Primary Key)
   - `name`
   - `email`
   - `department`
   - `semester`

2. **`marks`** (linked to `students` via `student_id` with `ON DELETE CASCADE`):
   - `mark_id` (Primary Key)
   - `student_id` (Foreign Key)
   - `subject`
   - `marks_obtained`
   - `max_marks`

## Features (Step 1)

- **Overview Tab**: Aggregated student performance summary (subjects count, total marks, overall percentage).
- **Students Tab**: Create, Read/Search, Update, and Delete student records.
- **Marks Tab**: Create, Read/Filter, Update, and Delete subject marks for students.

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```
