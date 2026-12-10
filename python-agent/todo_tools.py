"""The agent's "hands": plain Python functions, plus descriptions the model can read.

The model never runs this code itself. It only ASKS for a tool by name,
and our loop runs the function and sends the result back.
"""

TODOS: list[dict] = []  # in-memory store, like the Spring Boot app


def add_todo(title: str) -> dict:
    next_id = max((t["id"] for t in TODOS), default=0) + 1  # not len()+1: ids must stay unique after deletes
    todo = {"id": next_id, "title": title, "done": False}
    TODOS.append(todo)
    return todo


def list_todos() -> dict:
    return {"todos": TODOS}


def complete_todo(id: int) -> dict:
    for todo in TODOS:
        if todo["id"] == id:
            todo["done"] = True
            return todo
    return {"error": f"No to-do with id {id}"}


# Name -> function, so the loop can look up what the model asked for.
TOOL_FUNCTIONS = {
    "add_todo": add_todo,
    "list_todos": list_todos,
    "complete_todo": complete_todo,
}

# The tool "menu" sent to the model: name + description + input format (JSON Schema).
# The description is what the model reads to decide WHEN to use a tool.
TOOL_SCHEMAS = [
    {
        "name": "add_todo",
        "description": "Add a new item to the user's to-do list.",
        "parameters": {
            "type": "object",
            "properties": {"title": {"type": "string", "description": "What needs doing"}},
            "required": ["title"],
        },
    },
    {
        "name": "list_todos",
        "description": "Show every item on the to-do list with its id and done status.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "complete_todo",
        "description": "Mark a to-do item as done, by its id.",
        "parameters": {
            "type": "object",
            "properties": {"id": {"type": "integer", "description": "The to-do's id"}},
            "required": ["id"],
        },
    },
]


# ---- Long-term memory (used from Step 4) -------------------------------------
# The list above lives in RAM and vanishes when the program ends.
# These two functions keep it in a JSON file between runs.
import json
from pathlib import Path


def load_todos(path: Path) -> None:
    if path.exists():
        TODOS[:] = json.loads(path.read_text())  # replace contents, keep the same list object


def save_todos(path: Path) -> None:
    path.write_text(json.dumps(TODOS, indent=2))


# ---- Risky tools (used from Step 5) --------------------------------------------
# Kept OUT of TOOL_SCHEMAS on purpose: Steps 2-4 never see them.
# Step 5 adds them to the menu together with a permission check.

def delete_todo(id: int) -> dict:
    for i, todo in enumerate(TODOS):
        if todo["id"] == id:
            return {"deleted": TODOS.pop(i)}
    return {"error": f"No to-do with id {id}"}


def clear_todos() -> dict:
    count = len(TODOS)
    TODOS.clear()
    return {"deleted_count": count}


RISKY_FUNCTIONS = {"delete_todo": delete_todo, "clear_todos": clear_todos}

RISKY_SCHEMAS = [
    {
        "name": "delete_todo",
        "description": "Permanently delete one to-do item, by its id.",
        "parameters": {
            "type": "object",
            "properties": {"id": {"type": "integer", "description": "The to-do's id"}},
            "required": ["id"],
        },
    },
    {
        "name": "clear_todos",
        "description": "Permanently delete EVERY item on the to-do list.",
        "parameters": {"type": "object", "properties": {}},
    },
]
