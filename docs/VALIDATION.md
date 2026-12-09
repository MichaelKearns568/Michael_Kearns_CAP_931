# Starter validation notes

## Verified in the preparation environment

- Python 3.13.5: all nine standard-library unit tests passed.
- Python source compiled successfully.
- Offline report generated from the example inputs; saved in `outputs/demo_report.md`.
- Live orchestration tested using mocked agents and a mocked model, including failure when the research agent does not call the tool.
- New Groq configuration test verifies the default model, model override, missing API key and ChatGroq constructor parameters using mocks.

## Not verified in the preparation environment

- Python 3.12 download was blocked by DNS and PyPI access timed out when retrying `uv lock` with installed Python 3.13; the dependency lockfile is not included. Generate it locally with `uv sync`.
- Streamlit and LangChain dependencies were not installed in the preparation environment, so actual browser rendering and agent-library integration have not been executed here.
- No Groq key was provided. No live Groq API request was made. Confirm model availability, billing and tool calling locally.
- The declared dependency ranges are intended for the LangChain 1.x APIs; exact resolved versions will depend on the lock generated on your machine.

## Instructor local acceptance checks

1. `uv sync` completes and generates `uv.lock`.
2. `uv run python -m unittest discover -s tests -v` passes.
3. `uv run streamlit run app.py` opens the six-field form.
4. Offline demo produces a labeled sample report and downloads Markdown.
5. Invalid URL or missing input displays an error, with no API request.
6. After adding credentials, `uv run python test_connection.py` succeeds.
7. Live Groq mode generates a report, shows a successful research tool call, and retains the demonstration warning.
8. `.env` is ignored by Git. No real API key is in the repository.

If a live model fails, verify the model ID in the Groq console, API billing and current LangChain/Groq integration documentation. Keep offline mode available during class.
