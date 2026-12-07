"""
recommendation_engine.py
------------------------
Content-Based Learning Resource Recommendation Engine using
Scikit-learn TF-IDF vectorization and Cosine Similarity.
Matches resources to student queries, subjects, skill level, and weak areas.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    _HAS_SKLEARN = True
except Exception:
    _HAS_SKLEARN = False

_EN_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in",
    "into", "is", "it", "of", "on", "or", "that", "the", "this", "to", "with",
}


class RecommendationEngine:
    """Recommends educational resources using TF-IDF and cosine similarity."""

    def __init__(self, resources_data: List[Dict[str, Any]]) -> None:
        self.resources_data = resources_data or []
        self._vectorizer: Optional[Any] = None
        self._tfidf_matrix = None
        self._vocab: Dict[str, int] = {}
        self._idf: Optional[np.ndarray] = None
        self._build_matrix()

    @staticmethod
    def _clean_text(text: str) -> str:
        """Normalize text for TF-IDF indexing and querying."""
        return re.sub(r"[^a-zA-Z0-9+#\s]", " ", (text or "").lower()).strip()

    @staticmethod
    def _tokenize_ngrams(doc: str) -> List[str]:
        words = [w for w in doc.split() if w not in _EN_STOPWORDS]
        bigrams = [f"{words[i]} {words[i + 1]}" for i in range(len(words) - 1)]
        return words + bigrams

    def _fit_numpy_tfidf(self, documents: List[str]) -> Tuple[Dict[str, int], np.ndarray, np.ndarray]:
        tokenized = [self._tokenize_ngrams(doc) for doc in documents]
        vocab: Dict[str, int] = {}
        df_counts: Counter = Counter()
        for toks in tokenized:
            for term in set(toks):
                df_counts[term] += 1
                if term not in vocab:
                    vocab[term] = len(vocab)
        n_docs = len(documents)
        idf = np.zeros(len(vocab), dtype=float)
        for term, idx in vocab.items():
            idf[idx] = math.log((1 + n_docs) / (1 + df_counts[term])) + 1.0
        matrix = np.zeros((n_docs, len(vocab)), dtype=float)
        for row_i, toks in enumerate(tokenized):
            for term, cnt in Counter(toks).items():
                if term in vocab:
                    matrix[row_i, vocab[term]] = cnt * idf[vocab[term]]
            norm = np.linalg.norm(matrix[row_i])
            if norm > 0:
                matrix[row_i] /= norm
        return vocab, idf, matrix

    def _compute_similarities(self, cleaned_query: str) -> np.ndarray:
        if _HAS_SKLEARN and self._vectorizer is not None:
            q_vec = self._vectorizer.transform([cleaned_query])
            return cosine_similarity(q_vec, self._tfidf_matrix).flatten()
        if not self._vocab or self._idf is None or self._tfidf_matrix is None:
            return np.zeros(len(self.resources_data), dtype=float)
        vec = np.zeros(len(self._vocab), dtype=float)
        for term, cnt in Counter(self._tokenize_ngrams(cleaned_query)).items():
            if term in self._vocab:
                idx = self._vocab[term]
                vec[idx] = cnt * self._idf[idx]
        norm = np.linalg.norm(vec)
        if norm == 0:
            return np.zeros(len(self.resources_data), dtype=float)
        vec /= norm
        return self._tfidf_matrix @ vec

    def _build_matrix(self) -> None:
        """Vectorize all learning resources into a TF-IDF feature matrix."""
        if not self.resources_data:
            return

        documents: List[str] = []
        for res in self.resources_data:
            tags = " ".join(res.get("tags", []))
            doc = " ".join([
                res.get("title", ""),
                res.get("title", ""),
                res.get("subject", ""),
                res.get("topic", ""),
                res.get("topic", ""),
                res.get("type", ""),
                res.get("difficulty", ""),
                tags,
                tags,
                res.get("description", ""),
            ])
            documents.append(self._clean_text(doc))

        if _HAS_SKLEARN:
            self._vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
            self._tfidf_matrix = self._vectorizer.fit_transform(documents)
        else:
            self._vocab, self._idf, self._tfidf_matrix = self._fit_numpy_tfidf(documents)

    def recommend_by_query(
        self,
        query: str,
        subject_filter: Optional[str] = None,
        difficulty_filter: Optional[str] = None,
        type_filter: Optional[str] = None,
        top_k: int = 5,
    ) -> List[Dict[str, Any]]:
        """
        Return the top-k learning resources ranked by TF-IDF cosine similarity
        to the provided search query and optional metadata filters.
        """
        if not self.resources_data:
            return []

        cleaned_query = self._clean_text(query)
        if cleaned_query and self._tfidf_matrix is not None:
            similarities = self._compute_similarities(cleaned_query)
        else:
            similarities = [0.5] * len(self.resources_data)

        ranked: List[Dict[str, Any]] = []
        for idx, res in enumerate(self.resources_data):
            if subject_filter and subject_filter != "All Subjects" and res.get("subject") != subject_filter:
                continue
            if difficulty_filter and difficulty_filter != "All Levels" and res.get("difficulty") != difficulty_filter:
                continue
            if type_filter and type_filter != "All Types" and res.get("type") != type_filter:
                continue

            sim_pct = round(float(similarities[idx]) * 100.0, 1)
            item = dict(res)
            item["similarity_score"] = sim_pct
            item["reason"] = (
                f"Matches your search query ({sim_pct}% TF-IDF relevance)"
                if cleaned_query
                else f"Curated {res.get('difficulty', '')} {res.get('type', 'Resource')} in {res.get('subject', '')}"
            )
            ranked.append(item)

        ranked.sort(key=lambda r: r["similarity_score"], reverse=True)
        return ranked[: max(1, top_k)]

    def recommend_for_student(
        self,
        student: Dict[str, Any],
        weak_topics: Optional[List[Dict[str, Any]]] = None,
        weak_subjects: Optional[List[str]] = None,
        pending_topics: Optional[List[Dict[str, str]]] = None,
        top_k: int = 6,
    ) -> List[Dict[str, Any]]:
        """
        Generate personalized recommendations combining weak topics, weak subjects,
        pending curriculum topics, and student skill level using TF-IDF similarity.
        """
        if not self.resources_data or self._tfidf_matrix is None:
            return []

        skill_level = student.get("skill_level", "Beginner")
        preferred_subjects = student.get("preferred_subjects", [])

        query_terms: List[str] = []
        weak_topic_names = set()
        for wt in weak_topics or []:
            topic_name = wt.get("topic", "")
            subj_name = wt.get("subject", "")
            if topic_name:
                weak_topic_names.add(topic_name)
                # Repeat weak topics to weight them higher in the TF-IDF query vector
                query_terms.extend([topic_name, topic_name, subj_name])

        weak_subject_set = set(weak_subjects or [])
        for ws in weak_subject_set:
            query_terms.extend([ws, ws])

        for pt in (pending_topics or [])[:5]:
            query_terms.append(pt.get("topic", ""))
            query_terms.append(pt.get("subject", ""))

        if not query_terms:
            query_terms.extend(preferred_subjects or ["Python", "Data Science"])
        query_terms.append(skill_level)

        profile_query = self._clean_text(" ".join(query_terms))
        similarities = self._compute_similarities(profile_query)

        scored_items: List[Dict[str, Any]] = []
        for idx, res in enumerate(self.resources_data):
            base_sim = float(similarities[idx])
            boost = 0.0
            reasons: List[str] = []

            if res.get("topic") in weak_topic_names:
                boost += 0.25
                reasons.append(f"Targets weak topic: {res.get('topic')}")
            elif res.get("subject") in weak_subject_set:
                boost += 0.12
                reasons.append(f"Strengthens {res.get('subject')}")

            if res.get("difficulty") == skill_level:
                boost += 0.08
                reasons.append(f"Tailored to {skill_level} level")

            if not reasons:
                reasons.append(f"Recommended next step in {res.get('subject')}")

            final_score = min(99.9, round((base_sim + boost) * 100.0, 1))
            item = dict(res)
            item["similarity_score"] = final_score
            item["reason"] = " • ".join(reasons)
            scored_items.append(item)

        scored_items.sort(key=lambda r: r["similarity_score"], reverse=True)
        return scored_items[: max(1, top_k)]
