"""Text-to-speech tool using Edge-TTS."""

import asyncio
import nest_asyncio
import edge_tts
import config

nest_asyncio.apply()


def generate_speech(text: str, output_path: str, voice: str = None) -> str:
    if voice is None:
        voice = config.TTS_VOICE_FEMALE
    try:
        communicate = edge_tts.Communicate(text, voice)
        asyncio.run(communicate.save(output_path))
        return f"Audio saved to {output_path}"
    except Exception as e:
        alt_voice = (
            config.TTS_VOICE_MALE
            if voice == config.TTS_VOICE_FEMALE
            else config.TTS_VOICE_FEMALE
        )
        try:
            communicate = edge_tts.Communicate(text, alt_voice)
            asyncio.run(communicate.save(output_path))
            return f"Audio saved to {output_path} (using alternate voice {alt_voice})"
        except Exception as e2:
            return f"TTS error: {str(e)}. Alternate voice also failed: {str(e2)}"
