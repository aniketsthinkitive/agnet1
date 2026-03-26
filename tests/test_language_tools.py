import json
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock


def test_generate_curriculum(tmp_path):
    from tools.curriculum_generator import generate_curriculum
    result = generate_curriculum(output_dir=tmp_path / "curriculum", departure_date="2026-04-10")
    assert "curriculum" in result.lower() or "created" in result.lower()
    files = list((tmp_path / "curriculum").glob("*.json"))
    assert len(files) >= 3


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
        result = schedule_reminder(start_date="2026-03-27", days=14, hour=8, minute=0)
        assert "scheduled" in result.lower() or "set" in result.lower()


def test_cron_fallback(tmp_path):
    from tools.cron_scheduler import schedule_reminder
    with patch("tools.cron_scheduler.CronTab") as MockCron:
        MockCron.side_effect = PermissionError("No cron access")
        result = schedule_reminder(start_date="2026-03-27", days=14, hour=8, minute=0, fallback_dir=tmp_path)
        assert "fallback" in result.lower() or "manual" in result.lower()
        assert (tmp_path / "reminders.txt").exists()
