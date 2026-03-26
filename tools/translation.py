"""LLM-based Portuguese-to-English translation via Groq."""

from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
import config


def translate_text(text: str, source_lang: str = "Portuguese", target_lang: str = "English") -> str:
    try:
        llm = ChatGroq(
            model=config.GROQ_MODEL,
            api_key=config.GROQ_API_KEY,
            temperature=0.1,
        )
        messages = [
            SystemMessage(content=(
                f"You are a precise translator from {source_lang} to {target_lang}. "
                "Preserve technical terminology, legal structure, and formal register. "
                "This is not a casual translation — maintain the original document's precision."
            )),
            HumanMessage(content=f"Translate the following:\n\n{text}"),
        ]
        response = llm.invoke(messages)
        return response.content
    except Exception as e:
        return f"Translation error: {str(e)}. Original text: {text}"
