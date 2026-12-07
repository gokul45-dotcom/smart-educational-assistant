"""
quiz_generator.py
-----------------
Generates multiple-choice quizzes across Easy, Medium, Hard, and Adaptive
difficulty levels, evaluates student submissions, calculates marks and
percentages, and breaks down topic-level accuracy.
"""

from __future__ import annotations

import random
from typing import Any, Dict, List, Optional


class QuizGenerator:
    """Handles quiz generation, adaptive difficulty selection, and automatic grading."""

    DIFFICULTIES = ("Easy", "Medium", "Hard")

    def __init__(self, questions_data: List[Dict[str, Any]]) -> None:
        self.questions_data = questions_data or []

    def get_subjects(self) -> List[str]:
        """Return sorted unique subjects present in the question bank."""
        return sorted({q["subject"] for q in self.questions_data if "subject" in q})

    def get_topics(self, subject: Optional[str] = None) -> List[str]:
        """Return sorted unique topics, optionally filtered by subject."""
        pool = self.questions_data
        if subject and subject != "All Subjects":
            pool = [q for q in pool if q.get("subject") == subject]
        return sorted({q["topic"] for q in pool if "topic" in q})

    def determine_adaptive_difficulty(
        self, student: Optional[Dict[str, Any]], subject: str
    ) -> str:
        """
        Recommend quiz difficulty based on student's historical quiz scores
        in the chosen subject (or overall/skill level if no history exists).
        """
        if not student:
            return "Easy"

        history = student.get("quiz_history", [])
        subject_scores = [
            float(item.get("percentage", 0.0))
            for item in history
            if subject == "All Subjects" or item.get("subject") == subject
        ]

        if subject_scores:
            recent_avg = sum(subject_scores[-3:]) / len(subject_scores[-3:])
            if recent_avg >= 85.0:
                return "Hard"
            if recent_avg >= 60.0:
                return "Medium"
            return "Easy"

        # Fallback to student's declared skill level when no prior quizzes exist
        skill_map = {
            "Beginner": "Easy",
            "Intermediate": "Medium",
            "Advanced": "Hard",
        }
        return skill_map.get(student.get("skill_level", "Beginner"), "Easy")

    def generate_quiz(
        self,
        subject: str = "Python",
        difficulty: str = "Easy",
        num_questions: int = 5,
        topic: Optional[str] = None,
        student: Optional[Dict[str, Any]] = None,
        seed: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Build a quiz of up to `num_questions` items matching the requested criteria.
        If `difficulty == 'Adaptive'`, resolves difficulty from student performance.
        Returns a dictionary containing `resolved_difficulty` and `questions`.
        """
        if num_questions <= 0:
            raise ValueError("num_questions must be at least 1.")

        resolved_difficulty = difficulty
        if difficulty == "Adaptive":
            resolved_difficulty = self.determine_adaptive_difficulty(student, subject)

        pool = list(self.questions_data)
        if subject and subject != "All Subjects":
            pool = [q for q in pool if q.get("subject") == subject]
        if topic and topic != "All Topics":
            pool = [q for q in pool if q.get("topic") == topic]

        if not pool:
            return {
                "subject": subject,
                "requested_difficulty": difficulty,
                "resolved_difficulty": resolved_difficulty,
                "questions": [],
            }

        rng = random.Random(seed)

        if resolved_difficulty == "Mixed":
            selected_pool = list(pool)
            rng.shuffle(selected_pool)
        else:
            exact_matches = [q for q in pool if q.get("difficulty") == resolved_difficulty]
            rng.shuffle(exact_matches)
            selected_pool = list(exact_matches)

            # Top up from remaining difficulties within the same subject/topic if needed
            if len(selected_pool) < num_questions:
                selected_ids = {q["id"] for q in selected_pool}
                fallback = [q for q in pool if q["id"] not in selected_ids]
                rng.shuffle(fallback)
                selected_pool.extend(fallback)

        chosen = selected_pool[: min(num_questions, len(selected_pool))]
        return {
            "subject": subject,
            "requested_difficulty": difficulty,
            "resolved_difficulty": resolved_difficulty,
            "questions": chosen,
        }

    @staticmethod
    def _grade_from_percentage(percentage: float) -> str:
        """Map numeric percentage to a clear letter grade."""
        if percentage >= 90.0:
            return "A+"
        if percentage >= 80.0:
            return "A"
        if percentage >= 70.0:
            return "B"
        if percentage >= 60.0:
            return "C"
        if percentage >= 50.0:
            return "D"
        return "Needs Improvement"

    def evaluate_quiz(
        self,
        quiz_questions: List[Dict[str, Any]],
        user_answers: Dict[str, Optional[str]],
    ) -> Dict[str, Any]:
        """
        Grade submitted quiz answers, compute percentage, build topic breakdown,
        and attach explanations for review.
        """
        if not quiz_questions:
            raise ValueError("Cannot evaluate an empty quiz.")

        correct_count = 0
        details: List[Dict[str, Any]] = []
        topic_breakdown: Dict[str, Dict[str, int]] = {}

        for idx, q in enumerate(quiz_questions, start=1):
            qid = q["id"]
            chosen = user_answers.get(qid)
            correct = q["correct_answer"]
            is_correct = chosen is not None and chosen == correct

            if is_correct:
                correct_count += 1

            topic = q.get("topic", "General")
            if topic not in topic_breakdown:
                topic_breakdown[topic] = {"correct": 0, "total": 0}
            topic_breakdown[topic]["total"] += 1
            if is_correct:
                topic_breakdown[topic]["correct"] += 1

            details.append({
                "number": idx,
                "id": qid,
                "subject": q.get("subject", ""),
                "topic": topic,
                "difficulty": q.get("difficulty", ""),
                "question": q["question"],
                "user_answer": chosen if chosen is not None else "Not Answered",
                "correct_answer": correct,
                "is_correct": is_correct,
                "explanation": q.get("explanation", ""),
            })

        total = len(quiz_questions)
        percentage = round((correct_count / total) * 100.0, 2)

        return {
            "score": correct_count,
            "total": total,
            "percentage": percentage,
            "grade": self._grade_from_percentage(percentage),
            "passed": percentage >= 60.0,
            "topic_breakdown": topic_breakdown,
            "details": details,
        }
