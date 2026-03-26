"""Speech-to-text tool using local openai-whisper."""

try:
    import whisper
except ImportError:
    whisper = None

import config

_model = None


def _get_model():
    global _model
    if _model is None:
        if whisper is None:
            raise ImportError("openai-whisper is not installed")
        _model = whisper.load_model(config.WHISPER_MODEL)
    return _model


def transcribe_audio(audio_path: str) -> str:
    try:
        model = _get_model()
        result = model.transcribe(audio_path, language="pt")
        return result.get("text", "").strip()
    except Exception as e:
        return f"Transcription error: {str(e)}"


def compare_pronunciation(target: str, transcription: str) -> str:
    target_lower = target.lower().strip()
    trans_lower = transcription.lower().strip()
    if target_lower == trans_lower:
        return f"Excellent — perfect match. '{target}' pronounced correctly."
    feedback = [f"Target: '{target}'", f"Heard: '{transcription}'"]
    nasal_chars = ["ã", "õ", "ão", "ões"]
    for char in nasal_chars:
        if char in target_lower and char not in trans_lower:
            feedback.append(f"  - Nasal vowel '{char}' may need work — try producing it from the nose, not the mouth")
    if "rr" in target_lower or target_lower.startswith("r"):
        feedback.append("  - Brazilian 'r' at word start or 'rr' is pronounced like English 'h'")
    if "lh" in target_lower:
        feedback.append("  - 'lh' is pronounced like 'lli' in 'million'")
    if "nh" in target_lower:
        feedback.append("  - 'nh' is pronounced like 'ny' in 'canyon'")
    return "\n".join(feedback)
