---
name: translate
track: bonus
kind: local_formatter
requires_env: []
inputs: [text, source_lang, target_lang]
outputs: [translated, source_lang, target_lang, char_count]
side_effect: false
---
# translate

Translates text between Vietnamese and English using a dictionary-based approach.
Does not call external APIs — runs locally.

Use WHEN: user asks to translate content or when processing non-English text.
Supports auto-detection of source language.
