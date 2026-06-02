# V1 Improvements Note

This file documents the improvements made in Version 1 to address the failures observed in the `v0` base evaluation.

## Analyzed Failures from v0
- **R08_out_of_scope** & **R14_out_of_scope_coding**: The agent used the `send` tool to reply directly to out-of-scope queries (like math or coding).
- **R10_missing_handle** & **R11_missing_url**: The agent guessed the missing Twitter handle (`sama`) and missing URL instead of asking the user.
- **R12_confirm_before_send**: The agent used the `send` tool immediately without asking for user confirmation.
- **R13_parallel_web_and_tweets**: The agent appended "news" to the `lookup` query string and failed to pass the correct `topic: "news"` argument.

## Improvements Made

### 1. New Tool Built
- Added a `wikipedia_search` tool to fetch accurate, encyclopedic summaries using the Wikipedia REST API, replacing the previous tool concepts.

### 2. Prompt Optimization
Rewrote `system_prompt.md` to establish clear boundaries and rules:
- **Refuse out-of-scope**: Instructed the agent to refuse coding questions and to NOT use the `send` tool for answering general questions.
- **No guessing**: Instructed the agent to NEVER guess missing URLs or screen names. Instead, it must call `clarify` with `response_type: "text"`.
- **Confirmation required**: Instructed the agent to ALWAYS call `clarify` with `response_type: "yes_no"` before sending any messages to Telegram.
- **Argument conventions**: Specified that for news searches, `topic` MUST be `"news"` and `timeframe` MUST be explicitly set to `"day"` or `"week"`, without altering the query itself.

These changes are designed to improve `case_accuracy`, `tool_routing_accuracy`, and `argument_accuracy` in the v1 evaluation.
