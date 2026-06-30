"""Keyword extractor using KeyBERT."""

from typing import List, Tuple

from loguru import logger

try:
    from keybert import KeyBERT

    HAS_KEYBERT = True
except ImportError:
    HAS_KEYBERT = False

import re
from collections import Counter


class KeywordExtractor:
    """Extract keywords using KeyBERT with fallback to frequency analysis."""

    _model = None

    @classmethod
    def _get_model(cls):
        if cls._model is None and HAS_KEYBERT:
            try:
                cls._model = KeyBERT(model="all-MiniLM-L6-v2")
            except Exception as e:
                logger.error(f"Failed to load KeyBERT model: {e}")
        return cls._model

    @staticmethod
    def extract(text: str, top_n: int = 20) -> List[dict]:
        """Extract top keywords from text."""
        if not text or len(text.strip()) < 50:
            return []

        model = KeywordExtractor._get_model()

        if model and HAS_KEYBERT:
            return KeywordExtractor._extract_with_keybert(text, model, top_n)
        else:
            return KeywordExtractor._extract_with_frequency(text, top_n)

    @staticmethod
    def _extract_with_keybert(text: str, model, top_n: int) -> List[dict]:
        """Extract using KeyBERT."""
        try:
            keywords = model.extract_keywords(
                text[:10000],  # Limit input size
                keyphrase_ngram_range=(1, 3),
                stop_words="english",
                top_n=top_n,
                use_mmr=True,
                diversity=0.5,
            )
            return [
                {"keyword": kw, "score": round(score, 4), "source": "keybert"}
                for kw, score in keywords
            ]
        except Exception as e:
            logger.error(f"KeyBERT extraction failed: {e}")
            return KeywordExtractor._extract_with_frequency(text, top_n)

    @staticmethod
    def _extract_with_frequency(text: str, top_n: int) -> List[dict]:
        """Fallback: frequency-based keyword extraction."""
        # Simple stopwords list
        stopwords = {
            "the",
            "a",
            "an",
            "and",
            "or",
            "but",
            "in",
            "on",
            "at",
            "to",
            "for",
            "of",
            "with",
            "by",
            "is",
            "are",
            "was",
            "were",
            "be",
            "been",
            "being",
            "have",
            "has",
            "had",
            "do",
            "does",
            "did",
            "will",
            "would",
            "could",
            "should",
            "may",
            "might",
            "shall",
            "can",
            "this",
            "that",
            "these",
            "those",
            "it",
            "its",
            "not",
            "from",
            "as",
            "if",
            "then",
            "than",
            "so",
            "no",
            "all",
            "any",
            "each",
            "every",
            "both",
            "few",
            "more",
            "most",
            "other",
            "some",
            "such",
            "only",
            "own",
            "same",
            "just",
            "also",
            "very",
            "about",
        }

        words = re.findall(r"\b[a-zA-Z]{3,}\b", text.lower())
        filtered = [w for w in words if w not in stopwords]
        counter = Counter(filtered)

        return [
            {
                "keyword": word,
                "score": round(count / max(len(filtered), 1), 4),
                "source": "frequency",
            }
            for word, count in counter.most_common(top_n)
        ]
