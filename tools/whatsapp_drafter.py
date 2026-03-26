"""WhatsApp message draft tool — writes drafts to files."""

from pathlib import Path
from datetime import datetime


def draft_whatsapp(recipient: str, message: str, channel: str = "personal", output_dir: Path = None) -> str:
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
