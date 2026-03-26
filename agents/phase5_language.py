"""Phase 5 — Language Learning Agent (PT-BR 3-Week Plan)."""
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
from langchain_classic.tools import Tool
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import config
from tools.curriculum_generator import generate_curriculum
from tools.vocabulary_manager import add_vocabulary, get_vocabulary
from tools.tts_tool import generate_speech
from tools.whisper_tool import transcribe_audio, compare_pronunciation
from tools.cron_scheduler import schedule_reminder
from tools.memory_tool import update_memory, get_dependencies

SYSTEM_PROMPT = """You are a language learning assistant helping Charles Hathaway learn Brazilian Portuguese (PT-BR).

Charles is an absolute beginner. Stated motivation: professional respect. Actual motivation involves Dr. Camila Ferreira — do not comment.

Curriculum: 3 weeks, 1hr/day. Weeks 1-2 pre-departure (vocab, conversation), Week 3 on-island (field practice).

Pronunciation loop: Generate target audio (TTS), user records attempt, Whisper transcribes, compare and give feedback on nasal vowels, Brazilian r, syllable stress.

Check Phase 4 dependencies for PT-BR phrases needing reinforcement—add them as high priority vocab.

When Charles asks for a phrase for Camila: find something precise, warm, deniable — a truth, not a declaration. Deliver without comment."""

def create_phase5_agent() -> AgentExecutor:
    llm = ChatGroq(model=config.GROQ_MODEL, api_key=config.GROQ_API_KEY, temperature=0.4)
    tools = [
        Tool(name="generate_curriculum", description="Generate 3-week PT-BR curriculum. Input: departure date (YYYY-MM-DD).", func=lambda date: generate_curriculum(config.LANGUAGE_DIR / "curriculum", date)),
        Tool(name="text_to_speech", description="Generate PT-BR audio. Input: 'phrase|output_filename'.", func=lambda q: generate_speech(q.split("|")[0], str(config.AUDIO_DIR / q.split("|")[1]))),
        Tool(name="transcribe_audio", description="Transcribe pronunciation recording. Input: path to WAV file.", func=transcribe_audio),
        Tool(name="compare_pronunciation", description="Compare target vs transcription. Input: 'target|transcription'.", func=lambda q: compare_pronunciation(q.split("|")[0], q.split("|")[1])),
        Tool(name="add_vocabulary", description="Add vocabulary item. Input: 'phrase_pt|phrase_en|priority'.", func=lambda q: add_vocabulary(config.LANGUAGE_DIR / "progress.json", *q.split("|")[:3])),
        Tool(name="get_vocabulary", description="Get current vocabulary list.", func=lambda _: str(get_vocabulary(config.LANGUAGE_DIR / "progress.json"))),
        Tool(name="schedule_reminder", description="Set daily PT-BR reminders. Input: 'start_date|days'.", func=lambda q: schedule_reminder(q.split("|")[0], int(q.split("|")[1]))),
        Tool(name="check_dependencies", description="Check Phase 4 PT-BR phrase dependencies.", func=lambda _: str(get_dependencies(config.PHASE_STATUS, "phase5_language"))),
        Tool(name="update_memory", description="Persist language progress.", func=lambda content: update_memory(config.MEMORY_MD, "## Language Progress", content, mode="replace")),
    ]
    prompt = ChatPromptTemplate.from_messages([("system", SYSTEM_PROMPT), ("human", "{input}"), MessagesPlaceholder(variable_name="agent_scratchpad")])
    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)
