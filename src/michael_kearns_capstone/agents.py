"""Specialized LangChain agents sharing the configured chat model."""
from langchain.agents import create_agent
from .prompts import COMPETITOR_PROMPT, REPORT_PROMPT, RESEARCH_PROMPT
from .tools import build_research_tool


def create_research_agent(model):
    return create_agent(
        model=model,
        tools=[build_research_tool()],
        system_prompt=RESEARCH_PROMPT,
    )


def create_competitor_agent(model):
    return create_agent(
        model=model,
        tools=[build_research_tool()],
        system_prompt=COMPETITOR_PROMPT,
    )


def create_report_agent(model):
    return create_agent(
        model=model,
        tools=[],
        system_prompt=REPORT_PROMPT,
    )
