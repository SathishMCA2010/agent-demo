"""The agent's "hands": plain Python functions, plus descriptions the model can read.

The model never runs this code itself. It only ASKS for a tool by name,
and our loop runs the function and sends the result back.
"""

TODOS: list[dict] = []  # in-memory store, like the Spring Boot app


def add_todo(title: str) -> dict:
    todo = {"id": len(TODOS) + 1, "title": title, "done": False}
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
