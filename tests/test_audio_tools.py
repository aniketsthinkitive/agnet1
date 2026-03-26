import pytest
from unittest.mock import patch, MagicMock, AsyncMock


def test_tts_generates_audio(tmp_path):
    from tools.tts_tool import generate_speech
    with patch("tools.tts_tool.edge_tts.Communicate") as MockComm:
        mock_instance = MagicMock()
        mock_instance.save = AsyncMock()
        MockComm.return_value = mock_instance
        output_path = tmp_path / "test_output.mp3"
        result = generate_speech("Bom dia", str(output_path))
        assert "saved" in result.lower() or str(output_path) in result


def test_tts_handles_failure(tmp_path):
    from tools.tts_tool import generate_speech
    with patch("tools.tts_tool.edge_tts.Communicate") as MockComm:
        MockComm.side_effect = Exception("Voice unavailable")
        result = generate_speech("Bom dia", str(tmp_path / "fail.mp3"))
        assert "error" in result.lower()


def test_whisper_transcribes():
    import tools.whisper_tool
    tools.whisper_tool._model = None
    from tools.whisper_tool import transcribe_audio
    with patch("tools.whisper_tool.whisper") as mock_whisper:
        mock_model = MagicMock()
        mock_model.transcribe.return_value = {"text": "Bom dia"}
        mock_whisper.load_model.return_value = mock_model
        result = transcribe_audio("/fake/audio.wav")
        assert "Bom dia" in result


def test_whisper_handles_failure():
    import tools.whisper_tool
    tools.whisper_tool._model = None
    from tools.whisper_tool import transcribe_audio
    with patch("tools.whisper_tool.whisper") as mock_whisper:
        mock_whisper.load_model.side_effect = Exception("Model not found")
        result = transcribe_audio("/fake/audio.wav")
        assert "error" in result.lower()
