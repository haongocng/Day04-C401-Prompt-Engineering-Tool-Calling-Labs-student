from __future__ import annotations

from typing import Any


# Simple word-based translation dictionary for common terms
_vi_to_en = {
    "tin tức": "news", "hôm nay": "today", "tuần này": "this week",
    "tháng này": "this month", "năm nay": "this year",
    "tìm kiếm": "search", "bài viết": "article", "bài báo": "article",
    "tóm tắt": "summarize", "nội dung": "content", "chủ đề": "topic",
    "mạng xã hội": "social media", "tweet": "tweet", "bài đăng": "post",
    "công nghệ": "technology", "trí tuệ nhân tạo": "artificial intelligence",
    "khởi nghiệp": "startup", "nghiên cứu": "research",
}

_en_to_vi = {v: k for k, v in _vi_to_en.items()}


def _detect_language(text: str) -> str:
    """Simple language detection based on character patterns."""
    vietnamese_chars = set("àáãạảăắằẳẵặâấầẩẫậèéẹẻẽêềếểễệđìíĩỉịòóõọỏôốồổỗộơớờởỡợùúũụủưứừửữựỳýỹỷỵ")
    text_lower = text.lower()
    viet_count = sum(1 for c in text_lower if c in vietnamese_chars)
    if viet_count > 0:
        return "vi"
    return "en"


def _translate_vi_to_en(text: str) -> str:
    """Translate Vietnamese text to English using dictionary."""
    result = text.lower()
    for vi, en in sorted(_vi_to_en.items(), key=lambda x: -len(x[0])):
        result = result.replace(vi, en)
    return result


def _translate_en_to_vi(text: str) -> str:
    """Translate English text to Vietnamese using dictionary."""
    result = text.lower()
    for en, vi in sorted(_en_to_vi.items(), key=lambda x: -len(x[0])):
        result = result.replace(en, vi)
    return result


def translate_text(text: str = "", source_lang: str = "auto", target_lang: str = "en") -> dict[str, Any]:
    """
    Translate text between Vietnamese and English.
    Uses a simple dictionary-based approach for common research terms.

    Args:
        text: The text to translate
        source_lang: Source language ('vi', 'en', or 'auto' for detection)
        target_lang: Target language ('vi' or 'en')

    Returns:
        Dict with translated text, detected language, etc.
    """
    try:
        if not text or not text.strip():
            return {
                "tool": "translate",
                "error": "empty_text",
                "message": "No text provided to translate",
            }

        # Detect source language
        if source_lang == "auto":
            detected_lang = _detect_language(text)
        else:
            detected_lang = source_lang

        # Translate
        if detected_lang == "vi" and target_lang == "en":
            translated = _translate_vi_to_en(text)
        elif detected_lang == "en" and target_lang == "vi":
            translated = _translate_en_to_vi(text)
        else:
            # Same language or unsupported pair
            translated = text

        return {
            "tool": "translate",
            "original": text,
            "translated": translated,
            "source_lang": detected_lang,
            "target_lang": target_lang,
            "char_count": len(text),
            "message": f"Translated from {detected_lang} to {target_lang}",
        }

    except Exception as exc:
        return {
            "tool": "translate",
            "error": type(exc).__name__,
            "message": str(exc),
        }
