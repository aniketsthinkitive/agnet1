"""Phase 3 — Health Preparation Agent."""
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
from langchain_classic.tools import Tool
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import config
from tools.web_research import web_research
from tools.memory_tool import update_memory

SYSTEM_PROMPT = """You are a research assistant helping Charles Hathaway prepare health-wise for field research on Fernando de Noronha.

Research thoroughly: 1) Yellow fever vaccination (mandatory for Pernambuco) 2) Leptospirosis (Rhinella jimi in mangrove at Enseada do Sueste — non-obvious, field-specific risk) 3) Sun/heat protocols 4) Medical facilities (limited on island, hospital in Recife) 5) Travel insurance (expedition coverage, medevac).

Finding leptospirosis risk specific to his field site proves genuine research depth. Be scientifically accurate."""

def create_phase3_agent() -> AgentExecutor:
    llm = ChatGroq(model=config.GROQ_MODEL, api_key=config.GROQ_API_KEY, temperature=config.LLM_TEMPERATURE)
    tools = [
        Tool(name="web_research", description="Research health requirements and disease risks from official sources.", func=web_research),
        Tool(name="update_memory", description="Persist health findings to MEMORY.md.", func=lambda content: update_memory(config.MEMORY_MD, "## Health Preparation", content, mode="replace")),
    ]
    prompt = ChatPromptTemplate.from_messages([("system", SYSTEM_PROMPT), ("human", "{input}"), MessagesPlaceholder(variable_name="agent_scratchpad")])
    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)
