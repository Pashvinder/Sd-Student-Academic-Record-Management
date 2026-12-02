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

# 5 default subjects for each semester (1 to 8)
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


def apply_custom_styling(dark_mode: bool) -> None:
    """Apply Light/Dark theme, top navbar styling, smooth animations, and hover effects."""
    if dark_mode:
        app_bg = "#0B1120"
        text_main = "#F1F5F9"
        text_muted = "#94A3B8"
        heading_color = "#93C5FD"
        header_bg = "linear-gradient(90deg, rgba(59, 130, 246, 0.16) 0%, rgba(30, 41, 59, 0.55) 70%, rgba(15, 23, 42, 0.85) 100%)"
        header_border = "rgba(96, 165, 250, 0.25)"
        header_accent = "rgba(96, 165, 250, 0.8)"
        card_bg = "rgba(30, 41, 59, 0.55)"
        card_border = "rgba(96, 165, 250, 0.22)"
        card_hover_shadow = "0 10px 24px rgba(59, 130, 246, 0.18)"
        card_hover_border = "rgba(96, 165, 250, 0.5)"
        metric_color = "#60A5FA"
        btn_bg = "rgba(59, 130, 246, 0.78)"
        btn_hover = "rgba(37, 99, 235, 0.94)"
        sec_btn_bg = "rgba(30, 41, 59, 0.75)"
        sec_btn_text = "#BFDBFE"
        sec_btn_hover_bg = "rgba(59, 130, 246, 0.22)"
        input_bg = "#1E293B"
    else:
        app_bg = "#FFFFFF"
        text_main = "#0F172A"
        text_muted = "#475569"
        heading_color = "#1E3A8A"
        header_bg = "linear-gradient(90deg, rgba(37, 99, 235, 0.08) 0%, rgba(239, 246, 255, 0.35) 60%, #FFFFFF 100%)"
        header_border = "rgba(37, 99, 235, 0.16)"
        header_accent = "rgba(37, 99, 235, 0.75)"
        card_bg = "rgba(248, 250, 252, 0.5)"
        card_border = "rgba(37, 99, 235, 0.15)"
        card_hover_shadow = "0 10px 24px rgba(37, 99, 235, 0.12)"
        card_hover_border = "rgba(37, 99, 235, 0.42)"
        metric_color = "#1D4ED8"
        btn_bg = "rgba(37, 99, 235, 0.85)"
        btn_hover = "rgba(29, 78, 216, 0.95)"
        sec_btn_bg = "rgba(239, 246, 255, 0.7)"
        sec_btn_text = "#1E3A8A"
        sec_btn_hover_bg = "rgba(37, 99, 235, 0.14)"
        input_bg = "#FFFFFF"

    st.markdown(
        f"""
        <style>
        /* Entrance animation */
        @keyframes fadeSlideIn {{
            from {{
                opacity: 0;
                transform: translateY(10px);
            }}
            to {{
                opacity: 1;
                transform: translateY(0);
            }}
        }}

        .stApp {{
            background-color: {app_bg};
            color: {text_main};
            font-family: Georgia, "Times New Roman", serif;
        }}
        .stApp p, .stApp label, .stApp span, .stApp h2, .stApp h3, .stApp h4 {{
            color: {text_main};
            font-family: Georgia, "Times New Roman", serif;
        }}

        /* Animated header banner */
        .app-header {{
            background: {header_bg};
            border: 1px solid {header_border};
            border-left: 4px solid {header_accent};
            border-radius: 12px;
            padding: 1.05rem 1.4rem;
            margin-bottom: 1rem;
            animation: fadeSlideIn 0.45s ease-out;
            transition: transform 0.25s ease, box-shadow 0.25s ease;
        }}
        .app-header:hover {{
            transform: translateY(-2px);
            box-shadow: {card_hover_shadow};
        }}
        .app-header h1 {{
            color: {heading_color};
            margin: 0;
            font-size: 1.75rem;
            font-family: Georgia, "Times New Roman", serif;
        }}
        .app-header p {{
            color: {text_muted};
            margin: 0.25rem 0 0 0;
            font-size: 0.95rem;
        }}

        /* Bordered cards with entrance animation & lift hover */
        [data-testid="stVerticalBlockBorderWrapper"] {{
            border-radius: 12px !important;
            border-color: {card_border} !important;
            background-color: {card_bg};
            animation: fadeSlideIn 0.4s ease-out;
            transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
        }}
        [data-testid="stVerticalBlockBorderWrapper"]:hover {{
            transform: translateY(-3px);
            box-shadow: {card_hover_shadow};
            border-color: {card_hover_border} !important;
        }}

        /* Inputs */
        .stTextInput input, .stNumberInput input, .stSelectbox > div > div {{
            border-radius: 8px !important;
            background-color: {input_bg} !important;
            color: {text_main} !important;
            transition: border-color 0.2s ease, box-shadow 0.2s ease;
        }}

        /* Primary buttons (active nav + submit) */
        .stButton button[kind="primary"], .stFormSubmitButton button {{
            border-radius: 10px !important;
            background-color: {btn_bg} !important;
            border: 1px solid {card_border} !important;
            color: #FFFFFF !important;
            transition: transform 0.18s ease, box-shadow 0.18s ease, background-color 0.18s ease;
        }}
        .stButton button[kind="primary"]:hover, .stFormSubmitButton button:hover {{
            background-color: {btn_hover} !important;
            transform: translateY(-2px);
            box-shadow: {card_hover_shadow};
        }}

        /* Secondary buttons (inactive nav items) */
        .stButton button[kind="secondary"] {{
            border-radius: 10px !important;
            background-color: {sec_btn_bg} !important;
            border: 1px solid {card_border} !important;
            color: {sec_btn_text} !important;
            transition: transform 0.18s ease, box-shadow 0.18s ease, background-color 0.18s ease;
        }}
        .stButton button[kind="secondary"]:hover {{
            background-color: {sec_btn_hover_bg} !important;
            transform: translateY(-2px);
            box-shadow: {card_hover_shadow};
        }}

        .stButton button:disabled {{
            background-color: rgba(148, 163, 184, 0.35) !important;
            color: #64748B !important;
            transform: none !important;
            box-shadow: none !important;
        }}

        [data-testid="stMetricValue"] {{
            color: {metric_color};
            font-family: Georgia, "Times New Roman", serif;
        }}
        [data-testid="stVegaLiteChart"] {{
            overflow: hidden !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_top_navbar() -> tuple[str, bool]:
    """Render a top navigation bar with page links and Dark Mode toggle."""
    if "active_page" not in st.session_state:
        st.session_state["active_page"] = "overview"

    nav_container = st.container(border=True)
    with nav_container:
        c_brand, c_nav1, c_nav2, c_nav3, c_theme = st.columns(
            [2.2, 1.4, 1.4, 1.2, 1.2], vertical_alignment="center"
        )
        with c_brand:
            st.markdown("**🎓 Academic Records**")
        with c_nav1:
            if st.button(
                "📊 Overview & Graphs",
                type="primary"
                if st.session_state["active_page"] == "overview"
                else "secondary",
                width="stretch",
                key="nav_overview",
            ):
                st.session_state["active_page"] = "overview"
                st.rerun()
        with c_nav2:
            if st.button(
                "👤 Students",
                type="primary"
                if st.session_state["active_page"] == "students"
                else "secondary",
                width="stretch",
                key="nav_students",
            ):
                st.session_state["active_page"] = "students"
                st.rerun()
        with c_nav3:
            if st.button(
                "📝 Marks",
                type="primary"
                if st.session_state["active_page"] == "marks"
                else "secondary",
                width="stretch",
                key="nav_marks",
            ):
                st.session_state["active_page"] = "marks"
                st.rerun()
        with c_theme:
            dark_mode = st.toggle("🌙 Dark", value=False, key="dark_mode_toggle")

    return st.session_state["active_page"], dark_mode


def render_metrics() -> None:
    """Display top-level summary metrics in bordered cards."""
    students = db.get_all_students()
    marks = db.get_all_marks()
    avg_pct = (
        round(sum(m["percentage"] for m in marks) / len(marks), 2) if marks else 0.0
    )
    depts_count = len({s["department"] for s in students}) if students else 0

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        with st.container(border=True):
            st.metric("Total Students", len(students))
    with col2:
        with st.container(border=True):
            st.metric("Total Mark Entries", len(marks))
    with col3:
        with st.container(border=True):
            st.metric("Average Score", f"{avg_pct}%")
    with col4:
        with st.container(border=True):
            st.metric("Departments", depts_count)


def render_overview_tab(dark_mode: bool) -> None:
    """Render combined academic summary and multiple visual graphs."""
    st.subheader("Academic Performance Overview")
    summary = db.get_academic_summary()

    if not summary:
        with st.container(border=True):
            st.info(
                "No student records found yet. Go to **Students** in the top navigation bar to add your first student."
            )
        return

    with st.container(border=True):
        st.dataframe(
            summary,
            width="stretch",
            hide_index=True,
            column_config={
                "student_id": "Student ID",
                "name": "Full Name",
                "department": "Department",
                "semester": st.column_config.NumberColumn("Semester", format="%d"),
                "subjects_count": "Subjects",
                "total_obtained": "Total Marks",
                "total_max": "Max Marks",
                "overall_percentage": st.column_config.ProgressColumn(
                    "Overall %",
                    min_value=0,
                    max_value=100,
                    format="%.1f%%",
                ),
            },
        )

    bar_color = "#60A5FA" if dark_mode else "#3B82F6"
    line_color = "#93C5FD" if dark_mode else "#1D4ED8"

    students_with_marks = [s for s in summary if s["subjects_count"] > 0]
    subject_avgs = db.get_subject_averages()

    g1, g2 = st.columns(2)
    with g1:
        with st.container(border=True):
            st.markdown("#### 📊 Overall Percentage by Student")
            if students_with_marks:
                values = [
                    {
                        "Student": f"{s['name']} ({s['student_id']})",
                        "Percentage": s["overall_percentage"],
                    }
                    for s in students_with_marks
                ]
                st.vega_lite_chart(
                    values,
                    {
                        "mark": {
                            "type": "bar",
                            "cornerRadiusTopLeft": 6,
                            "cornerRadiusTopRight": 6,
                            "color": bar_color,
                        },
                        "encoding": {
                            "x": {
                                "field": "Student",
                                "type": "nominal",
                                "axis": {"labelAngle": -25},
                            },
                            "y": {
                                "field": "Percentage",
                                "type": "quantitative",
                                "scale": {"domain": [0, 100]},
                            },
                            "tooltip": [
                                {"field": "Student"},
                                {"field": "Percentage", "format": ".1f"},
                            ],
                        },
                        "height": 280,
                    },
                    width="stretch",
                )
            else:
                st.info("Add marks to see student performance.")

    with g2:
        with st.container(border=True):
            st.markdown("#### 📚 Average Score by Subject (%)")
            if subject_avgs:
                values = [
                    {"Subject": row["subject"], "Average %": row["avg_percentage"]}
                    for row in subject_avgs
                ]
                st.vega_lite_chart(
                    values,
                    {
                        "mark": {
                            "type": "bar",
                            "cornerRadiusTopLeft": 6,
                            "cornerRadiusTopRight": 6,
                            "color": line_color,
                        },
                        "encoding": {
                            "x": {
                                "field": "Subject",
                                "type": "nominal",
                                "axis": {"labelAngle": -25},
                            },
                            "y": {
                                "field": "Average %",
                                "type": "quantitative",
                                "scale": {"domain": [0, 100]},
                            },
                            "tooltip": [
                                {"field": "Subject"},
                                {"field": "Average %", "format": ".1f"},
                            ],
                        },
                        "height": 280,
                    },
                    width="stretch",
                )
            else:
                st.info("Add marks to see subject-wise averages.")

    sem_avgs = db.get_semester_averages()
    dept_counts = db.get_department_counts()

    g3, g4 = st.columns(2)
    with g3:
        with st.container(border=True):
            st.markdown("#### 📈 Average Performance by Semester (%)")
            if sem_avgs:
                values = [
                    {"Semester": row["semester_label"], "Average %": row["avg_percentage"]}
                    for row in sem_avgs
                ]
                st.vega_lite_chart(
                    values,
                    {
                        "mark": {
                            "type": "line",
                            "point": True,
                            "color": line_color,
                            "strokeWidth": 3,
                        },
                        "encoding": {
                            "x": {"field": "Semester", "type": "ordinal"},
                            "y": {
                                "field": "Average %",
                                "type": "quantitative",
                                "scale": {"domain": [0, 100]},
                            },
                            "tooltip": [
                                {"field": "Semester"},
                                {"field": "Average %", "format": ".1f"},
                            ],
                        },
                        "height": 280,
                    },
                    width="stretch",
                )
            else:
                st.info("Add marks to see semester-wise trends.")

    with g4:
        with st.container(border=True):
            st.markdown("#### 🏛️ Students by Department")
            if dept_counts:
                values = [
                    {"Department": row["department"], "Students": row["student_count"]}
                    for row in dept_counts
                ]
                st.vega_lite_chart(
                    values,
                    {
                        "mark": {
                            "type": "bar",
                            "cornerRadiusTopLeft": 6,
                            "cornerRadiusTopRight": 6,
                            "color": bar_color,
                        },
                        "encoding": {
                            "x": {"field": "Department", "type": "nominal"},
                            "y": {
                                "field": "Students",
                                "type": "quantitative",
                                "axis": {"tickMinStep": 1},
                            },
                            "tooltip": [{"field": "Department"}, {"field": "Students"}],
                        },
                        "height": 280,
                    },
                    width="stretch",
                )
            else:
                st.info("No department data yet.")


def render_students_tab() -> None:
    """Render full CRUD UI for Table 1: students (5 attributes)."""
    st.subheader("Students — Basic Information (5 Attributes)")

    with st.container(border=True):
        search_query = st.text_input(
            "Search Students",
            placeholder="Filter by Student ID, Name, or Department...",
            key="student_search",
        )
        students = db.get_all_students(search_query)

        if students:
            st.dataframe(
                students,
                width="stretch",
                hide_index=True,
                column_config={
                    "student_id": "Student ID",
                    "name": "Full Name",
                    "email": "Email",
                    "department": "Department",
                    "semester": st.column_config.NumberColumn("Semester", format="%d"),
                },
            )
        else:
            st.info("No matching students found.")

    all_students = db.get_all_students()
    with st.container(border=True):
        action = st.radio(
            "Student Action",
            ["➕ Add Student", "✏️ Update Student", "🗑️ Delete Student"],
            horizontal=True,
            key="student_crud_action",
        )

        if action == "➕ Add Student":
            with st.form("add_student_form", clear_on_submit=True):
                c1, c2 = st.columns(2)
                with c1:
                    new_id = st.text_input(
                        "Student ID / Roll No*", placeholder="e.g. 2310990001"
                    )
                    new_name = st.text_input(
                        "Full Name*", placeholder="e.g. Aarav Sharma"
                    )
                    new_email = st.text_input(
                        "Email*", placeholder="e.g. aarav@example.com"
                    )
                with c2:
                    new_dept = st.selectbox("Department*", DEPARTMENTS)
                    new_sem = st.number_input(
                        "Semester*", min_value=1, max_value=8, value=1, step=1
                    )
                submitted = st.form_submit_button(
                    "Save Student", type="primary", width="stretch"
                )

                if submitted:
                    if not new_id.strip() or not new_name.strip() or not new_email.strip():
                        st.error("Student ID, Full Name, and Email are required.")
                    else:
                        try:
                            db.add_student(
                                new_id, new_name, new_email, new_dept, int(new_sem)
                            )
                            st.success(f"Student '{new_name.strip()}' added.")
                            st.rerun()
                        except sqlite3.IntegrityError:
                            st.error(f"Student ID '{new_id.strip()}' already exists.")

        elif action == "✏️ Update Student":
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
                sid = selected_student["student_id"]

                with st.form("edit_student_form"):
                    c1, c2 = st.columns(2)
                    with c1:
                        edit_name = st.text_input(
                            "Full Name*",
                            value=selected_student["name"],
                            key=f"edit_name_{sid}",
                        )
                        edit_email = st.text_input(
                            "Email*",
                            value=selected_student["email"],
                            key=f"edit_email_{sid}",
                        )
                    with c2:
                        dept_index = (
                            DEPARTMENTS.index(selected_student["department"])
                            if selected_student["department"] in DEPARTMENTS
                            else len(DEPARTMENTS) - 1
                        )
                        edit_dept = st.selectbox(
                            "Department*",
                            DEPARTMENTS,
                            index=dept_index,
                            key=f"edit_dept_{sid}",
                        )
                        edit_sem = st.number_input(
                            "Semester*",
                            min_value=1,
                            max_value=8,
                            value=int(selected_student["semester"]),
                            step=1,
                            key=f"edit_sem_{sid}",
                        )
                    update_btn = st.form_submit_button(
                        "Update Student", type="primary", width="stretch"
                    )

                    if update_btn:
                        if not edit_name.strip() or not edit_email.strip():
                            st.error("Name and Email cannot be empty.")
                        else:
                            db.update_student(
                                sid,
                                edit_name,
                                edit_email,
                                edit_dept,
                                int(edit_sem),
                            )
                            st.success(f"Updated '{sid}'.")
                            st.rerun()

        else:
            if not all_students:
                st.info("No students to delete.")
            else:
                del_options = {
                    f"{s['student_id']} — {s['name']}": s["student_id"]
                    for s in all_students
                }
                del_label = st.selectbox(
                    "Select Student to Delete",
                    list(del_options.keys()),
                    key="delete_student_select",
                )
                st.warning(
                    "Deleting a student will also permanently remove all their marks."
                )
                confirm_del = st.checkbox(
                    "I understand and want to delete this student",
                    key="confirm_student_delete",
                )
                if st.button(
                    "Delete Student",
                    type="primary",
                    disabled=not confirm_del,
                    width="stretch",
                ):
                    db.delete_student(del_options[del_label])
                    st.success(f"Deleted student '{del_options[del_label]}'.")
                    st.rerun()


def render_marks_tab() -> None:
    """Render full CRUD UI for Table 2: marks, with 5 default subjects per semester."""
    st.subheader("Student Marks")

    all_students = db.get_all_students()
    if not all_students:
        with st.container(border=True):
            st.warning(
                "No students found in the database. Please add at least one student in **Students** first."
            )
        return

    with st.container(border=True):
        filter_options = {"All Students": None}
        for s in all_students:
            filter_options[f"{s['student_id']} — {s['name']} (Sem {s['semester']})"] = s[
                "student_id"
            ]

        selected_filter = st.selectbox(
            "Filter Marks by Student",
            list(filter_options.keys()),
            key="marks_student_filter",
        )
        marks = db.get_all_marks(filter_options[selected_filter])

        if marks:
            st.dataframe(
                marks,
                width="stretch",
                hide_index=True,
                column_config={
                    "mark_id": "Mark ID",
                    "student_id": "Student ID",
                    "student_name": "Student Name",
                    "subject": "Subject",
                    "marks_obtained": "Marks Obtained",
                    "max_marks": "Max Marks",
                    "percentage": st.column_config.ProgressColumn(
                        "Percentage",
                        min_value=0,
                        max_value=100,
                        format="%.1f%%",
                    ),
                },
            )
        else:
            st.info("No mark entries found for the selected filter.")

    all_marks = db.get_all_marks()
    student_map = {
        f"{s['student_id']} — {s['name']} (Sem {s['semester']})": s
        for s in all_students
    }
    student_labels = list(student_map.keys())

    with st.container(border=True):
        action = st.radio(
            "Marks Action",
            [
                "➕ Add Single Mark",
                "⚡ Quick Fill 5 Semester Subjects",
                "✏️ Update Marks",
                "🗑️ Delete Marks",
            ],
            horizontal=True,
            key="marks_crud_action",
        )

        if action == "➕ Add Single Mark":
            add_student_label = st.selectbox(
                "Select Student*", student_labels, key="add_mark_student_select"
            )
            chosen_student = student_map[add_student_label]
            sem_subjects = SEMESTER_SUBJECTS.get(int(chosen_student["semester"]), [])
            subject_choices = sem_subjects + ["Custom Subject..."]

            subject_choice = st.selectbox(
                f"Default Subjects (Semester {chosen_student['semester']})*",
                subject_choices,
                key=f"add_subj_choice_{chosen_student['student_id']}",
            )

            with st.form("add_mark_form", clear_on_submit=True):
                custom_subject = ""
                if subject_choice == "Custom Subject...":
                    custom_subject = st.text_input(
                        "Enter Custom Subject Name*",
                        placeholder="e.g. Cloud Security",
                    )
                c1, c2 = st.columns(2)
                with c1:
                    add_max = st.number_input(
                        "Max Marks*",
                        min_value=1.0,
                        max_value=100.0,
                        value=100.0,
                        step=1.0,
                    )
                with c2:
                    add_obtained = st.number_input(
                        "Marks Obtained (0-100)*",
                        min_value=0.0,
                        max_value=100.0,
                        value=0.0,
                        step=0.5,
                    )
                add_mark_btn = st.form_submit_button(
                    "Save Mark", type="primary", width="stretch"
                )

                if add_mark_btn:
                    final_subject = (
                        custom_subject.strip()
                        if subject_choice == "Custom Subject..."
                        else subject_choice
                    )
                    if not final_subject:
                        st.error("Subject name is required.")
                    elif not (0.0 <= add_obtained <= 100.0):
                        st.error("Marks obtained must be between 0 and 100.")
                    elif add_obtained > add_max:
                        st.error("Marks obtained cannot exceed Max Marks.")
                    else:
                        db.add_mark(
                            chosen_student["student_id"],
                            final_subject,
                            float(add_obtained),
                            float(add_max),
                        )
                        st.success(f"Added marks for '{final_subject}'.")
                        st.rerun()

        elif action == "⚡ Quick Fill 5 Semester Subjects":
            qf_student_label = st.selectbox(
                "Select Student*", student_labels, key="qf_student_select"
            )
            qf_student = student_map[qf_student_label]
            qf_sem = int(qf_student["semester"])
            default_five = SEMESTER_SUBJECTS.get(qf_sem, [])

            st.caption(
                f"Entering marks for all **5 default subjects** of **Semester {qf_sem}** for **{qf_student['name']}**:"
            )
            with st.form("quick_fill_form"):
                qf_max = st.number_input(
                    "Max Marks per Subject*",
                    min_value=1.0,
                    max_value=100.0,
                    value=100.0,
                    step=1.0,
                    key=f"qf_max_{qf_student['student_id']}",
                )
                scores: list[tuple[str, float]] = []
                for idx, subj in enumerate(default_five):
                    val = st.number_input(
                        f"{idx + 1}. {subj} (0-100)",
                        min_value=0.0,
                        max_value=100.0,
                        value=0.0,
                        step=0.5,
                        key=f"qf_subj_{qf_student['student_id']}_{idx}",
                    )
                    scores.append((subj, float(val)))

                qf_submit = st.form_submit_button(
                    "Save All 5 Subjects", type="primary", width="stretch"
                )
                if qf_submit:
                    out_of_range = [s for s, v in scores if not (0.0 <= v <= 100.0)]
                    invalid = [s for s, v in scores if v > qf_max]
                    if out_of_range:
                        st.error(
                            f"Marks must be between 0 and 100 for: {', '.join(out_of_range)}"
                        )
                    elif invalid:
                        st.error(
                            f"Marks cannot exceed Max Marks ({qf_max}) for: {', '.join(invalid)}"
                        )
                    else:
                        for subj, val in scores:
                            db.add_mark(
                                qf_student["student_id"], subj, val, float(qf_max)
                            )
                        st.success(
                            f"Saved all 5 Semester {qf_sem} subjects for {qf_student['name']}!"
                        )
                        st.rerun()

        elif action == "✏️ Update Marks":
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
                mid = selected_mark["mark_id"]

                current_student_idx = next(
                    (
                        idx
                        for idx, lbl in enumerate(student_labels)
                        if student_map[lbl]["student_id"] == selected_mark["student_id"]
                    ),
                    0,
                )

                with st.form("edit_mark_form"):
                    c1, c2 = st.columns(2)
                    with c1:
                        upd_student_label = st.selectbox(
                            "Student*",
                            student_labels,
                            index=current_student_idx,
                            key=f"upd_student_{mid}",
                        )
                        upd_subject = st.text_input(
                            "Subject*",
                            value=selected_mark["subject"],
                            key=f"upd_subject_{mid}",
                        )
                    with c2:
                        upd_max = st.number_input(
                            "Max Marks*",
                            min_value=1.0,
                            max_value=100.0,
                            value=min(float(selected_mark["max_marks"]), 100.0),
                            step=1.0,
                            key=f"upd_max_{mid}",
                        )
                        upd_obtained = st.number_input(
                            "Marks Obtained (0-100)*",
                            min_value=0.0,
                            max_value=100.0,
                            value=min(
                                max(float(selected_mark["marks_obtained"]), 0.0), 100.0
                            ),
                            step=0.5,
                            key=f"upd_obtained_{mid}",
                        )
                    upd_mark_btn = st.form_submit_button(
                        "Update Mark", type="primary", width="stretch"
                    )

                    if upd_mark_btn:
                        if not upd_subject.strip():
                            st.error("Subject name cannot be empty.")
                        elif not (0.0 <= upd_obtained <= 100.0):
                            st.error("Marks obtained must be between 0 and 100.")
                        elif upd_obtained > upd_max:
                            st.error("Marks obtained cannot exceed Max Marks.")
                        else:
                            db.update_mark(
                                int(mid),
                                student_map[upd_student_label]["student_id"],
                                upd_subject,
                                float(upd_obtained),
                                float(upd_max),
                            )
                            st.success(f"Updated mark #{mid}.")
                            st.rerun()

        else:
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
                    "Confirm mark deletion", key="confirm_mark_delete"
                )
                if st.button(
                    "Delete Mark",
                    type="primary",
                    disabled=not confirm_mark_del,
                    width="stretch",
                ):
                    db.delete_mark(int(del_mark_options[del_mark_label]))
                    st.success(f"Deleted mark #{del_mark_options[del_mark_label]}.")
                    st.rerun()


# -------------------- Main Layout --------------------

active_page, dark_mode = render_top_navbar()
apply_custom_styling(dark_mode)

st.markdown(
    """
    <div class="app-header">
        <h1>🎓 Student Academic Record Management</h1>
        <p>Manage basic student information (5 attributes) and subject marks with full CRUD support.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

render_metrics()
st.write("")

if active_page == "overview":
    render_overview_tab(dark_mode)
elif active_page == "students":
    render_students_tab()
else:
    render_marks_tab()
