"""
educational_assistant.py
------------------------
Core orchestrator connecting JSON persistence, the Tutoring Engine,
Quiz Generator, Recommendation Engine, Performance Analytics,
Study Planner, and PDF Progress Report generation.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from fpdf import FPDF

from analytics import PerformanceAnalytics
from quiz_generator import QuizGenerator
from recommendation_engine import RecommendationEngine
from study_planner import StudyPlanner
from tutoring_engine import TutoringEngine


def _sanitize_pdf_text(text: str) -> str:
    """Ensure text uses Latin-1 compatible characters for built-in PDF fonts."""
    replacements = {
        "→": "->",
        "•": "-",
        "—": "-",
        "–": "-",
        "’": "'",
        "‘": "'",
        "“": '"',
        "”": '"',
        "≥": ">=",
        "≤": "<=",
    }
    cleaned = str(text or "")
    for src, dst in replacements.items():
        cleaned = cleaned.replace(src, dst)
    return cleaned.encode("latin-1", errors="ignore").decode("latin-1")


class EducationalAssistant:
    """Unified facade for the AI Smart Educational Assistant application."""

    def __init__(self, base_dir: Optional[Path] = None) -> None:
        self.base_dir = Path(base_dir) if base_dir else Path(__file__).resolve().parent
        self.data_dir = self.base_dir / "data"
        self.reports_dir = self.base_dir / "reports"
        self.reports_dir.mkdir(parents=True, exist_ok=True)

        self.students_path = self.data_dir / "students.json"
        self.questions_path = self.data_dir / "questions.json"
        self.resources_path = self.data_dir / "resources.json"
        self.subjects_path = self.data_dir / "subjects.json"

        self.subjects_data: Dict[str, Any] = self._load_json(self.subjects_path, default={})
        self.questions_data: List[Dict[str, Any]] = self._load_json(self.questions_path, default=[])
        self.resources_data: List[Dict[str, Any]] = self._load_json(self.resources_path, default=[])
        self.students: List[Dict[str, Any]] = self._load_json(self.students_path, default=[])

        self.tutor = TutoringEngine(self.subjects_data)
        self.quiz_gen = QuizGenerator(self.questions_data)
        self.recommender = RecommendationEngine(self.resources_data)
        self.analytics = PerformanceAnalytics()
        self.planner = StudyPlanner()

    @staticmethod
    def _load_json(path: Path, default: Any) -> Any:
        """Read JSON safely with fallback to default if missing or malformed."""
        try:
            with path.open("r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return default

    @staticmethod
    def _save_json(path: Path, payload: Any) -> None:
        """Persist data cleanly to JSON with UTF-8 encoding."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

    def save_students(self) -> None:
        """Save all student records back to data/students.json."""
        self._save_json(self.students_path, self.students)

    def list_students(self) -> List[Dict[str, Any]]:
        """Return all registered student profiles."""
        return self.students

    def get_student(self, student_id: str) -> Optional[Dict[str, Any]]:
        """Lookup a student profile by student_id."""
        for student in self.students:
            if student.get("student_id") == student_id:
                return student
        return None

    def create_student(
        self,
        name: str,
        student_id: str,
        email: str = "",
        skill_level: str = "Beginner",
        preferred_subjects: Optional[List[str]] = None,
        daily_study_hours: float = 1.5,
    ) -> Dict[str, Any]:
        """Register a new student profile and persist it to students.json."""
        clean_name = (name or "").strip()
        clean_id = (student_id or "").strip().upper()
        if not clean_name or not clean_id:
            raise ValueError("Student Name and Student ID are required.")
        if self.get_student(clean_id) is not None:
            raise ValueError(f"Student ID '{clean_id}' already exists.")

        new_student = {
            "student_id": clean_id,
            "name": clean_name,
            "email": (email or f"{clean_id.lower()}@dataalcott.edu").strip(),
            "skill_level": skill_level if skill_level in ("Beginner", "Intermediate", "Advanced") else "Beginner",
            "preferred_subjects": preferred_subjects or ["Python", "Data Science"],
            "daily_study_hours": float(daily_study_hours),
            "completed_topics": {subj: [] for subj in self.subjects_data.keys()},
            "quiz_history": [],
            "chat_history": [],
            "created_at": datetime.now().strftime("%Y-%m-%d"),
        }
        self.students.append(new_student)
        self.save_students()
        return new_student

    def update_student_profile(
        self,
        student_id: str,
        skill_level: Optional[str] = None,
        daily_study_hours: Optional[float] = None,
        preferred_subjects: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Update mutable student learning preferences and save."""
        student = self.get_student(student_id)
        if not student:
            raise ValueError(f"Student '{student_id}' not found.")

        if skill_level in ("Beginner", "Intermediate", "Advanced"):
            student["skill_level"] = skill_level
        if daily_study_hours is not None:
            student["daily_study_hours"] = max(0.5, min(8.0, float(daily_study_hours)))
        if preferred_subjects is not None:
            student["preferred_subjects"] = preferred_subjects

        self.save_students()
        return student

    def toggle_topic_completion(
        self, student_id: str, subject: str, topic: str, completed: bool
    ) -> None:
        """Mark or unmark a topic as completed for a given student."""
        student = self.get_student(student_id)
        if not student:
            raise ValueError(f"Student '{student_id}' not found.")

        completed_map = student.setdefault("completed_topics", {})
        subj_topics = completed_map.setdefault(subject, [])

        if completed and topic not in subj_topics:
            subj_topics.append(topic)
        elif not completed and topic in subj_topics:
            subj_topics.remove(topic)

        self.save_students()

    def record_quiz_attempt(
        self,
        student_id: str,
        subject: str,
        difficulty: str,
        eval_result: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Save an evaluated quiz result into the student's quiz history."""
        student = self.get_student(student_id)
        if not student:
            raise ValueError(f"Student '{student_id}' not found.")

        history = student.setdefault("quiz_history", [])
        attempt_entry = {
            "quiz_id": f"QZ-{1001 + len(history) + int(datetime.now().strftime('%H%M'))}",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "subject": subject,
            "difficulty": difficulty,
            "score": int(eval_result["score"]),
            "total": int(eval_result["total"]),
            "percentage": float(eval_result["percentage"]),
            "topic_breakdown": eval_result.get("topic_breakdown", {}),
        }
        history.append(attempt_entry)
        self.save_students()
        return attempt_entry

    def record_chat_interaction(
        self,
        student_id: str,
        question: str,
        detected_subject: Optional[str],
        detected_topic: Optional[str],
    ) -> None:
        """Persist recent tutoring interactions for learning history."""
        student = self.get_student(student_id)
        if not student:
            return
        chats = student.setdefault("chat_history", [])
        chats.append({
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "question": question[:200],
            "detected_subject": detected_subject,
            "detected_topic": detected_topic,
        })
        # Keep the last 30 interactions per student to keep JSON compact
        if len(chats) > 30:
            student["chat_history"] = chats[-30:]
        self.save_students()

    def get_pending_topics_list(self, student_id: str) -> List[Dict[str, str]]:
        """Return a flat list of pending {subject, topic} entries for a student."""
        student = self.get_student(student_id)
        if not student:
            return []
        progress = self.analytics.get_topic_progress(student, self.subjects_data)
        pending: List[Dict[str, str]] = []
        for subj, lists in progress.items():
            for t in lists["pending"]:
                pending.append({"subject": subj, "topic": t})
        return pending

    def generate_pdf_report(self, student_id: str) -> Dict[str, Any]:
        """
        Generate a formatted PDF learning progress report in reports/
        and return its path and raw bytes for download.
        """
        student = self.get_student(student_id)
        if not student:
            raise ValueError(f"Student '{student_id}' not found.")

        summary = self.analytics.compute_summary(student, self.subjects_data)
        subj_rows = self.analytics.get_subject_records(student, self.subjects_data)
        feedback = self.analytics.generate_personalized_feedback(student, self.subjects_data)
        weak_info = self.analytics.identify_weak_areas(student, self.subjects_data)

        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()

        # Header Banner
        pdf.set_fill_color(49, 46, 129)
        pdf.rect(0, 0, 210, 32, style="F")
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 18)
        pdf.set_xy(12, 8)
        pdf.cell(0, 8, "AI Smart Educational Assistant", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 11)
        pdf.set_x(12)
        pdf.cell(
            0,
            6,
            "Student Learning & Performance Progress Report | Data Alcott Systems",
            new_x="LMARGIN",
            new_y="NEXT",
        )

        # Student Profile Section
        pdf.set_text_color(30, 41, 59)
        pdf.set_y(40)
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 8, "Student Profile", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        profile_lines = [
            f"Name: {student.get('name')}   |   Student Code: {student.get('student_id')}",
            f"Skill Level: {student.get('skill_level')}   |   Daily Study Target: {student.get('daily_study_hours')} hrs/day",
            f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        ]
        for line in profile_lines:
            pdf.cell(0, 6, _sanitize_pdf_text(line), new_x="LMARGIN", new_y="NEXT")

        # Overall Metrics
        pdf.ln(4)
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 8, "Performance Summary", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        metrics_line = (
            f"Quizzes Taken: {summary['total_quizzes']}  |  "
            f"Avg Score: {summary['average_score']}%  |  "
            f"Highest: {summary['highest_score']}%  |  "
            f"Lowest: {summary['lowest_score']}%"
        )
        progress_line = (
            f"Topics Completed: {summary['completed_topics_count']} / {summary['total_topics_count']} "
            f"({summary['completion_percentage']}%)  |  Trend: {summary['trend']}"
        )
        pdf.cell(0, 6, _sanitize_pdf_text(metrics_line), new_x="LMARGIN", new_y="NEXT")
        pdf.cell(0, 6, _sanitize_pdf_text(progress_line), new_x="LMARGIN", new_y="NEXT")

        # Subject Breakdown Table
        pdf.ln(4)
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 8, "Subject-Wise Breakdown", new_x="LMARGIN", new_y="NEXT")
        pdf.set_fill_color(241, 245, 249)
        pdf.set_font("Helvetica", "B", 10)
        col_widths = [48, 25, 30, 42, 35]
        headers = ["Subject", "Quizzes", "Avg Score", "Topics Done", "Status"]
        for w, h in zip(col_widths, headers):
            pdf.cell(w, 7, h, border=1, fill=True)
        pdf.ln()

        pdf.set_font("Helvetica", "", 10)
        for row in subj_rows:
            vals = [
                str(row["subject"]),
                str(row["quizzes_taken"]),
                f"{row['avg_score']}%",
                f"{row['completed_topics']} / {row['total_topics']}",
                str(row["status"]),
            ]
            for w, v in zip(col_widths, vals):
                pdf.cell(w, 7, _sanitize_pdf_text(v), border=1)
            pdf.ln()

        # Personalized Feedback
        pdf.ln(5)
        pdf.set_x(pdf.l_margin)
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 8, "Personalized AI Feedback & Recommendations", new_x="LMARGIN", new_y="NEXT")
        pdf.set_x(pdf.l_margin)
        pdf.set_font("Helvetica", "B", 10)
        pdf.multi_cell(pdf.epw, 6, _sanitize_pdf_text(feedback["headline"]), new_x="LMARGIN", new_y="NEXT")
        pdf.set_x(pdf.l_margin)
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(pdf.epw, 6, _sanitize_pdf_text(feedback["encouragement"]), new_x="LMARGIN", new_y="NEXT")

        pdf.ln(2)
        pdf.set_x(pdf.l_margin)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(0, 6, "Areas to Improve:", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for item in feedback["areas_to_improve"]:
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(pdf.epw, 5, _sanitize_pdf_text(f"- {item}"), new_x="LMARGIN", new_y="NEXT")

        if weak_info["weak_topics"]:
            pdf.ln(2)
            pdf.set_x(pdf.l_margin)
            pdf.set_font("Helvetica", "B", 10)
            pdf.cell(0, 6, "Weak Topics Identified (<75% accuracy):", new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", "", 10)
            for wt in weak_info["weak_topics"][:5]:
                pdf.set_x(pdf.l_margin)
                pdf.multi_cell(
                    pdf.epw,
                    5,
                    _sanitize_pdf_text(
                        f"- {wt['subject']}: {wt['topic']} ({wt['accuracy']}% over {wt['total']} questions)"
                    ),
                    new_x="LMARGIN",
                    new_y="NEXT",
                )

        pdf.ln(2)
        pdf.set_x(pdf.l_margin)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(0, 6, "Actionable Learning Tips:", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for tip in feedback["learning_tips"]:
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(pdf.epw, 5, _sanitize_pdf_text(f"- {tip}"), new_x="LMARGIN", new_y="NEXT")

        filename = f"{student_id}_progress_report.pdf"
        output_path = self.reports_dir / filename
        pdf.output(str(output_path))
        pdf_bytes = output_path.read_bytes()

        return {
            "path": str(output_path),
            "filename": filename,
            "bytes": pdf_bytes,
        }
