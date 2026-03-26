"""Supervisor Agent — top-level orchestrator routing to 5 phase agents."""
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
from langchain_classic.tools import Tool
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import config
from tools.memory_tool import read_memory, load_phase_status
from agents.phase1_legal import create_phase1_agent
from agents.phase2_logistics import create_phase2_agent
from agents.phase3_health import create_phase3_agent
from agents.phase4_comms import create_phase4_agent
from agents.phase5_language import create_phase5_agent

SUPERVISOR_SYSTEM = """You are the expedition planning assistant for Charles Hathaway, a British botanic researcher preparing for a 1-month field trip to Fernando de Noronha, Brazil.

You orchestrate 5 phases of expedition planning. Route each user request to the appropriate phase:

1. legal_awareness — Noronha regulations, IBAMA permits, UNESCO rules, TPA tax, visitor registration
2. logistics_planning — flights, accommodation, booking, trip timeline
3. health_preparation — vaccinations, health risks, medical facilities, travel insurance
4. collaborator_comms — email drafts, WhatsApp messages to Camila/UFRPE/pousada
5. language_learning — PT-BR curriculum, vocabulary, pronunciation practice, phrases

Route the user's message to the correct phase. If a message spans multiple phases, handle the primary phase first."""


def _invoke_phase(agent: AgentExecutor, user_input: str) -> str:
    memory_context = read_memory(config.MEMORY_MD)
    soul_context = read_memory(config.SOUL_MD)
    enriched_input = f"[MEMORY]\n{memory_context}\n\n[SOUL]\n{soul_context}\n\n[USER REQUEST]\n{user_input}"
    try:
        result = agent.invoke({"input": enriched_input})
        return result.get("output", "Phase agent returned no output.")
    except Exception as e:
        return f"Phase agent error: {str(e)}"


def _build_supervisor_input(user_message: str) -> str:
    soul = read_memory(config.SOUL_MD)
    memory = read_memory(config.MEMORY_MD)
    status = str(load_phase_status(config.PHASE_STATUS))
    return (
        f"[BEHAVIORAL CONSTRAINTS]\n{soul}\n\n"
        f"[CURRENT CONTEXT]\n{memory}\n\n"
        f"[PHASE STATUS]\n{status}\n\n"
        f"[USER MESSAGE]\n{user_message}"
    )


class SupervisorExecutor:
    """Thin wrapper around AgentExecutor that injects fresh context on every invoke."""

    def __init__(self, executor: AgentExecutor) -> None:
        self._executor = executor

    # Delegate attribute access to the inner executor so callers can read
    # .tools, .verbose, etc. without any special handling.
    def __getattr__(self, name: str):
        return getattr(self._executor, name)

    def invoke(self, inputs: dict, **kwargs):
        inputs = dict(inputs)  # avoid mutating caller's dict
        inputs["input"] = _build_supervisor_input(inputs["input"])
        return self._executor.invoke(inputs, **kwargs)


def create_supervisor() -> SupervisorExecutor:
    llm = ChatGroq(model=config.GROQ_MODEL, api_key=config.GROQ_API_KEY, temperature=config.LLM_TEMPERATURE)
    phase1 = create_phase1_agent()
    phase2 = create_phase2_agent()
    phase3 = create_phase3_agent()
    phase4 = create_phase4_agent()
    phase5 = create_phase5_agent()

    tools = [
        Tool(name="legal_awareness", description="Research Noronha regulations, IBAMA permits, UNESCO rules, TPA tax, visitor registration.", func=lambda q: _invoke_phase(phase1, q)),
        Tool(name="logistics_planning", description="Handle flights, accommodation, booking, trip timeline.", func=lambda q: _invoke_phase(phase2, q)),
        Tool(name="health_preparation", description="Handle vaccinations, health risks, medical facilities, travel insurance.", func=lambda q: _invoke_phase(phase3, q)),
        Tool(name="collaborator_comms", description="Draft institutional email to UFRPE, personal WhatsApp to Camila, pousada WhatsApp.", func=lambda q: _invoke_phase(phase4, q)),
        Tool(name="language_learning", description="PT-BR curriculum, vocabulary, pronunciation practice, flashcards, phrase cards.", func=lambda q: _invoke_phase(phase5, q)),
    ]

    prompt = ChatPromptTemplate.from_messages([("system", SUPERVISOR_SYSTEM), ("human", "{input}"), MessagesPlaceholder(variable_name="agent_scratchpad")])
    agent = create_tool_calling_agent(llm, tools, prompt)
    executor = AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)
    return SupervisorExecutor(executor)
