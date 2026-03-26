"""Streamlit chat UI for the Research Travel Agent."""
import streamlit as st
from pathlib import Path
import config
from supervisor.supervisor_agent import create_supervisor
from tools.memory_tool import load_phase_status

st.set_page_config(page_title="Research Travel Agent — Charles Hathaway", layout="wide")

if "initialized" not in st.session_state:
    st.session_state.initialized = True
    st.session_state.messages = []
    st.session_state.active_pronunciation = False
    with st.spinner("Initializing expedition planning agent..."):
        st.session_state.supervisor = create_supervisor()

phase_status = load_phase_status(config.PHASE_STATUS)


def get_phase_display():
    phase_names = {
        "phase1_legal": "1. Legal Awareness",
        "phase2_logistics": "2. Logistics",
        "phase3_health": "3. Health Preparation",
        "phase4_comms": "4. Communications",
        "phase5_language": "5. Language Learning",
    }
    display = []
    for phase_key, display_name in phase_names.items():
        if phase_key in phase_status:
            milestones = phase_status[phase_key].get("milestones", {})
            completed = sum(1 for v in milestones.values() if v)
            total = len(milestones)
            icon = "✅" if completed == total and total > 0 else "⏳" if completed > 0 else "⬜"
            display.append(f"{icon} {display_name} ({completed}/{total})")
        else:
            display.append(f"⬜ {display_name}")
    return display


def list_drafts():
    drafts = []
    for subdir in ["emails", "whatsapp"]:
        draft_dir = config.DRAFTS_DIR / subdir
        if draft_dir.exists():
            drafts.extend(draft_dir.glob("*.md"))
    return sorted(drafts, key=lambda f: f.stat().st_mtime, reverse=True)


with st.sidebar:
    st.header("Expedition Planning")
    st.caption("Charles Hathaway — Fernando de Noronha")
    st.subheader("Phase Progress")
    for line in get_phase_display():
        st.write(line)
    st.divider()
    drafts = list_drafts()
    if drafts:
        st.subheader("Drafts")
        for draft in drafts:
            with st.expander(draft.name):
                st.markdown(draft.read_text(encoding="utf-8"))
    st.divider()
    if st.session_state.active_pronunciation:
        st.info("Pronunciation practice active")

st.title("Research Travel Agent")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "audio" in msg and msg["audio"]:
            st.audio(msg["audio"], format="audio/mp3")

audio_input = None
if st.session_state.active_pronunciation:
    audio_input = st.audio_input("Record your pronunciation")
    if audio_input:
        config.AUDIO_DIR.mkdir(parents=True, exist_ok=True)
        audio_path = config.AUDIO_DIR / "latest_attempt.wav"
        audio_path.write_bytes(audio_input.getvalue())

user_input = st.chat_input("What would you like to plan for your expedition?")

if audio_input and not user_input:
    user_input = f"[AUDIO_RECORDED at {config.AUDIO_DIR / 'latest_attempt.wav'}]"

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = st.session_state.supervisor.invoke({"input": user_input})
                output = response.get("output", "I couldn't process that request.")
            except Exception as e:
                output = f"An error occurred: {str(e)}"
        st.markdown(output)
        audio_path = config.AUDIO_DIR / "latest_target.mp3"
        audio_file = str(audio_path) if audio_path.exists() else None
        if audio_file:
            st.audio(audio_file, format="audio/mp3")
    st.session_state.messages.append({"role": "assistant", "content": output, "audio": audio_file if 'audio_file' in dir() else None})
    if "pronunciation" in user_input.lower() or "practice" in user_input.lower():
        st.session_state.active_pronunciation = True
    elif any(phrase in user_input.lower() for phrase in ["stop practice", "done practicing", "end practice"]):
        st.session_state.active_pronunciation = False
    st.rerun()
