"""Vocabulary manager with spaced repetition tracking."""

import json
from pathlib import Path
from datetime import datetime


def add_vocabulary(progress_file: Path, phrase_pt: str, phrase_en: str, priority: str = "normal") -> str:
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
    progress_file = Path(progress_file)
    data = json.loads(progress_file.read_text())
    vocab = data.get("vocabulary_learned", [])
    return sorted(vocab, key=lambda v: 0 if v.get("priority") == "high" else 1)


def record_practice(progress_file: Path, phrase_pt: str, correct: bool) -> str:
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
    progress_file = Path(progress_file)
    data = json.loads(progress_file.read_text())
    data["streak"] += 1
    progress_file.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    return f"Streak updated to {data['streak']} days"
