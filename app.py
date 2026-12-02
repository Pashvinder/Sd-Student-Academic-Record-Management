import sqlite3
import streamlit as st

import db

st.set_page_config(
    page_title="Student Academic Record Management",
    page_icon="🎓",
    layout="wide",
)

# Ensure database tables exist on startup
db.init_db()

DEPARTMENTS = ["CSE", "IT", "ECE", "EEE", "ME", "CE", "BBA", "MBA", "Other"]


def render_metrics() -> None:
    """Display top-level summary metrics."""
    students = db.get_all_students()
    marks = db.get_all_marks()
    avg_pct = (
        round(sum(m["percentage"] for m in marks) / len(marks), 2) if marks else 0.0
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Students", len(students))
    col2.metric("Total Mark Entries", len(marks))
    col3.metric("Average Score (%)", f"{avg_pct}%")


def render_overview_tab() -> None:
    """Render combined academic summary across both tables."""
    st.subheader("Academic Performance Overview")
    summary = db.get_academic_summary()

    if not summary:
        st.info(
            "No student records found yet. Add students in the **Students** tab to get started."
        )
        return

    st.dataframe(
        summary,
        use_container_width=True,
        hide_index=True,
        column_config={
            "student_id": "Student ID",
            "name": "Name",
            "department": "Department",
            "semester": "Semester",
            "subjects_count": "Subjects",
            "total_obtained": "Total Marks",
            "total_max": "Max Marks",
            "overall_percentage": st.column_config.NumberColumn(
                "Overall %", format="%.2f%%"
            ),
        },
    )


def render_students_tab() -> None:
    """Render full CRUD UI for Table 1: students (5 attributes)."""
    st.subheader("Manage Students (Basic Information — 5 Attributes)")

    # --- READ ---
    search_query = st.text_input(
        "Search Students",
        placeholder="Filter by Student ID, Name, or Department...",
        key="student_search",
    )
    students = db.get_all_students(search_query)

    if students:
        st.dataframe(
            students,
            use_container_width=True,
            hide_index=True,
            column_config={
                "student_id": "Student ID",
                "name": "Full Name",
                "email": "Email",
                "department": "Department",
                "semester": "Semester",
            },
        )
    else:
        st.info("No matching students found.")

    st.divider()

    # --- CREATE, UPDATE, DELETE ---
    all_students = db.get_all_students()
    col_add, col_edit, col_del = st.columns(3)

    with col_add:
        st.markdown("#### ➕ Add Student")
        with st.form("add_student_form", clear_on_submit=True):
            new_id = st.text_input("Student ID / Roll No*", placeholder="e.g. 2310990001")
            new_name = st.text_input("Full Name*", placeholder="e.g. Aarav Sharma")
            new_email = st.text_input("Email*", placeholder="e.g. aarav@example.com")
            new_dept = st.selectbox("Department*", DEPARTMENTS)
            new_sem = st.number_input("Semester*", min_value=1, max_value=8, value=1, step=1)
            submitted = st.form_submit_button("Add Student", use_container_width=True)

            if submitted:
                if not new_id.strip() or not new_name.strip() or not new_email.strip():
                    st.error("Student ID, Full Name, and Email are required.")
                else:
                    try:
                        db.add_student(new_id, new_name, new_email, new_dept, int(new_sem))
                        st.success(f"Student '{new_name.strip()}' added.")
                        st.rerun()
                    except sqlite3.IntegrityError:
                        st.error(f"Student ID '{new_id.strip()}' already exists.")

    with col_edit:
        st.markdown("#### ✏️ Update Student")
        if not all_students:
            st.info("Add a student first to edit.")
        else:
            student_options = {
                f"{s['student_id']} — {s['name']}": s for s in all_students
            }
            selected_label = st.selectbox(
                "Select Student to Edit",
                list(student_options.keys()),
                key="edit_student_select",
            )
            selected_student = student_options[selected_label]

            with st.form("edit_student_form"):
                edit_name = st.text_input("Full Name*", value=selected_student["name"])
                edit_email = st.text_input("Email*", value=selected_student["email"])
                dept_index = (
                    DEPARTMENTS.index(selected_student["department"])
                    if selected_student["department"] in DEPARTMENTS
                    else len(DEPARTMENTS) - 1
                )
                edit_dept = st.selectbox("Department*", DEPARTMENTS, index=dept_index)
                edit_sem = st.number_input(
                    "Semester*",
                    min_value=1,
                    max_value=8,
                    value=int(selected_student["semester"]),
                    step=1,
                )
                update_btn = st.form_submit_button(
                    "Update Student", use_container_width=True
                )

                if update_btn:
                    if not edit_name.strip() or not edit_email.strip():
                        st.error("Name and Email cannot be empty.")
                    else:
                        db.update_student(
                            selected_student["student_id"],
                            edit_name,
                            edit_email,
                            edit_dept,
                            int(edit_sem),
                        )
                        st.success(f"Updated '{selected_student['student_id']}'.")
                        st.rerun()

    with col_del:
        st.markdown("#### 🗑️ Delete Student")
        if not all_students:
            st.info("No students to delete.")
        else:
            del_options = {
                f"{s['student_id']} — {s['name']}": s["student_id"] for s in all_students
            }
            del_label = st.selectbox(
                "Select Student to Delete",
                list(del_options.keys()),
                key="delete_student_select",
            )
            st.caption("⚠️ Deleting a student also removes all their marks.")
            confirm_del = st.checkbox("Confirm deletion", key="confirm_student_delete")
            if st.button(
                "Delete Student",
                type="primary",
                disabled=not confirm_del,
                use_container_width=True,
            ):
                db.delete_student(del_options[del_label])
                st.success(f"Deleted student '{del_options[del_label]}'.")
                st.rerun()


def render_marks_tab() -> None:
    """Render full CRUD UI for Table 2: marks."""
    st.subheader("Manage Student Marks")

    all_students = db.get_all_students()
    if not all_students:
        st.warning(
            "No students found in the database. Please add at least one student in the **Students** tab first."
        )
        return

    # --- READ ---
    filter_options = {"All Students": None}
    for s in all_students:
        filter_options[f"{s['student_id']} — {s['name']}"] = s["student_id"]

    selected_filter = st.selectbox(
        "Filter Marks by Student",
        list(filter_options.keys()),
        key="marks_student_filter",
    )
    marks = db.get_all_marks(filter_options[selected_filter])

    if marks:
        st.dataframe(
            marks,
            use_container_width=True,
            hide_index=True,
            column_config={
                "mark_id": "Mark ID",
                "student_id": "Student ID",
                "student_name": "Student Name",
                "subject": "Subject",
                "marks_obtained": "Marks Obtained",
                "max_marks": "Max Marks",
                "percentage": st.column_config.NumberColumn("Percentage", format="%.2f%%"),
            },
        )
    else:
        st.info("No mark entries found for the selected filter.")

    st.divider()

    # --- CREATE, UPDATE, DELETE ---
    all_marks = db.get_all_marks()
    student_map = {f"{s['student_id']} — {s['name']}": s["student_id"] for s in all_students}
    student_labels = list(student_map.keys())

    col_add, col_edit, col_del = st.columns(3)

    with col_add:
        st.markdown("#### ➕ Add Marks")
        with st.form("add_mark_form", clear_on_submit=True):
            add_student_label = st.selectbox("Student*", student_labels)
            add_subject = st.text_input("Subject*", placeholder="e.g. Data Structures")
            add_max = st.number_input(
                "Max Marks*", min_value=1.0, max_value=1000.0, value=100.0, step=1.0
            )
            add_obtained = st.number_input(
                "Marks Obtained*", min_value=0.0, max_value=1000.0, value=0.0, step=0.5
            )
            add_mark_btn = st.form_submit_button("Add Mark", use_container_width=True)

            if add_mark_btn:
                if not add_subject.strip():
                    st.error("Subject name is required.")
                elif add_obtained > add_max:
                    st.error("Marks obtained cannot exceed Max Marks.")
                else:
                    db.add_mark(
                        student_map[add_student_label],
                        add_subject,
                        float(add_obtained),
                        float(add_max),
                    )
                    st.success(f"Added marks for '{add_subject.strip()}'.")
                    st.rerun()

    with col_edit:
        st.markdown("#### ✏️ Update Marks")
        if not all_marks:
            st.info("Add a mark entry first to edit.")
        else:
            mark_options = {
                f"#{m['mark_id']} | {m['student_id']} — {m['subject']} ({m['marks_obtained']}/{m['max_marks']})": m
                for m in all_marks
            }
            edit_mark_label = st.selectbox(
                "Select Mark Entry",
                list(mark_options.keys()),
                key="edit_mark_select",
            )
            selected_mark = mark_options[edit_mark_label]

            current_student_idx = next(
                (
                    idx
                    for idx, lbl in enumerate(student_labels)
                    if student_map[lbl] == selected_mark["student_id"]
                ),
                0,
            )

            with st.form("edit_mark_form"):
                upd_student_label = st.selectbox(
                    "Student*", student_labels, index=current_student_idx
                )
                upd_subject = st.text_input("Subject*", value=selected_mark["subject"])
                upd_max = st.number_input(
                    "Max Marks*",
                    min_value=1.0,
                    max_value=1000.0,
                    value=float(selected_mark["max_marks"]),
                    step=1.0,
                )
                upd_obtained = st.number_input(
                    "Marks Obtained*",
                    min_value=0.0,
                    max_value=1000.0,
                    value=float(selected_mark["marks_obtained"]),
                    step=0.5,
                )
                upd_mark_btn = st.form_submit_button(
                    "Update Mark", use_container_width=True
                )

                if upd_mark_btn:
                    if not upd_subject.strip():
                        st.error("Subject name cannot be empty.")
                    elif upd_obtained > upd_max:
                        st.error("Marks obtained cannot exceed Max Marks.")
                    else:
                        db.update_mark(
                            int(selected_mark["mark_id"]),
                            student_map[upd_student_label],
                            upd_subject,
                            float(upd_obtained),
                            float(upd_max),
                        )
                        st.success(f"Updated mark #{selected_mark['mark_id']}.")
                        st.rerun()

    with col_del:
        st.markdown("#### 🗑️ Delete Marks")
        if not all_marks:
            st.info("No mark entries to delete.")
        else:
            del_mark_options = {
                f"#{m['mark_id']} | {m['student_id']} — {m['subject']} ({m['marks_obtained']}/{m['max_marks']})": m[
                    "mark_id"
                ]
                for m in all_marks
            }
            del_mark_label = st.selectbox(
                "Select Mark Entry to Delete",
                list(del_mark_options.keys()),
                key="delete_mark_select",
            )
            confirm_mark_del = st.checkbox(
                "Confirm deletion", key="confirm_mark_delete"
            )
            if st.button(
                "Delete Mark",
                type="primary",
                disabled=not confirm_mark_del,
                use_container_width=True,
            ):
                db.delete_mark(int(del_mark_options[del_mark_label]))
                st.success(f"Deleted mark #{del_mark_options[del_mark_label]}.")
                st.rerun()


# -------------------- Main Layout --------------------

st.title("🎓 Student Academic Record Management")
st.caption(
    "Built exclusively with Streamlit & SQLite — managing basic student info (5 attributes) and subject marks."
)

render_metrics()
st.divider()

tab_overview, tab_students, tab_marks = st.tabs(
    ["📋 Overview", "👤 Students (Basic Info)", "📝 Marks"]
)

with tab_overview:
    render_overview_tab()

with tab_students:
    render_students_tab()

with tab_marks:
    render_marks_tab()
