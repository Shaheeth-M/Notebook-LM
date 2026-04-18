from tavily import TavilyClient
import os

def web_search(query):
    client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

    result = client.search(query=query, max_results=3)

    content = ""
    for r in result["results"]:
        content += f"{r['title']}\n{r['content']}\n\n"

    return content