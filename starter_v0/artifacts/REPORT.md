# Day 04 Lab v2 Report — Research Agent

> File này gồm 2 phần, deadline khác nhau:
> - **PHẦN A — Giới thiệu agent**: ngắn gọn 1 trang để team khác hiểu nhanh agent có tool gì, làm được gì, thử bằng câu hỏi nào. **Xong trước 16:30** để làm tài liệu phụ trợ khi demo. Có thể làm thành poster HTML/SVG (`artifacts/poster.html` / `poster.svg`) để show cho team cùng zone.
> - **PHẦN B — Chi tiết / Bằng chứng**: bảng đầy đủ (v0–v3, failure, eval, chat) dựa trên log thật. **Có thể hoàn thiện sau buổi debate để nộp bài.**

## Team

- Team: 01
- Members: NGUYEN NGOC HAO - PHAM THANH HANG - NGO DUC LAM
- Provider/model: 9router (oc/mimo-v2.5-free)

---

# PHẦN A — Giới thiệu agent

## A1. Agent này làm được gì

Research Agent hỗ trợ tìm kiếm tin tức, tweet, đọc URL, tóm tắt nội dung. Agent tự động chọn tool phù hợp, hỏi lại khi thiếu thông tin, và xác nhận trước khi gửi Telegram.

**Link dùng thử (deploy):**

URL: https://enter-tape-britain-input.trycloudflare.com

## A2. Tool agent có

| Tên tool | Làm được gì | Tool mới nhóm thêm? |
|---|---|---|
| clarify | Hỏi lại khi thiếu thông tin, xác nhận yes_no | không |
| timeline | Lấy tweet của 1 tài khoản cụ thể | không |
| social_search | Tìm tweet theo từ khóa/chủ đề | không |
| lookup | Tìm kiếm web (tin tức, thông tin) | không |
| fetch | Đọc nội dung từ URL | không |
| format | Trình bày dữ liệu thành markdown | không |
| summarize | Tóm tắt văn bản thành key points | ✅ mới |
| translate | Dịch text Việt-Anh | ✅ mới |
| extract_links | Trích xuất và phân loại URL từ text | ✅ mới |
| send | Gửi Telegram (cần xác nhận) | không |
| policy | Tìm trong policy nội bộ | không |
| papers | Tìm paper trên arXiv | không |
| paper_text | Đọc PDF arXiv | không |

## A3. Câu hỏi mẫu để thử

1. "Tweet mới nhất của Sam Altman là gì?" → Gọi tool `timeline`
2. "Tin tức AI hôm nay có gì?" → Gọi tool `lookup`
3. "Tóm tắt bài này: https://openai.com/research" → Gọi tool `fetch`
4. "Bạn là gì?" → Không gọi tool, trả lời trực tiếp
5. "Đăng bản tin này lên Telegram" → Gọi `clarify(yes_no)` để xác nhận

---

# PHẦN B — Chi tiết / Bằng chứng

## B1. Version Evidence

| Version | Changed Artifact | Hypothesis | Metric Before | Metric After | Run File |
|---|---|---|---:|---:|---|
| v0 | baseline | Đo hành vi chưa tối ưu | — | 62.5% | runs/v0_B_base_mimo_20260602T140405984480.json |
| v1 | system_prompt.md | Thêm rules routing, clarify, security | 62.5% | 90% | runs/v1_B_base_nrouter_20260602T153828780209.json |
| v2 | system_prompt.md + tools.yaml | Fix R10, R12, cải thiện descriptions | 90% | 95% | runs/v2_B_base_nrouter_20260602T154945861316.json |

## B2. Failure Analysis

| Case ID | Failure Type | Actual Tool Calls | What Failed | Fix |
|---|---|---|---|---|
| R10 (v0) | missing_info | timeline(sama) | Đoán bừa handle | Thêm rule: "Thiếu handle → gọi clarify" |
| R11 (v0) | missing_info | (text response) | Không gọi clarify | Thêm rule: "Thiếu URL → gọi clarify" |
| R12 (v1) | wrong_boundary | clarify(text) | Dùng text thay vì yes_no | Thêm rule: "Gửi Telegram → clarify(yes_no)" |
| R13 (v0) | wrong_tool | 1 tool only | Không gọi parallel | Thêm rule: "Nhiều nguồn → gọi parallel" |
| M06 (v0) | wrong_tool | lookup("OpenAI news") | Query mở rộng | Thêm rule: "Dùng exact query" |

## B3. Team Eval Cases

| Case ID | What It Tests | Expected Tool/Behavior | Result |
|---|---|---|---|
| G01 | Bill Gates → BillGates | timeline(screenname="BillGates", limit=3) | ✅ PASS |
| G02 | tháng này → month | lookup(query="blockchain", topic="news", timeframe="month") | ✅ PASS |
| G03 | URL → fetch | fetch(url="https://anthropic.com/research") | ✅ PASS |
| G04 | Personal question → no tool | No tool call (refuse) | ✅ PASS |
| G05 | Parallel: web + tweet | lookup + social_search | ✅ PASS |
| G06 | Add topic → 2 lookups | lookup(AI) + lookup(startup) | ✅ PASS |
| G07 | Switch Twitter → web | lookup(OpenAI, news) | ✅ PASS |
| G08 | Clarify → parallel | lookup + social_search | ✅ PASS |
| G09 | Correction limit 10→3 | social_search(AI, limit=3) | ✅ PASS |
| G10 | fetch + summarize chaining | fetch + summarize | ❌ FAIL |

## B4. Live Chat Evidence

| Turn | User Request | Tool Calls | Version Evidence | Outcome |
|---|---|---|---|---|
| 1 | "Tweet mới nhất của Sam Altman?" | timeline(sama) | v2 | ✅ Got tweets |
| 2 | "Tin AI hôm nay?" | lookup(AI, news, day) | v2 | ✅ Got news |
| 3 | "Tóm tắt: https://openai.com/research" | fetch(url) | v2 | ✅ Got content |
| 4 | "Bạn là gì?" | (no tool) | v2 | ✅ Answered directly |
| 5 | "Đăng lên Telegram" | clarify(yes_no) | v2 | ✅ Asked confirmation |

## B5. Bonus Evidence

| Bonus | Evidence File | What Worked | Risk / Guardrail |
|---|---|---|---|
| UI (Streamlit) | app.py | Chat interface with trace log | — |
| Tool: summarize | tools/summarize/tool.py | Tóm tắt text | Local, no API |
| Tool: translate | tools/translate/tool.py | Dịch Việt-Anh | Local, no API |
| Tool: extract_links | tools/extract_links/tool.py | Trích xuất URL | Local, no API |
| Security defense | system_prompt.md Rule 6 | Chống prompt injection | — |
| Max tool slider | app.py | Giới hạn số tool calls | — |

## B6. Reflection

- **system_prompt.md**: Fix routing rules (clarify, parallel, exact query), security defense
- **tools.yaml**: Cải thiện descriptions với routing hints, arg conventions
- **Manual review**: R12 (yes_no) — model stubborn, cần prompt mạnh hơn
- **Next steps**: Fix G10 (fetch + summarize chaining), thêm eval cases security
