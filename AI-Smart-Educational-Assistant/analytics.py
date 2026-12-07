"""
analytics.py
------------
Performance Analytics & Personalized Feedback Engine powered by Pandas & NumPy
(with automatic NumPy/Python fallback if Pandas compiled extensions are unavailable).
Computes quiz statistics, performance trends, subject/topic mastery, weak area
identification, cohort metrics for Parent/Teacher views, and tailored feedback.
"""

from __future__ import annotations

import sys
from typing import Any, Dict, List

import numpy as np

try:
    import pandas as pd
    _HAS_PANDAS = True
except Exception:
    for _mod in list(sys.modules):
        if _mod == "pandas" or _mod.startswith("pandas."):
            sys.modules.pop(_mod, None)
    pd = None  # type: ignore[assignment]
    _HAS_PANDAS = False


class PerformanceAnalytics:
    """Computes student learning metrics, weak areas, and personalized feedback."""

    @staticmethod
    def get_quiz_records(student: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Return chronologically sorted quiz attempt records with attempt numbers."""
        history = student.get("quiz_history", [])
        if not history:
            return []
        sorted_hist = sorted(history, key=lambda h: str(h.get("timestamp", "")))
        records: List[Dict[str, Any]] = []
        for idx, item in enumerate(sorted_hist, start=1):
            records.append({
                "quiz_id": item.get("quiz_id", f"QZ-{idx}"),
                "timestamp": item.get("timestamp", ""),
                "subject": item.get("subject", ""),
                "difficulty": item.get("difficulty", ""),
                "score": int(item.get("score", 0)),
                "total": int(item.get("total", 0)),
                "percentage": float(item.get("percentage", 0.0)),
                "attempt_number": idx,
            })
        return records

    def get_quiz_dataframe(self, student: Dict[str, Any]) -> Any:
        """Convert a student's quiz history into a DataFrame (or list of dicts if Pandas unavailable)."""
        records = self.get_quiz_records(student)
        if _HAS_PANDAS:
            if not records:
                return pd.DataFrame(
                    columns=["quiz_id", "timestamp", "subject", "difficulty", "score", "total", "percentage", "attempt_number"]
                )
            return pd.DataFrame(records)
        return records

    @staticmethod
    def get_topic_progress(
        student: Dict[str, Any], subjects_data: Dict[str, Any]
    ) -> Dict[str, Dict[str, List[str]]]:
        """Return completed and pending topics for every subject."""
        completed_map = student.get("completed_topics", {})
        progress: Dict[str, Dict[str, List[str]]] = {}

        for subject, info in subjects_data.items():
            all_topics = list(info.get("topics", {}).keys())
            done = [t for t in all_topics if t in completed_map.get(subject, [])]
            pending = [t for t in all_topics if t not in done]
            progress[subject] = {"completed": done, "pending": pending}
        return progress

    def compute_summary(
        self, student: Dict[str, Any], subjects_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Calculate overall KPI metrics for a student."""
        records = self.get_quiz_records(student)
        progress = self.get_topic_progress(student, subjects_data)

        completed_count = sum(len(v["completed"]) for v in progress.values())
        total_topics = sum(len(v["completed"]) + len(v["pending"]) for v in progress.values())
        completion_pct = round((completed_count / total_topics) * 100.0, 1) if total_topics else 0.0

        if not records:
            return {
                "total_quizzes": 0,
                "average_score": 0.0,
                "highest_score": 0.0,
                "lowest_score": 0.0,
                "total_questions": 0,
                "total_correct": 0,
                "completed_topics_count": completed_count,
                "total_topics_count": total_topics,
                "completion_percentage": completion_pct,
                "trend": "Not Enough Data",
            }

        percentages = np.array([r["percentage"] for r in records], dtype=float)
        trend = "Steady"
        if len(percentages) >= 2:
            delta = float(percentages[-1] - np.mean(percentages[:-1]))
            if delta >= 5.0:
                trend = "Improving"
            elif delta <= -5.0:
                trend = "Needs Focus"

        return {
            "total_quizzes": int(len(records)),
            "average_score": round(float(np.mean(percentages)), 1),
            "highest_score": round(float(np.max(percentages)), 1),
            "lowest_score": round(float(np.min(percentages)), 1),
            "total_questions": int(sum(r["total"] for r in records)),
            "total_correct": int(sum(r["score"] for r in records)),
            "completed_topics_count": completed_count,
            "total_topics_count": total_topics,
            "completion_percentage": completion_pct,
            "trend": trend,
        }

    def get_subject_records(
        self, student: Dict[str, Any], subjects_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Aggregate quiz scores and topic completion per subject as a list of records."""
        records = self.get_quiz_records(student)
        progress = self.get_topic_progress(student, subjects_data)

        rows: List[Dict[str, Any]] = []
        for subject in subjects_data.keys():
            subj_scores = [r["percentage"] for r in records if r["subject"] == subject]
            done_n = len(progress[subject]["completed"])
            total_n = done_n + len(progress[subject]["pending"])
            comp_pct = round((done_n / total_n) * 100.0, 1) if total_n else 0.0

            if not subj_scores:
                avg_score = 0.0
                best_score = 0.0
                quizzes_taken = 0
                status = "Not Tested"
            else:
                avg_score = round(float(np.mean(subj_scores)), 1)
                best_score = round(float(np.max(subj_scores)), 1)
                quizzes_taken = len(subj_scores)
                if avg_score >= 80.0:
                    status = "Strong"
                elif avg_score >= 65.0:
                    status = "Developing"
                else:
                    status = "Weak"

            rows.append({
                "subject": subject,
                "quizzes_taken": quizzes_taken,
                "avg_score": avg_score,
                "best_score": best_score,
                "completed_topics": done_n,
                "total_topics": total_n,
                "completion_pct": comp_pct,
                "status": status,
            })

        return rows

    def get_subject_performance(
        self, student: Dict[str, Any], subjects_data: Dict[str, Any]
    ) -> Any:
        """Aggregate quiz scores and topic completion per subject."""
        rows = self.get_subject_records(student, subjects_data)
        return pd.DataFrame(rows) if _HAS_PANDAS else rows

    def identify_weak_areas(
        self,
        student: Dict[str, Any],
        subjects_data: Dict[str, Any],
        threshold: float = 75.0,
    ) -> Dict[str, Any]:
        """Identify weak subjects and specific weak/strong topics from quiz history."""
        subj_rows = self.get_subject_records(student, subjects_data)
        tested = [r for r in subj_rows if r["quizzes_taken"] > 0]

        weak_subjects = [r["subject"] for r in tested if r["avg_score"] < threshold]
        if not weak_subjects and tested:
            lowest_row = min(tested, key=lambda r: r["avg_score"])
            if float(lowest_row["avg_score"]) < 85.0:
                weak_subjects = [str(lowest_row["subject"])]

        topic_stats: Dict[tuple, Dict[str, int]] = {}
        for quiz in student.get("quiz_history", []):
            subj = quiz.get("subject", "")
            for topic, counts in quiz.get("topic_breakdown", {}).items():
                key = (subj, topic)
                if key not in topic_stats:
                    topic_stats[key] = {"correct": 0, "total": 0}
                topic_stats[key]["correct"] += int(counts.get("correct", 0))
                topic_stats[key]["total"] += int(counts.get("total", 0))

        weak_topics: List[Dict[str, Any]] = []
        strong_topics: List[Dict[str, Any]] = []

        for (subj, topic), counts in topic_stats.items():
            total = counts["total"]
            if total == 0:
                continue
            acc = round((counts["correct"] / total) * 100.0, 1)
            entry = {
                "subject": subj,
                "topic": topic,
                "accuracy": acc,
                "correct": counts["correct"],
                "total": total,
            }
            if acc < threshold:
                weak_topics.append(entry)
            else:
                strong_topics.append(entry)

        weak_topics.sort(key=lambda x: x["accuracy"])
        strong_topics.sort(key=lambda x: x["accuracy"], reverse=True)

        return {
            "weak_subjects": weak_subjects,
            "weak_topics": weak_topics,
            "strong_topics": strong_topics,
        }

    def generate_personalized_feedback(
        self, student: Dict[str, Any], subjects_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Produce actionable, encouraging personalized feedback for the student."""
        name = student.get("name", "Learner")
        skill_level = student.get("skill_level", "Beginner")
        summary = self.compute_summary(student, subjects_data)
        weak_info = self.identify_weak_areas(student, subjects_data)
        subj_rows = self.get_subject_records(student, subjects_data)

        if summary["total_quizzes"] == 0:
            return {
                "headline": f"Welcome aboard, {name}! Ready to start your learning journey?",
                "encouragement": (
                    f"You are starting at the **{skill_level}** level. Take your first 5-question quiz "
                    "or ask the AI Tutor a question so we can map your strengths and build a tailored plan."
                ),
                "strengths": ["Fresh slate with full curriculum roadmap ready to explore."],
                "areas_to_improve": ["Complete an initial diagnostic quiz in Python or Data Science."],
                "learning_tips": [
                    "Start with Easy difficulty quizzes to build momentum.",
                    "Use the AI Tutor to review examples before marking a topic completed.",
                    "Follow Day 1 of your 7-Day Study Plan for 20-30 minutes.",
                ],
                "next_difficulty": "Easy" if skill_level == "Beginner" else "Medium",
            }

        avg = summary["average_score"]
        if avg >= 85.0:
            headline = f"Outstanding performance, {name}! ({avg}% Average)"
            encouragement = (
                "Your consistency across subjects is impressive. You are ready to challenge yourself "
                "with Hard-level quizzes and applied coding exercises."
            )
            next_diff = "Hard"
        elif avg >= 70.0:
            headline = f"Solid progress, {name}! ({avg}% Average)"
            encouragement = (
                "You have a strong grasp of the fundamentals! Focusing a little extra review on your "
                "lower-scoring topics will quickly push your average above 85%."
            )
            next_diff = "Medium"
        else:
            headline = f"Keep going, {name}—every quiz builds mastery! ({avg}% Average)"
            encouragement = (
                "Learning technical concepts takes iteration. Review the explanations for missed questions "
                "with the AI Tutor and practice one topic at a time."
            )
            next_diff = "Easy"

        strengths: List[str] = []
        strong_subjs = [r["subject"] for r in subj_rows if r["avg_score"] >= 80.0]
        if strong_subjs:
            strengths.append(f"Strong mastery in: {', '.join(strong_subjs)}.")
        if weak_info["strong_topics"]:
            top_names = ", ".join(t["topic"] for t in weak_info["strong_topics"][:3])
            strengths.append(f"High accuracy on topics: {top_names}.")
        if summary["trend"] == "Improving":
            strengths.append("Positive upward score trend in your most recent attempt!")
        if not strengths:
            strengths.append(f"Completed {summary['completed_topics_count']} curriculum topics so far.")

        areas_to_improve: List[str] = []
        if weak_info["weak_topics"]:
            for wt in weak_info["weak_topics"][:3]:
                areas_to_improve.append(
                    f"{wt['subject']} → {wt['topic']} ({wt['accuracy']}% accuracy)"
                )
        if weak_info["weak_subjects"]:
            areas_to_improve.append(
                f"Prioritize practice quizzes in: {', '.join(weak_info['weak_subjects'])}."
            )
        untested = [r["subject"] for r in subj_rows if r["quizzes_taken"] == 0]
        if untested:
            areas_to_improve.append(f"Take your first quiz in untested subject(s): {', '.join(untested)}.")
        if not areas_to_improve:
            areas_to_improve.append("Try Hard-level Adaptive quizzes across all subjects to test edge cases.")

        tips = [
            "Review incorrect quiz explanations immediately and ask the AI Tutor for an example.",
            "Use the TF-IDF Resource Recommender to find targeted articles/labs for weak topics.",
            f"Stick to {student.get('daily_study_hours', 1.5)} hrs/day using the 7-Day Study Plan.",
        ]

        return {
            "headline": headline,
            "encouragement": encouragement,
            "strengths": strengths,
            "areas_to_improve": areas_to_improve,
            "learning_tips": tips,
            "next_difficulty": next_diff,
        }

    def build_cohort_records(
        self, students: List[Dict[str, Any]], subjects_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Build cohort summary records across all students."""
        rows: List[Dict[str, Any]] = []
        for s in students:
            stats = self.compute_summary(s, subjects_data)
            weak_info = self.identify_weak_areas(s, subjects_data)
            weak_str = ", ".join(weak_info["weak_subjects"]) if weak_info["weak_subjects"] else "None"
            rows.append({
                "Student ID": s.get("student_id", ""),
                "Name": s.get("name", ""),
                "Skill Level": s.get("skill_level", "Beginner"),
                "Quizzes Taken": stats["total_quizzes"],
                "Avg Score (%)": stats["average_score"],
                "Highest (%)": stats["highest_score"],
                "Completion (%)": stats["completion_percentage"],
                "Trend": stats["trend"],
                "Focus Areas": weak_str,
            })
        return rows

    def build_cohort_summary(
        self, students: List[Dict[str, Any]], subjects_data: Dict[str, Any]
    ) -> Any:
        """Build a summary DataFrame (or list of dicts) across all students."""
        rows = self.build_cohort_records(students, subjects_data)
        return pd.DataFrame(rows) if _HAS_PANDAS else rows
