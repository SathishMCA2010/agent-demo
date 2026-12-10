# Build an agent in Python, step by step

Every agent has the same 5 parts. Each step adds some of them.

| Step | File | Parts added | What you see |
|---|---|---|---|
| 1 | `step1_hello_gemini.py` (or `step1_hello.py` for Claude) | 1. Model, 2. Instructions | One question in, one answer out |
| 2 | `step2_tools_gemini.py` | 3. Tools | The model **asks** to run `add_todo`; nothing runs yet |
| 3 | `step3_agent_loop_gemini.py` | 4. Context, 5. The loop | think → act → look → repeat, until the task is done |
| 4 | `step4_memory_gemini.py` | Memory | A chat that remembers earlier messages ("now mark it done"), and a to-do list saved in `todos.json` |
| 5 | `step5_guardrails_gemini.py` | Guardrails | Each tool is allow / ask / deny; "ask" waits for your y/n. Every call is logged to `agent_log.jsonl` |
| 6 | `step6_subagent_gemini.py` | Subagent | The main agent hands a review to a second agent with its own prompt, fresh context and read-only tools |
| 7 | `step7_compact_gemini.py` | Compaction | When the chat gets long, old messages are replaced by a summary |

`todo_tools.py` holds the tools: plain Python functions plus the descriptions the model reads.
`agent_core.py` (from Step 5) is the Step 3 loop as one reusable function, with `before_tool` / `after_tool` hooks.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Set your key (see `.env.example`). Never commit a real key.

```bash
export GEMINI_API_KEY=...      # Windows PowerShell: $env:GEMINI_API_KEY="..."
```

Pick a model your key can use, then set it:

```bash
python list_models_gemini.py
export GEMINI_MODEL=<one of the names it printed>
```

## Run

```bash
python step1_hello_gemini.py
python step2_tools_gemini.py
python step3_agent_loop_gemini.py "add buy milk and show my list"
python step4_memory_gemini.py
python step5_guardrails_gemini.py
python step6_subagent_gemini.py
python step7_compact_gemini.py
```
