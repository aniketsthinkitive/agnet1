"""PDF reader tool using LangChain PyPDFLoader."""

from langchain_community.document_loaders import PyPDFLoader


def read_pdf(filepath: str) -> str:
    try:
        loader = PyPDFLoader(filepath)
        docs = loader.load()
        if not docs:
            return f"No content found in {filepath}"
        content = "\n\n".join(doc.page_content for doc in docs)
        if len(content) > 15000:
            content = content[:15000] + "\n\n[Content truncated]"
        return content
    except Exception as e:
        return f"Error reading PDF {filepath}: {str(e)}"
