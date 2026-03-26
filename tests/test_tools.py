import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock


def test_web_research_returns_string():
    from tools.web_research import web_research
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
