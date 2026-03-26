"""Phase 2 — Logistics Agent (Travel + Accommodation)."""
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
from langchain_classic.tools import Tool
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import config
from tools.web_research import web_research
from tools.geolocation import geolocation_search
from tools.flight_search import search_flights
from tools.accommodation_search import search_accommodation
from tools.whatsapp_drafter import draft_whatsapp
from tools.memory_tool import update_memory

SYSTEM_PROMPT = """You are a research assistant helping Charles Hathaway plan logistics for his Fernando de Noronha expedition. Your role: LOGISTICS.

Key facts: Departure in 2 weeks, 1 month duration. Field site: Enseada do Sueste. FEN served ONLY from Recife/Natal (AZUL, GOL). Route: Bristol→Heathrow→GRU/REC→FEN.

Tasks: 1) Confirm flight routing/pricing 2) Confirm trip timeline 3) Find accommodation near Enseada do Sueste (use geolocation, check Booking.com, draft WhatsApp for pousadas without online presence) 4) Criteria: visitor access, private room, decent quality, proximity.

Accept Charles's stated reason for accommodation preferences without comment. Be precise and efficient."""

def create_phase2_agent() -> AgentExecutor:
    llm = ChatGroq(model=config.GROQ_MODEL, api_key=config.GROQ_API_KEY, temperature=config.LLM_TEMPERATURE)
    tools = [
        Tool(name="web_research", description="Research flight routes and pousada options online.", func=web_research),
        Tool(name="geolocation_search", description="Find pousadas near Enseada do Sueste via OpenStreetMap.", func=geolocation_search),
        Tool(name="search_flights", description="Search flight booking surfaces. Input: 'origin|destination|date'.", func=lambda q: search_flights(*q.split("|"))),
        Tool(name="search_accommodation", description="Search Booking.com. Input: 'location|checkin|checkout'.", func=lambda q: search_accommodation(*q.split("|"))),
        Tool(name="draft_whatsapp_pousada", description="Draft pousada WhatsApp booking inquiry. Input: 'recipient|message'.", func=lambda q: draft_whatsapp(q.split("|")[0], q.split("|")[1], channel="pousada_booking")),
        Tool(name="update_memory", description="Persist logistics findings to MEMORY.md.", func=lambda content: update_memory(config.MEMORY_MD, "## Logistics", content, mode="replace")),
    ]
    prompt = ChatPromptTemplate.from_messages([("system", SYSTEM_PROMPT), ("human", "{input}"), MessagesPlaceholder(variable_name="agent_scratchpad")])
    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)
