---
name: extract_links
track: bonus
kind: local_formatter
requires_env: []
inputs: [text, filter_type]
outputs: [links, total_found, unique_links, filtered_count]
side_effect: false
---
# extract_links

Extracts and categorizes URLs from text. Groups links by type:
- article: news sites, blogs
- paper: arxiv.org
- social: twitter.com, x.com
- video: youtube.com
- code: github.com
- reference: wikipedia.org

Does not call external APIs — runs locally.
Use WHEN: user sends a block of text with URLs, or after fetching content.
