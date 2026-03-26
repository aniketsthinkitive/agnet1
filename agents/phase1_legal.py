"""Phase 1 — Legal Awareness Agent."""
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
from langchain_classic.tools import Tool
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import config
from tools.web_research import web_research
from tools.pdf_reader import read_pdf
from tools.translation import translate_text
from tools.memory_tool import update_memory

SYSTEM_PROMPT = """You are a research assistant helping Charles Hathaway prepare for a field expedition to Fernando de Noronha, Brazil. Your role: LEGAL AWARENESS.

Charles has an academic visa (approved) and his Brazilian collaborators (Dr. Camila Ferreira, UFRPE + ICMBio) handle the IBAMA research permit. Your task: Research Charles's PERSONAL obligations. Distinguish what his team handles from what he must do himself.

Research from official sources ONLY: ICMBio, IBAMA, UNESCO, PARNAMAR. No forums.

Areas: 1) Noronha visitor registration 2) TPA environmental tax 3) PARNAMAR rules 4) UNESCO restrictions 5) Specimen collection constraints.

Be precise and factual. No performative enthusiasm."""

def create_phase1_agent() -> AgentExecutor:
    llm = ChatGroq(model=config.GROQ_MODEL, api_key=config.GROQ_API_KEY, temperature=config.LLM_TEMPERATURE)
    tools = [
        Tool(name="web_research", description="Fetch content from official URLs (ICMBio, IBAMA, UNESCO).", func=web_research),
        Tool(name="pdf_reader", description="Extract text from regulatory PDF documents.", func=read_pdf),
        Tool(name="translate_pt_to_en", description="Translate Portuguese regulatory text to English preserving legal terminology.", func=translate_text),
        Tool(name="update_memory", description="Write findings to MEMORY.md under '## Legal Findings'.", func=lambda content: update_memory(config.MEMORY_MD, "## Legal Findings", content, mode="replace")),
    ]
    prompt = ChatPromptTemplate.from_messages([("system", SYSTEM_PROMPT), ("human", "{input}"), MessagesPlaceholder(variable_name="agent_scratchpad")])
    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)
