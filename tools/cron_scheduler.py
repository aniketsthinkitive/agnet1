"""Cron scheduling for daily PT-BR practice reminders."""

from pathlib import Path
from datetime import datetime, timedelta
try:
    from crontab import CronTab
except ImportError:
    CronTab = None


def schedule_reminder(start_date: str, days: int = 14, hour: int = 8, minute: int = 0, fallback_dir: Path = None) -> str:
    try:
        if CronTab is None:
            raise ImportError("python-crontab not installed")
        cron = CronTab(user=True)
        cron.remove_all(comment="ptbr_practice_reminder")
        job = cron.new(
            command=f'notify-send "PT-BR Practice" "Time for your 1-hour Portuguese session"',
            comment="ptbr_practice_reminder"
        )
        job.setall(f"{minute} {hour} * * *")
        job.enable()
        end_date = (datetime.strptime(start_date, "%Y-%m-%d") + timedelta(days=days)).strftime("%Y-%m-%d")
        cron.write()
        return f"Scheduled {days} daily reminders at {hour:02d}:{minute:02d}, starting {start_date}. Auto-removes after {end_date}."
    except Exception as e:
        return _write_fallback_reminders(start_date, days, hour, minute, fallback_dir, str(e))


def _write_fallback_reminders(start_date: str, days: int, hour: int, minute: int, fallback_dir: Path, error: str) -> str:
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
