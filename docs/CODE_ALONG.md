# Instructor code-along | 60 minutes

| Minutes | Demonstration | Checkpoint |
|---|---|---|
| 0–5 | Review capstone inputs, output, architecture | Explain provider vs. agent vs. tool vs. UI |
| 5–15 | Extract project, open VS Code, `uv sync`, run app | Offline report appears |
| 15–25 | Inspect models.py, tools.py, config.py and `.env.example` | Explain validation and test Groq connection |
| 25–40 | Walk through prompts.py, agents.py and workflow.py | Run live workflow and confirm tool call |
| 40–50 | Walk through app.py and session state | Download report; reject an invalid URL |
| 50–60 | Run unit tests and discuss learner TODOs | Choose a research extension and plan independent work |

## Live coding checkpoints

1. Change the sample product or value proposition in the form, generate another offline report, and identify which pieces of output change. The offline path is plain Python.
2. Inspect `demo_research()` and the `@tool` decorator in `tools.py`. Ask: why should tool data be treated as untrusted?
3. Inspect `get_model()` and change the `GROQ_MODEL` variable only after confirming model availability. Run `uv run python test_connection.py`.
4. Read `create_research_agent()` and `create_report_agent()`. Identify their distinct instructions and available tools. Live mode requires a successful tool call before report generation.
5. In `workflow.py`, trace the user input into the research result and the research result into the writer. Ask learners where a competitor agent or verifier should be inserted.
6. Modify a report prompt, generate a new live report, and compare results using the same inputs. Keep changes small, monitor API costs, and do not enter private customer data.
7. Show the research-stage output and explain why it is not the complete agent event trace. Run `uv run python -m unittest discover -s tests -v`.

## Independent extension boundaries

Do not implement the real research pipeline in the starter code-along. Ask learners to propose a source retrieval strategy, evidence format, verification rule, and specialist role. Have them validate their final report against the actual sources rather than trusting model-generated citations. For production, discuss SSRF, untrusted web content, rate limits, secrets, source provenance, and API cost controls.
