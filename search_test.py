import os

from dotenv import load_dotenv
from langchain_tavily import TavilySearch

load_dotenv()

search_tool = TavilySearch(
    max_results=5
)

result = search_tool.invoke({
    "query": "AI agent trends 2026"
})

print(result)