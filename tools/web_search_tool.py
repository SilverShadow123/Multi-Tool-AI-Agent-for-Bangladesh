from langchain_core.tools import tool


@tool
def WebSearchTool(query: str) -> str:
    """
    Search the internet using DuckDuckGo for general knowledge questions.

    Use this tool for questions that are NOT about specific data in the
    Bangladesh databases. Examples:
    - "What is the healthcare policy of Bangladesh?"
    - "What is the role of DGHS in Bangladesh?"
    - "History of education in Bangladesh"
    - "What is the national food of Bangladesh?"
    - General definitions, policies, history, and cultural context.

    Do NOT use this for counting hospitals, finding restaurants, or listing
    institutions — use the dedicated DB tools for those.

    The input should be a search query string.
    """
    try:
        from ddgs import DDGS

        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=4))

        if not results:
            return f"No web results found for: {query}"

        lines = [f"Web search results for '{query}':\n"]
        for i, r in enumerate(results, 1):
            lines.append(f"{i}. {r['title']}")
            lines.append(f"   {r['body']}")
            lines.append(f"   Source: {r['href']}\n")

        return "\n".join(lines)

    except Exception as e:
        return f"Web search failed: {e}"
