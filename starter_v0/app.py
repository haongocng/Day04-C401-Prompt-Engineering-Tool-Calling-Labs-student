import streamlit as st
import json
from pathlib import Path
from datetime import datetime

from env_loader import load_lab_env
from providers import make_provider
from tools import load_tool_declarations, to_openai_tools
from chat import run_model_tool_loop, trim_history

# Setup environment
ROOT = Path(__file__).parent
ARTIFACTS_DIR = ROOT / "artifacts"
load_lab_env(ROOT)

st.set_page_config(page_title="AI Research Agent", page_icon="🕵️", layout="centered")

st.title("🕵️ Research Agent UI")
st.caption("Powered by OpenRouter & Tool Calling")

# Sidebar for configuration
with st.sidebar:
    st.header("Configuration")
    provider_name = st.selectbox("Provider", ["openrouter", "openai", "anthropic", "gemini"], index=0)
    version = st.text_input("Version", value="v0")
    max_rounds = st.slider("Max Tool Rounds", min_value=1, max_value=10, value=4)
    st.markdown("---")
    st.markdown("*Edit `artifacts/system_prompt.md` and `artifacts/tools.yaml` to change agent behavior.*")

# Initialize session state for messages
if "messages" not in st.session_state:
    st.session_state.messages = []

# Load prompt and tools dynamically
@st.cache_data
def load_assets():
    system_prompt = (ARTIFACTS_DIR / "system_prompt.md").read_text(encoding="utf-8")
    tool_declarations = load_tool_declarations(ARTIFACTS_DIR / "tools.yaml")
    openai_tools = to_openai_tools(tool_declarations)
    return system_prompt, openai_tools

system_prompt, openai_tools = load_assets()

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
    
    # Store user message
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Prepare context for the model
    # We use trim_history to limit context window just like chat.py
    history_window = 5
    messages_for_model = [
        {"role": "system", "content": system_prompt},
        *trim_history(st.session_state.messages, history_window)
    ]

    # Initialize provider
    try:
        provider = make_provider(provider_name)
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

                # Store assistant response
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": assistant_text,
                    "tool_events": tool_events
                })

            except Exception as e:
                st.error(f"Lỗi: {e}")
