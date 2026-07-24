# Autonomous Data Analysis Agent

An AI agent that autonomously analyzes tabular datasets (CSV/Excel). Given a natural-language question, it plans an analysis step, writes and executes real pandas code in a sandboxed environment, evaluates whether the evidence answers the question, and — if not — loops back and tries again. When satisfied, it synthesizes everything it found into a clear, human-readable report.

Built with **LangGraph**, **Groq (Llama 3.3 70B)**, **FastAPI**, and **pandas**.

## Why this project

Most RAG-style agents retrieve and summarize existing text. This agent is different: it **writes and executes its own code**, reasons over real numerical output, and **self-corrects when its code fails** — a genuinely cyclic agentic pattern (plan → act → observe → decide) rather than a linear pipeline.

## Architecture

```
                     ┌────────────────────────────┐
                     │                            │
                     ▼                            │
   ┌─────────┐   ┌──────────┐   ┌──────────┐      │
   │ Planner │──▶│ Executor │──▶│ Observer │──────┘
   └─────────┘   └──────────┘   └──────────┘   (loop if not done)
                                      │
                                (done: exit loop)
                                      ▼
                                ┌──────────┐
                                │ Reporter │
                                └──────────┘
                                      │
                                      ▼
                              Final human-readable report
```

- **Planner** — reads the question, dataset schema, and history of past attempts; writes ONE focused piece of pandas code per turn (not a full script up front), so errors can be corrected precisely rather than derailing an entire plan.
- **Executor** — runs that code inside a restricted sandbox and captures the real output or error.
- **Observer** — a separate LLM call that judges, from the real evidence gathered so far, whether the question has actually been answered. Kept separate from the Planner to avoid self-evaluation bias. Backed by a hard `max_iterations` cap that guarantees the loop terminates even if the LLM is indecisive.
- **Reporter** — runs once, after the loop exits, and turns the full investigation log into a clear final answer.

## The sandbox

LLM-generated code is never run with full Python access. `sandbox.py` executes code with:
- An **allowlist** of safe builtins (`print`, `len`, `sum`, etc.) — not a blocklist, since allowlists fail safe by default.
- Only `pd` (pandas), `plt` (matplotlib), and `df` (the dataset) exposed as globals — no `import`, `os`, `subprocess`, or file access.
- Errors are caught and returned as text rather than crashing — the agent treats a failed attempt as information to reason over, not a fatal error.

This is intentionally a lighter-weight sandbox suitable for trusted/controlled input during development. A Docker-based sandbox (full process isolation) is the planned upgrade for handling fully adversarial input in production.

## Example run 1 — self-correction

Question: *"How many unique email domains are used by customers?"*

The agent's first attempt used the wrong column name casing, saw the resulting error, and corrected itself on the next attempt — without any human intervention:

| Attempt | Code | Result |
|---|---|---|
| 1 | `df['email'].str.split('@').str[1].nunique()` | `Error: KeyError: 'email'` |
| 2 | `print(df.columns)` | *(inspected real column names)* |
| 3 | `df['Email'].str.split('@').str[1].nunique()` | `98` ✅ |

**Final report:** *"We found that customers use 98 unique email domains."*

## Example run 2 — multi-step reasoning

Question: *"Which year had the most customer sign-ups, and how many customers signed up that year?"*

```
Subscription Date
2021    43
2020    38
2022    19
```

**Final report:** *"The year with the most sign-ups was 2021, with 43 customers — compared to 38 in 2020 and 19 in 2022."*

This required the agent to extract a year from a raw date string, aggregate counts, and identify the maximum — genuinely impossible to do correctly in a single blind attempt.

## Design decisions (interview notes)

- **One code step per Planner call, not a full script** — enables targeted error recovery instead of restarting a whole plan after one bug.
- **Observer is a separate LLM call from the Planner** — avoids the failure mode where a model marks its own incomplete work as "good enough."
- **`iterations` cap checked before any LLM call** — guarantees deterministic loop termination regardless of model behavior.
- **The DataFrame is never stored in `AgentState`** — state stays lightweight and serializable; the DataFrame is injected into the Executor node via a closure (`make_executor_node(df)`) instead.
- **Allowlist over blocklist for the sandbox** — safer by default, since anything not explicitly permitted simply doesn't exist in the executed code's scope.

## Setup

```bash
git clone <your-repo-url>
cd data-analysis-agent
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

Create a `.env` file:
```
GROQ_API_KEY=your_key_here
```

Run the API:
```bash
uvicorn app.main:app --reload
```

Then open `http://127.0.0.1:8000/docs` and use the `/analyze` endpoint: upload a CSV/Excel file, provide a question, and (optionally) a `max_iterations` value.

## Tech stack

LangGraph · LangChain · Groq (Llama 3.3 70B) · FastAPI · pandas · matplotlib

## Roadmap

- [ ] Docker-based sandbox for real process isolation
- [ ] Chart/visualization output in the final report
- [ ] Streaming intermediate steps (Planner/Executor/Observer progress) via SSE
- [ ] Minimal frontend for live demos