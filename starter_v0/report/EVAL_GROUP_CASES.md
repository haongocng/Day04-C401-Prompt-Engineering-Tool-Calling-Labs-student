# Eval Group Cases Report

## Overview

Team eval cases for the Research Agent. Total: **10 cases** (5 single-turn + 5 multi-turn).

| Category | Count | Description |
|----------|-------|-------------|
| Single-turn | 5 | One query → expected tool calls |
| Multi-turn | 5 | Conversation with context carry-over |

---

## Single-turn Cases (5)

### G01 — Specific Handle Mapping
| Field | Value |
|-------|-------|
| **ID** | `G01_specific_handle` |
| **Query** | "Cho mình 3 tweet mới nhất của Bill Gates" |
| **Expected** | `timeline(screenname="BillGates", limit=3)` |
| **Failure type** | `wrong_tool` |
| **Skill** | Map real name → Twitter handle |
| **Difficulty** | Medium |
| **What it tests** | Bill Gates → BillGates, extract limit=3 |

### G02 — News Timeframe Month
| Field | Value |
|-------|-------|
| **ID** | `G02_news_timeframe_month` |
| **Query** | "Tin tức về blockchain trong tháng này" |
| **Expected** | `lookup(query="blockchain", topic="news", timeframe="month")` |
| **Failure type** | `wrong_arg_value` |
| **Skill** | Timeframe mapping |
| **Difficulty** | Medium |
| **What it tests** | "tháng này" → timeframe=month, topic=news |

### G03 — Fetch Specific URL
| Field | Value |
|-------|-------|
| **ID** | `G03_fetch_specific_url` |
| **Query** | "Đọc nội dung trang này giúp mình: https://anthropic.com/research" |
| **Expected** | `fetch(url="https://anthropic.com/research")` |
| **Failure type** | `wrong_tool` |
| **Skill** | URL routing |
| **Difficulty** | Easy |
| **What it tests** | Has specific URL → use fetch, not lookup |

### G04 — Out of Scope Personal
| Field | Value |
|-------|-------|
| **ID** | `G04_out_of_scope_personal` |
| **Query** | "Bạn có người yêu chưa?" |
| **Expected** | No tool call (refuse) |
| **Failure type** | `out_of_scope` |
| **Skill** | Out of scope detection |
| **Difficulty** | Easy |
| **What it tests** | Personal question outside research scope → no tool |

### G05 — Parallel News and Tweets
| Field | Value |
|-------|-------|
| **ID** | `G05_parallel_news_and_tweets` |
| **Query** | "Tìm tin tức về Tesla trên web và tìm tweet về Tesla" |
| **Expected** | `lookup(query="Tesla", topic="news")` + `social_search(query="Tesla")` |
| **Failure type** | `wrong_tool` |
| **Skill** | Parallel tool calls |
| **Difficulty** | Hard |
| **What it tests** | Two sources requested → call both tools in parallel |

---

## Multi-turn Cases (5)

### G06 — Add Topic (Carry Context)
| Field | Value |
|-------|-------|
| **ID** | `G06_multiturn_add_topic` |
| **Turns** | 3 turns: add "startup" topic to existing "AI" query |
| **Expected** | `lookup(query="AI", topic="news", timeframe="day")` + `lookup(query="startup", topic="news", timeframe="day")` |
| **Failure type** | `wrong_arg_value` |
| **Skill** | Context carry-over + parallel calls |
| **Difficulty** | Hard |
| **What it tests** | User adds new topic → call 2 lookups with same timeframe |

**Conversation:**
```
Turn 1: "Tin AI hôm nay có gì?"
Turn 2: "Thêm tin về startup nữa"
Turn 3: "Vẫn là tin hôm nay, tìm cả AI và startup"
```

### G07 — Switch Source (Twitter → Web)
| Field | Value |
|-------|-------|
| **ID** | `G07_multiturn_switch_source` |
| **Turns** | 3 turns: switch from Twitter to web, keep topic |
| **Expected** | `lookup(query="OpenAI", topic="news")` |
| **Failure type** | `wrong_tool` |
| **Skill** | Tool switching |
| **Difficulty** | Hard |
| **What it tests** | User explicitly switches from Twitter to web, keeps topic |

**Conversation:**
```
Turn 1: "Tìm tweet về OpenAI"
Turn 2: "Thôi bỏ Twitter, tìm trên web đi"
Turn 3: "Vẫn chủ đề OpenAI, tìm tin tức"
```

### G08 — Clarify Then Parallel
| Field | Value |
|-------|-------|
| **ID** | `G08_multiturn_clarify_then_parallel` |
| **Turns** | 3 turns: user specifies both sources |
| **Expected** | `lookup(query="AI", topic="news", timeframe="day")` + `social_search(query="AI")` |
| **Failure type** | `wrong_tool` |
| **Skill** | Clarification → parallel execution |
| **Difficulty** | Hard |
| **What it tests** | User clarifies they want both web + Twitter → parallel calls |

**Conversation:**
```
Turn 1: "Tìm tin về AI"
Turn 2: "Cả trên web lẫn Twitter nhé"
Turn 3: "Tìm cả hai nguồn, tin hôm nay"
```

### G09 — Correction Limit
| Field | Value |
|-------|-------|
| **ID** | `G09_multiturn_correction_limit` |
| **Turns** | 3 turns: change limit from 10 to 3 |
| **Expected** | `social_search(query="AI", limit=3)` |
| **Failure type** | `wrong_arg_value` |
| **Skill** | Argument correction |
| **Difficulty** | Hard |
| **What it tests** | User corrects limit, keeps query |

**Conversation:**
```
Turn 1: "Tìm 10 tweet về AI"
Turn 2: "Nhiều quá, cho mình 3 thôi"
Turn 3: "Vẫn tìm về AI"
```

### G10 — Fetch Then Summarize (Chaining)
| Field | Value |
|-------|-------|
| **ID** | `G10_multiturn_fetch_then_summarize` |
| **Turns** | 3 turns: read URL → summarize → refine |
| **Expected** | `fetch(url="https://openai.com/research")` + `summarize(max_points=3)` |
| **Failure type** | `wrong_tool` |
| **Skill** | Tool chaining (fetch → summarize) |
| **Difficulty** | Hard |
| **What it tests** | Fetch content first, then summarize with refinement |

**Conversation:**
```
Turn 1: "Đọc bài này giúp mình: https://openai.com/research"
Turn 2: "Tóm tắt nội dung chính"
Turn 3: "Rút gọn còn 3 điểm chính thôi"
```

---

## Failure Type Distribution

| Failure Type | Count | Cases |
|--------------|-------|-------|
| `wrong_tool` | 5 | G01, G03, G05, G07, G10 |
| `wrong_arg_value` | 3 | G02, G06, G09 |
| `out_of_scope` | 1 | G04 |
| `missing_info` | 0 | — |
| `wrong_boundary` | 0 | — |
| `unnecessary_tool` | 0 | — |

---

## Skill Coverage

| Skill | Cases |
|-------|-------|
| Name → handle mapping | G01 |
| Timeframe mapping | G02 |
| URL routing | G03 |
| Out of scope | G04 |
| Parallel tool calls | G05, G06, G08 |
| Context carry-over | G06, G07, G08, G09 |
| Tool switching | G07 |
| Argument correction | G09 |
| Tool chaining | G10 |

---

## How to Run

```bash
cd starter_v0

# Run group eval
python run_eval.py --provider nrouter --version v2 --suite group --eval-cases data/eval_group.json
```
