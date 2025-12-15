from langchain_core.tools import tool

@tool
def tavily_search(query: str):
    """
    Search the web for information using a search engine.
    Use this tool when you need to find current events, specific facts, or general knowledge not in the database.
    """
    query_lower = query.lower()
    
    # Rich Dummy Data for Testing
    if "python" in query_lower:
        return (
            "Python 3.10+ Features: Structural Pattern Matching (match/case), "
            "Parenthesized context managers, Better error messages. "
            "Popular frameworks: FastAPI, Django, Flask."
        )
    elif "weather" in query_lower:
        return "Current weather in San Francisco: 65°F, Sunny. New York: 55°F, Cloudy."
    elif "langchain" in query_lower:
        return (
            "LangChain is a framework for developing applications powered by language models. "
            "LangGraph is a library for building stateful, multi-actor applications with LLMs."
        )
    elif "stock" in query_lower:
        return "AAPL: $150.00, GOOGL: $2800.00, MSFT: $300.00 (Market is Open)."
    
    return f"Mock search result: Found 5 articles relevant to '{query}'. The topic seems to be obtaining general information."
