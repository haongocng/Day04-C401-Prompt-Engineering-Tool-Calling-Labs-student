import streamlit as st
import json
from pathlib import Path
from datetime import datetime
import os

from env_loader import load_lab_env
from providers import make_provider
from tools import load_tool_declarations, to_openai_tools
from chat import run_model_tool_loop, trim_history, write_transcript, now_iso, safe_slug
from versioning import build_artifact_version, artifact_version_dict

# Setup environment
ROOT = Path(__file__).parent
ARTIFACTS_DIR = ROOT / "artifacts"
TRANSCRIPTS_DIR = ROOT / "transcripts"
load_lab_env(ROOT)

st.set_page_config(page_title="AI Research Agent", page_icon="🕵️", layout="centered")

st.title("🕵️ Research Agent UI")
st.caption("Powered by OpenRouter & Tool Calling")

# Sidebar for configuration
with st.sidebar:
    st.header("Configuration")
    provider_name = st.selectbox("Provider", ["openrouter", "openai", "anthropic", "gemini"], index=0)
    version = st.text_input("Version", value="v1")
    max_rounds = st.slider("Max Tool Rounds", min_value=1, max_value=10, value=4)
    st.markdown("---")
    st.markdown("*Edit `artifacts/system_prompt.md` and `artifacts/tools.yaml` to change agent behavior.*")

# Initialize session state for messages and transcript
if "messages" not in st.session_state:
    st.session_state.messages = []
    
if "turn_index" not in st.session_state:
    st.session_state.turn_index = 0

# Load prompt and tools dynamically
@st.cache_data
def load_assets():
    system_prompt_path = ARTIFACTS_DIR / "system_prompt.md"
    tools_path = ARTIFACTS_DIR / "tools.yaml"
    system_prompt = system_prompt_path.read_text(encoding="utf-8")
    tool_declarations = load_tool_declarations(tools_path)
    openai_tools = to_openai_tools(tool_declarations)
    return system_prompt, openai_tools, system_prompt_path, tools_path

system_prompt, openai_tools, system_prompt_path, tools_path = load_assets()

# Initialize transcript in session state
if "transcript" not in st.session_state:
    artifact_version = build_artifact_version(version, system_prompt_path, tools_path)
    timestamp = datetime.now().strftime("%Y%m%dT%H%M%S%f")
    transcript_id = "_".join([
        safe_slug(version),
        safe_slug(provider_name),
        timestamp,
    ])
    st.session_state.transcript_path = TRANSCRIPTS_DIR / f"{transcript_id}.transcript.json"
    st.session_state.transcript = {
        "transcript_id": transcript_id,
        **artifact_version_dict(artifact_version),
        "provider": provider_name,
        "model": None, # Will be set later when provider is initialized
        "system_prompt": str(system_prompt_path),
        "tools": str(tools_path),
        "history_window": 5,
        "max_tool_rounds": max_rounds,
        "created_at": now_iso(),
        "updated_at": now_iso(),
        "turns": [],
    }

# Render chat history
for msg in st.session_state.messages:
    if msg["role"] == "user":
        with st.chat_message("user"):
            st.write(msg["content"])
    elif msg["role"] == "assistant":
        with st.chat_message("assistant"):
            st.write(msg["content"])
            if msg.get("tool_events"):
                with st.expander("🛠️ Tool Execution Details"):
                    for ev in msg["tool_events"]:
                        st.json(ev)

# Handle new user input
if prompt := st.chat_input("Hỏi tôi về tin tức hoặc nghiên cứu..."):
    # Show user message
    with st.chat_message("user"):
        st.write(prompt)
    
    st.session_state.turn_index += 1
    
    # Record turn start for transcript
    turn_record = {
        "turn_index": st.session_state.turn_index,
        "started_at": now_iso(),
        "user": prompt,
        "status": "started",
        "assistant_text": None,
        "rounds": [],
        "tool_events": [],
    }
    
    # Store user message in memory
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Prepare context for the model
    messages_for_model = [
        {"role": "system", "content": system_prompt},
        *trim_history(st.session_state.messages, 5)
    ]

    # Initialize provider
    try:
        provider = make_provider(provider_name)
        st.session_state.transcript["model"] = getattr(provider, "default_model", None)
    except Exception as e:
        st.error(f"Error initializing provider: {e}")
        st.stop()

    # Get response from agent
    with st.chat_message("assistant"):
        with st.spinner("Đang suy nghĩ và gọi tool..."):
            try:
                result = run_model_tool_loop(
                    provider=provider,
                    messages=messages_for_model,
                    tools=openai_tools,
                    model=getattr(provider, "default_model", None),
                    max_tool_rounds=max_rounds
                )
                
                turn_record.update(result)
                assistant_text = result["assistant_text"]
                tool_events = result.get("tool_events", [])
                status = result.get("status", "answered")

                st.write(assistant_text)
                
                if tool_events:
                    with st.expander(f"🛠️ {len(tool_events)} Tools Called"):
                        for ev in tool_events:
                            st.json(ev)
                
                if status == "waiting_for_user":
                    st.info("Agent đang chờ bạn cung cấp thêm thông tin (Clarify).")
                elif status == "max_tool_rounds":
                    st.warning("Đã đạt giới hạn số vòng gọi tool tối đa.")

                # Store assistant response in memory
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": assistant_text,
                    "tool_events": tool_events
                })

            except Exception as e:
                turn_record.update({
                    "status": "provider_error",
                    "error": f"{type(e).__name__}: {str(e)}",
                })
                st.error(f"Lỗi: {e}")

    # Finalize turn and save transcript
    turn_record["ended_at"] = now_iso()
    st.session_state.transcript["turns"].append(turn_record)
    write_transcript(st.session_state.transcript_path, st.session_state.transcript)
