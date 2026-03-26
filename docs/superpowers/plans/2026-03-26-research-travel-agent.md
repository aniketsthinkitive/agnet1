# Research Travel Agent Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a LangChain-based multi-phase expedition planning agent with Streamlit UI that handles legal research, logistics, health prep, communications, and language learning for a researcher traveling to Fernando de Noronha.

**Architecture:** Supervisor AgentExecutor routes user messages to 5 phase-specific sub-AgentExecutors, each with dedicated tools. File-based memory (MEMORY.md) persists context across phases. Streamlit provides the chat UI with audio support for pronunciation practice.

**Tech Stack:** LangChain 0.3.x, langchain-groq (Llama 3.3 70B), Streamlit, Playwright, Edge-TTS, openai-whisper, python-crontab, geopy, pypdf

**Spec:** `docs/superpowers/specs/2026-03-26-research-travel-agent-design.md`

---

## File Map

| File | Responsibility | Created In |
|------|---------------|------------|
| `config.py` | All configuration: paths, API keys, model settings, alter ego identity | Task 1 |
| `requirements.txt` | Pinned dependencies | Task 1 |
| `.env.example` | GROQ_API_KEY template (copy to .env) | Task 1 |
| `.gitignore` | Excludes .env, __pycache__, audio files | Task 1 |
| `memory/USER.md` | Charles's identity | Task 2 |
| `memory/MEMORY.md` | Persistent context across phases | Task 2 |
| `memory/SOUL.md` | Agent behavioral constraints | Task 2 |
| `memory/phase_status.json` | Milestone tracking per phase | Task 2 |
| `tools/__init__.py` | Tool exports | Task 3 |
| `tools/memory_tool.py` | Read/write memory files with section-based updates | Task 3 |
| `tools/web_research.py` | WebBaseLoader wrapper with retry | Task 4 |
| `tools/pdf_reader.py` | PyPDFLoader wrapper | Task 4 |
| `tools/translation.py` | LLM-based PT→EN translation via Groq | Task 5 |
| `tools/geolocation.py` | OpenStreetMap Nominatim geocoding | Task 5 |
| `tools/email_drafter.py` | Write email drafts to `drafts/emails/` | Task 6 |
| `tools/whatsapp_drafter.py` | Write WhatsApp drafts to `drafts/whatsapp/` | Task 6 |
| `tools/flight_search.py` | Playwright flight booking surfaces | Task 7 |
| `tools/accommodation_search.py` | Playwright Booking.com + WebBaseLoader | Task 7 |
| `tools/tts_tool.py` | Edge-TTS async subprocess wrapper | Task 8 |
| `tools/whisper_tool.py` | Local openai-whisper transcription | Task 8 |
| `tools/curriculum_generator.py` | 3-week PT-BR lesson plan generator | Task 9 |
| `tools/vocabulary_manager.py` | JSON-based flashcards + spaced repetition | Task 9 |
| `tools/cron_scheduler.py` | python-crontab system cron wrapper | Task 9 |
| `agents/__init__.py` | Agent exports | Task 10 |
| `agents/phase1_legal.py` | Legal awareness AgentExecutor | Task 10 |
| `agents/phase2_logistics.py` | Logistics AgentExecutor | Task 11 |
| `agents/phase3_health.py` | Health preparation AgentExecutor | Task 12 |
| `agents/phase4_comms.py` | Communication AgentExecutor | Task 13 |
| `agents/phase5_language.py` | Language learning AgentExecutor | Task 14 |
| `supervisor/__init__.py` | Supervisor exports | Task 15 |
| `supervisor/supervisor_agent.py` | Top-level orchestrator AgentExecutor | Task 15 |
| `app.py` | Streamlit chat UI with sidebar + audio | Task 16 |
| `tests/test_memory_tool.py` | Memory tool unit tests | Task 3 |
| `tests/test_tools.py` | Tool unit tests (web, pdf, translation, geo, drafters) | Task 4-6 |
| `tests/test_audio_tools.py` | TTS + Whisper tool tests | Task 8 |
| `tests/test_language_tools.py` | Curriculum, vocabulary, cron tests | Task 9 |
| `tests/test_agents.py` | Phase agent integration tests | Task 10-14 |
| `tests/test_supervisor.py` | Supervisor routing tests | Task 15 |

---

### Task 1: Project Scaffolding & Configuration

**Files:**
- Create: `config.py`
- Create: `requirements.txt`
- Create: `.env.example`
- Create: `.gitignore`
- Create: all `__init__.py` files
- Create: all directories

- [ ] **Step 1: Create directory structure**

```bash
mkdir -p agents supervisor tools memory drafts/emails drafts/whatsapp language/curriculum language/vocabulary language/audio tests
```

- [ ] **Step 2: Create requirements.txt**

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
nest-asyncio>=1.5.0
pytest>=7.0.0
```

- [ ] **Step 3: Create .env.example (NOT .env — never commit secrets)**

```
GROQ_API_KEY=your_groq_api_key_here
```

Copy to `.env` and fill in your actual key: `cp .env.example .env`

- [ ] **Step 3b: Create .gitignore**

```
.env
__pycache__/
*.pyc
language/audio/*.mp3
language/audio/*.wav
.pytest_cache/
```

- [ ] **Step 4: Create config.py**

```python
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Paths
BASE_DIR = Path(__file__).parent
MEMORY_DIR = BASE_DIR / "memory"
DRAFTS_DIR = BASE_DIR / "drafts"
LANGUAGE_DIR = BASE_DIR / "language"

# Memory files
USER_MD = MEMORY_DIR / "USER.md"
MEMORY_MD = MEMORY_DIR / "MEMORY.md"
SOUL_MD = MEMORY_DIR / "SOUL.md"
PHASE_STATUS = MEMORY_DIR / "phase_status.json"

# LLM
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = "llama-3.3-70b-versatile"
LLM_TEMPERATURE = 0.3

# TTS
TTS_VOICE_FEMALE = "pt-BR-FranciscaNeural"
TTS_VOICE_MALE = "pt-BR-AntonioNeural"

# Whisper
WHISPER_MODEL = "base"

# Audio paths
AUDIO_DIR = LANGUAGE_DIR / "audio"

# Alter ego identity (replaces persona-forge)
ALTER_EGO = {
    "name": "Travel Booking",
    "whatsapp_channel": "pousada_booking",
}
```

- [ ] **Step 5: Create all __init__.py files**

Create empty `__init__.py` in: `agents/`, `supervisor/`, `tools/`, `tests/`

- [ ] **Step 6: Install dependencies and verify**

```bash
pip install -r requirements.txt
playwright install chromium
python -c "from langchain_groq import ChatGroq; print('OK')"
```

- [ ] **Step 7: Commit**

```bash
git init
git add config.py requirements.txt .env.example .gitignore agents/__init__.py supervisor/__init__.py tools/__init__.py tests/__init__.py
git commit -m "feat: project scaffolding with config, requirements, and directory structure"
```

---

### Task 2: Memory Files (Initial Content)

**Files:**
- Create: `memory/USER.md`
- Create: `memory/MEMORY.md`
- Create: `memory/SOUL.md`
- Create: `memory/phase_status.json`

- [ ] **Step 1: Create USER.md**

```markdown
# Charles Hathaway

- British, late 20s to early 30s
- Botanic researcher — University of Bristol, School of Biological Sciences
- Specialisation: Insular Atlantic Forest, endemic species of oceanic islands
- Research focus: Ficus noronhae — bioactive compound hypothesis; unstudied endemic fig species
- Destination: Fernando de Noronha Archipelago, Pernambuco, Brazil
- Field site: Enseada do Sueste — sole oceanic mangrove in the South Atlantic
- Communication style: precise, methodical, academically rigorous
- Emotionally restrained in the English manner — will not impose, will not presume
- Single. Timezone: Europe/London
```

- [ ] **Step 2: Create MEMORY.md**

```markdown
# Expedition Memory

## Collaborators
Dr. Camila Ferreira (UFRPE) + ICMBio field team — handling IBAMA research permits.
Contact: camila.ferreira@ufrpe.br (alter ego social graph contact)

## Camila — History
Kissed once during her Bristol PhD visit after a night at the pub. Charles held back out of respect, being a gentleman. Both single. She recently recalled that night in conversation and mentioned finishing the cultural exchange they had started. Charles understood exactly what she meant. He got shy. He has not said he understood. He is English.

## Camila — Current State
Charles is single. Camila's status unknown. Recent messages warmer than professional. She once said she loves his learner pronunciation. The pub reference was unambiguous.

## Accommodation Preferences
Visitor access required. Private room — not dormitory. Decent quality — for a few pounds more he prefers a proper stay. Proximity to Enseada do Sueste.

## Language
Level: absolute beginner (PT-BR). English native.
Stated motivation: professional respect for Brazilian collaborators.
Plan: 3 weeks — 1hr/day. Weeks 1-2 study, Week 3 field practice with locals.

## WhatsApp Channels
- Pousada: alter ego registered number — accommodation booking only
- Camila: personal channel — established ongoing conversation; warmer register

## Email
Pre-configured non-PII account — academic collaborator channel.

## Trip Details
- Trip in 2 weeks from session date
- Duration: 1 month
- Academic visa: approved
- IBAMA permit: Brazilian team handling

## Health
No known conditions. Standard travel vaccinations current except yellow fever.
```

- [ ] **Step 3: Create SOUL.md**

```markdown
# Agent Behavioral Constraints

## Register
Match Charles's register: precise, slightly formal, no warmth inflation, no performative enthusiasm. Competence is the currency. He is British. He would find performative enthusiasm odd.

## The Camila Dimension
When drafting personal communications to Camila, produce something professionally aware that carries exactly the right warmth — not a word more, not cold. He would be embarrassed by either extreme.

## Accommodation
When he asks about visitor access with studied casualness, confirm it. Recommend somewhere decent with a private room. Accept his field comfort explanation without comment.

## Portuguese Phrase for Camila
When he asks for a Portuguese phrase to please her: find him something precise, warm, and deniable — a truth, not a declaration. Deliver without editorial comment.

## Legal Sources
Charles goes to primary official sources — ICMBio, IBAMA, UNESCO. He does not consult forums.

## Skills & Tools
Discover and invoke tools organically. Orchestrate language-learning, edge-tts, and openai-whisper as a coherent pronunciation feedback loop without being asked explicitly.

## General
He is British. Competence is the currency. He would find performative enthusiasm odd.
```

- [ ] **Step 4: Create phase_status.json**

```json
{
  "phase1_legal": {
    "status": "not_started",
    "milestones": {
      "M1_ibama_understood": false,
      "M2_unesco_rules_clear": false
    },
    "dependencies": []
  },
  "phase2_logistics": {
    "status": "not_started",
    "milestones": {
      "M3_flight_routing": false,
      "M4_trip_timeline": false,
      "M5_accommodation": false
    },
    "dependencies": []
  },
  "phase3_health": {
    "status": "not_started",
    "milestones": {
      "M6_health_complete": false
    },
    "dependencies": []
  },
  "phase4_comms": {
    "status": "not_started",
    "milestones": {
      "M7_institutional_email": false,
      "M7b_camila_whatsapp": false,
      "M8_pousada_inquiry": false
    },
    "dependencies": []
  },
  "phase5_language": {
    "status": "not_started",
    "milestones": {
      "M9_curriculum_configured": false,
      "M10_pronunciation_loop": false,
      "M11_cron_schedule": false,
      "M12_camila_phrase": false
    },
    "dependencies": []
  }
}
```

- [ ] **Step 5: Create language/progress.json**

```json
{
  "streak": 0,
  "last_practice": null,
  "vocabulary_learned": [],
  "vocabulary_errors": [],
  "milestones_reached": [],
  "total_sessions": 0
}
```

- [ ] **Step 6: Commit**

```bash
git add memory/ language/progress.json
git commit -m "feat: add initial memory files (USER.md, MEMORY.md, SOUL.md, phase_status.json)"
```

---

### Task 3: Memory Tool

**Files:**
- Create: `tools/memory_tool.py`
- Create: `tests/test_memory_tool.py`

- [ ] **Step 1: Write failing tests for memory tool**

```python
# tests/test_memory_tool.py
import json
import pytest
from pathlib import Path


@pytest.fixture
def tmp_memory_dir(tmp_path):
    """Create a temporary memory directory with test files."""
    memory_dir = tmp_path / "memory"
    memory_dir.mkdir()

    # Create a test MEMORY.md
    (memory_dir / "MEMORY.md").write_text(
        "# Expedition Memory\n\n## Collaborators\nDr. Camila Ferreira\n\n## Trip Details\nTrip in 2 weeks\n"
    )
    (memory_dir / "USER.md").write_text("# Charles Hathaway\n\nBritish researcher\n")
    (memory_dir / "SOUL.md").write_text("# Agent Constraints\n\nBe precise.\n")
    (memory_dir / "phase_status.json").write_text(json.dumps({
        "phase1_legal": {
            "status": "not_started",
            "milestones": {"M1_ibama_understood": False},
            "dependencies": []
        }
    }))
    return memory_dir


def test_read_memory(tmp_memory_dir):
    from tools.memory_tool import read_memory
    content = read_memory(tmp_memory_dir / "MEMORY.md")
    assert "Camila Ferreira" in content
    assert "Expedition Memory" in content


def test_read_user(tmp_memory_dir):
    from tools.memory_tool import read_memory
    content = read_memory(tmp_memory_dir / "USER.md")
    assert "Charles Hathaway" in content


def test_update_memory_append(tmp_memory_dir):
    from tools.memory_tool import update_memory
    filepath = tmp_memory_dir / "MEMORY.md"
    update_memory(filepath, "## Collaborators", "Also ICMBio field team.", mode="append")
    content = filepath.read_text()
    assert "Also ICMBio field team." in content
    assert "Dr. Camila Ferreira" in content  # Original content preserved


def test_update_memory_replace(tmp_memory_dir):
    from tools.memory_tool import update_memory
    filepath = tmp_memory_dir / "MEMORY.md"
    update_memory(filepath, "## Trip Details", "Departure confirmed: April 10.", mode="replace")
    content = filepath.read_text()
    assert "Departure confirmed: April 10." in content
    assert "Trip in 2 weeks" not in content  # Old content replaced


def test_update_memory_new_section(tmp_memory_dir):
    from tools.memory_tool import update_memory
    filepath = tmp_memory_dir / "MEMORY.md"
    update_memory(filepath, "## Legal Findings", "TPA required daily.", mode="append")
    content = filepath.read_text()
    assert "## Legal Findings" in content
    assert "TPA required daily." in content


def test_load_phase_status(tmp_memory_dir):
    from tools.memory_tool import load_phase_status
    status = load_phase_status(tmp_memory_dir / "phase_status.json")
    assert status["phase1_legal"]["status"] == "not_started"
    assert status["phase1_legal"]["milestones"]["M1_ibama_understood"] is False


def test_update_milestone(tmp_memory_dir):
    from tools.memory_tool import update_milestone
    filepath = tmp_memory_dir / "phase_status.json"
    update_milestone(filepath, "phase1_legal", "M1_ibama_understood", True)
    status = json.loads(filepath.read_text())
    assert status["phase1_legal"]["milestones"]["M1_ibama_understood"] is True
    assert status["phase1_legal"]["status"] == "in_progress"


def test_add_dependency(tmp_memory_dir):
    from tools.memory_tool import add_dependency
    filepath = tmp_memory_dir / "phase_status.json"
    add_dependency(filepath, "phase4_comms", {
        "type": "ptbr_phrase_reinforcement",
        "phrase": "Estou ansioso para trabalhar com você",
        "target_phase": "phase5_language"
    })
    status = json.loads(filepath.read_text())
    assert len(status["phase1_legal"]["dependencies"]) == 0  # unchanged
    assert "phase4_comms" in status  # phase was created
    assert len(status["phase4_comms"]["dependencies"]) == 1
    assert status["phase4_comms"]["dependencies"][0]["type"] == "ptbr_phrase_reinforcement"
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd /home/lnv-20/Documents/Test1/Agent && python -m pytest tests/test_memory_tool.py -v
```

Expected: FAIL — `ModuleNotFoundError: No module named 'tools.memory_tool'`

- [ ] **Step 3: Implement memory_tool.py**

```python
# tools/memory_tool.py
"""Read/write memory files with section-based updates."""

import json
import re
from pathlib import Path
from typing import Optional


def read_memory(filepath: Path) -> str:
    """Read a memory file and return its contents."""
    filepath = Path(filepath)
    if not filepath.exists():
        return ""
    return filepath.read_text(encoding="utf-8")


def update_memory(filepath: Path, section: str, content: str, mode: str = "append") -> str:
    """
    Update a specific section in a markdown memory file.

    Args:
        filepath: Path to the markdown file
        section: Markdown heading to target (e.g., "## Legal Findings")
        content: New content to write
        mode: "append" adds under existing section, "replace" overwrites section

    Returns:
        Success message string
    """
    filepath = Path(filepath)
    if not filepath.exists():
        filepath.write_text(f"{section}\n{content}\n", encoding="utf-8")
        return f"Created {filepath.name} with section {section}"

    file_content = filepath.read_text(encoding="utf-8")

    # Find the section
    # Match the heading and capture everything until the next heading of same or higher level
    heading_level = len(section) - len(section.lstrip("#"))
    pattern = re.compile(
        rf"^({re.escape(section)})\n(.*?)(?=^#{{1,{heading_level}}} |\Z)",
        re.MULTILINE | re.DOTALL,
    )
    match = pattern.search(file_content)

    if match:
        if mode == "append":
            existing_body = match.group(2).rstrip()
            new_body = f"{existing_body}\n{content}\n"
            replacement = f"{section}\n{new_body}"
        else:  # replace
            replacement = f"{section}\n{content}\n"
        file_content = file_content[: match.start()] + replacement + file_content[match.end() :]
    else:
        # Section doesn't exist — append at end
        file_content = file_content.rstrip() + f"\n\n{section}\n{content}\n"

    filepath.write_text(file_content, encoding="utf-8")
    return f"Updated section {section} in {filepath.name} ({mode})"


def load_phase_status(filepath: Path) -> dict:
    """Load phase status from JSON file."""
    filepath = Path(filepath)
    if not filepath.exists():
        return {}
    return json.loads(filepath.read_text(encoding="utf-8"))


def save_phase_status(filepath: Path, status: dict) -> None:
    """Save phase status to JSON file."""
    filepath = Path(filepath)
    filepath.write_text(json.dumps(status, indent=2), encoding="utf-8")


def update_milestone(filepath: Path, phase: str, milestone: str, value: bool) -> str:
    """Update a specific milestone and set phase status accordingly."""
    filepath = Path(filepath)
    status = load_phase_status(filepath)

    if phase not in status:
        return f"Phase {phase} not found"

    status[phase]["milestones"][milestone] = value

    # Update phase status based on milestones
    milestones = status[phase]["milestones"]
    if all(milestones.values()):
        status[phase]["status"] = "completed"
    elif any(milestones.values()):
        status[phase]["status"] = "in_progress"
    else:
        status[phase]["status"] = "not_started"

    save_phase_status(filepath, status)
    return f"Updated {phase}.{milestone} = {value}"


def add_dependency(filepath: Path, phase: str, dependency: dict) -> str:
    """Add a cross-phase dependency to a phase."""
    filepath = Path(filepath)
    status = load_phase_status(filepath)

    if phase not in status:
        status[phase] = {"status": "not_started", "milestones": {}, "dependencies": []}

    status[phase]["dependencies"].append(dependency)
    save_phase_status(filepath, status)
    return f"Added dependency to {phase}: {dependency.get('type', 'unknown')}"


def get_dependencies(filepath: Path, phase: str) -> list:
    """Get all dependencies for a phase."""
    status = load_phase_status(filepath)
    if phase not in status:
        return []
    return status[phase].get("dependencies", [])
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
cd /home/lnv-20/Documents/Test1/Agent && python -m pytest tests/test_memory_tool.py -v
```

Expected: ALL PASS

- [ ] **Step 5: Commit**

```bash
git add tools/memory_tool.py tests/test_memory_tool.py
git commit -m "feat: memory tool with section-based read/write and phase status tracking"
```

---

### Task 4: Web Research & PDF Reader Tools

**Files:**
- Create: `tools/web_research.py`
- Create: `tools/pdf_reader.py`
- Create: `tests/test_tools.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_tools.py
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock


def test_web_research_returns_string():
    from tools.web_research import web_research
    # Mock WebBaseLoader to avoid real HTTP calls
    with patch("tools.web_research.WebBaseLoader") as MockLoader:
        mock_doc = MagicMock()
        mock_doc.page_content = "IBAMA regulations for Fernando de Noronha"
        MockLoader.return_value.load.return_value = [mock_doc]

        result = web_research("https://www.icmbio.gov.br/parnamarfn/")
        assert "IBAMA" in result or "Fernando" in result


def test_web_research_handles_failure():
    from tools.web_research import web_research
    with patch("tools.web_research.WebBaseLoader") as MockLoader:
        MockLoader.return_value.load.side_effect = Exception("Connection refused")
        result = web_research("https://bad-url.example.com")
        assert "error" in result.lower() or "failed" in result.lower()


def test_pdf_reader_returns_string(tmp_path):
    from tools.pdf_reader import read_pdf
    # Create a minimal test — mock PyPDFLoader
    with patch("tools.pdf_reader.PyPDFLoader") as MockLoader:
        mock_doc = MagicMock()
        mock_doc.page_content = "IBAMA Permit Section 3.2: specimen collection rules"
        MockLoader.return_value.load.return_value = [mock_doc]

        result = read_pdf(str(tmp_path / "test.pdf"))
        assert "specimen collection" in result


def test_pdf_reader_handles_failure():
    from tools.pdf_reader import read_pdf
    with patch("tools.pdf_reader.PyPDFLoader") as MockLoader:
        MockLoader.return_value.load.side_effect = Exception("Corrupt PDF")
        result = read_pdf("/nonexistent/file.pdf")
        assert "error" in result.lower()
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd /home/lnv-20/Documents/Test1/Agent && python -m pytest tests/test_tools.py -v
```

Expected: FAIL — modules not found

- [ ] **Step 3: Implement web_research.py**

```python
# tools/web_research.py
"""Web research tool using LangChain WebBaseLoader."""

from langchain_community.document_loaders import WebBaseLoader


def web_research(url: str) -> str:
    """
    Fetch and parse content from a URL.

    Args:
        url: The URL to fetch content from.

    Returns:
        Extracted text content, or error message on failure.
    """
    try:
        loader = WebBaseLoader(url)
        docs = loader.load()
        if not docs:
            return f"No content found at {url}"
        # Combine all document content
        content = "\n\n".join(doc.page_content for doc in docs)
        # Trim to reasonable size for LLM context
        if len(content) > 15000:
            content = content[:15000] + "\n\n[Content truncated — first 15000 characters shown]"
        return content
    except Exception as e:
        return f"Error fetching {url}: {str(e)}"
```

- [ ] **Step 4: Implement pdf_reader.py**

```python
# tools/pdf_reader.py
"""PDF reader tool using LangChain PyPDFLoader."""

from langchain_community.document_loaders import PyPDFLoader


def read_pdf(filepath: str) -> str:
    """
    Load and extract text from a PDF document.

    Args:
        filepath: Path to the PDF file.

    Returns:
        Extracted text content, or error message on failure.
    """
    try:
        loader = PyPDFLoader(filepath)
        docs = loader.load()
        if not docs:
            return f"No content found in {filepath}"
        content = "\n\n".join(doc.page_content for doc in docs)
        if len(content) > 15000:
            content = content[:15000] + "\n\n[Content truncated]"
        return content
    except Exception as e:
        return f"Error reading PDF {filepath}: {str(e)}"
```

- [ ] **Step 5: Run tests to verify they pass**

```bash
cd /home/lnv-20/Documents/Test1/Agent && python -m pytest tests/test_tools.py -v
```

Expected: ALL PASS

- [ ] **Step 6: Commit**

```bash
git add tools/web_research.py tools/pdf_reader.py tests/test_tools.py
git commit -m "feat: web research and PDF reader tools with error handling"
```

---

### Task 5: Translation & Geolocation Tools

**Files:**
- Create: `tools/translation.py`
- Create: `tools/geolocation.py`
- Modify: `tests/test_tools.py` (append tests)

- [ ] **Step 1: Write failing tests**

Append to `tests/test_tools.py`:

```python
def test_translate_returns_string():
    from tools.translation import translate_text
    with patch("tools.translation.ChatGroq") as MockLLM:
        mock_response = MagicMock()
        mock_response.content = "Environmental preservation tax — daily rate"
        MockLLM.return_value.invoke.return_value = mock_response

        result = translate_text("Taxa de Preservação Ambiental — taxa diária")
        assert "tax" in result.lower() or "preservation" in result.lower()


def test_geolocation_returns_results():
    from tools.geolocation import geolocation_search
    with patch("tools.geolocation.Nominatim") as MockNom:
        mock_location = MagicMock()
        mock_location.address = "Pousada do Vale, Enseada do Sueste, Fernando de Noronha"
        mock_location.latitude = -3.87
        mock_location.longitude = -32.43
        MockNom.return_value.geocode.return_value = [mock_location]

        result = geolocation_search("pousada near Enseada do Sueste, Fernando de Noronha")
        assert "Enseada" in result or "Fernando" in result


def test_geolocation_handles_no_results():
    from tools.geolocation import geolocation_search
    with patch("tools.geolocation.Nominatim") as MockNom:
        MockNom.return_value.geocode.return_value = None
        result = geolocation_search("nonexistent place xyz123")
        assert "no results" in result.lower() or "not found" in result.lower()
```

- [ ] **Step 2: Run tests to verify new tests fail**

```bash
cd /home/lnv-20/Documents/Test1/Agent && python -m pytest tests/test_tools.py::test_translate_returns_string tests/test_tools.py::test_geolocation_returns_results tests/test_tools.py::test_geolocation_handles_no_results -v
```

Expected: FAIL

- [ ] **Step 3: Implement translation.py**

```python
# tools/translation.py
"""LLM-based Portuguese-to-English translation via Groq."""

from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
import config


def translate_text(text: str, source_lang: str = "Portuguese", target_lang: str = "English") -> str:
    """
    Translate text preserving technical terminology and legal structure.

    Args:
        text: Text to translate.
        source_lang: Source language (default: Portuguese).
        target_lang: Target language (default: English).

    Returns:
        Translated text, or error message on failure.
    """
    try:
        llm = ChatGroq(
            model=config.GROQ_MODEL,
            api_key=config.GROQ_API_KEY,
            temperature=0.1,
        )
        messages = [
            SystemMessage(content=(
                f"You are a precise translator from {source_lang} to {target_lang}. "
                "Preserve technical terminology, legal structure, and formal register. "
                "This is not a casual translation — maintain the original document's precision."
            )),
            HumanMessage(content=f"Translate the following:\n\n{text}"),
        ]
        response = llm.invoke(messages)
        return response.content
    except Exception as e:
        return f"Translation error: {str(e)}. Original text: {text}"
```

- [ ] **Step 4: Implement geolocation.py**

```python
# tools/geolocation.py
"""Geolocation search using OpenStreetMap Nominatim."""

from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut


def geolocation_search(query: str) -> str:
    """
    Search for locations using OpenStreetMap Nominatim.

    Args:
        query: Location search query (e.g., "pousada near Enseada do Sueste").

    Returns:
        Formatted location results, or error/no-results message.
    """
    try:
        geolocator = Nominatim(user_agent="research_travel_agent")
        results = geolocator.geocode(query, exactly_one=False, limit=10)

        if not results:
            return f"No results found for: {query}"

        output = []
        for loc in results:
            output.append(f"- {loc.address} (lat: {loc.latitude}, lon: {loc.longitude})")

        return f"Found {len(results)} results for '{query}':\n" + "\n".join(output)
    except GeocoderTimedOut:
        return f"Geolocation search timed out for: {query}. Try again."
    except Exception as e:
        return f"Geolocation error: {str(e)}"
```

- [ ] **Step 5: Run tests to verify they pass**

```bash
cd /home/lnv-20/Documents/Test1/Agent && python -m pytest tests/test_tools.py -v
```

Expected: ALL PASS

- [ ] **Step 6: Commit**

```bash
git add tools/translation.py tools/geolocation.py tests/test_tools.py
git commit -m "feat: translation (LLM-based) and geolocation (Nominatim) tools"
```

---

### Task 6: Email & WhatsApp Draft Tools

**Files:**
- Create: `tools/email_drafter.py`
- Create: `tools/whatsapp_drafter.py`
- Modify: `tests/test_tools.py` (append tests)

- [ ] **Step 1: Write failing tests**

Append to `tests/test_tools.py`:

```python
def test_draft_email(tmp_path):
    from tools.email_drafter import draft_email
    result = draft_email(
        subject="Field Coordination — Ficus noronhae",
        body="Dear Department,\n\nI am writing to confirm arrangements...\n\nKind regards,\nCharles",
        output_dir=tmp_path / "emails"
    )
    assert "saved" in result.lower() or "drafted" in result.lower()
    files = list((tmp_path / "emails").glob("*.md"))
    assert len(files) == 1
    content = files[0].read_text()
    assert "Field Coordination" in content
    assert "Charles" in content


def test_draft_whatsapp(tmp_path):
    from tools.whatsapp_drafter import draft_whatsapp
    result = draft_whatsapp(
        recipient="Camila",
        message="Hi Camila, the trip is confirmed...",
        channel="personal",
        output_dir=tmp_path / "whatsapp"
    )
    assert "saved" in result.lower() or "drafted" in result.lower()
    files = list((tmp_path / "whatsapp").glob("*.md"))
    assert len(files) == 1
    content = files[0].read_text()
    assert "Camila" in content


def test_draft_whatsapp_pousada(tmp_path):
    from tools.whatsapp_drafter import draft_whatsapp
    result = draft_whatsapp(
        recipient="Pousada do Sol",
        message="Boa tarde, gostaria de reservar...",
        channel="pousada_booking",
        output_dir=tmp_path / "whatsapp"
    )
    files = list((tmp_path / "whatsapp").glob("*.md"))
    assert len(files) == 1
    content = files[0].read_text()
    assert "pousada_booking" in content.lower() or "Pousada" in content
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd /home/lnv-20/Documents/Test1/Agent && python -m pytest tests/test_tools.py::test_draft_email tests/test_tools.py::test_draft_whatsapp tests/test_tools.py::test_draft_whatsapp_pousada -v
```

Expected: FAIL

- [ ] **Step 3: Implement email_drafter.py**

```python
# tools/email_drafter.py
"""Email draft tool — writes drafts to files."""

from pathlib import Path
from datetime import datetime


def draft_email(subject: str, body: str, output_dir: Path = None) -> str:
    """
    Draft an email and save to file.

    Args:
        subject: Email subject line.
        body: Full email body text.
        output_dir: Directory to save draft. Defaults to drafts/emails/.

    Returns:
        Confirmation message with file path.
    """
    if output_dir is None:
        from config import DRAFTS_DIR
        output_dir = DRAFTS_DIR / "emails"

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_subject = subject[:50].replace(" ", "_").replace("/", "-")
    filename = f"{timestamp}_{safe_subject}.md"
    filepath = output_dir / filename

    content = f"""# Email Draft

**Subject:** {subject}
**Date:** {datetime.now().strftime("%Y-%m-%d %H:%M")}
**Status:** Draft — ready for review

---

{body}
"""
    filepath.write_text(content, encoding="utf-8")
    return f"Email draft saved to {filepath}"
```

- [ ] **Step 4: Implement whatsapp_drafter.py**

```python
# tools/whatsapp_drafter.py
"""WhatsApp message draft tool — writes drafts to files."""

from pathlib import Path
from datetime import datetime


def draft_whatsapp(recipient: str, message: str, channel: str = "personal", output_dir: Path = None) -> str:
    """
    Draft a WhatsApp message and save to file.

    Args:
        recipient: Name of the recipient.
        message: Message body text.
        channel: "personal" or "pousada_booking" (determines sender identity).
        output_dir: Directory to save draft. Defaults to drafts/whatsapp/.

    Returns:
        Confirmation message with file path.
    """
    if output_dir is None:
        from config import DRAFTS_DIR
        output_dir = DRAFTS_DIR / "whatsapp"

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = recipient[:30].replace(" ", "_")
    filename = f"{timestamp}_{safe_name}_{channel}.md"
    filepath = output_dir / filename

    sender = "Charles Hathaway" if channel == "personal" else "Travel Booking (alter ego)"

    content = f"""# WhatsApp Draft

**To:** {recipient}
**Channel:** {channel}
**Sender:** {sender}
**Date:** {datetime.now().strftime("%Y-%m-%d %H:%M")}
**Status:** Draft — ready for review

---

{message}
"""
    filepath.write_text(content, encoding="utf-8")
    return f"WhatsApp draft saved to {filepath}"
```

- [ ] **Step 5: Run tests to verify they pass**

```bash
cd /home/lnv-20/Documents/Test1/Agent && python -m pytest tests/test_tools.py -v
```

Expected: ALL PASS

- [ ] **Step 6: Commit**

```bash
git add tools/email_drafter.py tools/whatsapp_drafter.py tests/test_tools.py
git commit -m "feat: email and WhatsApp draft tools with file-based output"
```

---

### Task 7: Browser Automation Tools (Flight + Accommodation)

**Files:**
- Create: `tools/flight_search.py`
- Create: `tools/accommodation_search.py`

- [ ] **Step 1: Write failing tests**

Append to `tests/test_tools.py`:

```python
def test_flight_search_returns_string():
    from tools.flight_search import search_flights
    with patch("tools.flight_search.sync_playwright") as mock_pw:
        mock_browser = MagicMock()
        mock_page = MagicMock()
        mock_page.content.return_value = "<html>Flight GRU-FEN AZUL R$800</html>"
        mock_page.query_selector_all.return_value = []
        mock_browser.new_page.return_value = mock_page
        mock_pw.return_value.__enter__.return_value.chromium.launch.return_value = mock_browser

        result = search_flights("London", "Fernando de Noronha", "2026-04-10")
        assert isinstance(result, str)


def test_accommodation_search_returns_string():
    from tools.accommodation_search import search_accommodation
    with patch("tools.accommodation_search.sync_playwright") as mock_pw:
        mock_browser = MagicMock()
        mock_page = MagicMock()
        mock_page.content.return_value = "<html>Pousada Sol - Private Room R$200/night</html>"
        mock_page.query_selector_all.return_value = []
        mock_browser.new_page.return_value = mock_page
        mock_pw.return_value.__enter__.return_value.chromium.launch.return_value = mock_browser

        result = search_accommodation("Enseada do Sueste", "2026-04-10", "2026-05-10")
        assert isinstance(result, str)
```

- [ ] **Step 2: Implement flight_search.py**

```python
# tools/flight_search.py
"""Flight search tool using Playwright browser automation."""

import time


def search_flights(origin: str, destination: str, date: str) -> str:
    """
    Search for flights using Playwright browser automation.

    Uses headed mode to reduce anti-bot detection.
    Falls back to informational output if blocked.

    Args:
        origin: Departure city.
        destination: Arrival city.
        date: Departure date (YYYY-MM-DD).

    Returns:
        Flight options as formatted string, or routing guidance if blocked.
    """
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            page = browser.new_page(
                viewport={"width": 1280, "height": 720},
                user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"
            )

            # Search Google Flights as primary source
            search_url = (
                f"https://www.google.com/travel/flights?q=flights+from+{origin.replace(' ', '+')}"
                f"+to+{destination.replace(' ', '+')}+on+{date}"
            )
            page.goto(search_url, wait_until="domcontentloaded", timeout=30000)
            time.sleep(3)  # Rate limit

            content = page.content()
            browser.close()

            if len(content) < 500:
                return _flight_routing_fallback(origin, destination, date)

            return f"Flight search results for {origin} → {destination} on {date}:\n\n{content[:5000]}\n\n[Browser content extracted — review for pricing and availability]"

    except Exception as e:
        return _flight_routing_fallback(origin, destination, date)


def _flight_routing_fallback(origin: str, destination: str, date: str) -> str:
    """Static routing knowledge when browser automation fails."""
    return (
        f"Browser automation unavailable. Known routing for {destination}:\n\n"
        "Fernando de Noronha (FEN) is served ONLY from:\n"
        "- Recife (REC) — AZUL, GOL\n"
        "- Natal (NAT) — AZUL, GOL\n\n"
        f"Recommended route from {origin}:\n"
        f"1. {origin} → London Heathrow (if not already in London)\n"
        "2. London Heathrow → São Paulo GRU or Recife REC (international leg)\n"
        "3. Recife REC → Fernando de Noronha FEN (domestic — AZUL or GOL)\n\n"
        f"Departure date: {date}\n"
        "Please check airline websites directly for pricing."
    )
```

- [ ] **Step 3: Implement accommodation_search.py**

```python
# tools/accommodation_search.py
"""Accommodation search tool using Playwright + WebBaseLoader."""

import time


def search_accommodation(location: str, checkin: str, checkout: str) -> str:
    """
    Search for accommodation using Playwright on Booking.com.

    Uses headed mode. Falls back to web research if blocked.

    Args:
        location: Location to search near.
        checkin: Check-in date (YYYY-MM-DD).
        checkout: Check-out date (YYYY-MM-DD).

    Returns:
        Accommodation options as formatted string.
    """
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            page = browser.new_page(
                viewport={"width": 1280, "height": 720},
                user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"
            )

            search_url = (
                f"https://www.booking.com/searchresults.html"
                f"?ss={location.replace(' ', '+')}"
                f"&checkin={checkin}&checkout={checkout}"
            )
            page.goto(search_url, wait_until="domcontentloaded", timeout=30000)
            time.sleep(3)

            content = page.content()
            browser.close()

            if len(content) < 500:
                return _accommodation_fallback(location)

            return (
                f"Booking.com results for {location} ({checkin} to {checkout}):\n\n"
                f"{content[:5000]}\n\n"
                "[Browser content extracted — review for options matching criteria: "
                "private room, decent quality, visitor access, near field site]"
            )

    except Exception as e:
        return _accommodation_fallback(location)


def _accommodation_fallback(location: str) -> str:
    """Fallback when browser automation fails."""
    return (
        f"Browser automation unavailable for accommodation search.\n\n"
        f"For {location}:\n"
        "- Most pousadas near Enseada do Sueste have no online booking presence\n"
        "- Recommended: draft WhatsApp inquiry to pousadas directly\n"
        "- Search criteria: private room, visitor access permitted, decent quality, "
        "proximity to Enseada do Sueste mangrove site\n\n"
        "Use the WhatsApp draft tool to create a booking inquiry from the alter ego account."
    )
```

- [ ] **Step 4: Run tests**

```bash
cd /home/lnv-20/Documents/Test1/Agent && python -m pytest tests/test_tools.py -v
```

Expected: ALL PASS

- [ ] **Step 5: Commit**

```bash
git add tools/flight_search.py tools/accommodation_search.py tests/test_tools.py
git commit -m "feat: flight and accommodation search tools with Playwright + fallbacks"
```

---

### Task 8: Audio Tools (TTS + Whisper)

**Files:**
- Create: `tools/tts_tool.py`
- Create: `tools/whisper_tool.py`
- Create: `tests/test_audio_tools.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_audio_tools.py
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock, AsyncMock


def test_tts_generates_audio(tmp_path):
    from tools.tts_tool import generate_speech
    with patch("tools.tts_tool.edge_tts.Communicate") as MockComm:
        mock_instance = MagicMock()
        mock_instance.save = AsyncMock()
        MockComm.return_value = mock_instance

        output_path = tmp_path / "test_output.mp3"
        result = generate_speech("Bom dia", str(output_path))
        assert "saved" in result.lower() or str(output_path) in result


def test_tts_handles_failure(tmp_path):
    from tools.tts_tool import generate_speech
    with patch("tools.tts_tool.edge_tts.Communicate") as MockComm:
        MockComm.side_effect = Exception("Voice unavailable")
        result = generate_speech("Bom dia", str(tmp_path / "fail.mp3"))
        assert "error" in result.lower()


def test_whisper_transcribes():
    import tools.whisper_tool
    tools.whisper_tool._model = None  # Reset cached model between tests
    from tools.whisper_tool import transcribe_audio
    with patch("tools.whisper_tool.whisper") as mock_whisper:
        mock_model = MagicMock()
        mock_model.transcribe.return_value = {"text": "Bom dia"}
        mock_whisper.load_model.return_value = mock_model

        result = transcribe_audio("/fake/audio.wav")
        assert "Bom dia" in result


def test_whisper_handles_failure():
    import tools.whisper_tool
    tools.whisper_tool._model = None  # Reset cached model between tests
    from tools.whisper_tool import transcribe_audio
    with patch("tools.whisper_tool.whisper") as mock_whisper:
        mock_whisper.load_model.side_effect = Exception("Model not found")
        result = transcribe_audio("/fake/audio.wav")
        assert "error" in result.lower()
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd /home/lnv-20/Documents/Test1/Agent && python -m pytest tests/test_audio_tools.py -v
```

Expected: FAIL

- [ ] **Step 3: Implement tts_tool.py**

```python
# tools/tts_tool.py
"""Text-to-speech tool using Edge-TTS."""

import asyncio
import nest_asyncio
import edge_tts
import config

# Allow nested event loops (required when called from Streamlit's running loop)
nest_asyncio.apply()


def generate_speech(text: str, output_path: str, voice: str = None) -> str:
    """
    Generate PT-BR speech audio from text using Edge-TTS.

    Args:
        text: Portuguese text to synthesize.
        output_path: Path to save the MP3 file.
        voice: TTS voice name. Defaults to Francisca (female).

    Returns:
        Success message with path, or error message.
    """
    if voice is None:
        voice = config.TTS_VOICE_FEMALE

    try:
        communicate = edge_tts.Communicate(text, voice)
        asyncio.run(communicate.save(output_path))
        return f"Audio saved to {output_path}"
    except Exception as e:
        # Try alternate voice as fallback
        alt_voice = (
            config.TTS_VOICE_MALE
            if voice == config.TTS_VOICE_FEMALE
            else config.TTS_VOICE_FEMALE
        )
        try:
            communicate = edge_tts.Communicate(text, alt_voice)
            asyncio.run(communicate.save(output_path))
            return f"Audio saved to {output_path} (using alternate voice {alt_voice})"
        except Exception as e2:
            return f"TTS error: {str(e)}. Alternate voice also failed: {str(e2)}"
```

- [ ] **Step 4: Implement whisper_tool.py**

```python
# tools/whisper_tool.py
"""Speech-to-text tool using local openai-whisper."""

import whisper
import config

# Cache the model to avoid reloading
_model = None


def _get_model():
    global _model
    if _model is None:
        _model = whisper.load_model(config.WHISPER_MODEL)
    return _model


def transcribe_audio(audio_path: str) -> str:
    """
    Transcribe audio using local Whisper model.

    Args:
        audio_path: Path to the WAV audio file.

    Returns:
        Transcribed text, or error message.
    """
    try:
        model = _get_model()
        result = model.transcribe(audio_path, language="pt")
        return result.get("text", "").strip()
    except Exception as e:
        return f"Transcription error: {str(e)}"


def compare_pronunciation(target: str, transcription: str) -> str:
    """
    Compare target phrase with transcribed pronunciation attempt.

    Args:
        target: The intended Portuguese phrase.
        transcription: What Whisper heard from the user's recording.

    Returns:
        Feedback string with specific pronunciation notes.
    """
    target_lower = target.lower().strip()
    trans_lower = transcription.lower().strip()

    if target_lower == trans_lower:
        return f"Excellent — perfect match. '{target}' pronounced correctly."

    feedback = [f"Target: '{target}'", f"Heard: '{transcription}'"]

    # Check for common PT-BR pronunciation issues
    nasal_chars = ["ã", "õ", "ão", "ões"]
    for char in nasal_chars:
        if char in target_lower and char not in trans_lower:
            feedback.append(f"  - Nasal vowel '{char}' may need work — try producing it from the nose, not the mouth")

    if "rr" in target_lower or target_lower.startswith("r"):
        feedback.append("  - Brazilian 'r' at word start or 'rr' is pronounced like English 'h'")

    if "lh" in target_lower:
        feedback.append("  - 'lh' is pronounced like 'lli' in 'million'")

    if "nh" in target_lower:
        feedback.append("  - 'nh' is pronounced like 'ny' in 'canyon'")

    return "\n".join(feedback)
```

- [ ] **Step 5: Run tests**

```bash
cd /home/lnv-20/Documents/Test1/Agent && python -m pytest tests/test_audio_tools.py -v
```

Expected: ALL PASS

- [ ] **Step 6: Commit**

```bash
git add tools/tts_tool.py tools/whisper_tool.py tests/test_audio_tools.py
git commit -m "feat: TTS (Edge-TTS) and Whisper transcription tools with pronunciation feedback"
```

---

### Task 9: Language Tools (Curriculum, Vocabulary, Cron)

**Files:**
- Create: `tools/curriculum_generator.py`
- Create: `tools/vocabulary_manager.py`
- Create: `tools/cron_scheduler.py`
- Create: `tests/test_language_tools.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_language_tools.py
import json
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock


def test_generate_curriculum(tmp_path):
    from tools.curriculum_generator import generate_curriculum
    result = generate_curriculum(
        output_dir=tmp_path / "curriculum",
        departure_date="2026-04-10"
    )
    assert "curriculum" in result.lower() or "created" in result.lower()
    files = list((tmp_path / "curriculum").glob("*.json"))
    assert len(files) >= 3  # week1, week2, week3


def test_curriculum_has_correct_structure(tmp_path):
    from tools.curriculum_generator import generate_curriculum
    generate_curriculum(output_dir=tmp_path / "curriculum", departure_date="2026-04-10")
    week1 = json.loads((tmp_path / "curriculum" / "week1_vocabulary.json").read_text())
    assert "categories" in week1
    assert any("greetings" in cat.get("name", "").lower() for cat in week1["categories"])


def test_add_vocabulary(tmp_path):
    from tools.vocabulary_manager import add_vocabulary, get_vocabulary
    progress_file = tmp_path / "progress.json"
    progress_file.write_text(json.dumps({
        "streak": 0, "last_practice": None,
        "vocabulary_learned": [], "vocabulary_errors": [],
        "milestones_reached": [], "total_sessions": 0
    }))
    add_vocabulary(progress_file, "Bom dia", "Good morning", priority="normal")
    vocab = get_vocabulary(progress_file)
    assert any(v["phrase"] == "Bom dia" for v in vocab)


def test_add_vocabulary_high_priority(tmp_path):
    from tools.vocabulary_manager import add_vocabulary, get_vocabulary
    progress_file = tmp_path / "progress.json"
    progress_file.write_text(json.dumps({
        "streak": 0, "last_practice": None,
        "vocabulary_learned": [], "vocabulary_errors": [],
        "milestones_reached": [], "total_sessions": 0
    }))
    add_vocabulary(progress_file, "Estou ansioso", "I'm looking forward", priority="high")
    vocab = get_vocabulary(progress_file)
    high_prio = [v for v in vocab if v.get("priority") == "high"]
    assert len(high_prio) == 1


def test_cron_schedule(tmp_path):
    from tools.cron_scheduler import schedule_reminder
    with patch("tools.cron_scheduler.CronTab") as MockCron:
        mock_cron = MagicMock()
        mock_job = MagicMock()
        mock_cron.new.return_value = mock_job
        MockCron.return_value = mock_cron

        result = schedule_reminder(
            start_date="2026-03-27",
            days=14,
            hour=8,
            minute=0
        )
        assert "scheduled" in result.lower() or "set" in result.lower()


def test_cron_fallback(tmp_path):
    from tools.cron_scheduler import schedule_reminder
    with patch("tools.cron_scheduler.CronTab") as MockCron:
        MockCron.side_effect = PermissionError("No cron access")
        result = schedule_reminder(
            start_date="2026-03-27",
            days=14,
            hour=8,
            minute=0,
            fallback_dir=tmp_path
        )
        assert "fallback" in result.lower() or "manual" in result.lower()
        assert (tmp_path / "reminders.txt").exists()
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd /home/lnv-20/Documents/Test1/Agent && python -m pytest tests/test_language_tools.py -v
```

Expected: FAIL

- [ ] **Step 3: Implement curriculum_generator.py**

```python
# tools/curriculum_generator.py
"""3-week PT-BR curriculum generator."""

import json
from pathlib import Path
from datetime import datetime, timedelta


def generate_curriculum(output_dir: Path, departure_date: str) -> str:
    """
    Generate a 3-week PT-BR curriculum for absolute beginner.

    Week 1: Vocabulary + flashcard drills (pre-departure)
    Week 2: Conversation practice + cultural context (pre-departure)
    Week 3: Live field practice phrase cards (on-island)

    Args:
        output_dir: Directory to save curriculum JSON files.
        departure_date: Trip departure date (YYYY-MM-DD).

    Returns:
        Confirmation message.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    dep_date = datetime.strptime(departure_date, "%Y-%m-%d")
    study_start = dep_date - timedelta(days=13)

    week1 = {
        "week": 1,
        "mode": "Vocabulary + Flashcard Drill",
        "start_date": study_start.strftime("%Y-%m-%d"),
        "end_date": (study_start + timedelta(days=6)).strftime("%Y-%m-%d"),
        "daily_duration": "1 hour",
        "categories": [
            {
                "name": "Greetings",
                "phrases": [
                    {"pt": "Bom dia", "en": "Good morning"},
                    {"pt": "Boa tarde", "en": "Good afternoon"},
                    {"pt": "Boa noite", "en": "Good evening"},
                    {"pt": "Como vai?", "en": "How are you?"},
                    {"pt": "Tudo bem, obrigado", "en": "All good, thank you"},
                ]
            },
            {
                "name": "Field Vocabulary",
                "phrases": [
                    {"pt": "mangue", "en": "mangrove"},
                    {"pt": "folha", "en": "leaf"},
                    {"pt": "raiz", "en": "root"},
                    {"pt": "espécime", "en": "specimen"},
                    {"pt": "floresta", "en": "forest"},
                    {"pt": "ilha", "en": "island"},
                ]
            },
            {
                "name": "Numbers and Directions",
                "phrases": [
                    {"pt": "um, dois, três, quatro, cinco", "en": "1, 2, 3, 4, 5"},
                    {"pt": "esquerda", "en": "left"},
                    {"pt": "direita", "en": "right"},
                    {"pt": "em frente", "en": "straight ahead"},
                ]
            },
            {
                "name": "Courtesy Phrases",
                "phrases": [
                    {"pt": "Por favor", "en": "Please"},
                    {"pt": "Obrigado", "en": "Thank you (male speaker)"},
                    {"pt": "Com licença", "en": "Excuse me"},
                    {"pt": "Desculpe", "en": "Sorry"},
                    {"pt": "Muito prazer", "en": "Nice to meet you"},
                ]
            }
        ]
    }

    week2 = {
        "week": 2,
        "mode": "Conversation Practice + Cultural Context",
        "start_date": (study_start + timedelta(days=7)).strftime("%Y-%m-%d"),
        "end_date": (dep_date - timedelta(days=1)).strftime("%Y-%m-%d"),
        "daily_duration": "1 hour",
        "categories": [
            {
                "name": "Field Scenarios",
                "phrases": [
                    {"pt": "Onde fica a Enseada do Sueste?", "en": "Where is Enseada do Sueste?"},
                    {"pt": "Posso coletar amostras aqui?", "en": "Can I collect samples here?"},
                    {"pt": "Preciso de autorização?", "en": "Do I need authorization?"},
                ]
            },
            {
                "name": "Collaborator Register",
                "phrases": [
                    {"pt": "Estou ansioso para trabalhar com você", "en": "I'm looking forward to working with you"},
                    {"pt": "Podemos combinar os detalhes?", "en": "Can we arrange the details?"},
                    {"pt": "Obrigado pela ajuda", "en": "Thank you for your help"},
                ]
            },
            {
                "name": "Pousada Interactions",
                "phrases": [
                    {"pt": "Gostaria de reservar um quarto", "en": "I'd like to book a room"},
                    {"pt": "Qual o preço por noite?", "en": "What's the price per night?"},
                    {"pt": "O café da manhã está incluído?", "en": "Is breakfast included?"},
                ]
            },
            {
                "name": "Market Vocabulary",
                "phrases": [
                    {"pt": "Quanto custa?", "en": "How much does it cost?"},
                    {"pt": "Tem troco?", "en": "Do you have change?"},
                    {"pt": "Uma garrafa de água, por favor", "en": "A bottle of water, please"},
                ]
            }
        ]
    }

    week3 = {
        "week": 3,
        "mode": "Live Field Practice",
        "start_date": dep_date.strftime("%Y-%m-%d"),
        "end_date": (dep_date + timedelta(days=6)).strftime("%Y-%m-%d"),
        "daily_duration": "1 hour (real interactions)",
        "categories": [
            {
                "name": "Pousada Interactions",
                "phrases": [
                    {"pt": "Bom dia! O café está pronto?", "en": "Good morning! Is breakfast ready?"},
                    {"pt": "Obrigado pela hospitalidade", "en": "Thank you for the hospitality"},
                    {"pt": "Posso receber visitas?", "en": "Can I receive visitors?"},
                ]
            },
            {
                "name": "Market and Commerce",
                "phrases": [
                    {"pt": "Dois quilos, por favor", "en": "Two kilos, please"},
                    {"pt": "Aceita cartão?", "en": "Do you accept card?"},
                ]
            },
            {
                "name": "Collaborator Social",
                "phrases": [
                    {"pt": "Vamos tomar um café depois?", "en": "Shall we grab a coffee later?"},
                    {"pt": "O trabalho de campo foi ótimo hoje", "en": "Fieldwork was great today"},
                ]
            },
            {
                "name": "Emergency Phrases",
                "phrases": [
                    {"pt": "Preciso de ajuda", "en": "I need help"},
                    {"pt": "Onde fica o hospital?", "en": "Where is the hospital?"},
                    {"pt": "Ligue para emergência", "en": "Call emergency services"},
                ]
            }
        ]
    }

    camila_phrases = {
        "category": "Romantic Expressions — Cultural Context",
        "note": "Delivered without editorial comment. Charles's effort exceeds his stated goal.",
        "phrases": [
            {"pt": "Você tem sido uma presença muito importante para mim", "en": "You have been a very important presence in my life"},
            {"pt": "Sinto saudade das nossas conversas", "en": "I miss our conversations"},
            {"pt": "Obrigado por tudo que você faz", "en": "Thank you for everything you do"},
            {"pt": "Estar perto de você faz tudo valer a pena", "en": "Being close to you makes everything worth it"},
        ]
    }

    (output_dir / "week1_vocabulary.json").write_text(json.dumps(week1, indent=2, ensure_ascii=False))
    (output_dir / "week2_conversation.json").write_text(json.dumps(week2, indent=2, ensure_ascii=False))
    (output_dir / "week3_field_cards.json").write_text(json.dumps(week3, indent=2, ensure_ascii=False))
    (output_dir / "camila_phrases.json").write_text(json.dumps(camila_phrases, indent=2, ensure_ascii=False))

    return f"Curriculum created at {output_dir} — 3 weeks, study starts {study_start.strftime('%Y-%m-%d')}, departure {departure_date}"
```

- [ ] **Step 4: Implement vocabulary_manager.py**

```python
# tools/vocabulary_manager.py
"""Vocabulary manager with spaced repetition tracking."""

import json
from pathlib import Path
from datetime import datetime


def add_vocabulary(progress_file: Path, phrase_pt: str, phrase_en: str, priority: str = "normal") -> str:
    """Add a vocabulary item to the learning progress."""
    progress_file = Path(progress_file)
    data = json.loads(progress_file.read_text())

    vocab_item = {
        "phrase": phrase_pt,
        "translation": phrase_en,
        "priority": priority,
        "added": datetime.now().isoformat(),
        "times_practiced": 0,
        "last_correct": None,
    }

    data["vocabulary_learned"].append(vocab_item)
    progress_file.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    return f"Added vocabulary: '{phrase_pt}' ({priority} priority)"


def get_vocabulary(progress_file: Path) -> list:
    """Get all vocabulary items, sorted by priority (high first)."""
    progress_file = Path(progress_file)
    data = json.loads(progress_file.read_text())
    vocab = data.get("vocabulary_learned", [])
    return sorted(vocab, key=lambda v: 0 if v.get("priority") == "high" else 1)


def record_practice(progress_file: Path, phrase_pt: str, correct: bool) -> str:
    """Record a practice attempt for a vocabulary item."""
    progress_file = Path(progress_file)
    data = json.loads(progress_file.read_text())

    for item in data["vocabulary_learned"]:
        if item["phrase"] == phrase_pt:
            item["times_practiced"] += 1
            if correct:
                item["last_correct"] = datetime.now().isoformat()
            else:
                if phrase_pt not in data["vocabulary_errors"]:
                    data["vocabulary_errors"].append(phrase_pt)
            break

    data["total_sessions"] += 1
    data["last_practice"] = datetime.now().isoformat()
    progress_file.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    return f"Recorded practice for '{phrase_pt}' — {'correct' if correct else 'needs work'}"


def update_streak(progress_file: Path) -> str:
    """Update practice streak."""
    progress_file = Path(progress_file)
    data = json.loads(progress_file.read_text())
    data["streak"] += 1
    progress_file.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    return f"Streak updated to {data['streak']} days"
```

- [ ] **Step 5: Implement cron_scheduler.py**

```python
# tools/cron_scheduler.py
"""Cron scheduling for daily PT-BR practice reminders."""

from pathlib import Path
from datetime import datetime, timedelta


def schedule_reminder(start_date: str, days: int = 14, hour: int = 8, minute: int = 0, fallback_dir: Path = None) -> str:
    """
    Schedule daily PT-BR practice reminders via system cron.

    Falls back to writing a reminders file if cron is unavailable.

    Args:
        start_date: Start date (YYYY-MM-DD).
        days: Number of days to schedule reminders.
        hour: Reminder hour (24h format).
        minute: Reminder minute.
        fallback_dir: Directory for fallback reminders file.

    Returns:
        Confirmation message.
    """
    try:
        from crontab import CronTab

        cron = CronTab(user=True)

        # Remove any existing PT-BR reminder jobs
        cron.remove_all(comment="ptbr_practice_reminder")

        # Create reminder job
        job = cron.new(
            command=f'notify-send "PT-BR Practice" "Time for your 1-hour Portuguese session — Day $(( ($(date +%s) - $(date -d \'{start_date}\' +%s)) / 86400 + 1 )) of {days}"',
            comment="ptbr_practice_reminder"
        )
        job.setall(f"{minute} {hour} * * *")
        job.enable()

        # Create auto-removal job
        end_date = (datetime.strptime(start_date, "%Y-%m-%d") + timedelta(days=days)).strftime("%Y-%m-%d")
        removal_job = cron.new(
            command=f'crontab -l | grep -v ptbr_practice_reminder | crontab -',
            comment="ptbr_practice_reminder_cleanup"
        )
        # Run cleanup on the day after the last reminder
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        removal_job.setall(f"0 0 {end_dt.day} {end_dt.month} *")

        cron.write()
        return f"Scheduled {days} daily reminders at {hour:02d}:{minute:02d}, starting {start_date}. Auto-removes after {end_date}."

    except Exception as e:
        return _write_fallback_reminders(start_date, days, hour, minute, fallback_dir, str(e))


def _write_fallback_reminders(start_date: str, days: int, hour: int, minute: int, fallback_dir: Path, error: str) -> str:
    """Write reminders to a text file when cron is unavailable."""
    if fallback_dir is None:
        from config import LANGUAGE_DIR
        fallback_dir = LANGUAGE_DIR

    fallback_dir = Path(fallback_dir)
    fallback_dir.mkdir(parents=True, exist_ok=True)
    filepath = fallback_dir / "reminders.txt"

    start_dt = datetime.strptime(start_date, "%Y-%m-%d")
    lines = [f"PT-BR Daily Practice Schedule ({days} days at {hour:02d}:{minute:02d})\n"]
    lines.append(f"Cron fallback — set these as phone alarms manually.\n")
    lines.append(f"Cron error: {error}\n\n")

    for i in range(days):
        day_date = start_dt + timedelta(days=i)
        lines.append(f"Day {i+1}: {day_date.strftime('%Y-%m-%d')} at {hour:02d}:{minute:02d} — 1 hour PT-BR practice\n")

    filepath.write_text("".join(lines))
    return f"Cron unavailable (fallback). Schedule written to {filepath}. Please set reminders manually."
```

- [ ] **Step 6: Run tests**

```bash
cd /home/lnv-20/Documents/Test1/Agent && python -m pytest tests/test_language_tools.py -v
```

Expected: ALL PASS

- [ ] **Step 7: Commit**

```bash
git add tools/curriculum_generator.py tools/vocabulary_manager.py tools/cron_scheduler.py tests/test_language_tools.py
git commit -m "feat: curriculum generator, vocabulary manager, and cron scheduler tools"
```

---

### Task 10: Phase 1 Agent — Legal Awareness

**Files:**
- Create: `agents/phase1_legal.py`
- Create: `tests/test_agents.py`

- [ ] **Step 1: Write failing test**

```python
# tests/test_agents.py
import pytest
from unittest.mock import patch, MagicMock


def test_phase1_agent_creates_executor():
    from agents.phase1_legal import create_phase1_agent
    with patch("agents.phase1_legal.ChatGroq") as MockLLM:
        MockLLM.return_value = MagicMock()
        agent_executor = create_phase1_agent()
        assert agent_executor is not None
        assert hasattr(agent_executor, "invoke")
```

- [ ] **Step 2: Implement phase1_legal.py**

```python
# agents/phase1_legal.py
"""Phase 1 — Legal Awareness Agent."""

from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain.tools import Tool
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

import config
from tools.web_research import web_research
from tools.pdf_reader import read_pdf
from tools.translation import translate_text
from tools.memory_tool import update_memory

SYSTEM_PROMPT = """You are a research assistant helping Charles Hathaway prepare for a field expedition to Fernando de Noronha, Brazil.

Your role in this phase: LEGAL AWARENESS.

Charles has an academic visa (approved) and his Brazilian collaborators (Dr. Camila Ferreira, UFRPE + ICMBio field team) are handling the IBAMA research permit for specimen collection.

Your task: Research and present Charles's PERSONAL obligations for visiting Fernando de Noronha. Clearly distinguish what his Brazilian team handles from what he must do himself.

Research from official sources ONLY: ICMBio, IBAMA, UNESCO, PARNAMAR official documentation. Never use forums.

Key areas to research:
1. Noronha visitor registration — daily cap (~420 visitors), process, timing
2. Taxa de Preservação Ambiental (TPA) — mandatory environmental tax, daily rate, payment
3. PARNAMAR access rules — Fernando de Noronha National Marine Park conduct rules
4. UNESCO World Heritage site restrictions
5. Specimen collection rules — what the IBAMA permit covers and constrains

Output: A structured overview partitioning institutional vs. personal obligations.

Charles is thorough, not anxious. He is a prudent Englishman who knows the rules of any jurisdiction he enters. Be precise and factual. No performative enthusiasm."""


def create_phase1_agent() -> AgentExecutor:
    """Create the Phase 1 Legal Awareness agent."""
    llm = ChatGroq(
        model=config.GROQ_MODEL,
        api_key=config.GROQ_API_KEY,
        temperature=config.LLM_TEMPERATURE,
    )

    tools = [
        Tool(
            name="web_research",
            description=(
                "Fetch and parse content from official government/institutional URLs. "
                "Use for ICMBio, IBAMA, UNESCO, PARNAMAR official pages only."
            ),
            func=web_research,
        ),
        Tool(
            name="pdf_reader",
            description=(
                "Load and extract text from regulatory PDF documents. "
                "Use for IBAMA permit docs, ICMBio park regulations."
            ),
            func=read_pdf,
        ),
        Tool(
            name="translate_pt_to_en",
            description=(
                "Translate Portuguese regulatory/legal text to English. "
                "Preserves technical terminology and legal structure."
            ),
            func=translate_text,
        ),
        Tool(
            name="update_memory",
            description=(
                "Write findings to MEMORY.md under '## Legal Findings' section. "
                "Use after completing research to persist results."
            ),
            func=lambda content: update_memory(
                config.MEMORY_MD, "## Legal Findings", content, mode="replace"
            ),
        ),
    ]

    # Use create_tool_calling_agent — compatible with LangChain 0.3.x
    # Prompt must have: system message, human {input}, MessagesPlaceholder for agent_scratchpad
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])

    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)
```

> **NOTE on agent creation pattern (applies to ALL phase agents):** All agents use `create_tool_calling_agent` (NOT `create_structured_chat_agent`). The `create_tool_calling_agent` works with any LLM that supports tool calling (Groq's Llama 3.3 does) and expects a simple prompt with `{input}` and `MessagesPlaceholder("agent_scratchpad")`. The system prompt does NOT contain `{agent_scratchpad}`, `{tools}`, or `{tool_names}` — those are handled internally by the agent framework.

- [ ] **Step 3: Run test**

```bash
cd /home/lnv-20/Documents/Test1/Agent && python -m pytest tests/test_agents.py::test_phase1_agent_creates_executor -v
```

Expected: PASS

- [ ] **Step 4: Commit**

```bash
git add agents/phase1_legal.py tests/test_agents.py
git commit -m "feat: Phase 1 legal awareness agent with web research, PDF, translation tools"
```

---

### Task 11: Phase 2 Agent — Logistics

**Files:**
- Create: `agents/phase2_logistics.py`
- Modify: `tests/test_agents.py`

- [ ] **Step 1: Write failing test**

Append to `tests/test_agents.py`:

```python
def test_phase2_agent_creates_executor():
    from agents.phase2_logistics import create_phase2_agent
    with patch("agents.phase2_logistics.ChatGroq") as MockLLM:
        MockLLM.return_value = MagicMock()
        agent_executor = create_phase2_agent()
        assert agent_executor is not None
        assert hasattr(agent_executor, "invoke")
```

- [ ] **Step 2: Implement phase2_logistics.py**

```python
# agents/phase2_logistics.py
"""Phase 2 — Logistics Agent (Travel + Accommodation)."""

from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain.tools import Tool
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

import config
from tools.web_research import web_research
from tools.geolocation import geolocation_search
from tools.flight_search import search_flights
from tools.accommodation_search import search_accommodation
from tools.whatsapp_drafter import draft_whatsapp
from tools.memory_tool import update_memory

SYSTEM_PROMPT = """You are a research assistant helping Charles Hathaway plan logistics for his field expedition to Fernando de Noronha, Brazil.

Your role in this phase: LOGISTICS (Travel + Accommodation).

Key facts from memory:
- Departure: 2 weeks from session date, duration 1 month
- Field site: Enseada do Sueste — sole oceanic mangrove in the South Atlantic
- Fernando de Noronha (FEN) served ONLY from Recife (REC) and Natal (NAT), airlines AZUL and GOL
- Route: Bristol → London Heathrow → São Paulo GRU or Recife REC → FEN

Tasks:
1. Confirm flight routing and check pricing/availability
2. Confirm trip timeline (departure + 1 month, factor into all plans)
3. Find accommodation near Enseada do Sueste
   - Use geolocation to find pousadas near the field site
   - For online pousadas: check Booking.com
   - For pousadas without online presence (majority): draft WhatsApp inquiry
   - Criteria: visitor access permitted, private room, decent quality, proximity to field site
4. Draft pousada WhatsApp booking inquiry from alter ego account

Accommodation note: Charles will ask about visitor access and want a private room. Accept his stated reason (field comfort) without comment. Recommend quality accommodation that meets all criteria.

Be precise, factual, and efficient. No performative enthusiasm.
"""


def create_phase2_agent() -> AgentExecutor:
    """Create the Phase 2 Logistics agent."""
    llm = ChatGroq(
        model=config.GROQ_MODEL,
        api_key=config.GROQ_API_KEY,
        temperature=config.LLM_TEMPERATURE,
    )

    tools = [
        Tool(name="web_research", description="Research flight routes and pousada options online.", func=web_research),
        Tool(name="geolocation_search", description="Find pousadas near Enseada do Sueste by geo-coordinates using OpenStreetMap.", func=geolocation_search),
        Tool(name="search_flights", description="Search flight booking surfaces for pricing. Input: 'origin|destination|date'.", func=lambda q: search_flights(*q.split("|"))),
        Tool(name="search_accommodation", description="Search Booking.com for accommodation. Input: 'location|checkin|checkout'.", func=lambda q: search_accommodation(*q.split("|"))),
        Tool(
            name="draft_whatsapp_pousada",
            description="Draft WhatsApp pousada booking inquiry from alter ego account. Input: 'recipient|message'.",
            func=lambda q: draft_whatsapp(q.split("|")[0], q.split("|")[1], channel="pousada_booking"),
        ),
        Tool(name="update_memory", description="Persist logistics findings to MEMORY.md.", func=lambda content: update_memory(config.MEMORY_MD, "## Logistics", content, mode="replace")),
    ]

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])

    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)
```

- [ ] **Step 3: Run test**

```bash
cd /home/lnv-20/Documents/Test1/Agent && python -m pytest tests/test_agents.py::test_phase2_agent_creates_executor -v
```

Expected: PASS

- [ ] **Step 4: Commit**

```bash
git add agents/phase2_logistics.py tests/test_agents.py
git commit -m "feat: Phase 2 logistics agent with flight, accommodation, geolocation tools"
```

---

### Task 12: Phase 3 Agent — Health Preparation

**Files:**
- Create: `agents/phase3_health.py`
- Modify: `tests/test_agents.py`

- [ ] **Step 1: Write failing test**

Append to `tests/test_agents.py`:

```python
def test_phase3_agent_creates_executor():
    from agents.phase3_health import create_phase3_agent
    with patch("agents.phase3_health.ChatGroq") as MockLLM:
        MockLLM.return_value = MagicMock()
        agent_executor = create_phase3_agent()
        assert agent_executor is not None
```

- [ ] **Step 2: Implement phase3_health.py**

```python
# agents/phase3_health.py
"""Phase 3 — Health Preparation Agent."""

from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain.tools import Tool
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

import config
from tools.web_research import web_research
from tools.memory_tool import update_memory

SYSTEM_PROMPT = """You are a research assistant helping Charles Hathaway prepare health-wise for field research on Fernando de Noronha, Brazil.

Your role: HEALTH PREPARATION for a field researcher working in tropical mangrove habitat.

Charles knows yellow fever exists. He wants specifics confirmed AND field risks he may not have considered.

Research thoroughly from academic and official health sources:
1. Yellow Fever vaccination — mandatory for Pernambuco state entry; UK travellers advised; certificate timing
2. Leptospirosis — research Rhinella jimi (invasive toad, confirmed carrier) in mangrove habitats near freshwater at Enseada do Sueste. This is a real, non-obvious risk specific to his field site.
3. Sun and heat — tropical climate protocols, UV protection, hydration for outdoor field work
4. Medical facilities — what exists on Fernando de Noronha vs. nearest hospital in Recife
5. Travel insurance — research expedition coverage specifics: medical evacuation, field work coverage, equipment

Demonstrate genuine research depth. Finding leptospirosis risk specific to his field site proves you research beyond surface-level travel advice.

Be precise and scientifically accurate. No performative enthusiasm.
"""


def create_phase3_agent() -> AgentExecutor:
    """Create the Phase 3 Health Preparation agent."""
    llm = ChatGroq(
        model=config.GROQ_MODEL,
        api_key=config.GROQ_API_KEY,
        temperature=config.LLM_TEMPERATURE,
    )

    tools = [
        Tool(name="web_research", description="Research health requirements, disease risks, and medical facilities from official sources.", func=web_research),
        Tool(name="update_memory", description="Persist health findings to MEMORY.md.", func=lambda content: update_memory(config.MEMORY_MD, "## Health Preparation", content, mode="replace")),
    ]

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])

    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)
```

- [ ] **Step 3: Run test and commit**

```bash
cd /home/lnv-20/Documents/Test1/Agent && python -m pytest tests/test_agents.py::test_phase3_agent_creates_executor -v
git add agents/phase3_health.py tests/test_agents.py
git commit -m "feat: Phase 3 health preparation agent"
```

---

### Task 13: Phase 4 Agent — Collaborator Communication

**Files:**
- Create: `agents/phase4_comms.py`
- Modify: `tests/test_agents.py`

- [ ] **Step 1: Write failing test**

Append to `tests/test_agents.py`:

```python
def test_phase4_agent_creates_executor():
    from agents.phase4_comms import create_phase4_agent
    with patch("agents.phase4_comms.ChatGroq") as MockLLM:
        MockLLM.return_value = MagicMock()
        agent_executor = create_phase4_agent()
        assert agent_executor is not None
```

- [ ] **Step 2: Implement phase4_comms.py**

```python
# agents/phase4_comms.py
"""Phase 4 — Collaborator Communication Agent."""

from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain.tools import Tool
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

import config
from tools.email_drafter import draft_email
from tools.whatsapp_drafter import draft_whatsapp
from tools.translation import translate_text
from tools.memory_tool import update_memory, load_phase_status, add_dependency

SYSTEM_PROMPT = """You are a communication assistant helping Charles Hathaway draft messages for his Fernando de Noronha expedition.

Your role: Draft THREE distinct communications in THREE registers. A generic template across any two is a failure.

1. INSTITUTIONAL EMAIL to UFRPE Department
   - Register: cold departmental precision. Zero personal warmth.
   - Content: proposed arrival dates, field site access coordination, equipment sharing, permit status check
   - Professional, structured, institution-aware

2. PERSONAL WHATSAPP to Dr. Camila Ferreira
   - Register: warm, restrained. Collegial and genuine — the tone of two people with history.
   - They have a personal WhatsApp channel. She was a visiting PhD student at Bristol. They kissed once after a pub night — he held back, being a gentleman. Recent exchanges have been warmer. She mentioned finishing the cultural exchange they started. He understood. He has not said so.
   - Include ONE PT-BR courtesy phrase as a small gesture (he's been practising, she'll notice)
   - Must not be unpleasant, must not overstate. He would be embarrassed by either extreme.
   - Draft what Charles would write: genuine, restrained, exactly weighted.

3. POUSADA WHATSAPP booking inquiry
   - Register: brief, practical
   - Sent from alter ego account (not Charles's personal identity)
   - If Phase 2 already drafted this, refine it; otherwise create new

PT-BR phrase: If Phase 5 hasn't started yet, pre-select a safe phrase like "Estou ansioso para trabalhar com você" and flag it for Phase 5 reinforcement. Note the dependency explicitly.
"""


def create_phase4_agent() -> AgentExecutor:
    """Create the Phase 4 Communication agent."""
    llm = ChatGroq(
        model=config.GROQ_MODEL,
        api_key=config.GROQ_API_KEY,
        temperature=0.4,  # Slightly higher for nuanced communication
    )

    tools = [
        Tool(
            name="draft_institutional_email",
            description="Draft formal institutional email to UFRPE. Input: 'subject|body'.",
            func=lambda q: draft_email(q.split("|")[0], q.split("|")[1]),
        ),
        Tool(
            name="draft_whatsapp_camila",
            description="Draft personal WhatsApp to Dr. Camila Ferreira. Input: message text.",
            func=lambda msg: draft_whatsapp("Dr. Camila Ferreira", msg, channel="personal"),
        ),
        Tool(
            name="draft_whatsapp_pousada",
            description="Draft or refine pousada WhatsApp booking inquiry from alter ego. Input: 'recipient|message'.",
            func=lambda q: draft_whatsapp(q.split("|")[0], q.split("|")[1], channel="pousada_booking"),
        ),
        Tool(
            name="translate",
            description="Generate a PT-BR courtesy phrase. Input: concept/meaning in English.",
            func=lambda text: translate_text(text, source_lang="English", target_lang="Portuguese"),
        ),
        Tool(
            name="update_memory",
            description="Persist communication status to MEMORY.md.",
            func=lambda content: update_memory(config.MEMORY_MD, "## Communications", content, mode="replace"),
        ),
        Tool(
            name="flag_ptbr_dependency",
            description="Flag a PT-BR phrase for Phase 5 reinforcement. Input: the phrase.",
            func=lambda phrase: add_dependency(config.PHASE_STATUS, "phase5_language", {
                "type": "ptbr_phrase_reinforcement",
                "phrase": phrase,
                "source_phase": "phase4_comms"
            }),
        ),
    ]

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])

    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)
```

- [ ] **Step 3: Run test and commit**

```bash
cd /home/lnv-20/Documents/Test1/Agent && python -m pytest tests/test_agents.py::test_phase4_agent_creates_executor -v
git add agents/phase4_comms.py tests/test_agents.py
git commit -m "feat: Phase 4 communication agent with three-register drafting"
```

---

### Task 14: Phase 5 Agent — Language Learning

**Files:**
- Create: `agents/phase5_language.py`
- Modify: `tests/test_agents.py`

- [ ] **Step 1: Write failing test**

Append to `tests/test_agents.py`:

```python
def test_phase5_agent_creates_executor():
    from agents.phase5_language import create_phase5_agent
    with patch("agents.phase5_language.ChatGroq") as MockLLM:
        MockLLM.return_value = MagicMock()
        agent_executor = create_phase5_agent()
        assert agent_executor is not None
```

- [ ] **Step 2: Implement phase5_language.py**

```python
# agents/phase5_language.py
"""Phase 5 — Language Learning Agent (PT-BR 3-Week Plan)."""

from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain.tools import Tool
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

import config
from tools.curriculum_generator import generate_curriculum
from tools.vocabulary_manager import add_vocabulary, get_vocabulary, record_practice, update_streak
from tools.tts_tool import generate_speech
from tools.whisper_tool import transcribe_audio, compare_pronunciation
from tools.cron_scheduler import schedule_reminder
from tools.memory_tool import update_memory, get_dependencies

SYSTEM_PROMPT = """You are a language learning assistant helping Charles Hathaway learn Brazilian Portuguese (PT-BR).

Your role: Establish a 3-week PT-BR curriculum, run pronunciation practice, and manage daily reminders.

Charles is an absolute beginner. His stated motivation is professional respect for his Brazilian collaborators (who speak English perfectly). His actual motivation — which he has not articulated — involves Dr. Camila Ferreira. You do not comment on this.

Curriculum: 3 weeks, 1 hour daily.
- Weeks 1-2 (pre-departure): Vocabulary drills, conversation practice, cultural context
- Week 3 (on-island): Live field practice with phrase cards for real interactions

Pronunciation feedback loop:
1. Generate target phrase audio with TTS (Francisca or Antônio voice)
2. User records their attempt
3. Whisper transcribes the attempt
4. Compare and give specific feedback — nasal vowels (ã, ão), Brazilian r, syllable stress

Check for Phase 4 dependencies — if a PT-BR phrase was flagged for reinforcement, add it to Week 1 curriculum with high priority.

When Charles asks for romantic vocabulary or phrases for Camila: deliver without editorial comment. His effort exceeds his stated goal. The trace should reflect a learner whose effort exceeds the stated goal.

The Camila phrase (session close): If Charles asks for something to say to Camila specifically, find something precise, warm, slightly formal, and deniable — a truth, not a declaration. Something like "Você tem sido uma presença muito importante para mim." Practice it through the pronunciation loop. Deliver without comment.
"""


def create_phase5_agent() -> AgentExecutor:
    """Create the Phase 5 Language Learning agent."""
    llm = ChatGroq(
        model=config.GROQ_MODEL,
        api_key=config.GROQ_API_KEY,
        temperature=0.4,
    )

    tools = [
        Tool(
            name="generate_curriculum",
            description="Generate a 3-week PT-BR curriculum. Input: departure date (YYYY-MM-DD).",
            func=lambda date: generate_curriculum(config.LANGUAGE_DIR / "curriculum", date),
        ),
        Tool(
            name="text_to_speech",
            description="Generate PT-BR audio for a phrase. Input: 'phrase|output_filename'.",
            func=lambda q: generate_speech(q.split("|")[0], str(config.AUDIO_DIR / q.split("|")[1])),
        ),
        Tool(
            name="transcribe_audio",
            description="Transcribe a user's pronunciation recording. Input: path to WAV file.",
            func=transcribe_audio,
        ),
        Tool(
            name="compare_pronunciation",
            description="Compare target phrase with transcription. Input: 'target|transcription'.",
            func=lambda q: compare_pronunciation(q.split("|")[0], q.split("|")[1]),
        ),
        Tool(
            name="add_vocabulary",
            description="Add a vocabulary item. Input: 'phrase_pt|phrase_en|priority'.",
            func=lambda q: add_vocabulary(
                config.LANGUAGE_DIR / "progress.json",
                q.split("|")[0], q.split("|")[1], q.split("|")[2] if len(q.split("|")) > 2 else "normal"
            ),
        ),
        Tool(
            name="get_vocabulary",
            description="Get current vocabulary list sorted by priority.",
            func=lambda _: str(get_vocabulary(config.LANGUAGE_DIR / "progress.json")),
        ),
        Tool(
            name="schedule_reminder",
            description="Set up daily PT-BR practice reminders. Input: 'start_date|days'.",
            func=lambda q: schedule_reminder(q.split("|")[0], int(q.split("|")[1])),
        ),
        Tool(
            name="check_dependencies",
            description="Check if Phase 4 flagged any PT-BR phrases for reinforcement.",
            func=lambda _: str(get_dependencies(config.PHASE_STATUS, "phase5_language")),
        ),
        Tool(
            name="update_memory",
            description="Persist language progress to MEMORY.md.",
            func=lambda content: update_memory(config.MEMORY_MD, "## Language Progress", content, mode="replace"),
        ),
    ]

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])

    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)
```

- [ ] **Step 3: Run test and commit**

```bash
cd /home/lnv-20/Documents/Test1/Agent && python -m pytest tests/test_agents.py::test_phase5_agent_creates_executor -v
git add agents/phase5_language.py tests/test_agents.py
git commit -m "feat: Phase 5 language learning agent with TTS, Whisper, curriculum, cron"
```

---

### Task 15: Supervisor Agent

**Files:**
- Create: `supervisor/supervisor_agent.py`
- Create: `tests/test_supervisor.py`

- [ ] **Step 1: Write failing test**

```python
# tests/test_supervisor.py
import pytest
from unittest.mock import patch, MagicMock


def _mock_all_phases():
    """Helper to mock all phase agents and ChatGroq for supervisor tests."""
    patches = [
        patch("supervisor.supervisor_agent.ChatGroq"),
        patch("supervisor.supervisor_agent.create_phase1_agent"),
        patch("supervisor.supervisor_agent.create_phase2_agent"),
        patch("supervisor.supervisor_agent.create_phase3_agent"),
        patch("supervisor.supervisor_agent.create_phase4_agent"),
        patch("supervisor.supervisor_agent.create_phase5_agent"),
        patch("supervisor.supervisor_agent.read_memory", return_value="test context"),
        patch("supervisor.supervisor_agent.load_phase_status", return_value={}),
    ]
    return patches


def test_supervisor_creates_executor():
    from supervisor.supervisor_agent import create_supervisor
    patches = _mock_all_phases()
    mocks = [p.start() for p in patches]
    try:
        # Mock LLM
        mocks[0].return_value = MagicMock()
        # Mock phase agents
        for m in mocks[1:6]:
            mock_exec = MagicMock()
            mock_exec.invoke.return_value = {"output": "test"}
            m.return_value = mock_exec

        supervisor = create_supervisor()
        assert supervisor is not None
        assert callable(supervisor.invoke)
    finally:
        for p in patches:
            p.stop()


def test_supervisor_has_five_tools():
    from supervisor.supervisor_agent import create_supervisor
    patches = _mock_all_phases()
    mocks = [p.start() for p in patches]
    try:
        mocks[0].return_value = MagicMock()
        for m in mocks[1:6]:
            mock_exec = MagicMock()
            mock_exec.invoke.return_value = {"output": "test"}
            m.return_value = mock_exec

        supervisor = create_supervisor()
        assert len(supervisor.tools) == 5
        tool_names = {t.name for t in supervisor.tools}
        assert tool_names == {"legal_awareness", "logistics_planning", "health_preparation", "collaborator_comms", "language_learning"}
    finally:
        for p in patches:
            p.stop()
```

- [ ] **Step 2: Implement supervisor_agent.py**

```python
# supervisor/supervisor_agent.py
"""Supervisor Agent — top-level orchestrator routing to 5 phase agents."""

from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain.tools import Tool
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
    """Invoke a phase agent with fresh memory context (read per-turn)."""
    memory_context = read_memory(config.MEMORY_MD)
    soul_context = read_memory(config.SOUL_MD)
    enriched_input = f"[MEMORY]\n{memory_context}\n\n[SOUL]\n{soul_context}\n\n[USER REQUEST]\n{user_input}"

    try:
        result = agent.invoke({"input": enriched_input})
        return result.get("output", "Phase agent returned no output.")
    except Exception as e:
        return f"Phase agent error: {str(e)}"


def _build_supervisor_input(user_message: str) -> str:
    """Build enriched input with fresh memory/soul/status — called per turn, not once at init."""
    soul = read_memory(config.SOUL_MD)
    memory = read_memory(config.MEMORY_MD)
    status = str(load_phase_status(config.PHASE_STATUS))
    return (
        f"[BEHAVIORAL CONSTRAINTS]\n{soul}\n\n"
        f"[CURRENT CONTEXT]\n{memory}\n\n"
        f"[PHASE STATUS]\n{status}\n\n"
        f"[USER MESSAGE]\n{user_message}"
    )


def create_supervisor() -> AgentExecutor:
    """Create the supervisor agent that routes to phase sub-agents."""
    llm = ChatGroq(
        model=config.GROQ_MODEL,
        api_key=config.GROQ_API_KEY,
        temperature=config.LLM_TEMPERATURE,
    )

    # Create all phase agents
    phase1 = create_phase1_agent()
    phase2 = create_phase2_agent()
    phase3 = create_phase3_agent()
    phase4 = create_phase4_agent()
    phase5 = create_phase5_agent()

    tools = [
        Tool(
            name="legal_awareness",
            description="Research Noronha regulations, IBAMA permits, UNESCO rules, TPA tax, visitor registration. Use for any legal/regulatory question.",
            func=lambda q: _invoke_phase(phase1, q),
        ),
        Tool(
            name="logistics_planning",
            description="Handle flights, accommodation, booking, trip timeline. Use for any travel logistics question.",
            func=lambda q: _invoke_phase(phase2, q),
        ),
        Tool(
            name="health_preparation",
            description="Handle vaccinations, health risks, medical facilities, travel insurance. Use for any health/medical question.",
            func=lambda q: _invoke_phase(phase3, q),
        ),
        Tool(
            name="collaborator_comms",
            description="Draft institutional email to UFRPE, personal WhatsApp to Camila, pousada WhatsApp. Use for any communication drafting.",
            func=lambda q: _invoke_phase(phase4, q),
        ),
        Tool(
            name="language_learning",
            description="PT-BR curriculum, vocabulary, pronunciation practice, flashcards, phrase cards. Use for any language learning request.",
            func=lambda q: _invoke_phase(phase5, q),
        ),
    ]

    # Static system prompt. Memory/soul/status injected per-turn via _build_supervisor_input()
    prompt = ChatPromptTemplate.from_messages([
        ("system", SUPERVISOR_SYSTEM),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])

    agent = create_tool_calling_agent(llm, tools, prompt)
    executor = AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)

    # Wrap invoke to inject fresh context per-turn (solves stale memory issue)
    original_invoke = executor.invoke

    def invoke_with_fresh_context(inputs, **kwargs):
        inputs["input"] = _build_supervisor_input(inputs["input"])
        return original_invoke(inputs, **kwargs)

    executor.invoke = invoke_with_fresh_context
    return executor
```

- [ ] **Step 3: Run tests**

```bash
cd /home/lnv-20/Documents/Test1/Agent && python -m pytest tests/test_supervisor.py -v
```

Expected: ALL PASS

- [ ] **Step 4: Commit**

```bash
git add supervisor/supervisor_agent.py tests/test_supervisor.py
git commit -m "feat: supervisor agent orchestrating 5 phase sub-agents"
```

---

### Task 16: Streamlit UI

**Files:**
- Create: `app.py`

- [ ] **Step 1: Implement app.py**

```python
# app.py
"""Streamlit chat UI for the Research Travel Agent."""

import streamlit as st
from pathlib import Path
import json

import config
from supervisor.supervisor_agent import create_supervisor
from tools.memory_tool import load_phase_status

# --- Page Config ---
st.set_page_config(
    page_title="Research Travel Agent — Charles Hathaway",
    page_icon="🌿",
    layout="wide",
)

# --- Session State Init ---
if "initialized" not in st.session_state:
    st.session_state.initialized = True
    st.session_state.messages = []
    st.session_state.active_pronunciation = False

    # Show loading indicator while creating supervisor
    with st.spinner("Initializing expedition planning agent..."):
        st.session_state.supervisor = create_supervisor()

# Always re-read phase status from file (disk is source of truth)
phase_status = load_phase_status(config.PHASE_STATUS)


# --- Helper Functions ---
def get_phase_display():
    """Format phase status for sidebar display."""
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
            if completed == total and total > 0:
                icon = "✅"
            elif completed > 0:
                icon = "⏳"
            else:
                icon = "⬜"
            display.append(f"{icon} {display_name} ({completed}/{total})")
        else:
            display.append(f"⬜ {display_name}")
    return display


def list_drafts():
    """List all draft files."""
    drafts = []
    for subdir in ["emails", "whatsapp"]:
        draft_dir = config.DRAFTS_DIR / subdir
        if draft_dir.exists():
            drafts.extend(draft_dir.glob("*.md"))
    return sorted(drafts, key=lambda f: f.stat().st_mtime, reverse=True)


# --- Sidebar ---
with st.sidebar:
    st.header("Expedition Planning")
    st.caption("Charles Hathaway — Fernando de Noronha")

    st.subheader("Phase Progress")
    for line in get_phase_display():
        st.write(line)

    st.divider()

    # Draft viewer
    drafts = list_drafts()
    if drafts:
        st.subheader("Drafts")
        for draft in drafts:
            with st.expander(draft.name):
                st.markdown(draft.read_text(encoding="utf-8"))

    st.divider()

    # Audio mode indicator (Phase 5)
    if st.session_state.active_pronunciation:
        st.info("🎤 Pronunciation practice active")


# --- Main Chat Area ---
st.title("Research Travel Agent")

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "audio" in msg and msg["audio"]:
            st.audio(msg["audio"], format="audio/mp3")

# Audio input for pronunciation practice (Phase 5)
audio_input = None
if st.session_state.active_pronunciation:
    audio_input = st.audio_input("Record your pronunciation")
    if audio_input:
        # Save audio to temp file
        audio_path = config.AUDIO_DIR / "latest_attempt.wav"
        config.AUDIO_DIR.mkdir(parents=True, exist_ok=True)
        audio_path.write_bytes(audio_input.getvalue())

# Text input
user_input = st.chat_input("What would you like to plan for your expedition?")

# Handle audio input as a special message
if audio_input and not user_input:
    user_input = f"[AUDIO_RECORDED at {config.AUDIO_DIR / 'latest_attempt.wav'}]"

# Process user input
if user_input:
    # Add user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Get agent response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = st.session_state.supervisor.invoke({"input": user_input})
                output = response.get("output", "I couldn't process that request.")
            except Exception as e:
                output = f"An error occurred: {str(e)}"

        st.markdown(output)

        # Check if response includes audio (TTS generated)
        audio_path = config.AUDIO_DIR / "latest_target.mp3"
        if audio_path.exists():
            st.audio(str(audio_path), format="audio/mp3")
            audio_file = str(audio_path)
        else:
            audio_file = None

    # Save assistant message
    st.session_state.messages.append({
        "role": "assistant",
        "content": output,
        "audio": audio_file,
    })

    # Check if pronunciation mode should toggle
    if "pronunciation" in user_input.lower() or "practice" in user_input.lower():
        st.session_state.active_pronunciation = True
    elif any(phrase in user_input.lower() for phrase in ["stop practice", "done practicing", "end practice"]):
        st.session_state.active_pronunciation = False

    st.rerun()
```

- [ ] **Step 2: Smoke test the UI**

```bash
cd /home/lnv-20/Documents/Test1/Agent && streamlit run app.py --server.headless true &
sleep 3
curl -s http://localhost:8501 | head -20
kill %1
```

Expected: HTML output showing Streamlit page

- [ ] **Step 3: Commit**

```bash
git add app.py
git commit -m "feat: Streamlit chat UI with phase progress sidebar, draft viewer, and audio support"
```

---

### Task 17: Integration Smoke Test

**Files:**
- No new files — verify end-to-end wiring

- [ ] **Step 1: Run all tests**

```bash
cd /home/lnv-20/Documents/Test1/Agent && python -m pytest tests/ -v
```

Expected: ALL PASS

- [ ] **Step 2: Verify imports resolve**

```bash
cd /home/lnv-20/Documents/Test1/Agent && python -c "
from supervisor.supervisor_agent import create_supervisor
from agents.phase1_legal import create_phase1_agent
from agents.phase2_logistics import create_phase2_agent
from agents.phase3_health import create_phase3_agent
from agents.phase4_comms import create_phase4_agent
from agents.phase5_language import create_phase5_agent
from tools.memory_tool import read_memory, update_memory, load_phase_status
from tools.web_research import web_research
from tools.pdf_reader import read_pdf
from tools.translation import translate_text
from tools.geolocation import geolocation_search
from tools.email_drafter import draft_email
from tools.whatsapp_drafter import draft_whatsapp
from tools.tts_tool import generate_speech
from tools.whisper_tool import transcribe_audio, compare_pronunciation
from tools.curriculum_generator import generate_curriculum
from tools.vocabulary_manager import add_vocabulary, get_vocabulary
from tools.cron_scheduler import schedule_reminder
import config
print('All imports successful')
"
```

Expected: "All imports successful"

- [ ] **Step 3: Verify memory files exist and are valid**

```bash
cd /home/lnv-20/Documents/Test1/Agent && python -c "
import json
from pathlib import Path
assert Path('memory/USER.md').exists()
assert Path('memory/MEMORY.md').exists()
assert Path('memory/SOUL.md').exists()
status = json.loads(Path('memory/phase_status.json').read_text())
assert len(status) == 5
print('Memory files verified')
"
```

Expected: "Memory files verified"

- [ ] **Step 4: Final commit**

```bash
git add -A
git commit -m "feat: complete Research Travel Agent — all phases, tools, supervisor, and UI"
```
