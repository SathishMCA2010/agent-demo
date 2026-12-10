"""Step 6: a subagent. One agent hands a job to another.

The MAIN agent gets one extra tool: ask_reviewer(question).
When it calls that tool, we start a SECOND agent (the reviewer) with:
  - its OWN system prompt   (a different job)
  - its OWN, FRESH contents (it never sees your chat)
  - its OWN tool menu       (read-only: list_todos only, so it cannot change anything)
The reviewer runs its own loop, and only its final short report comes back
to the main agent as the tool result. Its working steps are thrown away.

This is exactly what .claude/agents/springboot-reviewer.md does in Claude Code.
"""
from pathlib import Path

from agent_core import run_agent, user_message
from gemini_common import MODEL, SYSTEM_PROMPT, make_client, tool_config
from todo_tools import TODOS, TOOL_FUNCTIONS, TOOL_SCHEMAS, list_todos, load_todos, save_todos

TODO_FILE = Path(__file__).with_name("todos.json")
client = make_client()

# ---- The subagent ----------------------------------------------------------------
REVIEWER_PROMPT = (
    "You review to-do lists. Call list_todos, then report in at most 4 short bullet points: "
    "duplicates, vague items that need a clearer title, and what to do first. "
    "You cannot change the list; only report."
)
REVIEWER_SCHEMAS = [s for s in TOOL_SCHEMAS if s["name"] == "list_todos"]  # read-only menu
reviewer_config = tool_config(schemas=REVIEWER_SCHEMAS, system_prompt=REVIEWER_PROMPT)


def ask_reviewer(question: str) -> dict:
    print("   ┌── reviewer subagent starts (fresh context) ──")
    reviewer_contents = [user_message(question)]  # NEW list: nothing from the main chat
    report = run_agent(client, MODEL, reviewer_config, reviewer_contents,
                       {"list_todos": list_todos}, label="reviewer")
    print(f"   └── reviewer done after {len(reviewer_contents)} entries; only the report goes back ──")
    return {"report": report}


# ---- The main agent ------------------------------------------------------------------
MAIN_SCHEMAS = TOOL_SCHEMAS + [{
    "name": "ask_reviewer",
    "description": "Ask a reviewer agent to check the whole to-do list for duplicates, "
                   "vague items and priorities. Use when the user wants advice about their list.",
    "parameters": {
        "type": "object",
        "properties": {"question": {"type": "string", "description": "What to review"}},
        "required": ["question"],
    },
}]
main_config = tool_config(schemas=MAIN_SCHEMAS, system_prompt=SYSTEM_PROMPT)
main_tools = {**TOOL_FUNCTIONS, "ask_reviewer": ask_reviewer}

load_todos(TODO_FILE)
print(f"Loaded {len(TODOS)} to-do(s). Try: 'add milk, buy milk and stuff, then review my list'.\n")

contents = []
while True:
    try:
        text = input("You: ").strip()
    except EOFError:
        break
    if text.lower() in ("", "exit", "quit"):
        break
    contents.append(user_message(text))
    answer = run_agent(client, MODEL, main_config, contents, main_tools, after_tool=lambda *a: save_todos(TODO_FILE))
    print("Agent:", answer, "\n")
