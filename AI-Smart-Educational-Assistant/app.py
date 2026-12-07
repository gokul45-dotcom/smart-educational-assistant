"""
app.py
------
Main Streamlit web application for the AI Smart Educational Assistant.
Project: AI Smart Educational Assistant | Task ID: AI-AG-010
Student: GOKUL V (DAS015113) | Data Alcott Systems Internship
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

import plotly.graph_objects as go
import streamlit as st

from analytics import _HAS_PANDAS
from educational_assistant import EducationalAssistant

# ---------------------------------------------------------------------------
# Page Configuration & Custom Theme Styling
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Smart Educational Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    .main-header {
        background: linear-gradient(135deg, #312e81 0%, #4f46e5 60%, #0ea5e9 100%);
        padding: 1.5rem 2rem;
        border-radius: 16px;
        color: #ffffff;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 25px rgba(49, 46, 129, 0.18);
    }
    .main-header h1 {
        margin: 0;
        font-size: 1.85rem;
        font-weight: 700;
        color: #ffffff;
    }
    .main-header p {
        margin: 0.35rem 0 0 0;
        opacity: 0.92;
        font-size: 0.98rem;
    }
    .info-card {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        border-left: 5px solid #4f46e5;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        margin-bottom: 0.85rem;
    }
    .weak-card {
        background-color: #fff7ed;
        border: 1px solid #fed7aa;
        border-left: 5px solid #ea580c;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        margin-bottom: 0.75rem;
    }
    .success-card {
        background-color: #ecfdf5;
        border: 1px solid #a7f3d0;
        border-left: 5px solid #10b981;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        margin-bottom: 0.75rem;
    }
    .resource-card {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.1rem 1.25rem;
        margin-bottom: 0.9rem;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }
    .badge {
        display: inline-block;
        padding: 0.18rem 0.6rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        margin-right: 0.35rem;
        background-color: #e0e7ff;
        color: #3730a3;
    }
    .badge-green {
        background-color: #d1fae5;
        color: #065f46;
    }
    .badge-amber {
        background-color: #fef3c7;
        color: #92400e;
    }
    .badge-rose {
        background-color: #ffe4e6;
        color: #9f1239;
    }
    div[data-testid="stMetric"] {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        padding: 0.9rem 1rem;
        border-radius: 12px;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Assistant & Session State Helpers
# ---------------------------------------------------------------------------
def get_assistant() -> EducationalAssistant:
    """Initialize or return the EducationalAssistant instance in session_state."""
    if "assistant" not in st.session_state:
        st.session_state.assistant = EducationalAssistant(Path(__file__).resolve().parent)
    return st.session_state.assistant


def init_session_defaults() -> None:
    """Ensure required session keys exist."""
    defaults = {
        "active_student_id": None,
        "nav_page": "🏠 Student Dashboard",
        "chat_messages": [],
        "tutor_context": None,
        "current_quiz": None,
        "quiz_evaluation": None,
        "study_plan": None,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def render_banner(title: str, subtitle: str) -> None:
    """Render a consistent gradient page header."""
    st.markdown(
        f"""
        <div class="main-header">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_table(rows: List[Dict[str, Any]]) -> None:
    """Render tabular data via st.dataframe when Pandas is active, or Markdown table fallback."""
    if not rows:
        return
    if _HAS_PANDAS:
        st.dataframe(rows, use_container_width=True, hide_index=True)
        return
    headers = list(rows[0].keys())
    header_line = "| " + " | ".join(str(h) for h in headers) + " |"
    sep_line = "| " + " | ".join("---" for _ in headers) + " |"
    body_lines = [
        "| " + " | ".join(str(row.get(h, "")) for h in headers) + " |"
        for row in rows
    ]
    st.markdown("\n".join([header_line, sep_line] + body_lines))


# ---------------------------------------------------------------------------
# Login / Student Selection View
# ---------------------------------------------------------------------------
def render_login_page(assistant: EducationalAssistant) -> None:
    """Render the welcome, student selection, and new registration page."""
    render_banner(
        "🎓 AI Smart Educational Assistant",
        "Personalized Subject Tutoring • Adaptive Quizzes • TF-IDF Recommendations • Progress Analytics",
    )

    col_left, col_right = st.columns([1.25, 1], gap="large")

    with col_left:
        st.subheader("Select Your Student Profile")
        students = assistant.list_students()
        if not students:
            st.warning("No student profiles found. Please register a new profile on the right.")
        else:
            options_map = {
                f"{s['name']} ({s['student_id']}) — {s['skill_level']}": s["student_id"]
                for s in students
            }
            selected_label = st.selectbox(
                "Choose a student account",
                list(options_map.keys()),
                index=0,
            )
            chosen_id = options_map[selected_label]
            chosen_student = assistant.get_student(chosen_id)

            if chosen_student:
                summary = assistant.analytics.compute_summary(chosen_student, assistant.subjects_data)
                st.markdown(
                    f"""
                    <div class="info-card">
                        <strong>👤 {chosen_student['name']}</strong> &nbsp;|&nbsp;
                        <span class="badge">{chosen_student['student_id']}</span>
                        <span class="badge badge-green">{chosen_student['skill_level']}</span><br/>
                        <small>📧 {chosen_student.get('email', '')} &nbsp;•&nbsp;
                        ⏱️ Target: {chosen_student.get('daily_study_hours', 2.0)} hrs/day &nbsp;•&nbsp;
                        📝 Quizzes: {summary['total_quizzes']} &nbsp;•&nbsp;
                        ✅ Topics: {summary['completed_topics_count']}/{summary['total_topics_count']}</small>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            c1, c2 = st.columns(2)
            with c1:
                if st.button("🚀 Enter Student Portal", type="primary", use_container_width=True):
                    st.session_state.active_student_id = chosen_id
                    st.session_state.nav_page = "🏠 Student Dashboard"
                    st.session_state.chat_messages = []
                    st.session_state.current_quiz = None
                    st.session_state.quiz_evaluation = None
                    st.rerun()
            with c2:
                if st.button("👩‍🏫 Open Parent / Teacher View", use_container_width=True):
                    st.session_state.active_student_id = chosen_id
                    st.session_state.nav_page = "👩‍🏫 Parent / Teacher Dashboard"
                    st.rerun()

        st.markdown("---")
        st.markdown("#### Supported Curriculum Subjects")
        subj_cols = st.columns(4)
        for idx, (subj_name, info) in enumerate(assistant.subjects_data.items()):
            with subj_cols[idx % 4]:
                st.markdown(
                    f"""
                    <div class="resource-card" style="text-align:center;">
                        <div style="font-size:1.7rem;">{info.get('icon', '📘')}</div>
                        <strong>{subj_name}</strong><br/>
                        <small>{len(info.get('topics', {}))} Topics</small>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    with col_right:
        st.subheader("Create New Student Profile")
        with st.form("register_student_form"):
            new_name = st.text_input("Full Name", placeholder="e.g., Ananya Rao")
            new_id = st.text_input("Student Code / ID", placeholder="e.g., DAS015120")
            new_email = st.text_input("Email Address", placeholder="ananya@dataalcott.edu")
            new_level = st.selectbox("Current Skill Level", ["Beginner", "Intermediate", "Advanced"])
            new_hours = st.slider("Daily Study Hours", min_value=0.5, max_value=6.0, value=2.0, step=0.5)
            new_subjects = st.multiselect(
                "Preferred Subjects",
                list(assistant.subjects_data.keys()),
                default=["Python", "Data Science"],
            )
            submitted = st.form_submit_button("✨ Register & Sign In", use_container_width=True)

            if submitted:
                try:
                    created = assistant.create_student(
                        name=new_name,
                        student_id=new_id,
                        email=new_email,
                        skill_level=new_level,
                        preferred_subjects=new_subjects,
                        daily_study_hours=new_hours,
                    )
                    st.session_state.active_student_id = created["student_id"]
                    st.session_state.nav_page = "🏠 Student Dashboard"
                    st.success(f"Welcome, {created['name']}! Profile created.")
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))


# ---------------------------------------------------------------------------
# Sidebar Navigation
# ---------------------------------------------------------------------------
def render_sidebar(assistant: EducationalAssistant, student: Dict[str, Any]) -> str:
    """Render sidebar profile card, skill switcher, and page navigation."""
    with st.sidebar:
        st.markdown("### 🎓 AI Smart Assistant")
        summary = assistant.analytics.compute_summary(student, assistant.subjects_data)

        st.markdown(
            f"""
            <div class="info-card">
                <strong>{student['name']}</strong><br/>
                <small>ID: <code>{student['student_id']}</code> &nbsp;|&nbsp; {student['skill_level']}</small>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.progress(
            min(1.0, summary["completion_percentage"] / 100.0),
            text=f"Curriculum: {summary['completion_percentage']}% ({summary['completed_topics_count']}/{summary['total_topics_count']} topics)",
        )

        # Live Skill Level Updater
        skill_options = ["Beginner", "Intermediate", "Advanced"]
        current_idx = skill_options.index(student.get("skill_level", "Beginner"))
        new_skill = st.selectbox("Skill Level (Personalizes AI Tutor)", skill_options, index=current_idx)
        if new_skill != student.get("skill_level"):
            assistant.update_student_profile(student["student_id"], skill_level=new_skill)
            st.toast(f"Skill level updated to {new_skill}!")
            st.rerun()

        st.markdown("---")
        pages = [
            "🏠 Student Dashboard",
            "🤖 AI Tutor Chatbot",
            "📝 Quiz Center",
            "📈 Learning Analytics",
            "📅 7-Day Study Plan",
            "📚 Resource Recommendations",
            "✅ Student Progress",
            "👩‍🏫 Parent / Teacher Dashboard",
        ]
        current_page = st.session_state.get("nav_page", pages[0])
        if current_page not in pages:
            current_page = pages[0]

        selected_page = st.radio(
            "Navigation",
            pages,
            index=pages.index(current_page),
            label_visibility="collapsed",
        )
        st.session_state.nav_page = selected_page

        st.markdown("---")
        if st.button("🔄 Switch / Logout Student", use_container_width=True):
            st.session_state.active_student_id = None
            st.session_state.chat_messages = []
            st.session_state.current_quiz = None
            st.session_state.quiz_evaluation = None
            st.rerun()

        st.caption("Data Alcott Systems • Task AI-AG-010")
        return selected_page


# ---------------------------------------------------------------------------
# Page 1: Student Dashboard
# ---------------------------------------------------------------------------
def render_dashboard_page(assistant: EducationalAssistant, student: Dict[str, Any]) -> None:
    """Render student overview dashboard with KPIs, feedback, and quick actions."""
    render_banner(
        f"🏠 Welcome back, {student['name']}!",
        f"Student Code: {student['student_id']} • Skill Level: {student['skill_level']} • Daily Target: {student.get('daily_study_hours', 2.0)} hrs",
    )

    summary = assistant.analytics.compute_summary(student, assistant.subjects_data)
    feedback = assistant.analytics.generate_personalized_feedback(student, assistant.subjects_data)
    subj_rows = assistant.analytics.get_subject_records(student, assistant.subjects_data)

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Average Quiz Score", f"{summary['average_score']}%", delta=summary["trend"])
    k2.metric("Quizzes Completed", summary["total_quizzes"], delta=f"Best: {summary['highest_score']}%")
    k3.metric(
        "Topics Mastered",
        f"{summary['completed_topics_count']} / {summary['total_topics_count']}",
        delta=f"{summary['completion_percentage']}%",
    )
    k4.metric("Recommended Quiz Level", feedback["next_difficulty"])

    col_main, col_side = st.columns([1.35, 1], gap="large")

    with col_main:
        st.subheader("Personalized AI Feedback")
        st.markdown(
            f"""
            <div class="success-card">
                <strong>💡 {feedback['headline']}</strong><br/>
                {feedback['encouragement']}
            </div>
            """,
            unsafe_allow_html=True,
        )

        f1, f2 = st.columns(2)
        with f1:
            st.markdown("**🌟 Strengths**")
            for s in feedback["strengths"]:
                st.markdown(f"- {s}")
        with f2:
            st.markdown("**🎯 Focus Areas**")
            for a in feedback["areas_to_improve"]:
                st.markdown(f"- {a}")

        st.markdown("**Recent Quiz History**")
        quiz_records = assistant.analytics.get_quiz_records(student)
        if not quiz_records:
            st.info("No quizzes taken yet. Head to **📝 Quiz Center** to take your first quiz!")
        else:
            display_rows = [
                {
                    "Date": r["timestamp"],
                    "Subject": r["subject"],
                    "Difficulty": r["difficulty"],
                    "Marks": f"{r['score']}/{r['total']}",
                    "Score (%)": r["percentage"],
                }
                for r in reversed(quiz_records[-5:])
            ]
            render_table(display_rows)

    with col_side:
        st.subheader("Subject Progress")
        for row in subj_rows:
            icon = assistant.subjects_data.get(row["subject"], {}).get("icon", "📘")
            st.markdown(
                f"**{icon} {row['subject']}** — {row['completed_topics']}/{row['total_topics']} topics "
                f"*(Avg Quiz: {row['avg_score']}%)*"
            )
            st.progress(min(1.0, float(row["completion_pct"]) / 100.0))

        st.markdown("---")
        st.subheader("Export Progress Report")
        report = assistant.generate_pdf_report(student["student_id"])
        st.download_button(
            label="📄 Download PDF Progress Report",
            data=report["bytes"],
            file_name=report["filename"],
            mime="application/pdf",
            type="primary",
            use_container_width=True,
        )
        st.caption(f"Saved copy: `{report['path']}`")


# ---------------------------------------------------------------------------
# Page 2: AI Tutor Chatbot
# ---------------------------------------------------------------------------
def render_tutor_page(assistant: EducationalAssistant, student: Dict[str, Any]) -> None:
    """Render the interactive NLP-powered AI Tutoring Chatbot."""
    render_banner(
        "🤖 AI Subject Tutor Chatbot",
        f"Personalized explanations for {student['skill_level']} level across Python, Data Science, Math & Web Dev",
    )

    top_col1, top_col2 = st.columns([1.2, 2])
    with top_col1:
        subj_filter = st.selectbox(
            "Subject Context",
            ["Auto-Detect"] + list(assistant.subjects_data.keys()),
        )
    with top_col2:
        st.markdown("**Quick Starter Questions:**")
        q_cols = st.columns(3)
        starter_prompts = [
            "Explain Python dictionaries",
            "How does Gradient Descent work?",
            "What is TF-IDF and Cosine Similarity?",
        ]
        for idx, sp in enumerate(starter_prompts):
            if q_cols[idx].button(sp, key=f"starter_{idx}", use_container_width=True):
                st.session_state["pending_tutor_prompt"] = sp

    # Initialize welcome message once
    if not st.session_state.chat_messages:
        st.session_state.chat_messages.append({
            "role": "assistant",
            "content": (
                f"Hi **{student['name']}**! Ask me anything about **Python**, **Data Science**, "
                f"**Mathematics**, or **Web Development**. I will explain it clearly for your "
                f"**{student['skill_level']}** skill level with examples!"
            ),
            "meta": None,
        })

    # Render chat history
    for idx, msg in enumerate(st.session_state.chat_messages):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            meta = msg.get("meta")
            if meta and meta.get("is_topic_match"):
                st.markdown(
                    f"<span class='badge'>Subject: {meta['detected_subject']}</span>"
                    f"<span class='badge badge-green'>Topic: {meta['detected_topic']}</span>"
                    f"<span class='badge badge-amber'>Match Confidence: {int(meta['confidence'] * 100)}%</span>",
                    unsafe_allow_html=True,
                )
                if meta.get("code_example"):
                    st.markdown("**Example:**")
                    st.code(meta["code_example"], language="python")
                if meta.get("key_takeaways"):
                    st.markdown("**Key Takeaways:**")
                    for tk in meta["key_takeaways"]:
                        st.markdown(f"- {tk}")
                if meta.get("practice_tip"):
                    st.info(f"💪 **Practice Challenge:** {meta['practice_tip']}")

                # Allow marking discussed topic as completed
                subj = meta["detected_subject"]
                topic = meta["detected_topic"]
                completed_list = student.get("completed_topics", {}).get(subj, [])
                if topic in completed_list:
                    st.caption(f"✅ '{topic}' is marked as completed in your progress tracker.")
                else:
                    if st.button(f"✅ Mark '{topic}' Completed", key=f"mark_done_{idx}"):
                        assistant.toggle_topic_completion(student["student_id"], subj, topic, True)
                        st.toast(f"Marked '{topic}' completed!")
                        st.rerun()

    # Read user input from either chat_input or quick prompt button
    user_query = st.chat_input("Ask a question (e.g., 'Explain Pandas DataFrames' or 'How do CSS Grids work?')")
    if "pending_tutor_prompt" in st.session_state:
        user_query = st.session_state.pop("pending_tutor_prompt")

    if user_query:
        st.session_state.chat_messages.append({"role": "user", "content": user_query, "meta": None})

        response = assistant.tutor.answer_question(
            question=user_query,
            skill_level=student.get("skill_level", "Beginner"),
            preferred_subject=subj_filter,
            last_context=st.session_state.get("tutor_context"),
        )
        if response.get("is_topic_match"):
            st.session_state.tutor_context = {
                "subject": response["detected_subject"],
                "topic": response["detected_topic"],
            }
            assistant.record_chat_interaction(
                student["student_id"],
                user_query,
                response["detected_subject"],
                response["detected_topic"],
            )

        st.session_state.chat_messages.append({
            "role": "assistant",
            "content": response["answer"],
            "meta": response,
        })
        st.rerun()


# ---------------------------------------------------------------------------
# Page 3: Quiz Generation & Evaluation
# ---------------------------------------------------------------------------
def render_quiz_page(assistant: EducationalAssistant, student: Dict[str, Any]) -> None:
    """Render quiz configuration, interactive MCQ form, and automatic evaluation."""
    render_banner(
        "📝 Adaptive Quiz Center",
        "Test your skills with Easy, Medium, Hard, or Adaptive difficulty MCQs and instant explanations",
    )

    with st.expander("⚙️ Configure New Quiz", expanded=(st.session_state.current_quiz is None)):
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            q_subject = st.selectbox("Subject", assistant.quiz_gen.get_subjects())
        with c2:
            topics_for_subj = ["All Topics"] + assistant.quiz_gen.get_topics(q_subject)
            q_topic = st.selectbox("Topic Filter", topics_for_subj)
        with c3:
            q_difficulty = st.selectbox("Difficulty", ["Adaptive", "Easy", "Medium", "Hard", "Mixed"])
        with c4:
            q_count = st.slider("Questions", min_value=3, max_value=10, value=5)

        if q_difficulty == "Adaptive":
            predicted_diff = assistant.quiz_gen.determine_adaptive_difficulty(student, q_subject)
            st.info(
                f"🧠 **Adaptive Mode:** Based on your past performance and skill level, "
                f"the assistant recommends **{predicted_diff}** difficulty for **{q_subject}**."
            )

        if st.button("🎯 Generate Quiz", type="primary"):
            quiz_bundle = assistant.quiz_gen.generate_quiz(
                subject=q_subject,
                difficulty=q_difficulty,
                num_questions=q_count,
                topic=q_topic,
                student=student,
            )
            if not quiz_bundle["questions"]:
                st.warning("No questions matched those filters. Try selecting 'All Topics'.")
            else:
                st.session_state.current_quiz = quiz_bundle
                st.session_state.quiz_evaluation = None
                st.rerun()

    quiz_bundle = st.session_state.current_quiz
    eval_result = st.session_state.quiz_evaluation

    if quiz_bundle and eval_result is None:
        questions = quiz_bundle["questions"]
        st.markdown(
            f"### {quiz_bundle['subject']} Quiz "
            f"*(Difficulty: **{quiz_bundle['resolved_difficulty']}** • {len(questions)} Questions)*"
        )
        with st.form("active_quiz_form"):
            user_answers: Dict[str, str] = {}
            for idx, q in enumerate(questions, start=1):
                st.markdown(f"**Q{idx}. [{q['topic']} • {q['difficulty']}]** {q['question']}")
                choice = st.radio(
                    f"Select answer for Q{idx}",
                    q["options"],
                    index=None,
                    key=f"quiz_opt_{q['id']}",
                    label_visibility="collapsed",
                )
                user_answers[q["id"]] = choice
                st.markdown("---")

            submitted = st.form_submit_button("✅ Submit Quiz & Evaluate", type="primary", use_container_width=True)
            if submitted:
                unanswered = [i + 1 for i, q in enumerate(questions) if user_answers.get(q["id"]) is None]
                if unanswered:
                    st.warning(f"Please answer all questions before submitting (missing Q: {unanswered}).")
                else:
                    result = assistant.quiz_gen.evaluate_quiz(questions, user_answers)
                    assistant.record_quiz_attempt(
                        student_id=student["student_id"],
                        subject=quiz_bundle["subject"],
                        difficulty=quiz_bundle["resolved_difficulty"],
                        eval_result=result,
                    )
                    st.session_state.quiz_evaluation = result
                    st.rerun()

    if eval_result is not None:
        passed = eval_result["passed"]
        banner_class = "success-card" if passed else "weak-card"
        status_emoji = "🎉 Passed!" if passed else "📘 Keep Practicing!"
        st.markdown(
            f"""
            <div class="{banner_class}">
                <h3>{status_emoji} Score: {eval_result['score']} / {eval_result['total']} ({eval_result['percentage']}%) — Grade {eval_result['grade']}</h3>
                <p>Your quiz result has been saved to your learning history.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.subheader("Answer Review & Explanations")
        for item in eval_result["details"]:
            icon = "✅" if item["is_correct"] else "❌"
            with st.expander(f"{icon} Q{item['number']}: {item['question']}", expanded=(not item["is_correct"])):
                st.markdown(f"- **Your Answer:** `{item['user_answer']}`")
                st.markdown(f"- **Correct Answer:** `{item['correct_answer']}`")
                st.info(f"**Explanation:** {item['explanation']}")

        if st.button("🔁 Take Another Quiz", type="primary"):
            st.session_state.current_quiz = None
            st.session_state.quiz_evaluation = None
            st.rerun()


# ---------------------------------------------------------------------------
# Page 4: Learning Analytics
# ---------------------------------------------------------------------------
def render_analytics_page(assistant: EducationalAssistant, student: Dict[str, Any]) -> None:
    """Render interactive Plotly analytics charts and weak-area diagnostics."""
    render_banner(
        "📈 Performance Analytics & Insights",
        "Interactive score trends, subject comparisons, weak topic detection, and personalized feedback",
    )

    summary = assistant.analytics.compute_summary(student, assistant.subjects_data)
    quiz_records = assistant.analytics.get_quiz_records(student)
    subj_rows = assistant.analytics.get_subject_records(student, assistant.subjects_data)
    weak_info = assistant.analytics.identify_weak_areas(student, assistant.subjects_data)
    feedback = assistant.analytics.generate_personalized_feedback(student, assistant.subjects_data)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Average Score", f"{summary['average_score']}%")
    m2.metric("Highest Score", f"{summary['highest_score']}%")
    m3.metric("Lowest Score", f"{summary['lowest_score']}%")
    m4.metric("Questions Answered", summary["total_questions"], delta=f"{summary['total_correct']} correct")

    if not quiz_records:
        st.info("Take at least one quiz in **📝 Quiz Center** to unlock interactive trend charts!")
    else:
        c1, c2 = st.columns(2, gap="large")
        with c1:
            fig_trend = go.Figure()
            subjects_in_hist = sorted({r["subject"] for r in quiz_records})
            for subj_name in subjects_in_hist:
                s_recs = [r for r in quiz_records if r["subject"] == subj_name]
                fig_trend.add_trace(go.Scatter(
                    x=[r["attempt_number"] for r in s_recs],
                    y=[r["percentage"] for r in s_recs],
                    mode="lines+markers",
                    name=subj_name,
                    text=[f"{r['timestamp']} | {r['difficulty']} ({r['score']}/{r['total']})" for r in s_recs],
                ))
            fig_trend.add_hline(y=75, line_dash="dash", line_color="#94a3b8", annotation_text="Target (75%)")
            fig_trend.update_layout(
                title="Quiz Score Trend Over Attempts",
                xaxis_title="Attempt #",
                yaxis_title="Score (%)",
                yaxis_range=[0, 105],
                height=380,
            )
            st.plotly_chart(fig_trend, use_container_width=True)

        with c2:
            fig_subj = go.Figure()
            fig_subj.add_trace(go.Bar(
                name="Avg Quiz Score (%)",
                x=[r["subject"] for r in subj_rows],
                y=[r["avg_score"] for r in subj_rows],
                marker_color="#4f46e5",
            ))
            fig_subj.add_trace(go.Bar(
                name="Topic Completion (%)",
                x=[r["subject"] for r in subj_rows],
                y=[r["completion_pct"] for r in subj_rows],
                marker_color="#0ea5e9",
            ))
            fig_subj.update_layout(
                barmode="group",
                title="Subject Mastery: Quiz Score vs Topic Completion",
                yaxis_range=[0, 105],
                height=380,
            )
            st.plotly_chart(fig_subj, use_container_width=True)

    st.markdown("---")
    w1, w2 = st.columns(2, gap="large")
    with w1:
        st.subheader("🚨 Weak Subjects & Topics (<75%)")
        if not weak_info["weak_topics"] and not weak_info["weak_subjects"]:
            st.markdown(
                "<div class='success-card'>No weak areas detected right now! Keep up the great momentum.</div>",
                unsafe_allow_html=True,
            )
        else:
            if weak_info["weak_subjects"]:
                st.markdown(f"**Subjects Needing Attention:** {', '.join(weak_info['weak_subjects'])}")
            for wt in weak_info["weak_topics"]:
                st.markdown(
                    f"""
                    <div class="weak-card">
                        <strong>{wt['subject']} → {wt['topic']}</strong><br/>
                        Accuracy: <strong>{wt['accuracy']}%</strong> ({wt['correct']}/{wt['total']} questions)
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    with w2:
        st.subheader("💬 Personalized Coaching Tips")
        st.markdown(f"**{feedback['headline']}**")
        st.write(feedback["encouragement"])
        for tip in feedback["learning_tips"]:
            st.markdown(f"- {tip}")

        report = assistant.generate_pdf_report(student["student_id"])
        st.download_button(
            "📥 Export Analytics & Feedback (PDF)",
            data=report["bytes"],
            file_name=report["filename"],
            mime="application/pdf",
            use_container_width=True,
        )


# ---------------------------------------------------------------------------
# Page 5: Personalized 7-Day Study Plan
# ---------------------------------------------------------------------------
def render_study_plan_page(assistant: EducationalAssistant, student: Dict[str, Any]) -> None:
    """Render customizable 7-day personalized study roadmap."""
    render_banner(
        "📅 Personalized 7-Day Study Plan",
        "Automatically prioritizes your weak topics, pending curriculum items, and daily study budget",
    )

    c1, c2, c3 = st.columns([1, 1.2, 1])
    with c1:
        hours = st.slider(
            "Daily Study Time (hours)",
            min_value=0.5,
            max_value=5.0,
            value=float(student.get("daily_study_hours", 2.0)),
            step=0.5,
        )
    with c2:
        focus_subj = st.selectbox(
            "Weekly Focus",
            ["Balanced (All Subjects)"] + list(assistant.subjects_data.keys()),
        )
    with c3:
        st.write("")
        st.write("")
        generate_clicked = st.button("🗓️ Generate / Refresh 7-Day Plan", type="primary", use_container_width=True)

    weak_info = assistant.analytics.identify_weak_areas(student, assistant.subjects_data)
    pending_list = assistant.get_pending_topics_list(student["student_id"])

    if generate_clicked or st.session_state.study_plan is None:
        if hours != student.get("daily_study_hours"):
            assistant.update_student_profile(student["student_id"], daily_study_hours=hours)
        st.session_state.study_plan = assistant.planner.generate_7_day_plan(
            student=student,
            subjects_data=assistant.subjects_data,
            weak_topics=weak_info["weak_topics"],
            pending_topics=pending_list,
            daily_hours=hours,
            focus_subject=focus_subj,
        )

    plan = st.session_state.study_plan
    for day_item in plan:
        badge_cls = "badge-rose" if "High" in day_item["priority"] else "badge"
        with st.container():
            st.markdown(
                f"""
                <div class="resource-card">
                    <span class="badge">{day_item['day']}</span>
                    <span class="{badge_cls}">{day_item['priority']}</span>
                    <span class="badge badge-green">⏱️ {day_item['duration_hours']} hrs</span>
                    <h4 style="margin:0.45rem 0 0.25rem 0;">{day_item['theme']}: {day_item['subject']} → {day_item['topic']}</h4>
                </div>
                """,
                unsafe_allow_html=True,
            )
            a_col, g_col = st.columns([2, 1])
            with a_col:
                for act in day_item["activities"]:
                    st.markdown(f"- {act}")
            with g_col:
                st.info(f"**Goal:** {day_item['goal']}")

    # Allow downloading plan as Markdown
    md_lines = [f"# 7-Day Study Plan for {student['name']} ({student['student_id']})\n"]
    for d in plan:
        md_lines.append(f"## {d['day']} - {d['theme']} ({d['subject']}: {d['topic']})")
        md_lines.append(f"**Duration:** {d['duration_hours']} hrs | **Priority:** {d['priority']}")
        for act in d["activities"]:
            md_lines.append(f"- {act}")
        md_lines.append(f"**Goal:** {d['goal']}\n")
    st.download_button(
        "⬇️ Download Study Plan (.md)",
        data="\n".join(md_lines),
        file_name=f"{student['student_id']}_7_day_study_plan.md",
        mime="text/markdown",
    )


# ---------------------------------------------------------------------------
# Page 6: TF-IDF Content Recommendations
# ---------------------------------------------------------------------------
def render_recommendations_page(assistant: EducationalAssistant, student: Dict[str, Any]) -> None:
    """Render personalized TF-IDF + Cosine Similarity resource recommendations."""
    render_banner(
        "📚 Smart Content Recommendations",
        "Powered by Scikit-learn TF-IDF Vectorization & Cosine Similarity tailored to your weak areas",
    )

    tab_personal, tab_search = st.tabs(["🎯 Personalized For You", "🔎 Search Learning Library"])

    with tab_personal:
        weak_info = assistant.analytics.identify_weak_areas(student, assistant.subjects_data)
        pending_list = assistant.get_pending_topics_list(student["student_id"])
        recs = assistant.recommender.recommend_for_student(
            student=student,
            weak_topics=weak_info["weak_topics"],
            weak_subjects=weak_info["weak_subjects"],
            pending_topics=pending_list,
            top_k=6,
        )
        st.caption(
            "These resources are ranked using TF-IDF cosine similarity against your weak topics, "
            f"pending subjects, and **{student['skill_level']}** skill level."
        )
        _render_resource_cards(recs)

    with tab_search:
        sc1, sc2, sc3 = st.columns([2, 1, 1])
        with sc1:
            query = st.text_input(
                "Describe what you want to learn",
                placeholder="e.g., cosine similarity nlp, pandas missing values, css grid",
            )
        with sc2:
            s_filter = st.selectbox("Subject", ["All Subjects"] + list(assistant.subjects_data.keys()))
        with sc3:
            d_filter = st.selectbox("Difficulty", ["All Levels", "Beginner", "Intermediate", "Advanced"])

        results = assistant.recommender.recommend_by_query(
            query=query,
            subject_filter=s_filter,
            difficulty_filter=d_filter,
            top_k=8,
        )
        if not results:
            st.warning("No resources matched your selected filters.")
        else:
            _render_resource_cards(results)


def _render_resource_cards(resources: List[Dict[str, Any]]) -> None:
    """Helper to display styled learning resource cards."""
    cols = st.columns(2, gap="medium")
    for idx, res in enumerate(resources):
        with cols[idx % 2]:
            st.markdown(
                f"""
                <div class="resource-card">
                    <span class="badge">{res.get('subject', '')}</span>
                    <span class="badge badge-green">{res.get('type', 'Resource')}</span>
                    <span class="badge badge-amber">{res.get('difficulty', '')} • {res.get('duration', '')}</span>
                    <h4 style="margin:0.5rem 0 0.3rem 0;">{res.get('title', '')}</h4>
                    <p style="font-size:0.92rem; color:#334155; margin-bottom:0.5rem;">{res.get('description', '')}</p>
                    <small><strong>Topic:</strong> {res.get('topic', '')} &nbsp;|&nbsp;
                    <strong>Relevance:</strong> {res.get('similarity_score', 0)}%</small><br/>
                    <small style="color:#4f46e5;">✨ {res.get('reason', '')}</small><br/>
                    <a href="{res.get('url', '#')}" target="_blank">Open Learning Resource ↗</a>
                </div>
                """,
                unsafe_allow_html=True,
            )


# ---------------------------------------------------------------------------
# Page 7: Student Progress Tracker
# ---------------------------------------------------------------------------
def render_progress_page(assistant: EducationalAssistant, student: Dict[str, Any]) -> None:
    """Render interactive topic checklist (completed vs pending) and learning log."""
    render_banner(
        "✅ Learning Progress Tracker",
        "Track completed and pending curriculum topics—changes save automatically to JSON",
    )

    progress = assistant.analytics.get_topic_progress(student, assistant.subjects_data)
    summary = assistant.analytics.compute_summary(student, assistant.subjects_data)

    st.progress(
        min(1.0, summary["completion_percentage"] / 100.0),
        text=f"Overall Mastery: {summary['completed_topics_count']} of {summary['total_topics_count']} topics completed ({summary['completion_percentage']}%)",
    )

    subj_tabs = st.tabs([f"{info.get('icon', '📘')} {subj}" for subj, info in assistant.subjects_data.items()])
    for tab, (subj, info) in zip(subj_tabs, assistant.subjects_data.items()):
        with tab:
            done_topics = set(progress[subj]["completed"])
            pending_topics = progress[subj]["pending"]

            c_done, c_pend = st.columns(2, gap="large")
            with c_done:
                st.markdown(f"#### Completed ({len(done_topics)})")
                if not done_topics:
                    st.caption("No topics completed in this subject yet.")
            with c_pend:
                st.markdown(f"#### Pending ({len(pending_topics)})")
                if not pending_topics:
                    st.success("All topics in this subject are completed!")

            st.markdown("---")
            st.markdown("**Update Topic Status:**")
            for topic_name, topic_data in info.get("topics", {}).items():
                is_done = topic_name in done_topics
                checked = st.checkbox(
                    f"{topic_name} — *{topic_data.get('summary', '')}*",
                    value=is_done,
                    key=f"chk_{student['student_id']}_{subj}_{topic_name}",
                )
                if checked != is_done:
                    assistant.toggle_topic_completion(student["student_id"], subj, topic_name, checked)
                    st.toast(f"{'Completed' if checked else 'Reopened'}: {topic_name}")
                    st.rerun()

    st.markdown("---")
    st.subheader("Recent AI Tutor Questions")
    chats = student.get("chat_history", [])
    if not chats:
        st.caption("No AI Tutor questions logged yet.")
    else:
        for ch in reversed(chats[-8:]):
            st.markdown(
                f"- `{ch.get('timestamp', '')}` — **{ch.get('question', '')}** "
                f"*({ch.get('detected_subject') or 'General'} → {ch.get('detected_topic') or 'Overview'})*"
            )


# ---------------------------------------------------------------------------
# Page 8: Parent / Teacher Dashboard
# ---------------------------------------------------------------------------
def render_parent_teacher_page(assistant: EducationalAssistant) -> None:
    """Render multi-student cohort monitoring dashboard for parents & teachers."""
    render_banner(
        "👩‍🏫 Parent / Teacher Monitoring Dashboard",
        "Compare student progress across the cohort, detect struggling topics early, and export reports",
    )

    students = assistant.list_students()
    if not students:
        st.warning("No students available.")
        return

    cohort_rows = assistant.analytics.build_cohort_records(students, assistant.subjects_data)

    avg_cohort_score = round(sum(r["Avg Score (%)"] for r in cohort_rows) / len(cohort_rows), 1)
    avg_cohort_comp = round(sum(r["Completion (%)"] for r in cohort_rows) / len(cohort_rows), 1)

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Students", len(cohort_rows))
    c2.metric("Cohort Avg Score", f"{avg_cohort_score}%")
    c3.metric("Cohort Avg Completion", f"{avg_cohort_comp}%")

    fig_cohort = go.Figure()
    fig_cohort.add_trace(go.Bar(
        name="Avg Score (%)",
        x=[r["Name"] for r in cohort_rows],
        y=[r["Avg Score (%)"] for r in cohort_rows],
        marker_color="#4f46e5",
    ))
    fig_cohort.add_trace(go.Bar(
        name="Completion (%)",
        x=[r["Name"] for r in cohort_rows],
        y=[r["Completion (%)"] for r in cohort_rows],
        marker_color="#0ea5e9",
    ))
    fig_cohort.update_layout(
        barmode="group",
        title="Cohort Comparison: Quiz Average vs Curriculum Completion",
        yaxis_range=[0, 105],
        height=370,
    )
    st.plotly_chart(fig_cohort, use_container_width=True)

    st.subheader("Student Cohort Overview")
    render_table(cohort_rows)

    st.markdown("---")
    st.subheader("Inspect Individual Student Report")
    id_map = {f"{s['name']} ({s['student_id']})": s["student_id"] for s in students}
    selected_label = st.selectbox("Select Student to Inspect", list(id_map.keys()))
    inspected_id = id_map[selected_label]
    inspected = assistant.get_student(inspected_id)

    if inspected:
        feedback = assistant.analytics.generate_personalized_feedback(inspected, assistant.subjects_data)
        weak_info = assistant.analytics.identify_weak_areas(inspected, assistant.subjects_data)
        col_a, col_b = st.columns([1.4, 1])
        with col_a:
            st.markdown(f"**Teacher Summary for {inspected['name']}:** {feedback['headline']}")
            st.write(feedback["encouragement"])
            if weak_info["weak_topics"]:
                st.markdown("**Topics Needing Mentor Support:**")
                for wt in weak_info["weak_topics"]:
                    st.markdown(f"- {wt['subject']} → {wt['topic']} ({wt['accuracy']}%)")
            else:
                st.success("No weak topics flagged for this student.")
        with col_b:
            report = assistant.generate_pdf_report(inspected_id)
            st.download_button(
                f"📄 Download {inspected['name']}'s PDF Report",
                data=report["bytes"],
                file_name=report["filename"],
                mime="application/pdf",
                type="primary",
                use_container_width=True,
            )


# ---------------------------------------------------------------------------
# Main App Entrypoint
# ---------------------------------------------------------------------------
def main() -> None:
    """Run the Streamlit application router."""
    init_session_defaults()
    assistant = get_assistant()

    active_id = st.session_state.get("active_student_id")
    if not active_id or assistant.get_student(active_id) is None:
        render_login_page(assistant)
        return

    student = assistant.get_student(active_id)
    page = render_sidebar(assistant, student)

    if page == "🏠 Student Dashboard":
        render_dashboard_page(assistant, student)
    elif page == "🤖 AI Tutor Chatbot":
        render_tutor_page(assistant, student)
    elif page == "📝 Quiz Center":
        render_quiz_page(assistant, student)
    elif page == "📈 Learning Analytics":
        render_analytics_page(assistant, student)
    elif page == "📅 7-Day Study Plan":
        render_study_plan_page(assistant, student)
    elif page == "📚 Resource Recommendations":
        render_recommendations_page(assistant, student)
    elif page == "✅ Student Progress":
        render_progress_page(assistant, student)
    elif page == "👩‍🏫 Parent / Teacher Dashboard":
        render_parent_teacher_page(assistant)


if __name__ == "__main__":
    main()
