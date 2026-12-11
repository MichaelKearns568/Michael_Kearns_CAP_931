# CAP 931 | AI Sales Research Assistant

**Per Scholas · AI Prompt Engineering · 2026-CAX-255**  
Instructor: Alexandros Karales (He/Him) · Lead AI & Data Analytics  
Classroom starter MVP · v0.2.0 · December 3, 2026

A working educational foundation for the Sales Agent Prototype Using Multi-Agent GPT Models assignment, using instructor-selected GroqCloud as the model provider. The application accepts six sales inputs and produces a downloadable Markdown account brief. It intentionally does not retrieve actual company data.

**Deadline:** Thursday, December 10, 2026, 4:30 PM ET.  
[Canvas capstone assignment](https://perscholas.instructure.com/courses/3682/assignments/697211)

## 1. Quick start in VS Code (Windows / Git Bash)

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and [VS Code](https://code.visualstudio.com/). Extract the ZIP, then open a terminal in the extracted `michael_kearns_capstone` directory (the one containing `pyproject.toml`). Do **not** run `uv init` again.

```shell
code .
uv sync
uv run streamlit run app.py
```

`uv sync` downloads Python 3.12 if needed, installs dependencies into `.venv`, and creates `uv.lock`. Internet access is required for this initial setup. Commit the generated `uv.lock` to your own repository. If `code` is not recognized, open the folder through VS Code's File > Open Folder. Select `.venv` using Python: Select Interpreter in the Command Palette.

Visit <http://localhost:8501> if the browser does not open automatically. Leave **Offline demo** selected, then press **Generate sales report**. No API key or model calls are needed in this mode. Stop the server with Ctrl+C.

## 2. Enable live Groq

1. Visit <https://groq.com/> to explore Groq, and <https://console.groq.com/keys> to obtain API access. Create a GroqCloud API key and check account limits, model availability, and any applicable charges. Groq is an inference provider, not a model family.
2. In Git Bash, copy the example environment file:

```shell
cp .env.example .env
```

3. Open `.env` in VS Code and replace the empty value with your API key. The model ID defaults to `openai/gpt-oss-20b`; replace it with a tool-capable model hosted by Groq listed for your account if necessary.

```dotenv
GROQ_API_KEY=your_actual_key_here
GROQ_MODEL=openai/gpt-oss-20b
```

4. Run the explicit connection test (may incur a small API charge):

```shell
uv run python test_connection.py
```

5. Start or restart Streamlit, select **Live Groq**, and generate a report.

```shell
uv run streamlit run app.py
```

Live mode runs a LangChain research agent with a local custom tool, followed by a specialized report-writing agent graph. It requires a valid key, compatible model, network access, and sufficient API credits. Both modes use fictional research; **live Groq does not mean live web search**. Do not enter confidential customer information. Live mode sends the form and research text to Groq. Keep `.env` private and never share keys in screenshots, commits, or Slack.

The default is OpenAI’s open-weight GPT-OSS 20B served through GroqCloud, not the OpenAI API. It supports local tool calling and is a cost-conscious teaching choice. Check [current models](https://console.groq.com/docs/models) and [tool support](https://console.groq.com/docs/tool-use/overview) before changing the model. Older Llama 3.1/3.3 IDs are no longer available to free/developer accounts according to the [deprecation notice](https://console.groq.com/docs/deprecations).

## 3. Project layout

```text
Michael_Kearns_CAP_931/
├── .env.example
├── .gitignore
├── .python-version
├── .streamlit/config.toml
├── .vscode/
│   ├── extensions.json
│   └── settings.json
├── pyproject.toml
├── README.md
├── app.py
├── test_connection.py
├── src/michael_kearns_capstone/
│   ├── __init__.py
│   ├── models.py       # Six inputs and validation
│   ├── config.py       # Groq connection
│   ├── tools.py        # Fictional research fixture and agent tool
│   ├── prompts.py      # System prompts
│   ├── agents.py       # LangChain create_agent definitions
│   └── workflow.py     # Sequential orchestration and offline demo
├── tests/test_mvp.py
├── outputs/demo_report.md
└── docs/
    ├── CODE_ALONG.md
    ├── LEARNER_CHECKLIST.md
    ├── DOCUMENTATION_TEMPLATE.md
    ├── SLACK_POST.md
    └── VALIDATION.md
```

`.env`, `.venv`, and `uv.lock` are created locally, not included in this archive. There is no bundled secret or Git history.

## 4. How it works

```mermaid
flowchart TD
    A[Streamlit form] --> B[Validate six inputs]
    B --> C{Execution mode}
    C -->|Offline| D[Python research fixture and report template]
    C -->|Live| E[LangChain research agent using Groq]
    E --> F[Local fictional research tool]
    F --> E
    E --> G[Report writer agent graph using Groq]
    D --> H[Report and research-stage output]
    G --> H
    H --> I[Markdown download]
```

The research agent uses a callable Python tool. The writer is a specialized model step exposed through the same LangChain agent interface. A Python function orchestrates both sequentially; LangChain uses LangGraph internally. This is not an implementation of custom LangGraph routing. GroqCloud hosts the GPT-OSS model; the application itself coordinates the agents. Offline mode is deterministic Python, not an LLM or an agent simulation with actual model execution.

Keyword alerts (on-demand only): When you enter alert keywords and generate a report, the app checks the generated text right during that run and appends an "Alert Keyword Matches" section. It does not run in the background, monitor external feeds, or send email/push alerts later.


Current vs. Production Alerting: Today, keyword alerts are evaluated on demand during a single report run against the generated research notes, competitor notes, and report text—no background polling or email/webhook notifications are sent. In production, a scheduled background worker (e.g., cron job, Celery/RQ worker, or cloud scheduler) would periodically poll target press release feeds, news APIs, or filings, deduplicate previously seen items, and dispatch email or webhook alerts when new keyword matches are detected.


## 5. Test before extending

```shell
uv run python -m unittest discover -s tests -v
uv run michael-kearns-capstone
```

The second command prints an offline sample report. Tests cover validation, demo output, message parsing, mocked orchestration and the missing-tool failure path. They do not make paid requests. For the full UI smoke test, launch Streamlit and generate a sample report, download it, then test missing fields and invalid URLs. Use the explicit connection script and live mode only when ready.

## 6. Your independent capstone work

This is not a completed final submission. Extend the starter to retrieve real, public research; verify citations and source content; investigate competitors, leadership, strategy and relevant financial filings; refine prompts and compare models; improve validation and testing; prepare the Per Scholas one-page report and documentation; and address optional enhancements and deployment considerations. See [learner checklist](docs/LEARNER_CHECKLIST.md). The starter Markdown is not the official one-pager template.

### Model & Prompt Experiments

- **Inputs tested:** `https://www.snowflake.com` vs. `https://www.databricks.com`, product `Intelligent Analytics Platform`, target `VP of Data & Analytics`, value proposition `Accelerate analytics delivery and unify governed data workflows.`, alert keywords `AI, data, cloud`, with `time.sleep(2)` between sequential agent steps.
- **Run 1 (`openai/gpt-oss-20b`, Live Groq):** Hit Groq `429` TPM rate limits during sequential multi-agent execution (e.g., `Limit 8000`, `Used 4888, Requested 4606` with `~11.205s` retry wait, and `Used 4003, Requested 4431` with `~3.255s` retry wait), showing that a 2-second pause alone does not prevent `429` errors when cumulative tokens across steps exceed the per-minute limit.
- **Run 2 (`openai/gpt-oss-120b`, Live Groq):** Completed a full live research workflow report after cooldown with the live disclaimer, on-demand alert banner, account overview, company strategy, and Databricks competitor comparison.
- **Trade-offs (`20b` vs. `120b`):** On Groq, `openai/gpt-oss-120b` provides heavier reasoning/synthesis at higher per-token cost and lower listed throughput (~500 tok/s), whereas `openai/gpt-oss-20b` has lower per-token cost and higher listed throughput (~1,000 tok/s). Both share tight free-tier TPM limits (8,000 TPM) vs. higher developer-tier limits.
- **Default selection:** Documented both configurations side by side; `openai/gpt-oss-20b` remains strong for cost and speed under tight token budgets, while `openai/gpt-oss-120b` is valuable when deeper multi-section synthesis succeeds within rate limits.

### Deployment & Operational Instructions

1. **Environment & Secrets Setup**
   - Install dependencies and lock versions using `uv sync` (`pyproject.toml` and `uv.lock`).
   - Copy `.env.example` to `.env` and set `GROQ_API_KEY` and `GROQ_MODEL` (defaulting to `openai/gpt-oss-20b`; `openai/gpt-oss-120b` optional for deeper synthesis).
   - Never commit `.env` or `.venv/` to Git (`.gitignore` excludes them).

2. **Local & Hosted Execution**
   - Run verification tests first: `uv run python -m unittest discover -s tests -v`.
   - Start the Streamlit app locally: `uv run streamlit run app.py`.
   - For hosted deployment (such as Streamlit Community Cloud, Docker, or a cloud VM), configure `GROQ_API_KEY` and `GROQ_MODEL` in the hosting platform's environment variables/secrets store and launch with `uv run streamlit run app.py --server.port 8501 --server.address 0.0.0.0`.

3. **Rate Limits, Background Alerts & Observability**
   - Sequential multi-agent steps can hit Groq `429` TPM limits (`8,000` TPM on tight tiers) even with `time.sleep(2)`; pair pacing with `retry-after`/backoff with jitter, context trimming/summarization between steps, or higher TPM tiers.
   - Move recurring keyword alerting and scheduled brief refreshes to background jobs/workers with deduplication and persistent storage rather than blocking user browser sessions.
   - Log step latency, `429`/API errors, and retrieval outcomes (timeouts, blocked pages, empty results), and push finalized updates to `https://github.com/MichaelKearns568/Michael_Kearns_CAP_931`.


## 7. Version control

Use a separate repository per learner project. Check whether the extracted directory is inside another repository before initializing:

```shell
git rev-parse --show-toplevel
```

If a parent repo is returned, move the project outside that repository or deliberately resolve the layout first. For a new independent project:

```shell
git init -b main
git check-ignore .env
git status --short
git add .
git diff --cached --name-only
git commit -m "Initialize CAP 931 starter MVP"
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Create an empty repository on GitHub first. Confirm `.env` is ignored and never staged. If a real key is ever committed, revoke and rotate it; adding `.gitignore` later is not sufficient. Replace the placeholders in the remote URL. Use `git push` for subsequent commits. Learners may use their own repository name without renaming the Python package; if renaming the package, update imports, build settings, entry point, and tests consistently.

## 8. Official references

- [GroqCloud API keys](https://console.groq.com/keys)
- [Groq API documentation](https://console.groq.com/docs/overview)
- [LangChain Groq integration](https://docs.langchain.com/oss/python/integrations/chat/groq)
- [LangChain ChatGroq reference](https://reference.langchain.com/python/langchain-groq/chat_models/ChatGroq)
- [LangChain agents](https://docs.langchain.com/oss/python/langchain/agents)
- [uv projects](https://docs.astral.sh/uv/concepts/projects/)
- [Streamlit documentation](https://docs.streamlit.io/)

See [validation notes](docs/VALIDATION.md) for what was actually tested and what still needs a local smoke test.
