"""
study_planner.py
----------------
Generates a personalized 7-day study plan tailored to the student's
skill level, daily available study hours, weak topics, and pending curriculum.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional


class StudyPlanner:
    """Builds structured 7-day personalized learning roadmaps."""

    @staticmethod
    def generate_7_day_plan(
        student: Dict[str, Any],
        subjects_data: Dict[str, Any],
        weak_topics: Optional[List[Dict[str, Any]]] = None,
        pending_topics: Optional[List[Dict[str, str]]] = None,
        daily_hours: Optional[float] = None,
        focus_subject: str = "Balanced (All Subjects)",
    ) -> List[Dict[str, Any]]:
        """
        Create a 7-day schedule balancing weak-topic remediation, new pending
        topics, interactive tutoring, resource study, and adaptive quizzes.
        """
        hours = float(daily_hours or student.get("daily_study_hours", 2.0))
        hours = max(0.5, min(6.0, round(hours, 1)))
        skill_level = student.get("skill_level", "Beginner")
        preferred = student.get("preferred_subjects", list(subjects_data.keys()))

        weak_queue = [
            {"subject": w["subject"], "topic": w["topic"], "reason": f"Weak Area ({w['accuracy']}% accuracy)"}
            for w in (weak_topics or [])
            if focus_subject == "Balanced (All Subjects)" or w["subject"] == focus_subject
        ]

        pending_queue = [
            {"subject": p["subject"], "topic": p["topic"], "reason": "Pending Curriculum Topic"}
            for p in (pending_topics or [])
            if focus_subject == "Balanced (All Subjects)" or p["subject"] == focus_subject
        ]
        # Prioritize preferred subjects first inside pending queue
        pending_queue.sort(key=lambda x: (0 if x["subject"] in preferred else 1))

        # Fallback pool if a student has completed every single topic
        fallback_pool: List[Dict[str, str]] = []
        for subj, info in subjects_data.items():
            if focus_subject != "Balanced (All Subjects)" and subj != focus_subject:
                continue
            for topic in info.get("topics", {}).keys():
                fallback_pool.append({"subject": subj, "topic": topic, "reason": "Mastery Revision"})

        used_topics = set()

        def pick_item(source_list: List[Dict[str, str]]) -> Optional[Dict[str, str]]:
            for item in source_list:
                key = (item["subject"], item["topic"])
                if key not in used_topics:
                    used_topics.add(key)
                    return item
            return None

        plan: List[Dict[str, Any]] = []
        day_themes = [
            "Concept Remediation & Core Review",
            "Targeted Practice & Weak Area Boost",
            "Guided Skill Building",
            "New Topic Exploration",
            "Applied Hands-On Exercises",
            "Mixed Revision & Practice Quiz",
            "Weekly Assessment & Reflection",
        ]

        for day_num in range(1, 8):
            if day_num <= 2:
                chosen = pick_item(weak_queue) or pick_item(pending_queue) or pick_item(fallback_pool)
                priority = "High (Remediation)" if chosen in weak_queue else "Normal"
            elif day_num <= 5:
                chosen = pick_item(pending_queue) or pick_item(weak_queue) or pick_item(fallback_pool)
                priority = "Core Progress"
            elif day_num == 6:
                chosen = pick_item(weak_queue) or pick_item(pending_queue) or pick_item(fallback_pool)
                priority = "Revision"
            else:
                subj_label = focus_subject if focus_subject != "Balanced (All Subjects)" else (preferred[0] if preferred else "All Subjects")
                chosen = {
                    "subject": subj_label,
                    "topic": "Cumulative Adaptive Review",
                    "reason": "Weekly Checkpoint",
                }
                priority = "Checkpoint"

            if chosen is None:
                chosen = {"subject": "Python", "topic": "Cumulative Practice", "reason": "Revision"}

            subj = chosen["subject"]
            topic = chosen["topic"]

            study_mins = int(round(hours * 60))
            concept_mins = max(15, int(study_mins * 0.4))
            practice_mins = max(15, int(study_mins * 0.4))
            quiz_mins = max(10, study_mins - concept_mins - practice_mins)

            if day_num == 7:
                activities = [
                    f"Review key takeaways from Days 1-6 ({concept_mins} mins).",
                    f"Take an Adaptive difficulty quiz in {subj} ({practice_mins} mins).",
                    f"Export PDF Progress Report & update completed topics ({quiz_mins} mins).",
                ]
                goal = f"Achieve >= 80% on your Day 7 checkpoint quiz and finalize weekly progress."
            else:
                activities = [
                    f"Ask AI Tutor to explain '{topic}' at {skill_level} level ({concept_mins} mins).",
                    f"Study top TF-IDF recommended resource & code/solve the practice tip ({practice_mins} mins).",
                    f"Complete a quick 5-question quiz on {subj} ({quiz_mins} mins).",
                ]
                goal = f"Understand {topic} ({chosen['reason']}) and score >= 75% in practice."

            plan.append({
                "day": f"Day {day_num}",
                "theme": day_themes[day_num - 1],
                "subject": subj,
                "topic": topic,
                "priority": priority,
                "duration_hours": hours,
                "activities": activities,
                "goal": goal,
            })

        return plan
