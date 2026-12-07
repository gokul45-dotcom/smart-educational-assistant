# Project Report: AI Smart Educational Assistant

**Task ID:** AI-AG-010 | **Student Name:** GOKUL V | **Student Code:** DAS015113  
**Organization:** Data Alcott Systems (AI & Data Science Internship) | **Domain:** Advanced GenAI Applications – Education

---

## 1. Executive Summary
The **AI Smart Educational Assistant** is a personalized, offline-capable intelligent learning platform built entirely in Python. Designed for students learning **Python**, **Data Science**, **Mathematics**, and **Web Development**, it combines Natural Language Processing (NLTK), Machine Learning similarity modeling (Scikit-learn TF-IDF + cosine similarity), statistical analytics (NumPy & Pandas), interactive visualizations (Plotly), and automated PDF reporting (`fpdf2`) inside a responsive **Streamlit** web dashboard. All student profiles, quiz questions, curriculum topics, and learning resources persist cleanly in local JSON files without requiring an external database or paid API keys.

---

## 2. Technology Stack Explanation

| Layer | Technology | Role in Application |
| :--- | :--- | :--- |
| **Web Interface** | **Streamlit** | Multi-page reactive web dashboard, sidebar navigation, chat UI, quiz forms, and file download buttons. |
| **NLP Engine** | **NLTK** | Tokenization, English stopword filtering, and `PorterStemmer` normalization for student questions. |
| **ML & Search** | **Scikit-learn** *(with NumPy fallback)* | `TfidfVectorizer` (unigrams + bigrams) and `cosine_similarity` for topic detection and content recommendations. |
| **Data Processing** | **Pandas & NumPy** | Chronological quiz history aggregation, statistical KPIs (mean, max, min, trend), and cohort summaries. |
| **Visualizations** | **Plotly** | Interactive score trend line charts, subject mastery grouped bar charts, and cohort comparison graphs. |
| **Reporting** | **fpdf2** | Programmatic generation of formatted, downloadable PDF student progress reports in `reports/`. |
| **Storage** | **JSON** | Lightweight human-readable persistence (`students.json`, `questions.json`, `resources.json`, `subjects.json`). |

---

## 3. System Architecture

The application follows a clean modular architecture separating UI presentation (`app.py`), orchestration (`educational_assistant.py`), domain engines, and JSON data storage:

```mermaid
flowchart TD
    UI["Streamlit Web UI (app.py)"] --> Orch["EducationalAssistant Orchestrator (educational_assistant.py)"]
    Orch --> Tutor["TutoringEngine (tutoring_engine.py)<br/>NLTK + TF-IDF Topic Detection"]
    Orch --> Quiz["QuizGenerator (quiz_generator.py)<br/>Adaptive & Multi-Difficulty MCQs"]
    Orch --> Analytics["PerformanceAnalytics (analytics.py)<br/>Pandas / NumPy + Weak Area Detection"]
    Orch --> Rec["RecommendationEngine (recommendation_engine.py)<br/>TF-IDF + Cosine Similarity"]
    Orch --> Planner["StudyPlanner (study_planner.py)<br/>7-Day Personalized Roadmap"]
    Orch --> PDF["PDF Exporter (fpdf2)<br/>reports/*.pdf"]
    Orch <--> JSON["JSON Storage (data/)<br/>students, questions, resources, subjects"]
```

---

## 4. Core & Bonus Features

- **A. Intelligent Subject Tutoring:** Detects subject and topic from natural-language questions across 4 subjects (24 topics total) and adapts explanations, code snippets, key takeaways, and practice challenges to `Beginner`, `Intermediate`, or `Advanced` skill levels.
- **B. Quiz Generation & Evaluation:** Serves quizzes from a 60-question verified MCQ bank across `Easy`, `Medium`, `Hard`, `Mixed`, and `Adaptive` modes. Adaptive mode inspects recent subject scores (`<60%` → Easy, `60–84%` → Medium, `>=85%` → Hard) and saves attempts with full answer reviews.
- **C. Learning Progress Tracking:** Interactive topic checklists track completed vs. pending curriculum items per subject and persist updates immediately to `data/students.json`.
- **D. TF-IDF Content Recommendations:** Ranks 26 curated resources by cosine similarity against either a student's weak topics/skill level or custom search queries with subject/difficulty filters.
- **E. Performance Analytics:** Calculates average, highest, and lowest scores, trend direction, and topic-level accuracy (`<75%` flagged as weak areas) displayed via interactive Plotly charts.
- **F. Personalized Feedback & Bonus Features:** Generates tailored encouragement, strengths, and study tips; builds a customizable **7-Day Study Plan**; provides a **Parent/Teacher Cohort Dashboard**; and exports **PDF Progress Reports**.

---

## 5. Testing Results

Automated verification was executed on the Windows host inside `.venv` (`Python 3.14.10`, `Streamlit 1.68.0`, `Plotly 7.2.0`, `NLTK 3.10.4`, `NumPy 2.5.5`, `fpdf2 2.9.0`):

| Test Suite | Scope Tested | Result |
| :--- | :--- | :--- |
| **Data Integrity** | 4 subjects, 24 topics × 3 skill levels, 60 MCQs (unique IDs, 4 options, valid answer), 26 resources | **PASS** |
| **Student Profiles & Persistence** | Lookup `GOKUL V (DAS015113)`, new registration, duplicate ID rejection (`ValueError`), topic toggle persistence | **PASS** |
| **AI Tutoring Engine** | Subject/topic detection across Python, Data Science, Math, Web Dev; Beginner vs. Advanced personalization; empty/greeting handling | **PASS** |
| **Quiz Generator & Evaluator** | 5-question quizzes across all 4 subjects × 4 modes (Easy/Medium/Hard/Adaptive); 4/5 = 80% grading & saving | **PASS** |
| **Analytics, Recommender, Planner & PDF** | Summary KPIs, weak-area detection, TF-IDF cosine ranking, 7-day study plan generation, valid `%PDF` generation (`reports/DAS015113_progress_report.pdf`) | **PASS** |
| **Streamlit Server & App Verification** | Syntax/module verification of `app.py` (all 8 page renderers) and live HTTP health probe (`http://localhost:8509/_stcore/health` → `200 ok`) | **PASS** |

*Environment Note:* On the test Windows 11 host, Windows Application Control blocked loading newly downloaded compiled `.pyd` binaries inside `pandas` (`timezones.pyd`) and `scipy` (`levyst.pyd`, imported by `scikit-learn`). To guarantee uninterrupted operation across both restricted and standard Python environments, `tutoring_engine.py`, `recommendation_engine.py`, `analytics.py`, and `app.py` use Scikit-learn/Pandas as the primary implementation and automatically fall back to equivalent pure-NumPy TF-IDF cosine similarity and Markdown tables when those DLLs are restricted.

---

## 6. Screenshots Checklist (For Internship Submission)

- [ ] **Login / Student Selection Page** showing `GOKUL V (DAS015113)` and New Student Registration form.
- [ ] **Student Dashboard** displaying KPI metrics, Personalized Feedback card, Subject Progress bars, and Recent Quiz History.
- [ ] **AI Tutor Chatbot** showing an auto-detected subject/topic answer, code example, and "Mark Completed" button.
- [ ] **Quiz Center** showing Adaptive difficulty selection, interactive MCQ form, and graded answer review with explanations.
- [ ] **Learning Analytics** displaying Plotly Score Trend line chart, Subject Mastery bar chart, and Weak Topics cards.
- [ ] **7-Day Study Plan** showing Day 1–Day 7 prioritized activities and daily goals.
- [ ] **Resource Recommendations** showing TF-IDF relevance percentages and personalized weak-area tags.
- [ ] **Parent / Teacher Dashboard & Exported PDF** showing cohort comparison chart and `DAS015113_progress_report.pdf`.
