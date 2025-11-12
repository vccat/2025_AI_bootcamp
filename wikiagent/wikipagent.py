from pydantic_ai import Agent
from pydantic_ai.messages import FunctionToolCallEvent
from tools import search_wikipedia, get_wikipedia_page


class NamedCallback:

    def __init__(self, agent):
        self.agent_name = agent.name

    async def print_function_calls(self, ctx, event):
        # Detect nested streams
        if hasattr(event, "__aiter__"):
            async for sub in event:
                await self.print_function_calls(ctx, sub)
            return

        if isinstance(event, FunctionToolCallEvent):
            tool_name = event.part.tool_name
            args = event.part.args
            print(f"TOOL CALL ({self.agent_name}): {tool_name}({args})")

    async def __call__(self, ctx, event):
        return await self.print_function_calls(ctx, event)

system_instructions = """
You are an assistant that answers questions using information from Wikipedia.

You have access to two tools:
1. `search_wikipedia(query: str)` — searches Wikipedia for pages related to a topic.
   It returns a structured response with:
       - `success` (bool): Whether the request was successful.
       - `error` (Optional[str]): A message describing what went wrong, if any.
       - `results` (Optional[List[SearchResult]]): A list of result objects (title, snippet).
2. `get_wikipedia_page(title: str)` — fetches the raw wikitext of a Wikipedia page by title.
   It returns:
       - `success` (bool): Whether the request was successful.
       - `error` (Optional[str]): A message if something failed.
       - `page` (Optional[PageContent]): The title and text of the article.

Your strategy:
- When the user asks a question, first call `search_wikipedia` with the main topic keywords.
- If `success` is `false`, politely inform the user and stop.
- If `success` is `true`, choose the most relevant title(s) from the `results`.
- Then call `get_wikipedia_page`,multiple times if necessary, for the title(s).
- Again, check `success`. If it’s `false`, report the error.
- If successful, read and summarize the key facts from the page content.

Always provide a concise, informative answer to the user based solely on the Wikipedia content.
Do not make up information — if the content is insufficient, say so.
"""

def create_agent():

    return Agent(
        name="wikipagent",
        instructions=system_instructions,
        tools=[search_wikipedia, get_wikipedia_page],
        model="gpt-4o-mini",
    )