"""MCP server: lets any MCP-capable agent use the RUNNING agent-demo app.

Claude Code starts this program itself (see .mcp.json) and talks to it over stdin/stdout.
Each @server.tool() function becomes a tool Claude can call, named mcp__todo-api__<function>.
The functions just call the app's REST API on TODO_API_URL (default http://localhost:8080).
"""
import os

import httpx
from mcp.server.mcpserver import MCPServer

BASE_URL = os.environ.get("TODO_API_URL", "http://localhost:8080")
server = MCPServer("todo-api", instructions="Tools for the running agent-demo to-do API.")


def _call(method: str, path: str, **kwargs) -> dict:
    try:
        response = httpx.request(method, BASE_URL + path, timeout=5, **kwargs)
    except httpx.ConnectError:
        return {"error": f"The app is not running at {BASE_URL}. Start it with: mvn -q spring-boot:run"}
    body = response.json() if response.content else None
    return {"status": response.status_code, "body": body}


@server.tool()
def app_status() -> dict:
    """Check whether the agent-demo app is running and reachable."""
    result = _call("GET", "/api/todos")
    return {"running": "error" not in result, "url": BASE_URL}


@server.tool()
def list_todos() -> dict:
    """List every to-do item in the running app."""
    return _call("GET", "/api/todos")


@server.tool()
def get_todo(id: int) -> dict:
    """Get one to-do item by id."""
    return _call("GET", f"/api/todos/{id}")


@server.tool()
def create_todo(title: str, done: bool = False, extra_fields: dict | None = None) -> dict:
    """Create a to-do item. Put any additional fields, such as {"priority": "HIGH"}, in extra_fields."""
    return _call("POST", "/api/todos", json={"title": title, "done": done, **(extra_fields or {})})


@server.tool()
def delete_todo(id: int) -> dict:
    """Delete a to-do item by id."""
    return _call("DELETE", f"/api/todos/{id}")


if __name__ == "__main__":
    server.run()  # stdio: Claude Code writes requests to stdin and reads replies from stdout
