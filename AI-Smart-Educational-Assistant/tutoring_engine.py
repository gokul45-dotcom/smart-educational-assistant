"""
tutoring_engine.py
------------------
Intelligent Subject Tutoring Engine powered by NLTK text preprocessing
and Scikit-learn TF-IDF cosine similarity for subject/topic detection.
Generates beginner-friendly, skill-level-personalized explanations with
code examples, key takeaways, and practice tips without external LLM APIs.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any, Dict, List, Optional, Tuple

import nltk
import numpy as np
from nltk.stem import PorterStemmer

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    _HAS_SKLEARN = True
except Exception:
    _HAS_SKLEARN = False

# Built-in fallback English stopwords in case NLTK stopwords corpus is not downloaded offline.
_FALLBACK_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does",
    "explain", "for", "from", "give", "how", "i", "in", "is", "it", "me",
    "of", "on", "or", "please", "tell", "that", "the", "this", "to", "what",
    "when", "where", "which", "who", "why", "with", "work", "works", "you",
}


def _load_nltk_resources() -> Tuple[set, bool]:
    """Load NLTK stopwords and punkt tokenizer safely with offline fallback."""
    stop_words = set(_FALLBACK_STOPWORDS)
    has_punkt = False
    try:
        nltk.data.find("corpora/stopwords")
        from nltk.corpus import stopwords
        stop_words.update(stopwords.words("english"))
    except LookupError:
        pass

    for resource in ("tokenizers/punkt_tab", "tokenizers/punkt"):
        try:
            nltk.data.find(resource)
            has_punkt = True
            break
        except LookupError:
            continue
    return stop_words, has_punkt


class TutoringEngine:
    """NLP-driven multi-subject tutoring assistant supporting skill-level personalization."""

    GREETING_WORDS = {"hi", "hello", "hey", "greetings", "namaste", "good morning", "good evening"}
    HELP_PHRASES = {"help", "what can you do", "what subjects", "topics", "menu", "guide"}

    def __init__(self, subjects_data: Dict[str, Any]) -> None:
        self.subjects_data = subjects_data or {}
        self.stemmer = PorterStemmer()
        self.stop_words, self._has_punkt = _load_nltk_resources()

        self._topic_records: List[Dict[str, Any]] = []
        self._vectorizer: Optional[TfidfVectorizer] = None
        self._tfidf_matrix = None
        self._build_knowledge_index()

    def preprocess_text(self, text: str) -> str:
        """Tokenize, remove stopwords, and stem text using NLTK."""
        if not text or not isinstance(text, str):
            return ""
        cleaned = re.sub(r"[^a-zA-Z0-9+#\s]", " ", text.lower())
        if self._has_punkt:
            try:
                tokens = nltk.word_tokenize(cleaned)
            except LookupError:
                tokens = re.findall(r"[a-z0-9+#]+", cleaned)
        else:
            tokens = re.findall(r"[a-z0-9+#]+", cleaned)

        processed = [
            self.stemmer.stem(tok)
            for tok in tokens
            if tok and tok not in self.stop_words and len(tok) > 1
        ]
        return " ".join(processed)

    def _build_knowledge_index(self) -> None:
        """Build a TF-IDF vector space index over all subject topics."""
        corpus: List[str] = []
        self._topic_records = []

        for subject, subj_info in self.subjects_data.items():
            topics = subj_info.get("topics", {})
            for topic_name, topic_data in topics.items():
                keywords = topic_data.get("keywords", [])
                explanations = topic_data.get("explanations", {})
                # Weight subject, topic title, and keywords by repeating them in the index document.
                raw_doc = " ".join([
                    subject, subject,
                    topic_name, topic_name, topic_name,
                    " ".join(keywords), " ".join(keywords),
                    topic_data.get("summary", ""),
                    " ".join(explanations.values()),
                ])
                processed_doc = self.preprocess_text(raw_doc)
                corpus.append(processed_doc)
                self._topic_records.append({
                    "subject": subject,
                    "topic": topic_name,
                    "keywords": [k.lower() for k in keywords],
                    "data": topic_data,
                })

        if corpus:
            if _HAS_SKLEARN:
                self._vectorizer = TfidfVectorizer(ngram_range=(1, 2))
                self._tfidf_matrix = self._vectorizer.fit_transform(corpus)
            else:
                self._vocab, self._idf, self._tfidf_matrix = self._fit_numpy_tfidf(corpus)

    @staticmethod
    def _tokenize_ngrams(doc: str) -> List[str]:
        words = doc.split()
        bigrams = [f"{words[i]} {words[i + 1]}" for i in range(len(words) - 1)]
        return words + bigrams

    def _fit_numpy_tfidf(self, corpus: List[str]) -> Tuple[Dict[str, int], np.ndarray, np.ndarray]:
        tokenized = [self._tokenize_ngrams(doc) for doc in corpus]
        vocab: Dict[str, int] = {}
        df_counts: Counter = Counter()
        for toks in tokenized:
            for term in set(toks):
                df_counts[term] += 1
                if term not in vocab:
                    vocab[term] = len(vocab)
        n_docs = len(corpus)
        idf = np.zeros(len(vocab), dtype=float)
        for term, idx in vocab.items():
            idf[idx] = math.log((1 + n_docs) / (1 + df_counts[term])) + 1.0
        matrix = np.zeros((n_docs, len(vocab)), dtype=float)
        for row_i, toks in enumerate(tokenized):
            counts = Counter(toks)
            for term, cnt in counts.items():
                if term in vocab:
                    matrix[row_i, vocab[term]] = cnt * idf[vocab[term]]
            norm = np.linalg.norm(matrix[row_i])
            if norm > 0:
                matrix[row_i] /= norm
        return vocab, idf, matrix

    def _query_similarity(self, processed_query: str) -> np.ndarray:
        if _HAS_SKLEARN and self._vectorizer is not None:
            query_vec = self._vectorizer.transform([processed_query])
            return cosine_similarity(query_vec, self._tfidf_matrix).flatten()
        vec = np.zeros(len(self._vocab), dtype=float)
        for term, cnt in Counter(self._tokenize_ngrams(processed_query)).items():
            if term in self._vocab:
                idx = self._vocab[term]
                vec[idx] = cnt * self._idf[idx]
        norm = np.linalg.norm(vec)
        if norm == 0:
            return np.zeros(len(self._topic_records), dtype=float)
        vec /= norm
        return self._tfidf_matrix @ vec

    def detect_subject_and_topic(
        self, query: str, preferred_subject: Optional[str] = None
    ) -> Tuple[Optional[str], Optional[str], float]:
        """
        Detect the best matching (subject, topic, confidence) for a student's question
        by combining TF-IDF cosine similarity with explicit keyword matching.
        """
        if not query or not self._topic_records or self._tfidf_matrix is None:
            return None, None, 0.0

        query_lower = query.lower()
        processed_query = self.preprocess_text(query)

        if processed_query.strip():
            sim_scores = self._query_similarity(processed_query)
        else:
            sim_scores = [0.0] * len(self._topic_records)

        best_idx = -1
        best_score = 0.0

        for idx, record in enumerate(self._topic_records):
            score = float(sim_scores[idx])

            # Direct keyword match boost improves precision on short queries like "what is numpy?"
            kw_hits = sum(1 for kw in record["keywords"] if kw in query_lower)
            if kw_hits:
                score += min(0.45, 0.18 * kw_hits)

            if record["subject"].lower() in query_lower:
                score += 0.12

            if preferred_subject and preferred_subject != "Auto-Detect":
                if record["subject"] == preferred_subject:
                    score += 0.15

            if score > best_score:
                best_score = score
                best_idx = idx

        if best_idx == -1 or best_score < 0.14:
            return None, None, round(best_score, 3)

        matched = self._topic_records[best_idx]
        confidence = min(0.99, round(best_score, 2))
        return matched["subject"], matched["topic"], confidence

    def answer_question(
        self,
        question: str,
        skill_level: str = "Beginner",
        preferred_subject: Optional[str] = None,
        last_context: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """
        Generate a structured, personalized tutoring response for a student question.
        """
        if not question or not question.strip():
            return {
                "answer": "Please type a question about Python, Data Science, Mathematics, or Web Development!",
                "detected_subject": None,
                "detected_topic": None,
                "confidence": 0.0,
                "skill_level": skill_level,
                "code_example": "",
                "key_takeaways": [],
                "practice_tip": "",
                "suggested_followups": [
                    "Explain Python Variables and Data Types",
                    "How do Pandas DataFrames work?",
                    "What is Bayes Theorem?",
                ],
                "is_topic_match": False,
            }

        clean_q = question.strip()
        q_lower = clean_q.lower()
        normalized_level = skill_level if skill_level in ("Beginner", "Intermediate", "Advanced") else "Beginner"

        # 1. Handle greetings
        if q_lower in self.GREETING_WORDS or any(q_lower.startswith(g + " ") for g in ("hi", "hello", "hey")):
            if len(q_lower.split()) <= 4:
                return {
                    "answer": (
                        f"Hello! I am your **AI Smart Educational Assistant**, tuned to your **{normalized_level}** skill level.\n\n"
                        "Ask me any concept from **Python**, **Data Science**, **Mathematics**, or **Web Development**—"
                        "for example, *'What are Python dictionaries?'*, *'Explain gradient descent'*, or *'How does CSS Flexbox work?'*."
                    ),
                    "detected_subject": None,
                    "detected_topic": None,
                    "confidence": 1.0,
                    "skill_level": normalized_level,
                    "code_example": "",
                    "key_takeaways": [],
                    "practice_tip": "",
                    "suggested_followups": [
                        "Explain Python Lists and Dictionaries",
                        "What is Supervised Machine Learning?",
                        "How does Gradient Descent work?",
                        "Explain REST APIs & JSON",
                    ],
                    "is_topic_match": False,
                }

        # 2. Handle help / topic listing requests
        if any(phrase in q_lower for phrase in self.HELP_PHRASES) and len(q_lower.split()) <= 7:
            lines = ["Here are the subjects and topics I can tutor you on:\n"]
            for subj, info in self.subjects_data.items():
                topic_names = ", ".join(info.get("topics", {}).keys())
                lines.append(f"- {info.get('icon', '')} **{subj}**: {topic_names}")
            return {
                "answer": "\n".join(lines),
                "detected_subject": None,
                "detected_topic": None,
                "confidence": 1.0,
                "skill_level": normalized_level,
                "code_example": "",
                "key_takeaways": [],
                "practice_tip": "",
                "suggested_followups": [
                    "Teach me Object-Oriented Programming",
                    "Explain TF-IDF and Cosine Similarity",
                ],
                "is_topic_match": False,
            }

        # 3. Check for skill-level override cues or follow-up questions on last_context
        target_level = normalized_level
        if any(w in q_lower for w in ("simpler", "simple", "beginner", "easy", "eli5")):
            target_level = "Beginner"
        elif any(w in q_lower for w in ("deeper", "advanced", "detail", "under the hood")):
            target_level = "Advanced"

        subject, topic, confidence = self.detect_subject_and_topic(clean_q, preferred_subject)

        # If query is a short follow-up like "give me an example" or "explain simpler", reuse last_context
        is_followup = any(
            phrase in q_lower
            for phrase in ("another example", "give example", "an example", "simpler", "easier", "more detail", "practice")
        )
        if (subject is None or topic is None) and is_followup and last_context:
            subject = last_context.get("subject")
            topic = last_context.get("topic")
            confidence = 0.85

        # 4. If still no confident topic match, give a helpful fallback response
        if not subject or not topic:
            available_subjects = ", ".join(self.subjects_data.keys())
            return {
                "answer": (
                    "I could not pinpoint an exact topic from that question yet. "
                    f"Right now I specialize in **{available_subjects}**.\n\n"
                    "Try asking with a specific concept name (for example: *'Python loops'*, *'Pandas groupby'*, "
                    "*'Bayes theorem'*, or *'JavaScript DOM events'*), or pick a subject from the sidebar filter!"
                ),
                "detected_subject": None,
                "detected_topic": None,
                "confidence": confidence,
                "skill_level": target_level,
                "code_example": "",
                "key_takeaways": [],
                "practice_tip": "",
                "suggested_followups": [
                    "Explain Control Flow and Loops in Python",
                    "What is Exploratory Data Analysis?",
                    "Explain Descriptive Statistics",
                    "How do REST APIs work?",
                ],
                "is_topic_match": False,
            }

        # 5. Build rich personalized tutoring explanation
        subj_info = self.subjects_data[subject]
        topic_data = subj_info["topics"][topic]
        explanation = topic_data["explanations"].get(
            target_level, topic_data["explanations"].get("Beginner", "")
        )
        example = topic_data["examples"].get(
            target_level, topic_data["examples"].get("Beginner", "")
        )
        takeaways = topic_data.get("key_takeaways", [])
        practice_tip = topic_data.get("practice_tip", "")
        summary = topic_data.get("summary", "")

        # Pick 2 related topics in the same subject for follow-up chips
        sibling_topics = [t for t in subj_info["topics"].keys() if t != topic][:2]
        followups = [f"Explain {t}" for t in sibling_topics]
        if target_level != "Advanced":
            followups.append(f"Explain {topic} at an Advanced level")
        if target_level != "Beginner":
            followups.append(f"Explain {topic} in simpler Beginner terms")

        formatted_answer = (
            f"### {subj_info.get('icon', '')} {subject} → {topic}\n"
            f"*Personalized for **{target_level}** level*\n\n"
            f"**Quick Summary:** {summary}\n\n"
            f"**Explanation:**\n{explanation}"
        )

        return {
            "answer": formatted_answer,
            "detected_subject": subject,
            "detected_topic": topic,
            "confidence": confidence,
            "skill_level": target_level,
            "code_example": example,
            "key_takeaways": takeaways,
            "practice_tip": practice_tip,
            "suggested_followups": followups,
            "is_topic_match": True,
        }
