🚀 *CAP 931 – Groq + LangChain Starter Project & Live Code-Along*

Hello everyone! I have prepared a functional starter MVP for our final capstone. We will walk through this project in VS Code, connect to the Groq API, build our understanding of agents and tools, and generate an example sales account report.

Download and extract the ZIP file shared with this message. Open the extracted folder in VS Code. Do not initialize another project inside it.

Run these commands from the project root:

```
uv sync
uv run streamlit run app.py
```

Select Offline demo and generate your first report. No API key is needed in this mode.

To enable live Groq, create your API key at https://console.groq.com/keys, copy `.env.example` to `.env`, and add your credentials. The default model is `openai/gpt-oss-20b`, hosted by GroqCloud. Review account limits, billing and model availability first. Never share your API key or commit it to GitHub.

```
uv run python test_connection.py
```

Restart Streamlit and select Live Groq. The research tool still returns fictional data, so this is NOT a completed capstone submission.

Your responsibility is to replace the demonstration research with real, verifiable information; improve the agents and prompts; document your experiments and model choice; generate the official one-page report; and complete all remaining assignment requirements. Read `README.md` and `docs/LEARNER_CHECKLIST.md` before beginning.

📚 CAP 931: https://perscholas.instructure.com/courses/3682/assignments/697211

📅 Due: Thursday, December 10, 2026, by 4:30 PM ET.

Build a functional version first, understand each component, and then make it your own. 🚀
