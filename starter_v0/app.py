"""
Research Agent — Streamlit Demo UI
Run: streamlit run app.py
"""
from __future__ import annotations

import json
import time
from datetime import datetime
from pathlib import Path

import streamlit as st

from env_loader import load_lab_env
from providers import make_provider
from tools import TOOL_FUNCTIONS, load_tool_declarations, to_openai_tools

ROOT = Path(__file__).parent
ARTIFACTS_DIR = ROOT / "artifacts"
LOGS_DIR = ROOT / "logs"
LOGS_DIR.mkdir(exist_ok=True)
load_lab_env(ROOT)

# ──────────────────────────── Page Config ────────────────────────────
st.set_page_config(page_title="Research Agent", page_icon="🔍", layout="wide")

# ──────────────────────────── Custom CSS ─────────────────────────────
st.markdown("""
<style>
    section[data-testid="stChatInput"] {
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
        z-index: 999;
        background: #0e1117;
        padding: 12px 40px 16px 40px;
        border-top: 1px solid #1e3a5f;
    }
    .main .block-container {
        padding-bottom: 100px;
    }
    .tool-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border: 1px solid #0f3460;
        border-radius: 10px;
        padding: 14px 18px;
        margin: 8px 0;
        font-size: 0.9em;
    }
    .tool-card .tool-name {
        color: #00d2ff;
        font-weight: 700;
        font-size: 1.05em;
    }
    .tool-card .tool-status-ok { color: #00e676; }
    .tool-card .tool-status-err { color: #ff5252; }
    .tool-card .tool-args {
        background: rgba(255,255,255,0.05);
        border-radius: 6px;
        padding: 8px 12px;
        margin: 6px 0;
        font-family: 'Consolas', monospace;
        font-size: 0.85em;
        color: #b0bec5;
    }
    .tool-card .tool-result {
        background: rgba(0,210,255,0.08);
        border-radius: 6px;
        padding: 8px 12px;
        margin: 6px 0;
        font-family: 'Consolas', monospace;
        font-size: 0.82em;
        color: #80cbc4;
        max-height: 200px;
        overflow-y: auto;
    }
    .round-badge {
        display: inline-block;
        background: #0f3460;
        color: #00d2ff;
        border-radius: 20px;
        padding: 2px 12px;
        font-size: 0.8em;
        font-weight: 600;
        margin: 4px 0;
    }
    .status-bar {
        background: linear-gradient(90deg, #1a1a2e, #16213e);
        border: 1px solid #0f3460;
        border-radius: 8px;
        padding: 8px 16px;
        margin: 8px 0;
        display: flex;
        gap: 24px;
        font-size: 0.85em;
    }
    .status-bar .stat-item { color: #78909c; }
    .status-bar .stat-value { color: #00d2ff; font-weight: 600; }
    .reasoning-block {
        background: rgba(123,47,186,0.12);
        border-left: 3px solid #7b2fba;
        border-radius: 0 8px 8px 0;
        padding: 10px 14px;
        margin: 6px 0;
        font-size: 0.88em;
        color: #ce93d8;
    }
    .action-summary {
        background: rgba(0,210,255,0.08);
        border: 1px solid rgba(0,210,255,0.2);
        border-radius: 8px;
        padding: 10px 14px;
        margin: 8px 0;
        font-size: 0.88em;
    }
    .no-tool {
        background: rgba(255,193,7,0.08);
        border: 1px solid rgba(255,193,7,0.2);
        border-radius: 8px;
        padding: 10px 14px;
        margin: 8px 0;
        font-size: 0.88em;
        color: #ffc107;
    }
</style>
""", unsafe_allow_html=True)


# ──────────────────────────── Session State ──────────────────────────
def init_state():
    for key, val in {
        "messages": [],
        "total_tool_calls": 0,
        "total_rounds": 0,
        "provider": "nrouter",
        "history_window": 5,
        "max_tool_rounds": 4,
        "max_tool_calls": 0,  # 0 = unlimited
    }.items():
        if key not in st.session_state:
            st.session_state[key] = val


init_state()


# ──────────────────────────── Helpers ────────────────────────────────
def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def result_preview(result: dict) -> str:
    if "error" in result:
        return f"ERROR: {result.get('message', '')[:200]}"
    if "items" in result:
        items = result["items"]
        if items and len(items) > 0:
            return f"Found {len(items)} items: {items[0].get('title', '')[:80]}"
        return "No items"
    if "markdown" in result:
        return result["markdown"][:150] + "..."
    if "awaiting_user" in result:
        return f"Waiting: {result.get('question', '')}"
    if "summary" in result:
        return result["summary"][:150] + "..."
    return json.dumps(result, ensure_ascii=False, default=str)[:200]


def render_tool_card(tool_name: str, args: dict, result: dict, round_idx: int, elapsed: float) -> str:
    has_error = "error" in result
    status_class = "tool-status-err" if has_error else "tool-status-ok"
    status_icon = "❌" if has_error else "✅"
    status_text = result.get("error", "OK") if has_error else "OK"
    preview = result_preview(result)

    args_str = json.dumps(args, ensure_ascii=False, sort_keys=True)
    result_str = json.dumps(result, ensure_ascii=False, indent=2, default=str)
    if len(result_str) > 600:
        result_str = result_str[:600] + "\n..."

    return f"""
<div class="tool-card">
    <div style="display:flex; justify-content:space-between; align-items:center;">
        <span class="tool-name">🔧 {tool_name}</span>
        <span class="{status_class}">{status_icon} {status_text} · {elapsed:.1f}s</span>
    </div>
    <div class="round-badge">Round {round_idx}</div>
    <div class="tool-args"><b>Args:</b> {args_str}</div>
    <details>
        <summary style="cursor:pointer; color:#78909c;">📋 Result: {preview[:60]}...</summary>
        <div style="padding:6px 0; color:#b0bec5;">{preview}</div>
    </details>
    <details>
        <summary style="cursor:pointer; color:#546e7a;">🔍 Full JSON</summary>
        <div class="tool-result"><pre style="margin:0; white-space:pre-wrap;">{result_str}</pre></div>
    </details>
</div>
"""


def render_action_summary(tool_events: list, total_rounds: int) -> str:
    """Render a summary of what the agent did."""
    if not tool_events:
        return '<div class="no-tool">⚡ No tools called — Agent answered directly</div>'

    tool_names = [e["tool"] for e in tool_events]
    tool_counts = {}
    for t in tool_names:
        tool_counts[t] = tool_counts.get(t, 0) + 1

    summary_parts = [f"{name} ×{count}" if count > 1 else name for name, count in tool_counts.items()]
    summary_str = ", ".join(summary_parts)

    return f"""
<div class="action-summary">
    <b>🔧 Agent used {len(tool_events)} tool(s):</b> {summary_str}<br>
    <span style="color:#78909c;">Rounds: {total_rounds} · Total calls: {len(tool_events)}</span>
</div>
"""


def save_trace_log(user_query: str, trace: dict) -> Path:
    ts = datetime.now().strftime("%Y%m%dT%H%M%S%f")
    log_path = LOGS_DIR / f"trace_{ts}.json"
    log_data = {
        "timestamp": now_iso(),
        "user_query": user_query,
        "model_response": trace["text"],
        "total_rounds": trace.get("total_rounds", 0),
        "total_tool_calls": len(trace["tool_events"]),
        "steps": [],
    }
    for i, event in enumerate(trace["tool_events"]):
        log_data["steps"].append({
            "step": i + 1,
            "action": "tool_call",
            "tool": event["tool"],
            "args": event["args"],
            "result_preview": result_preview(event["result"]),
            "result_full": event["result"],
            "has_error": "error" in event["result"],
        })
    log_path.write_text(json.dumps(log_data, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    return log_path


# ──────────────────────────── Agent Logic ────────────────────────────
def run_agent_query(prompt: str, system_prompt: str, openai_tools: list, prov, max_rounds: int, history_window: int, max_tool_calls: int = 0) -> dict:
    """
    Run agent query with optional tool call limit.
    max_tool_calls: 0 = unlimited, >0 = limit total tool calls
    """
    history = st.session_state.messages[:-1] if st.session_state.messages and st.session_state.messages[-1]["role"] == "user" else st.session_state.messages[:]
    if history_window > 0:
        history = history[-(history_window * 2):]

    messages = [{"role": "system", "content": system_prompt}]
    for h in history:
        messages.append({"role": h["role"], "content": h["content"]})
    messages.append({"role": "user", "content": prompt})

    all_trace_html = []
    all_tool_events = []
    all_reasoning = []
    assistant_text = ""
    total_rounds = 0
    tool_calls_count = 0

    for round_index in range(1, max_rounds + 1):
        total_rounds = round_index
        response = prov.complete(messages, openai_tools, temperature=0.0)
        calls = response.tool_calls

        if response.text:
            all_reasoning.append({"round": round_index, "type": "thinking", "content": response.text})

        if not calls:
            assistant_text = response.text or ""
            break

        # Check max_tool_calls limit
        if max_tool_calls > 0 and tool_calls_count + len(calls) > max_tool_calls:
            remaining = max_tool_calls - tool_calls_count
            if remaining <= 0:
                assistant_text = response.text or ""
                all_reasoning.append({
                    "round": round_index,
                    "type": "limit_reached",
                    "content": f"⚠️ Reached max tool calls limit ({max_tool_calls}). Stopping."
                })
                break
            calls = calls[:remaining]

        assistant_text = response.text or ""
        round_trace = []

        for call in calls:
            func = TOOL_FUNCTIONS.get(call.name)
            t1 = time.time()
            if not func:
                result = {"error": "unknown_tool", "message": f"No implementation for {call.name}"}
            else:
                try:
                    result = func(**call.args)
                except Exception as exc:
                    result = {"error": type(exc).__name__, "message": str(exc)}
            tool_time = time.time() - t1

            event = {"tool": call.name, "args": call.args, "result": result, "round": round_index, "elapsed": round(tool_time, 2)}
            all_tool_events.append(event)
            round_trace.append(render_tool_card(call.name, call.args, result, round_index, tool_time))
            tool_calls_count += 1

            if isinstance(result, dict) and result.get("awaiting_user"):
                assistant_text = result.get("question") or call.args.get("question") or "Bạn bổ sung thêm thông tin nhé."
                break

        all_trace_html.extend(round_trace)

        if any(isinstance(e["result"], dict) and e["result"].get("awaiting_user") for e in all_tool_events[-len(round_trace):]):
            break

        # Check if we hit the limit
        if max_tool_calls > 0 and tool_calls_count >= max_tool_calls:
            all_reasoning.append({
                "round": round_index,
                "type": "limit_reached",
                "content": f"✅ Reached max tool calls limit ({max_tool_calls})."
            })
            break

        tool_results_text = json.dumps(all_tool_events[-len(round_trace):], ensure_ascii=False, indent=2, default=str)
        if len(tool_results_text) > 24000:
            tool_results_text = tool_results_text[:24000] + "\n...<truncated>"

        messages.append({
            "role": "assistant",
            "content": f"{assistant_text}\n\nTOOL_CALLS_JSON:\n{json.dumps([{'name': c.name, 'args': c.args} for c in calls], ensure_ascii=False)}"
        })
        messages.append({
            "role": "user",
            "content": f"TOOL_RESULTS_JSON:\n{tool_results_text}\n\nUse only these tool results. If the user asked for a digest and the items are ready, call the formatting tool. Otherwise answer the user directly with cited sources when available."
        })

    return {
        "text": assistant_text,
        "trace_html": all_trace_html,
        "tool_events": all_tool_events,
        "reasoning": all_reasoning,
        "total_rounds": total_rounds,
    }


# ──────────────────────────── Sidebar ────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Settings")

    provider = st.selectbox("Provider", ["nrouter", "mimo", "openrouter", "openai", "anthropic", "gemini"], index=0)
    st.session_state.provider = provider

    st.divider()

    st.markdown("### 📊 Session Stats")
    col1, col2 = st.columns(2)
    col1.metric("💬 Messages", len(st.session_state.messages))
    col2.metric("🔧 Tools", st.session_state.total_tool_calls)

    st.divider()

    st.markdown("### 🎛️ Max Tool Calls")
    max_tool_calls = st.slider(
        "Giới hạn số tool calls mỗi lần",
        min_value=0,
        max_value=20,
        value=st.session_state.max_tool_calls,
        help="0 = không giới hạn, 1 = chỉ 1 tool, 2 = tối đa 2 tools..."
    )
    st.session_state.max_tool_calls = max_tool_calls
    if max_tool_calls == 0:
        st.caption("⚡ Không giới hạn — Agent tự quyết định")
    else:
        st.caption(f"🔒 Giới hạn: tối đa {max_tool_calls} tool call(s)")

    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.total_tool_calls = 0
        st.session_state.total_rounds = 0
        st.rerun()

    st.divider()
    st.markdown("### 📖 Quick Test")
    st.caption("Thử các câu sau:")
    st.code("Tweet mới nhất của Sam Altman?")
    st.code("Tin AI hôm nay có gì?")
    st.code("Tóm tắt: https://openai.com/research/")
    st.code("Mọi người nói gì về GPT-5 trên Twitter?")
    # st.code("Đăng bản tin này lên Telegram")

    st.divider()
    st.markdown("### 📁 Trace Logs")
    log_files = sorted(LOGS_DIR.glob("trace_*.json"), reverse=True)[:10]
    if log_files:
        for lf in log_files:
            st.caption(f"📄 {lf.name}")
    else:
        st.caption("Chưa có log nào")


# ──────────────────────────── Main Chat ──────────────────────────────
st.markdown("## 🔍 Research Agent")
st.caption("AI research assistant with tool calling")

# Status bar
if st.session_state.messages:
    st.markdown(f"""
    <div class="status-bar">
        <span class="stat-item">💬 <span class="stat-value">{len(st.session_state.messages)}</span> messages</span>
        <span class="stat-item">🔧 <span class="stat-value">{st.session_state.total_tool_calls}</span> tool calls</span>
        <span class="stat-item">🔄 <span class="stat-value">{st.session_state.total_rounds}</span> rounds</span>
    </div>
    """, unsafe_allow_html=True)

# Display chat history
for msg in st.session_state.messages:
    role = msg["role"]
    with st.chat_message(role, avatar="🧑" if role == "user" else "🤖"):
        st.markdown(msg["content"])
        # Show tool trace if available
        if "trace_html" in msg and msg["trace_html"]:
            with st.expander(f"🔍 Agent Trace — {len(msg.get('tool_events', []))} tool(s) called", expanded=False):
                # Action summary
                st.markdown(render_action_summary(msg.get("tool_events", []), msg.get("total_rounds", 1)), unsafe_allow_html=True)
                # Reasoning
                if "reasoning" in msg and msg["reasoning"]:
                    for r in msg["reasoning"]:
                        st.markdown(f'<div class="reasoning-block"><b>💭 Thinking (Round {r["round"]}):</b><br>{r["content"][:500]}</div>', unsafe_allow_html=True)
                    st.divider()
                # Tool cards
                for html in msg["trace_html"]:
                    st.markdown(html, unsafe_allow_html=True)
                # Log path
                if "log_path" in msg:
                    st.caption(f"📁 Log: `{msg['log_path']}`")
        elif "tool_events" in msg and not msg.get("tool_events"):
            st.markdown('<div class="no-tool">⚡ No tools called — Agent answered directly</div>', unsafe_allow_html=True)

# Chat input
if prompt := st.chat_input("Ask me anything about research, news, tweets..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="🧑"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="🤖"):
        status = st.empty()
        try:
            status.info("🔄 Loading...")
            system_prompt = (ARTIFACTS_DIR / "system_prompt.md").read_text(encoding="utf-8")
            tool_declarations = load_tool_declarations(ARTIFACTS_DIR / "tools.yaml")
            openai_tools = to_openai_tools(tool_declarations)
            prov = make_provider(provider)

            status.info("🤔 Agent is thinking...")
            result = run_agent_query(prompt, system_prompt, openai_tools, prov, st.session_state.max_tool_rounds, st.session_state.history_window, st.session_state.max_tool_calls)

            # Show trace (collapsible)
            if result["trace_html"]:
                with st.expander(f"🔍 Agent Trace — {len(result['tool_events'])} tool(s) called", expanded=True):
                    # Action summary
                    st.markdown(render_action_summary(result["tool_events"], result["total_rounds"]), unsafe_allow_html=True)
                    # Reasoning
                    if result["reasoning"]:
                        for r in result["reasoning"]:
                            st.markdown(f'<div class="reasoning-block"><b>💭 Thinking (Round {r["round"]}):</b><br>{r["content"][:500]}</div>', unsafe_allow_html=True)
                        st.divider()
                    # Tool cards
                    for html in result["trace_html"]:
                        st.markdown(html, unsafe_allow_html=True)
            else:
                # No tools called
                st.markdown('<div class="no-tool">⚡ No tools called — Agent answered directly</div>', unsafe_allow_html=True)

            # Response
            if result["text"]:
                st.markdown(result["text"])
            else:
                st.markdown("*(No text response — check trace above)*")

            status.empty()

            # Save trace log
            log_path = save_trace_log(prompt, result)

            st.session_state.messages.append({
                "role": "assistant",
                "content": result["text"] or "*(No text response)*",
                "trace_html": result["trace_html"],
                "tool_events": result["tool_events"],
                "reasoning": result["reasoning"],
                "total_rounds": result["total_rounds"],
                "log_path": str(log_path),
            })
            st.session_state.total_tool_calls += len(result["tool_events"])
            st.session_state.total_rounds += result["total_rounds"]

        except Exception as e:
            status.error(f"❌ {type(e).__name__}: {e}")
            st.session_state.messages.append({"role": "assistant", "content": f"❌ Error: {e}"})
