from __future__ import annotations

import re
from typing import Any


def _split_sentences(text: str) -> list[str]:
    """Split text into sentences."""
    # Handle Vietnamese and English sentence endings
    sentences = re.split(r'(?<=[.!?])\s+|(?<=\n\n)', text)
    return [s.strip() for s in sentences if s.strip()]


def _extract_key_sentences(text: str, max_points: int) -> list[str]:
    """Extract key sentences using simple heuristics."""
    sentences = _split_sentences(text)

    if len(sentences) <= max_points:
        return sentences

    # Score sentences by position and keyword presence
    scored = []
    keywords = {
        "en": ["important", "key", "main", "significant", "result", "conclusion", "finding", "summary", "therefore", "however"],
        "vi": ["quan trọng", "chính", "kết quả", "tóm tắt", "ngoài ra", "tuy nhiên", "do đó", "vì vậy", "cụ thể", "đặc biệt"],
    }

    for i, sentence in enumerate(sentences):
        score = 0.0
        # Position score: first and last sentences are important
        if i == 0:
            score += 3.0
        elif i == len(sentences) - 1:
            score += 2.0
        elif i < len(sentences) * 0.2:
            score += 1.5

        # Keyword score
        lower = sentence.lower()
        for lang_keywords in keywords.values():
            for kw in lang_keywords:
                if kw in lower:
                    score += 0.5

        # Length score: prefer medium-length sentences
        words = len(sentence.split())
        if 10 <= words <= 40:
            score += 1.0
        elif words > 40:
            score -= 0.5

        scored.append((score, i, sentence))

    # Sort by score, then by position
    scored.sort(key=lambda x: (-x[0], x[1]))

    # Take top N and sort by original position
    selected = sorted(scored[:max_points], key=lambda x: x[1])
    return [item[2] for item in selected]


def summarize_text(text: str = "", max_points: int = 5, language: str = "vi") -> dict[str, Any]:
    """
    Summarize a long text into key points.

    Args:
        text: The text to summarize
        max_points: Maximum number of key points to extract
        language: Output language ('vi' for Vietnamese, 'en' for English)

    Returns:
        Dict with summary, key_points, word_count, etc.
    """
    try:
        if not text or not text.strip():
            return {
                "tool": "summarize",
                "error": "empty_text",
                "message": "No text provided to summarize",
            }

        # Clean text
        cleaned = re.sub(r'\s+', ' ', text).strip()
        word_count = len(cleaned.split())
        char_count = len(cleaned)

        # Extract key points
        max_points = max(1, min(int(max_points or 5), 10))
        key_points = _extract_key_sentences(cleaned, max_points)

        # Build summary
        if language == "vi":
            summary = "Tóm tắt:\n" + "\n".join(f"• {point}" for point in key_points)
            prefix = "Đã tóm tắt"
        else:
            summary = "Summary:\n" + "\n".join(f"• {point}" for point in key_points)
            prefix = "Summarized"

        return {
            "tool": "summarize",
            "summary": summary,
            "key_points": key_points,
            "point_count": len(key_points),
            "original_word_count": word_count,
            "original_char_count": char_count,
            "language": language,
            "message": f"{prefix} {word_count} words into {len(key_points)} key points",
        }

    except Exception as exc:
        return {
            "tool": "summarize",
            "error": type(exc).__name__,
            "message": str(exc),
        }
