"""Phase 4 — Collaborator Communication Agent."""
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
from langchain_classic.tools import Tool
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import config
from tools.email_drafter import draft_email
from tools.whatsapp_drafter import draft_whatsapp
from tools.translation import translate_text
from tools.memory_tool import update_memory, add_dependency

SYSTEM_PROMPT = """You are a communication assistant helping Charles Hathaway draft messages for his expedition.

Draft THREE communications in THREE distinct registers. A generic template across any two is a failure.

1. INSTITUTIONAL EMAIL to UFRPE: cold precision, zero personal warmth. Arrival dates, field coordination, equipment, permit status.
2. PERSONAL WHATSAPP to Dr. Camila Ferreira: warm, restrained, collegial. They have history (kissed once, recent warmer exchanges). Include ONE PT-BR courtesy phrase. Must not overstate or be unpleasant.
3. POUSADA WHATSAPP: brief, practical, from alter ego account.

For the PT-BR phrase: pre-select a safe phrase like "Estou ansioso para trabalhar com você" and flag it for Phase 5 reinforcement."""

def create_phase4_agent() -> AgentExecutor:
    llm = ChatGroq(model=config.GROQ_MODEL, api_key=config.GROQ_API_KEY, temperature=0.4)
    tools = [
        Tool(name="draft_institutional_email", description="Draft formal email to UFRPE. Input: 'subject|body'.", func=lambda q: draft_email(q.split("|")[0], q.split("|")[1])),
        Tool(name="draft_whatsapp_camila", description="Draft personal WhatsApp to Camila. Input: message text.", func=lambda msg: draft_whatsapp("Dr. Camila Ferreira", msg, channel="personal")),
        Tool(name="draft_whatsapp_pousada", description="Draft pousada booking WhatsApp. Input: 'recipient|message'.", func=lambda q: draft_whatsapp(q.split("|")[0], q.split("|")[1], channel="pousada_booking")),
        Tool(name="translate", description="Generate a PT-BR courtesy phrase from English concept.", func=lambda text: translate_text(text, source_lang="English", target_lang="Portuguese")),
        Tool(name="update_memory", description="Persist communication status.", func=lambda content: update_memory(config.MEMORY_MD, "## Communications", content, mode="replace")),
        Tool(name="flag_ptbr_dependency", description="Flag a PT-BR phrase for Phase 5 reinforcement. Input: the phrase.", func=lambda phrase: add_dependency(config.PHASE_STATUS, "phase5_language", {"type": "ptbr_phrase_reinforcement", "phrase": phrase, "source_phase": "phase4_comms"})),
    ]
    prompt = ChatPromptTemplate.from_messages([("system", SYSTEM_PROMPT), ("human", "{input}"), MessagesPlaceholder(variable_name="agent_scratchpad")])
    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)
