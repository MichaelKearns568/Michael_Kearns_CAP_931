"""Sequential orchestration with explicit offline and live execution paths."""
import json
import time
from dataclasses import dataclass

from .models import SalesInputs
from .tools import demo_research

DISCLAIMER = (
    "**CLASSROOM DEMONSTRATION — NOT VERIFIED RESEARCH.** "
    "No live web sources were retrieved. Do not use this report for sales decisions."
)


@dataclass(frozen=True)
class WorkflowResult:
    report: str
    research: str
    mode: str
    model: str
    tool_called: bool


def message_text(message) -> str:
    """Handle text strings and text blocks across LangChain versions."""
    content = message.content
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            block if isinstance(block, str) else block.get("text", "")
            for block in content
            if isinstance(block, str)
            or (isinstance(block, dict) and block.get("type") == "text")
        )
    raise ValueError("Unexpected model response format.")


def _offline_report(inputs: SalesInputs) -> str:
    return f"""# Sales account brief — sample

## Account overview
- Prospect URL (user supplied): {inputs.company_url}
- Product: {inputs.product_name}
- Category: {inputs.product_category}

## Company strategy
Fictional scenario: Example Corporation is exploring cloud modernization and analytics. Actual company strategy is unverified.

## Competitor mentions
Candidate URLs supplied by the user: {', '.join(inputs.competitors)}. No relationships verified.

## Leadership information
Target customer: {inputs.target_customer}. Actual names, roles and statements are unverified.

## Product alignment and strategy
User-provided value proposition: {inputs.value_proposition}

Potential discovery question: Which reporting or automation problems are most important to the prospect? This is a hypothesis, not a verified need. Annual reports and financial filings were not retrieved.

## Sources and limitations
No sources retrieved. Supplied URLs are inputs, not evidence. Replace the fixture with cited public research and verify claims before using the report.
"""


def run_sales_workflow(inputs: SalesInputs, *, mode: str = "demo") -> WorkflowResult:
    if mode == "demo":
        research = demo_research(inputs.company_url)
        return WorkflowResult(
            DISCLAIMER + "\n\n" + _offline_report(inputs),
            research,
            mode,
            "Offline fixture (no LLM)",
            False,
        )
    if mode != "live":
        raise ValueError("Mode must be demo or live.")
    return _live_workflow(inputs)


def _live_workflow(inputs: SalesInputs) -> WorkflowResult:
    from .agents import (
        create_competitor_agent,
        create_report_agent,
        create_research_agent,
    )
    from .config import get_model

    model = get_model()
    input_data = json.dumps(inputs.to_dict(), indent=2)

    research_result = create_research_agent(model).invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "Research this account using the demo tool:\n" + input_data,
                }
            ]
        },
        config={"recursion_limit": 12},
    )
    messages = research_result["messages"]
    tool_called = any(
        getattr(msg, "type", None) == "tool"
        and getattr(msg, "name", None) == "get_company_research"
        and getattr(msg, "status", "success") != "error"
        for msg in messages
    )
    if not tool_called:
        raise RuntimeError(
            "Research agent did not successfully call the demo tool.")

    research = message_text(messages[-1]).strip()
    if not research:
        raise RuntimeError("Research agent returned no text.")

    # Pause between agent calls to stay within free-tier TPM rate limits
    time.sleep(2)

    competitor_result = create_competitor_agent(model).invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": json.dumps(
                        {
                            "sales_inputs": inputs.to_dict(),
                            "fictional_research": research,
                        }
                    ),
                }
            ]
        },
        config={"recursion_limit": 8},
    )
    competitor_messages = competitor_result.get("messages", [])
    competitor_notes = (
        message_text(competitor_messages[-1]
                     ).strip() if competitor_messages else ""
    )

    time.sleep(2)

    report_result = create_report_agent(model).invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": json.dumps(
                        {
                            "sales_inputs": inputs.to_dict(),
                            "fictional_research": research,
                            "competitor_notes": competitor_notes,
                        }
                    ),
                }
            ]
        },
        config={"recursion_limit": 8},
    )
    report = message_text(report_result["messages"][-1]).strip()
    if not report:
        raise RuntimeError("Report agent returned no text.")

    model_name = str(getattr(model, "model_name",
                     getattr(model, "model", "Groq")))
    return WorkflowResult(
        DISCLAIMER + "\n\n" + report,
        research,
        "live",
        model_name,
        True,
    )
