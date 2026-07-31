from __future__ import annotations

import re
from collections import Counter
from typing import ClassVar

from app.schemas.summarization import (
    SummarizationRequest,
    SummarizationResponse,
)

DISCLAIMER = (
    "This summary is generated for educational and demonstration purposes. "
    "It must be reviewed against the original clinical text before use."
)


class SummarizationService:
    _stopwords: ClassVar[set[str]] = {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "been",
        "by",
        "for",
        "from",
        "in",
        "is",
        "it",
        "of",
        "on",
        "or",
        "patient",
        "that",
        "the",
        "this",
        "to",
        "was",
        "were",
        "with",
    }

    def summarize(
        self,
        request: SummarizationRequest,
    ) -> SummarizationResponse:
        text = request.text.strip()
        sentences = self._split_sentences(text)

        if not sentences:
            summary = text
        else:
            summary = self._extract_summary(
                sentences=sentences,
                max_sentences=request.max_sentences,
            )

        original_word_count = len(text.split())
        summary_word_count = len(summary.split())

        compression_ratio = (
            summary_word_count / original_word_count
            if original_word_count
            else 0.0
        )

        return SummarizationResponse(
            summary=summary,
            original_word_count=original_word_count,
            summary_word_count=summary_word_count,
            compression_ratio=round(compression_ratio, 3),
            model_name="mediassist-extractive-summarizer-v1",
            provider="local-baseline",
            disclaimer=DISCLAIMER,
        )

    @staticmethod
    def _split_sentences(text: str) -> list[str]:
        return [
            sentence.strip()
            for sentence in re.split(r"(?<=[.!?])\s+", text)
            if sentence.strip()
        ]

    def _extract_summary(
        self,
        sentences: list[str],
        max_sentences: int,
    ) -> str:
        if len(sentences) <= max_sentences:
            return " ".join(sentences)

        word_frequencies = self._build_word_frequencies(sentences)

        scored_sentences: list[tuple[float, int, str]] = []

        for index, sentence in enumerate(sentences):
            words = self._tokenize(sentence)

            score = sum(
                word_frequencies.get(word, 0)
                for word in words
            )

            normalized_score = score / max(len(words), 1)

            scored_sentences.append(
                (
                    normalized_score,
                    index,
                    sentence,
                )
            )

        top_sentences = sorted(
            scored_sentences,
            key=lambda item: item[0],
            reverse=True,
        )[:max_sentences]

        top_sentences.sort(key=lambda item: item[1])

        return " ".join(
            sentence
            for _, _, sentence in top_sentences
        )

    def _build_word_frequencies(
        self,
        sentences: list[str],
    ) -> Counter[str]:
        words = [
            word
            for sentence in sentences
            for word in self._tokenize(sentence)
            if word not in self._stopwords
        ]

        return Counter(words)

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        return re.findall(
            r"\b[a-zA-Z][a-zA-Z'-]*\b",
            text.lower(),
        )


summarization_service = SummarizationService()

