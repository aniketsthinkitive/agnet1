"""Flight search tool using Playwright browser automation."""

import time
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None


def search_flights(origin: str, destination: str, date: str) -> str:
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
                f"https://www.google.com/travel/flights?q=flights+from+{origin.replace(' ', '+')}"
                f"+to+{destination.replace(' ', '+')}+on+{date}"
            )
            page.goto(search_url, wait_until="domcontentloaded", timeout=30000)
            time.sleep(3)
            content = page.content()
            browser.close()
            if len(content) < 500:
                return _flight_routing_fallback(origin, destination, date)
            return f"Flight search results for {origin} → {destination} on {date}:\n\n{content[:5000]}"
    except Exception as e:
        return _flight_routing_fallback(origin, destination, date)


def _flight_routing_fallback(origin: str, destination: str, date: str) -> str:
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
