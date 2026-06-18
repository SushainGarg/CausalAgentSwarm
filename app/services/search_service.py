import httpx
from app.core.config import settings

async def search_web(queries: list[str]) -> str:
    """Fires targeted search queries concurrently via Tavily and structures the output context."""
    if not settings.TAVILY_API_KEY:
        return "Extraction canceled: TAVILY_API_KEY configuration variable missing."

    combined_results = []
    
    # Open an async context manager to cycle requests safely
    async with httpx.AsyncClient() as client:
        for query in queries:
            try:
                response = await client.post(
                    "https://api.tavily.com/search",
                    json={
                        "api_key": settings.TAVILY_API_KEY,
                        "query": query,
                        "search_depth": "basic",
                        "max_results": 3
                    },
                    timeout=10.0
                )
                if response.status_code == 200:
                    data = response.json()
                    results = data.get("results", [])
                    # Extract snippets and format them into readable layout lists for the LLM
                    context = "\n".join([f"- {r.get('title', 'No Title')}: {r.get('content', '')}" for r in results])
                    combined_results.append(f"Query Target: '{query}'\nExtracted Records:\n{context}")
                else:
                    combined_results.append(f"Query '{query}' returned upstream error status: {response.status_code}")
            except Exception as e:
                combined_results.append(f"Query execution fail boundary hit for '{query}': {str(e)}")

    return "\n\n".join(combined_results)