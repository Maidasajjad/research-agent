"""The AI research agent: one CrewAI agent with a free DuckDuckGo search tool."""

import os
from datetime import date

# Turn off CrewAI's usage tracking (must be set before importing crewai)
os.environ["CREWAI_DISABLE_TELEMETRY"] = "true"
os.environ["CREWAI_TRACING_ENABLED"] = "false"

from crewai import LLM, Agent, Crew, Task
from crewai.tools import tool
from ddgs import DDGS

MODEL = "groq/openai/gpt-oss-120b"  # "groq/" tells CrewAI which provider to use
MAX_SEARCHES = 3  # kept small to stay inside Groq's free limits


def run_research(topic: str, api_key: str):
    """Research a topic. Returns (report_text, list_of_sources)."""
    sources = {}  # url -> title, filled in by the search tool
    searches_done = 0

    @tool("web_search")
    def web_search(query: str) -> str:
        """Search the web with DuckDuckGo. Input is a short search query."""
        nonlocal searches_done
        if searches_done >= MAX_SEARCHES:
            return "Search limit reached. Write the final report now."
        searches_done += 1

        # Try DuckDuckGo first. If it is busy, let ddgs pick another free engine
        results, problem = [], "no results"
        for backend in ("duckduckgo", "auto"):
            try:
                results = DDGS().text(query, max_results=4, backend=backend)
                break
            except Exception as error:
                problem = str(error)
        if not results:
            return f"Search failed: {problem}. Try a different query."

        lines = []
        for item in results:
            sources[item["href"]] = item["title"]
            lines.append(f"{item['title']}\n{item['href']}\n{item['body'][:300]}")
        return "\n\n".join(lines)

    llm = LLM(
        model=MODEL,
        api_key=api_key,
        temperature=0.3,
        max_tokens=3000,
        reasoning_effort="low",  # fewer tokens spent on thinking
        num_retries=5,  # retry if Groq says "too many requests"
    )

    researcher = Agent(
        role="Research Analyst",
        goal="Write accurate, clear research reports based on web search results",
        backstory="You are a careful researcher who never invents facts or links.",
        tools=[web_search],
        llm=llm,
        max_iter=6,
        allow_delegation=False,
        verbose=True,  # shows the agent's steps in the Streamlit Cloud logs
    )

    task = Task(
        description=(
            f"Today is {date.today():%d %B %Y}. Research this topic: {topic}\n"
            f"Use the web_search tool (at most {MAX_SEARCHES} searches), "
            "then write the report. Use only facts found in the search results. "
            "If the results are not enough, say so."
        ),
        expected_output=(
            "A Markdown report of 500 to 700 words with these headings: "
            "Title, Summary, Key Findings, Analysis, Conclusion. "
            "Do not add a sources section."
        ),
        agent=researcher,
    )

    result = Crew(agents=[researcher], tasks=[task]).kickoff()

    if not sources:
        raise RuntimeError(
            "The web search returned nothing. Wait a minute and try again."
        )
    return result.raw, sources
