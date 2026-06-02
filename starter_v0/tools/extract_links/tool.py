from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlparse


def _is_valid_url(url: str) -> bool:
    """Check if a string is a valid URL."""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def _categorize_url(url: str) -> str:
    """Categorize a URL by its domain."""
    try:
        parsed = urlparse(url)
        domain = parsed.netloc.lower().replace("www.", "")

        if any(d in domain for d in ["arxiv.org"]):
            return "paper"
        elif any(d in domain for d in ["twitter.com", "x.com"]):
            return "social"
        elif any(d in domain for d in ["youtube.com", "youtu.be"]):
            return "video"
        elif any(d in domain for d in ["github.com"]):
            return "code"
        elif any(d in domain for d in ["wikipedia.org"]):
            return "reference"
        else:
            return "article"
    except Exception:
        return "unknown"


def extract_links(text: str = "", filter_type: str = "all") -> dict[str, Any]:
    """
    Extract and categorize URLs from text.

    Args:
        text: The text to extract links from
        filter_type: Filter by type ('all', 'article', 'paper', 'social', 'video', 'code')

    Returns:
        Dict with extracted links, categorized by type.
    """
    try:
        if not text or not text.strip():
            return {
                "tool": "extract_links",
                "error": "empty_text",
                "message": "No text provided to extract links from",
            }

        # Extract URLs using regex
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        raw_urls = re.findall(url_pattern, text)

        # Clean and deduplicate
        seen = set()
        urls = []
        for url in raw_urls:
            # Remove trailing punctuation
            url = url.rstrip(".,;:!?')\"")
            if url not in seen and _is_valid_url(url):
                seen.add(url)
                urls.append(url)

        # Categorize
        categorized = []
        for url in urls:
            category = _categorize_url(url)
            if filter_type == "all" or category == filter_type:
                categorized.append({
                    "url": url,
                    "category": category,
                    "domain": urlparse(url).netloc.replace("www.", ""),
                })

        return {
            "tool": "extract_links",
            "total_found": len(raw_urls),
            "unique_links": len(urls),
            "filtered_count": len(categorized),
            "filter_type": filter_type,
            "links": categorized,
            "message": f"Found {len(categorized)} links" + (f" (filtered: {filter_type})" if filter_type != "all" else ""),
        }

    except Exception as exc:
        return {
            "tool": "extract_links",
            "error": type(exc).__name__,
            "message": str(exc),
        }
