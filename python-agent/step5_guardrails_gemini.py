"""Step 5: guardrails. The model asks; YOUR code decides.

New risky tools: delete_todo and clear_todos.
Two hooks wrap every tool call:

  before_tool  -> PERMISSIONS: each tool is "allow", "ask" or "deny".
                  "ask" pauses and asks you (y/n) before running.
                  A "no" is sent back to the model as an error it can react to.
  after_tool   -> LOGGING + SAVING: every call is written to agent_log.jsonl,
                  and the list is saved to todos.json.

This is exactly what Claude Code's permission prompts and hooks do.
"""
import json
import time
from pathlib import Path

from agent_core import run_agent, user_message
from gemini_common import MODEL, SYSTEM_PROMPT, make_client, tool_config
from todo_tools import (RISKY_FUNCTIONS, RISKY_SCHEMAS, TODOS, TOOL_FUNCTIONS,
                        TOOL_SCHEMAS, load_todos, save_todos)

HERE = Path(__file__).parent
TODO_FILE = HERE / "todos.json"
LOG_FILE = HERE / "agent_log.jsonl"

# The permission policy. Change these and watch the agent's behaviour change.
PERMISSIONS = {
    "add_todo": "allow",
    "list_todos": "allow",
    "complete_todo": "allow",
    "delete_todo": "ask",
    "clear_todos": "deny",
}


def before_tool(name, args):
    rule = PERMISSIONS.get(name, "deny")  # anything not listed is denied
    if rule == "allow":
        return None
    if rule == "deny":
        return {"error": f"Tool '{name}' is not allowed. Tell the user you cannot do this."}
    answer = input(f"   ⚠ The agent wants to run {name}({args}). Allow? [y/N] ").strip().lower()
    if answer == "y":
        return None
    return {"error": "The user declined this action. Do not retry it; ask what they want instead."}


def after_tool(name, args, result):
    entry = {"time": time.strftime("%H:%M:%S"), "tool": name, "args": args, "result": result}
    with LOG_FILE.open("a") as f:
        f.write(json.dumps(entry) + "\n")
    save_todos(TODO_FILE)


client = make_client()
config = tool_config(
    schemas=TOOL_SCHEMAS + RISKY_SCHEMAS,
    system_prompt=SYSTEM_PROMPT + " If a tool is blocked or declined, say so plainly; never pretend it worked.",
)
tools = {**TOOL_FUNCTIONS, **RISKY_FUNCTIONS}

load_todos(TODO_FILE)
print(f"Loaded {len(TODOS)} to-do(s). Permissions: {PERMISSIONS}\nType 'exit' to quit.\n")

contents = []
while True:
    try:
        text = input("You: ").strip()
    except EOFError:
        break
    if text.lower() in ("", "exit", "quit"):
        break
    contents.append(user_message(text))
    print("Agent:", run_agent(client, MODEL, config, contents, tools, before_tool, after_tool), "\n")

print(f"Every tool call is in {LOG_FILE.name}.")
