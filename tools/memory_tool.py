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
    filepath = Path(filepath)
    if not filepath.exists():
        filepath.write_text(f"{section}\n{content}\n", encoding="utf-8")
        return f"Created {filepath.name} with section {section}"

    file_content = filepath.read_text(encoding="utf-8")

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
        else:
            replacement = f"{section}\n{content}\n"
        file_content = file_content[: match.start()] + replacement + file_content[match.end() :]
    else:
        file_content = file_content.rstrip() + f"\n\n{section}\n{content}\n"

    filepath.write_text(file_content, encoding="utf-8")
    return f"Updated section {section} in {filepath.name} ({mode})"


def load_phase_status(filepath: Path) -> dict:
    filepath = Path(filepath)
    if not filepath.exists():
        return {}
    return json.loads(filepath.read_text(encoding="utf-8"))


def save_phase_status(filepath: Path, status: dict) -> None:
    filepath = Path(filepath)
    filepath.write_text(json.dumps(status, indent=2), encoding="utf-8")


def update_milestone(filepath: Path, phase: str, milestone: str, value: bool) -> str:
    filepath = Path(filepath)
    status = load_phase_status(filepath)
    if phase not in status:
        return f"Phase {phase} not found"
    status[phase]["milestones"][milestone] = value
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
    filepath = Path(filepath)
    status = load_phase_status(filepath)
    if phase not in status:
        status[phase] = {"status": "not_started", "milestones": {}, "dependencies": []}
    status[phase]["dependencies"].append(dependency)
    save_phase_status(filepath, status)
    return f"Added dependency to {phase}: {dependency.get('type', 'unknown')}"


def get_dependencies(filepath: Path, phase: str) -> list:
    status = load_phase_status(filepath)
    if phase not in status:
        return []
    return status[phase].get("dependencies", [])
