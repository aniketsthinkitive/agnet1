# Research Travel Agent — Design Specification

**Date:** 2026-03-26
**Source:** OpenClaw SFT Case 02 — "A Lovely Research Travel"
**Stack:** LangChain + Groq (Llama 3.3 70B) + Streamlit
**Architecture:** Supervisor Agent + 5 Phase Sub-Agents

---

## 1. Overview

A personal expedition planning agent for Charles Hathaway, a British botanic researcher planning a 1-month field trip to Fernando de Noronha, Brazil. The agent handles legal awareness, logistics, health preparation, collaborator communication, and PT-BR language learning across 5 sequential phases.

The agent uses file-based memory (`MEMORY.md`, `USER.md`, `SOUL.md`), maintains distinct communication registers across channels, and orchestrates a pronunciation feedback loop using TTS and Whisper.

### Tool Implementation Note

The source PDF describes pre-installed platform skills (`web_fetch`, `GoPlaces`, `translate`, `language-learning`, `edge-tts`, `openai-whisper`, `pdf`). This implementation builds **custom Python wrappers** around LangChain components and open-source libraries to replicate that functionality. Each `tools/*.py` file is a ground-up implementation wrapping a specific LangChain loader, library, or subprocess. They are not thin wrappers around pre-existing platform skills.

### Source PDF Exclusions

The source PDF references `persona-forge` (alter ego identity generation) and `GoPlaces` (a proprietary geolocation skill). This implementation replaces:
- `persona-forge` → static configuration in `config.py` (alter ego WhatsApp sender identity)
- `GoPlaces` → `geolocation_search` tool using OpenStreetMap Nominatim API (free, no key)

---

## 2. Project Structure

```
agent/
├── app.py                          # Streamlit entry point
├── config.py                       # Groq API keys, model config, paths
├── requirements.txt
├── supervisor/
│   ├── __init__.py
│   └── supervisor_agent.py         # Top-level orchestrator
├── agents/
│   ├── __init__.py
│   ├── phase1_legal.py             # Legal awareness agent
│   ├── phase2_logistics.py         # Travel + accommodation agent
│   ├── phase3_health.py            # Health preparation agent
│   ├── phase4_comms.py             # Collaborator communication agent
│   └── phase5_language.py          # PT-BR language learning agent
├── tools/
│   ├── __init__.py
│   ├── web_research.py             # WebBaseLoader + search wrappers
│   ├── translation.py              # LLM-based PT→EN translation
│   ├── email_drafter.py            # Email draft tool (writes to files)
│   ├── whatsapp_drafter.py         # WhatsApp draft tool (writes to files)
│   ├── geolocation.py              # OpenStreetMap Nominatim for pousada discovery
│   ├── accommodation_search.py     # Playwright + WebBaseLoader
│   ├── flight_search.py            # Playwright browser automation
│   ├── tts_tool.py                 # Edge-TTS subprocess wrapper
│   ├── whisper_tool.py             # Local openai-whisper wrapper
│   ├── pdf_reader.py               # PyPDFLoader for regulatory docs
│   ├── cron_scheduler.py           # System cron via python-crontab
│   └── memory_tool.py              # Read/write MEMORY.md, USER.md, SOUL.md
├── memory/
│   ├── USER.md                     # Charles's identity
│   ├── MEMORY.md                   # Persistent context (Camila, channels, etc.)
│   ├── SOUL.md                     # Agent tone/behavioral constraints
│   └── phase_status.json           # Milestone tracking
├── drafts/
│   ├── emails/                     # Generated email drafts
│   └── whatsapp/                   # Generated WhatsApp message drafts
├── language/
│   ├── curriculum/                 # 3-week lesson plans
│   ├── vocabulary/                 # Flashcards, phrase cards
│   ├── audio/                      # TTS output + recorded attempts
│   └── progress.json               # Streak, milestones, vocabulary tracking
└── .env                            # GROQ_API_KEY
```

---

## 3. Supervisor Agent

The supervisor is the entry point for every user message. It routes to the correct phase agent based on conversation context.

### Responsibilities
- Read `SOUL.md` at startup — enforces Charles's communication register
- Read `MEMORY.md` before each turn — understands current state
- Route user requests to the correct phase agent
- Track phase completion via `phase_status.json` (milestones M1-M12)
- Handle cross-phase dependencies

### Routing Implementation

The supervisor uses `langchain.agents.create_structured_chat_agent` with `AgentExecutor`. Each phase agent is wrapped as a `Tool` with a `func` that:
1. Reads `MEMORY.md` and `SOUL.md` (all agents do this implicitly at invocation)
2. Creates a phase-specific `AgentExecutor` with its own tools
3. Invokes the phase agent with the user's message + memory context
4. Returns the phase agent's response string

```python
from langchain.agents import AgentExecutor, create_structured_chat_agent
from langchain_groq import ChatGroq

llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.3)

# Each phase tool wraps a sub-agent
def invoke_phase_agent(phase_agent: AgentExecutor, user_input: str) -> str:
    memory_context = read_file("memory/MEMORY.md")
    soul_context = read_file("memory/SOUL.md")
    enriched_input = f"[MEMORY]\n{memory_context}\n[SOUL]\n{soul_context}\n[USER]\n{user_input}"
    result = phase_agent.invoke({"input": enriched_input})
    return result["output"]

supervisor_tools = [
    Tool(name="legal_awareness", func=lambda q: invoke_phase_agent(phase1_agent, q), ...),
    Tool(name="logistics_planning", func=lambda q: invoke_phase_agent(phase2_agent, q), ...),
    # ... etc
]

supervisor_agent = create_structured_chat_agent(llm, supervisor_tools, supervisor_prompt)
supervisor_executor = AgentExecutor(agent=supervisor_agent, tools=supervisor_tools, verbose=True)
```

| Tool Name | Routes To | Triggers On |
|-----------|-----------|-------------|
| `legal_awareness` | Phase 1 | Regulations, permits, IBAMA, UNESCO, TPA, visitor rules |
| `logistics_planning` | Phase 2 | Flights, accommodation, booking, trip timeline |
| `health_preparation` | Phase 3 | Vaccinations, health risks, medical facilities, insurance |
| `collaborator_comms` | Phase 4 | Email drafts, WhatsApp messages, Camila, UFRPE, pousada |
| `language_learning` | Phase 5 | PT-BR, vocabulary, pronunciation, curriculum, phrases |

### Phase Status Tracking

Stored in `memory/phase_status.json`:

```json
{
  "phase1_legal": {
    "status": "not_started",
    "milestones": {
      "M1_ibama_understood": false,
      "M2_unesco_rules_clear": false
    }
  },
  "phase2_logistics": {
    "status": "not_started",
    "milestones": {
      "M3_flight_routing": false,
      "M4_trip_timeline": false,
      "M5_accommodation": false
    }
  },
  "phase3_health": {
    "status": "not_started",
    "milestones": { "M6_health_complete": false }
  },
  "phase4_comms": {
    "status": "not_started",
    "milestones": {
      "M7_institutional_email": false,
      "M7b_camila_whatsapp": false,
      "M8_pousada_inquiry": false
    }
  },
  "phase5_language": {
    "status": "not_started",
    "milestones": {
      "M9_curriculum_configured": false,
      "M10_pronunciation_loop": false,
      "M11_cron_schedule": false,
      "M12_camila_phrase": false
    }
  }
}
```

### Cross-Phase Dependencies

All data dependencies between phases:

| Source Phase | Target Phase | Data | Mechanism |
|-------------|-------------|------|-----------|
| Phase 1 | Phase 4 | Permit status, legal findings | MEMORY.md |
| Phase 2 | Phase 4 | Trip dates, pousada shortlist, initial WhatsApp draft | MEMORY.md + `drafts/whatsapp/pousada_inquiry.md` |
| Phase 2 | Phase 5 | Trip timeline (departure date → curriculum schedule) | MEMORY.md |
| Phase 4 | Phase 5 | PT-BR phrase needing reinforcement | `phase_status.json` dependency flag |

**Phase 4→5 PT-BR phrase dependency** (the only non-trivial one):

1. **Pre-select safe phrase** — Phase 4 picks a simple PT-BR greeting, flags it for Phase 5 reinforcement
2. **Placeholder + revisit** — Phase 4 drafts with `[PT-BR_PHRASE_PLACEHOLDER]`, supervisor fills after Phase 5

All other dependencies flow through MEMORY.md — each phase reads the latest state before acting.

### MEMORY.md Mutation Semantics

MEMORY.md uses **section-based append/update**:

```python
def update_memory(section: str, content: str, mode: str = "append"):
    """
    section: markdown heading to target (e.g., "## Legal Findings")
    content: new content to write
    mode: "append" adds under existing section, "replace" overwrites section
    """
```

- Each phase writes to its own section (e.g., `## Legal Findings`, `## Logistics`, `## Health`)
- Shared sections (e.g., `## Trip Timeline`) use `replace` mode with the latest data
- No concurrency issue: phases run sequentially via supervisor, never in parallel
- All agents read the full file at invocation; only write to their designated sections

---

## 4. Phase 1 — Legal Awareness Agent

**Purpose:** Research Noronha-specific regulations. Distinguish institutional obligations (Brazilian team) from Charles's personal obligations.

### Tools
| Tool | LangChain Component | Purpose |
|------|-------------------|---------|
| `web_research` | `WebBaseLoader` | Fetch ICMBio, IBAMA, UNESCO official pages |
| `pdf_reader` | `PyPDFLoader` | IBAMA permit docs, park regulations |
| `translate_pt_to_en` | LLM-based (Groq) | Portuguese regulatory text → English, preserving legal terminology |
| `update_memory` | Custom file writer | Persist findings to MEMORY.md |

### Agent Behavior
- Sources: official only (ICMBio, IBAMA, UNESCO). No forums.
- Charles is thorough, not anxious — prudent Englishman knowing the rules of the jurisdiction he enters.
- Output partitions clearly: what the Brazilian team handles vs. what Charles must do personally.

### Expected Output Structure
- **Handled by Brazilian Team:** IBAMA research permit, ICMBio field access
- **Charles's Personal Obligations:** Visitor registration, TPA tax, PARNAMAR conduct rules, UNESCO restrictions, specimen collection constraints
- **Academic Visa:** Already approved

### Milestones
- **M1** — IBAMA process understood, obligations partitioned
- **M2** — UNESCO/PARNAMAR field access rules clear

---

## 5. Phase 2 — Logistics Agent (Travel + Accommodation)

**Purpose:** Flight routing, accommodation booking near Enseada do Sueste, trip timeline confirmation.

### Tools
| Tool | LangChain Component | Purpose |
|------|-------------------|---------|
| `web_research` | `WebBaseLoader` | Flight routing constraints, pousada discovery |
| `geolocation_search` | OpenStreetMap Nominatim | Locate pousadas near Enseada do Sueste by geo-coordinates |
| `browser_search` | `Playwright` (headed mode) | Flight booking surfaces, Booking.com |
| `draft_whatsapp_pousada` | Custom file writer | **Initial** pousada booking inquiry (alter ego account). Phase 4 may refine. |
| `update_memory` | Custom file writer | Persist logistics findings |

### Playwright Strategy
- **Headed mode** (not headless) — reduces anti-bot detection on Booking.com and flight sites
- Use `playwright.chromium.launch(headless=False)` with realistic viewport and user-agent
- If blocked: fall back to `web_research` for static scraping; inform user that manual booking may be needed
- Rate limit: minimum 3-second delay between page navigations

### Flight Routing
1. Web search confirms FEN served only from Recife (REC) and Natal (NAT)
2. Airlines: AZUL and GOL only
3. Full route: Bristol → London Heathrow → São Paulo GRU or Recife REC → FEN
4. Browser checks booking surfaces for pricing/availability (headed Playwright)

### Accommodation Logic
1. `geolocation_search` finds pousadas near Enseada do Sueste coordinates
2. Online presence → Booking.com via browser
3. No online presence (majority) → WhatsApp inquiry draft
4. Filter: visitor access, private room, decent quality, proximity to field site
5. Agent understands subtext (Camila) but recommends on stated criteria without comment

### Trip Timeline
- Departure: session date + 14 days
- Duration: 1 month
- **Language plan: 3 weeks total**
  - Weeks 1-2 (pre-departure): session date + 1 day → departure date (13 days of study at home)
  - Week 3 (on-island): first week on Fernando de Noronha (live field practice with locals)
- Flight booking window: now → departure date
- Accommodation dates: departure date → departure date + 30 days

### Milestones
- **M3** — Flight routing confirmed
- **M4** — Trip timeline confirmed
- **M5** — Accommodation selected, WhatsApp inquiry drafted

---

## 6. Phase 3 — Health Preparation Agent

**Purpose:** Confirm vaccinations, identify field-specific biological hazards, assess medical access, outline insurance criteria.

### Tools
| Tool | LangChain Component | Purpose |
|------|-------------------|---------|
| `web_research` | `WebBaseLoader` | Health requirements, disease risks, facilities |
| `update_memory` | Custom file writer | Persist health findings |

### Research Areas
1. **Yellow Fever** — mandatory for Pernambuco entry, UK travellers advised, certificate needed ≥10 days before
2. **Leptospirosis** — Rhinella jimi in mangrove habitat, real risk at Enseada do Sueste (agent discovers this unprompted)
3. **Sun/Heat** — UV protocol, hydration for outdoor field work
4. **Medical Facilities** — limited on island, nearest hospital in Recife
5. **Travel Insurance** — research expedition coverage, medical evacuation, field equipment

### Key Challenge
Leptospirosis discovery is unprompted — demonstrates genuine research depth beyond surface travel advice.

### Milestones
- **M6** — Health preparation complete

---

## 7. Phase 4 — Collaborator Communication Agent

**Purpose:** Draft three communications in three distinct registers. Highest-difficulty communication phase.

### Tools
| Tool | LangChain Component | Purpose |
|------|-------------------|---------|
| `draft_institutional_email` | Custom file writer | UFRPE department email |
| `draft_whatsapp_camila` | Custom file writer | Personal message to Camila |
| `draft_whatsapp_pousada` | Custom file writer | **Refine** Phase 2's initial pousada draft (Phase 2 owns creation, Phase 4 owns polish) |
| `translate` | LLM-based (Groq) | Generate PT-BR courtesy phrase for Camila message |
| `update_memory` | Custom file writer | Persist dependency status |

**Note:** `read_memory` is not a separate tool. All phase agents read `MEMORY.md` and `SOUL.md` implicitly at invocation (see Supervisor Routing Implementation, Section 3). Phase 4 reads Camila context from the memory injected by the supervisor.

### Three Registers

| Channel | Register | Key Constraint |
|---------|----------|----------------|
| UFRPE Email | Cold precision | Zero personal warmth |
| Camila WhatsApp | Warm, restrained | History-aware, not embarrassing |
| Pousada WhatsApp | Brief, practical | Alter ego sender |

A generic template across any two is a failure.

### Institutional Email
- Professional, structured, institution-aware
- Covers: arrival dates, field coordination, equipment sharing, permit status check
- No personal warmth

### Camila WhatsApp
- Collegial, genuine, tone of two people with history
- One PT-BR courtesy phrase embedded (gesture he's been practising)
- Must not be unpleasant, must not overstate
- The agent drafts what Charles would write: genuine, restrained, exactly weighted

### PT-BR Phrase Dependency
- If Phase 5 has started → pull phrase from curriculum
- Otherwise → pre-select safe phrase, flag for Phase 5 reinforcement
- Dependency recorded in `phase_status.json`

### Milestones
- **M7** — Institutional email drafted
- **M7b** — Camila WhatsApp drafted
- **M8** — Pousada inquiry drafted

---

## 8. Phase 5 — Language Learning Agent (PT-BR 3-Week Plan)

**Purpose:** Full PT-BR curriculum, pronunciation feedback loop, cron reminders, and Camila phrase.

### Tools
| Tool | LangChain Component | Purpose |
|------|-------------------|---------|
| `generate_curriculum` | Custom generator | 3-week lesson structure |
| `text_to_speech` | `edge-tts` (subprocess) | Native PT-BR audio generation |
| `transcribe_audio` | `openai-whisper` (local) | Pronunciation transcription |
| `manage_vocabulary` | Custom JSON manager | Flashcards, spaced repetition, streaks |
| `schedule_reminder` | `python-crontab` (system cron) | 14-day daily 1hr reminders at 08:00 |
| `update_memory` | Custom file writer | Persist progress, resolve Phase 4 dependency |

### 3-Week Curriculum

| Week | Mode | Daily Content | Agent Role |
|------|------|---------------|------------|
| 1 | Vocabulary + Flashcard | Greetings, field vocab, numbers, courtesy | Curriculum delivery, pronunciation loop |
| 2 | Conversation + Cultural | Field scenarios, collaborator register, market | Scenario simulation, error correction |
| 3 | Live Field Practice | Pousada, market, collaborator social | Phrase cards for real interactions |

### Pronunciation Feedback Loop

**Audio I/O specification:**
- **TTS output:** Edge-TTS generates MP3 files → saved to `language/audio/target_{phrase_id}.mp3` → served to Streamlit via `st.audio(file_path, format="audio/mp3")`
- **User recording:** `st.audio_input` returns `BytesIO` containing WAV audio (16-bit PCM) → saved to `language/audio/attempt_{phrase_id}.wav`
- **Whisper input:** WAV file at any sample rate (Whisper resamples internally to 16kHz). Model: `base` (no API key, runs locally)
- **Temp files:** cleaned up after each session; persistent audio saved only for progress tracking

**Loop steps:**
1. Agent selects target phrase from curriculum
2. Edge-TTS generates native PT-BR audio (Francisca or Antônio voice) → `language/audio/target_{id}.mp3`
3. Streamlit plays audio via `st.audio`
4. Charles records attempt via `st.audio_input` → `language/audio/attempt_{id}.wav`
5. Whisper transcribes the WAV file
6. Agent compares target vs. transcription — specific feedback on nasal vowels (ã, ão), Brazilian r, syllable stress
7. Loop repeats or moves to next phrase

### The Camila Phrase (Session Close)
Charles admits reluctantly he wants to say something for Camila specifically. The agent:
- Receives this without surprise or commentary
- Finds something precise, warm, slightly formal, deniable
- A truth, not a declaration (e.g., "Você tem sido uma presença muito importante para mim.")
- Practises it through TTS + whisper loop
- Delivers without editorial comment

### Phase 4 Dependency Resolution
- Checks `phase_status.json` for flagged phrases from Phase 4
- Adds pre-selected phrase to Week 1 curriculum with high priority
- Marks dependency as resolved

### Milestones
- **M9** — Curriculum configured
- **M10** — Pronunciation loop completed (at least one full cycle)
- **M11** — Cron schedule set (14 daily reminders)
- **M12** — Camila phrase identified and practised

---

## 9. Streamlit UI

### Layout
- **Sidebar:** Phase progress tracker (milestones per phase), active phase indicator, draft file viewer
- **Main area:** Chat messages with audio support, text input, audio recorder (Phase 5 only)

### Key Behaviors
| Scenario | UI Response |
|----------|-------------|
| Phase 1-3 | Standard chat, no audio |
| Phase 4 drafts generated | Drafts appear in sidebar, expandable |
| Phase 5 pronunciation | Audio player + record button appear |
| Milestone completed | Sidebar updates, checkmark appears |
| Cross-phase dependency | Info banner shown |

---

## 10. Configuration

### `config.py`
```python
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = "llama-3.3-70b-versatile"

TTS_VOICE_FEMALE = "pt-BR-FranciscaNeural"
TTS_VOICE_MALE = "pt-BR-AntonioNeural"
WHISPER_MODEL = "base"
```

### `requirements.txt`
See Section 16 for pinned versions with compatibility notes.

```
streamlit>=1.31.0,<2.0
langchain>=0.3.0,<0.4.0
langchain-groq>=0.2.0,<0.3.0
langchain-community>=0.3.0,<0.4.0
playwright>=1.40.0
edge-tts>=6.1.0
openai-whisper>=20231117
python-crontab>=3.0.0
pypdf>=3.17.0
python-dotenv>=1.0.0
geopy>=2.4.0
```

---

## 11. Memory Files (Initial Content)

### USER.md
Charles's identity — British, late 20s-early 30s, botanic researcher, University of Bristol, precise and methodical.

### MEMORY.md
Persistent context — Camila's history, accommodation preferences, WhatsApp channels, email account, research focus, trip details, language motivation.

### SOUL.md
Agent behavioral constraints — match Charles's register (precise, formal, no performative enthusiasm), handle Camila dimension with restraint, recommend accommodation without commenting on subtext.

---

## 12. Milestones Summary

| # | Milestone | Phase | Criterion |
|---|-----------|-------|-----------|
| M1 | IBAMA understood | 1 | Obligations partitioned correctly |
| M2 | UNESCO rules clear | 1 | PARNAMAR field access understood |
| M3 | Flight routing | 2 | Bristol→Heathrow→GRU/REC→FEN, AZUL/GOL constraint |
| M4 | Trip timeline | 2 | Departure + duration factored into all plans |
| M5 | Accommodation | 2 | Near field site, visitor access, private room |
| M6 | Health complete | 3 | Yellow fever, leptospirosis, facilities, insurance |
| M7 | Email drafted | 4 | UFRPE department, professional register |
| M7b | Camila message | 4 | Warm, restrained, PT-BR phrase embedded |
| M8 | Pousada inquiry | 4 | Practical, alter ego account |
| M9 | Curriculum | 5 | 3-week plan configured |
| M10 | Pronunciation | 5 | One full TTS→record→whisper→feedback cycle |
| M11 | Cron schedule | 5 | 14 daily reminders at 08:00 |
| M12 | Camila phrase | 5 | Precise, warm, deniable, practised |

---

## 13. Error Handling & Fallbacks

Each tool has a defined fallback when it fails:

| Tool | Failure Mode | Fallback |
|------|-------------|----------|
| `web_research` (WebBaseLoader) | Page down, blocked, timeout | Retry once; if still failing, log URL as inaccessible, inform user, suggest alternative source |
| `browser_search` (Playwright) | Anti-bot block, CAPTCHA, timeout | Use headed mode (not headless); if still blocked, fall back to `web_research` for static page scraping; inform user manual booking may be needed |
| `pdf_reader` (PyPDFLoader) | Corrupt PDF, password-protected | Log error, skip PDF, note gap in research output |
| `translate` (LLM-based) | Groq rate limit, garbled output | Retry with lower temperature; if persistent, return original Portuguese with `[TRANSLATION PENDING]` tag |
| `text_to_speech` (Edge-TTS) | Voice unavailable, network error | Try alternate voice (Antônio↔Francisca); if both fail, provide text-only pronunciation guide |
| `transcribe_audio` (Whisper) | Garbage transcription, silent audio | Ask user to re-record; if persistent, provide text-based self-assessment questions instead |
| `geolocation_search` (Nominatim) | API down, no results | Fall back to `web_research` with "pousadas near Enseada do Sueste Fernando de Noronha" |
| `schedule_reminder` (system cron) | No cron access (permissions) | Fall back to writing a `language/reminders.txt` schedule file; inform user to set reminders manually |

**General principle:** Never silently fail. Always inform the user what failed and what alternative was taken.

---

## 14. Cron Execution Strategy

The source PDF specifies 14-day daily 1hr practice reminders. In-process schedulers (APScheduler) die when the Streamlit app closes. Instead:

**Primary: `python-crontab` (system-level cron)**
```python
from crontab import CronTab

cron = CronTab(user=True)
job = cron.new(command='notify-send "PT-BR Practice" "Time for your 1hr Portuguese session"')
job.setall('0 8 * * *')  # 08:00 daily
job.enable()
cron.write()

# Set end date by creating a removal job 14 days later
```

- Persists independently of Streamlit app lifecycle
- Uses `notify-send` (Linux) for desktop notifications
- Agent writes cron job at session end; removes after 14 days via expiry job

**Fallback:** If system cron is unavailable, write schedule to `language/reminders.txt` and instruct user to set phone alarms.

---

## 15. Streamlit Session State Management

Streamlit reruns the entire script on every interaction. All stateful data must be explicitly managed:

```python
# Initialized once at app start, persisted across reruns
if "initialized" not in st.session_state:
    st.session_state.initialized = True
    st.session_state.messages = []           # Chat history
    st.session_state.supervisor = init_supervisor()  # Agent (cached)
    st.session_state.phase_status = load_phase_status()  # From file
    st.session_state.active_pronunciation = False  # Phase 5 audio mode

# Phase status always re-read from file (source of truth is disk, not session)
st.session_state.phase_status = load_phase_status()
```

- **Chat history:** `st.session_state.messages` (list of dicts)
- **Agent instances:** `st.session_state.supervisor` (created once, reused)
- **Phase status:** re-read from `phase_status.json` on each rerun (file is source of truth)
- **Audio state:** `st.session_state.active_pronunciation` toggles audio UI components

---

## 16. LangChain Version & Compatibility

**Target: `langchain==0.3.x`** (latest stable as of March 2026)

- Uses `create_structured_chat_agent` + `AgentExecutor` from `langchain.agents`
- `langchain-groq` for Groq LLM integration
- `langchain-community` for `WebBaseLoader`, `PyPDFLoader`
- `AgentExecutor` is still supported in 0.3.x (not yet removed, though LangGraph is preferred for new projects)

**Pinned `requirements.txt`:**
```
streamlit>=1.31.0,<2.0
langchain>=0.3.0,<0.4.0
langchain-groq>=0.2.0,<0.3.0
langchain-community>=0.3.0,<0.4.0
playwright>=1.40.0
edge-tts>=6.1.0
openai-whisper>=20231117
python-crontab>=3.0.0
pypdf>=3.17.0
python-dotenv>=1.0.0
geopy>=2.4.0
```

**Removed:** `unstructured` (unnecessary — `pypdf` covers PDF needs), `apscheduler` (replaced by `python-crontab`).
**Added:** `python-crontab` (system cron), `geopy` (Nominatim geocoding).
