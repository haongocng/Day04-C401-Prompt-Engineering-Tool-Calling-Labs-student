---
name: summarize
track: bonus
kind: local_formatter
requires_env: []
inputs: [text, max_points, language]
outputs: [summary, key_points, point_count, original_word_count]
side_effect: false
---
# summarize

Summarizes a long text into key points using sentence extraction.
Does not call external APIs — runs locally.

Use AFTER fetching content via `fetch` or `paper_text`.
Use WHEN the user asks to "tóm tắt", "summarize", or extract key points.

Supports Vietnamese and English output.
