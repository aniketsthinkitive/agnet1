"""Web research tool using LangChain WebBaseLoader."""

from langchain_community.document_loaders import WebBaseLoader


def web_research(url: str) -> str:
    try:
        loader = WebBaseLoader(url)
        docs = loader.load()
        if not docs:
            return f"No content found at {url}"
        content = "\n\n".join(doc.page_content for doc in docs)
        if len(content) > 15000:
            content = content[:15000] + "\n\n[Content truncated — first 15000 characters shown]"
        return content
    except Exception as e:
        return f"Error fetching {url}: {str(e)}"
