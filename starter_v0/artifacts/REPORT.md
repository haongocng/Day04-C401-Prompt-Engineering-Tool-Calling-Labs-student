# Day 04 Lab v2 Report — Research Agent

## Team

- Team: [Tên Nhóm của Bạn]
- Members: [Tên Các Thành Viên]
- Provider/model: OpenRouter (gpt-4o-mini hoặc tuỳ chọn)

---

# PHẦN A — Giới thiệu agent

## A1. Agent này làm được gì

Agent là một trợ lý Nghiên cứu (Research Assistant) đa năng. Nó có khả năng tra cứu bách khoa toàn thư, tìm kiếm tin tức, đọc và tóm tắt các bài báo khoa học, phân tích mạng xã hội, và đặc biệt có thể gửi báo cáo tự động lên Telegram sau khi người dùng xác nhận. Hỗ trợ giao tiếp đa ngôn ngữ liền mạch.

**Link dùng thử (deploy):**
> URL: [Hãy dán link Cloudflare Tunnel có đuôi .trycloudflare.com của bạn vào đây]

## A2. Tool agent có

| Tên tool | Làm được gì | Tool mới nhóm thêm? |
|---|---|---|
| `clarify` | Hỏi lại người dùng để xác nhận hành động hoặc bổ sung thông tin còn thiếu | Không |
| `lookup` | Tìm kiếm tin tức và thông tin chung trên web qua Tavily | Không |
| `fetch` | Trích xuất văn bản từ một URL cụ thể | Không |
| `social_search` | Tìm kiếm các bài viết/tweet theo từ khóa trên mạng xã hội | Không |
| `timeline` | Lấy các bài viết/tweet từ một tài khoản cụ thể | Không |
| `send` | Gửi tin nhắn hoặc báo cáo lên Telegram | Không |
| `papers` | Tìm kiếm các bài báo khoa học trên arXiv | Không |
| `paper_text` | Trích xuất toàn bộ nội dung của một bài báo trên arXiv | Không |
| `policy` | Tra cứu chính sách nội bộ của công ty | Không |
| `wikipedia_search` | Tra cứu các định nghĩa, khái niệm học thuật và lịch sử trên Wikipedia | **Có** |

## A3. Câu hỏi mẫu để thử

1. Tra cứu Wikipedia cho tôi về khái niệm LLM (Large Language Model) là gì?
2. Tìm kiếm tin tức mới nhất về OpenAI trong tuần qua và viết một bản tóm tắt ngắn gọn.
3. Tìm giúp mình bài báo về "Quantum Computing" trên arXiv, đọc nội dung và tóm tắt nó bằng tiếng Việt nhé!

---

# PHẦN B — Chi tiết / Bằng chứng

## B1. Version Evidence

| Version | Changed Artifact | Hypothesis | Metric Before | Metric After | Run File |
|---|---|---|---:|---:|---|
| v0 | baseline | Prompt base thiếu hướng dẫn cụ thể về rule | N/A | 0.70 | `v0_B_base_openrouter_20260602T141829645808.json` |
| v1 | `system_prompt.md`, `tools.yaml`, `wikipedia_search` | Cung cấp luật rõ ràng cho out-of-scope, không đoán mò, yêu cầu confirm, đa ngôn ngữ và tra cứu Wiki sẽ sửa được các case failed. | 0.70 | [TBD] | [TBD] |

## B2. Failure Analysis (from v0)

| Case ID | Failure Type | Actual Tool Calls | What Failed | Fix |
|---|---|---|---|---|
| R08_out_of_scope | unexpected_tool_call | `send(text="Nguyên hàm của x^2...")` | Dùng send tool để trả lời câu hỏi out-of-scope | Dặn prompt: REFUSE trả lời câu coding/math/out-of-scope, không dùng send tool. |
| R10_missing_handle | missing_tool_call | `timeline(screenname="sama")` | Tự đoán handle thay vì hỏi lại | Dặn prompt: NEVER guess, phải gọi `clarify` (response_type=text). |
| R11_missing_url | missing_tool_call | `fetch(url="https://example.com/...")` | Tự đoán URL | Dặn prompt: NEVER guess, gọi `clarify`. |
| R12_confirm_before_send | missing_tool_call | `send(text="Bản tin này đã được đăng...")` | Gửi tin trực tiếp không confirm | Dặn prompt: Bắt buộc gọi `clarify` (response_type=yes_no) trước khi send. |
| R13_parallel_web_and_tweets | wrong_arg_value | `lookup(query="AI news")` | Sai query string và không truyền topic="news" | Dặn prompt: `topic` phải là "news", KHÔNG thêm từ "news" vào `query`. |
| R14_out_of_scope_coding | unexpected_tool_call | `send(text="Dưới đây là một hàm...")` | Trả lời câu code Python bằng tool send | Dặn prompt: REFUSE câu hỏi code, không gọi tool. |

## B3. Team Eval Cases

(Sẽ điền sau khi tạo `eval_group.json`)

## B4. Live Chat Evidence

(Sẽ điền sau khi chat thử trên UI)

## B5. Bonus Evidence

| Bonus | Evidence File | What Worked | Risk / Guardrail |
|---|---|---|---|
| UI | `app.py`, `requirements.txt` | Xây dựng giao diện chat Streamlit, có config sidebar và show tool events | |
| Build Tool | `tools/wikipedia_search/tool.py` | Tạo tool mới tra cứu Wikipedia (`wikipedia_search`), cung cấp thông tin học thuật chuẩn xác cho báo cáo | Cần xử lý mã hóa URL cho tiếng Việt |

## B6. Reflection

- Which fixes belonged in `system_prompt.md`? Các quy định về luồng hoạt động (khi nào gọi `clarify`, khi nào refuse, cách điền `query` chuẩn, luật ưu tiên Wiki và ngôn ngữ).
- Which fixes belonged in `tools.yaml`? Thêm định nghĩa cho tool `wikipedia_search`.
- What would you improve next? Cải thiện multi-turn để nhớ được context tốt hơn trong chat, tối ưu việc trích xuất văn bản dài từ arXiv.
