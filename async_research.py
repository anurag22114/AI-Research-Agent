# async_research.py

import asyncio
from typing import List, Dict, Any

from tavily import TavilyClient

from observability import observe



class AsyncResearcher:

    def __init__(
        self,
        api_key: str,
        max_results: int = 5,
    ):

        self.client = TavilyClient(
            api_key=api_key
        )

        self.max_results = max_results

    # -----------------------------------------------------
    # Single search
    # -----------------------------------------------------

    async def search(
        self,
        query: str,
    ) -> Dict[str, Any]:

        loop = asyncio.get_running_loop()

        result = await loop.run_in_executor(
            None,
            lambda: self.client.search(
                query=query,
                max_results=self.max_results,
            ),
        )

        return result

    # -----------------------------------------------------
    # Parallel search
    # -----------------------------------------------------

    @observe
    async def search_multiple(
        self,
        queries: List[str],
    ):

        tasks = []

        for query in queries:

            task = self.search(query)

            tasks.append(task)

        results = await asyncio.gather(
            *tasks,
            return_exceptions=True,
        )

        successful_results = []

        for query, result in zip(
            queries,
            results,
        ):

            if isinstance(
                result,
                Exception,
            ):

                successful_results.append(
                    {
                        "query": query,
                        "error": str(result),
                    }
                )

            else:

                successful_results.append(
                    {
                        "query": query,
                        "result": result,
                    }
                )

        return successful_results