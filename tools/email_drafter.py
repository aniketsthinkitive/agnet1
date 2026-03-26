"""Email draft tool — writes drafts to files."""

from pathlib import Path
from datetime import datetime


def draft_email(subject: str, body: str, output_dir: Path = None) -> str:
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
