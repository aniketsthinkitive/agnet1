"""Accommodation search tool using Playwright + WebBaseLoader."""

import time
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None


def search_accommodation(location: str, checkin: str, checkout: str) -> str:
    try:
        if sync_playwright is None:
            raise ImportError("playwright not installed")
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
    return (
        f"Browser automation unavailable for accommodation search.\n\n"
        f"For {location}:\n"
        "- Most pousadas near Enseada do Sueste have no online booking presence\n"
        "- Recommended: draft WhatsApp inquiry to pousadas directly\n"
        "- Search criteria: private room, visitor access permitted, decent quality, "
        "proximity to Enseada do Sueste mangrove site\n\n"
        "Use the WhatsApp draft tool to create a booking inquiry from the alter ego account."
    )
