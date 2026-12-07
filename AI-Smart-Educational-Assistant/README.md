# 🎓 AI Smart Educational Assistant

**Data Alcott Systems — AI & Data Science Internship Submission**

| Field | Details |
| :--- | :--- |
| **Project Name** | AI Smart Educational Assistant |
| **Task ID** | `AI-AG-010` |
| **Student Name** | GOKUL V |
| **Student Code** | `DAS015113` |
| **Domain** | Advanced GenAI Applications – Education |
| **Language** | Python |

---

## 🌟 Overview

The **AI Smart Educational Assistant** is a modular, offline-ready, beginner-friendly educational web application built with **Python, NLTK, Scikit-learn, Pandas, NumPy, Plotly, fpdf2, and Streamlit**. It requires **no external database** and **no paid LLM API keys**—all student profiles, quiz banks, curriculum topics, and learning resources are stored cleanly in local JSON files.

---

## ✨ Key Features

### Core Modules
1. **🤖 Intelligent Subject Tutoring (`tutoring_engine.py`)**
   - Interactive chatbot supporting **Python**, **Data Science**, **Mathematics**, and **Web Development** (24 topics).
   - Uses **NLTK** preprocessing (tokenization, stopword filtering, Porter stemming) and **TF-IDF cosine similarity** + keyword scoring to detect subjects and topics automatically.
   - Delivers **skill-level personalized explanations** (`Beginner`, `Intermediate`, `Advanced`) with code examples, key takeaways, and practice challenges.
2. **📝 Quiz Generation & Evaluation (`quiz_generator.py`)**
   - 60 curated MCQs across **Easy**, **Medium**, **Hard**, **Mixed**, and **Adaptive** difficulty modes.
   - Automatic grading, percentage & letter-grade calculation, per-question explanations, and topic-level accuracy tracking.
3. **✅ Learning Progress Tracking (`educational_assistant.py`)**
   - Persistent JSON tracking (`data/students.json`) of completed vs. pending topics, quiz history, and recent tutor questions.
4. **📚 Content Recommendations (`recommendation_engine.py`)**
   - Uses **Scikit-learn TF-IDF vectorization & cosine similarity** to recommend targeted articles, videos, cheat sheets, and labs based on student weak areas, pending topics, skill level, or custom search queries.
5. **📈 Performance Analytics & Personalized Feedback (`analytics.py`)**
   - Computes average, highest, and lowest quiz scores, score trends, and subject mastery using **NumPy** and **Pandas**.
   - Visualizes trends and mastery with interactive **Plotly** charts.
   - Identifies weak subjects/topics (`< 75%` accuracy) and generates tailored encouragement and study tips.

### Bonus Features
- **Adaptive Quiz Difficulty** driven by recent subject performance.
- **Personalized 7-Day Study Plan (`study_planner.py`)** prioritizing weak areas and daily study hours (with `.md` export).
- **Parent / Teacher Monitoring Dashboard** comparing cohort scores, completion rates, and focus areas.
- **Downloadable PDF Progress Reports** generated via `fpdf2` in `reports/`.

---

## 📁 Project Structure

```text
AI-Smart-Educational-Assistant/
├── app.py                     # Streamlit multi-page UI & dashboard
├── educational_assistant.py   # Central orchestrator, JSON persistence & PDF export
├── tutoring_engine.py         # NLTK + TF-IDF subject/topic tutoring chatbot
├── quiz_generator.py          # Adaptive & multi-difficulty MCQ generator & grader
├── analytics.py               # Performance metrics, weak-area detection & feedback
├── recommendation_engine.py   # TF-IDF + cosine similarity resource recommender
├── study_planner.py           # Personalized 7-day study roadmap generator
├── data/
│   ├── students.json          # Student profiles, progress & quiz history
│   ├── questions.json         # 60 verified MCQs (Easy/Medium/Hard)
│   ├── resources.json         # 26 curated multi-format learning resources
│   └── subjects.json          # 4 subjects, 24 topics, multi-level explanations
├── reports/                   # Exported PDF student progress reports
├── requirements.txt           # Python dependencies
├── README.md                  # Setup & execution instructions
├── project_report.md          # Internship project report (1–2 pages)
└── .gitignore                 # Git ignore rules
```

---

## 🛠️ Windows PowerShell Execution Instructions

Open **Windows PowerShell** inside the `AI-Smart-Educational-Assistant` directory (`cd AI-Smart-Educational-Assistant`) and run:

### 1. Create a Virtual Environment
```powershell
python -m venv .venv
```

### 2. Activate the Virtual Environment
```powershell
.\.venv\Scripts\Activate.ps1
```
*(If PowerShell blocks script execution, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` first, or invoke `.\.venv\Scripts\python.exe` directly.)*

### 3. Install Requirements
```powershell
python -m pip install -r requirements.txt
```
*(Using `python -m pip` ensures compatibility even on Windows systems where standalone `pip.exe` is restricted by Application Control policies.)*

### 4. Run the Application
```powershell
python -m streamlit run app.py
```
*(If running inside a OneDrive-synced folder on Windows, you can disable the file watcher for faster startup: `python -m streamlit run app.py --server.fileWatcherType none`.)*

### 5. Open in Browser
Once Streamlit starts, open the local URL printed in the terminal (default):
- **Local URL:** `http://localhost:8501`

---

## 💡 Demo Login Credentials
Select **GOKUL V (`DAS015113`)** on the Student Login page (or register a brand-new student profile directly from the login screen).
