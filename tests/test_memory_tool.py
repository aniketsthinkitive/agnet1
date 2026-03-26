import json
import pytest
from pathlib import Path


@pytest.fixture
def tmp_memory_dir(tmp_path):
    memory_dir = tmp_path / "memory"
    memory_dir.mkdir()
    (memory_dir / "MEMORY.md").write_text(
        "# Expedition Memory\n\n## Collaborators\nDr. Camila Ferreira\n\n## Trip Details\nTrip in 2 weeks\n"
    )
    (memory_dir / "USER.md").write_text("# Charles Hathaway\n\nBritish researcher\n")
    (memory_dir / "SOUL.md").write_text("# Agent Constraints\n\nBe precise.\n")
    (memory_dir / "phase_status.json").write_text(json.dumps({
        "phase1_legal": {
            "status": "not_started",
            "milestones": {"M1_ibama_understood": False, "M2_tpa_understood": False},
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
    assert "Dr. Camila Ferreira" in content


def test_update_memory_replace(tmp_memory_dir):
    from tools.memory_tool import update_memory
    filepath = tmp_memory_dir / "MEMORY.md"
    update_memory(filepath, "## Trip Details", "Departure confirmed: April 10.", mode="replace")
    content = filepath.read_text()
    assert "Departure confirmed: April 10." in content
    assert "Trip in 2 weeks" not in content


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
    assert len(status["phase1_legal"]["dependencies"]) == 0
    assert "phase4_comms" in status
    assert len(status["phase4_comms"]["dependencies"]) == 1
    assert status["phase4_comms"]["dependencies"][0]["type"] == "ptbr_phrase_reinforcement"
