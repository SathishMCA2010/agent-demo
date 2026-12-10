# Use case: "Add a priority to to-dos"

One request to Claude Code that uses every piece of the architecture map.

> **Add a priority field to to-dos: LOW, MEDIUM or HIGH, default MEDIUM.**

## The pieces, and where they live

| Piece | File | Its job in this use case |
|---|---|---|
| CLAUDE.md | `CLAUDE.md` | Project rules, loaded every turn: run tests, test every field, never edit `pom.xml`, get a review before finishing |
| Skill | `.claude/skills/add-todo-field/SKILL.md` | The step-by-step recipe for adding a field. Loaded only when the request matches |
| Subagent | `.claude/agents/test-writer.md` | Writes the tests, in its own context; may only touch `src/test/` |
| Subagent | `.claude/agents/springboot-reviewer.md` | Reviews the change, read-only, returns a report |
| Built-in tools | (Claude Code) | Read, Grep, Edit, Bash (`mvn test`, `git diff`) |
| Permissions | `.claude/settings.json` → `permissions` | `mvn test` allowed, starting the app or `git push` asks you, `rm -rf` and pushing to `main` denied |
| Hook (before) | `.claude/hooks/protect_files.py` | Blocks any edit to `pom.xml` or `.env` |
| Hook (after) | `.claude/hooks/compile_after_java_edit.py` | Compiles after every Java edit and shows Claude any error at once |
| MCP connector | `.mcp.json` + `mcp/todo_api_server.py` | Tools that call the running app, for the live check |

## What happens, step by step

1. **Session starts.** Claude Code loads CLAUDE.md, the skill and agent menus, the hooks and permissions, and starts the `todo-api` MCP server (it asks you to approve it the first time).
2. **You send the request.** Claude matches it to the `add-todo-field` skill's description and calls the **Skill** tool. The recipe's text enters the conversation.
3. **Claude edits `Todo.java`** and adds a `Priority` enum. After each edit the **PostToolUse hook** compiles; a mistake comes back to Claude straight away.
4. **Claude updates the controller** to apply the MEDIUM default and return 400 for bad values.
5. **Tests go to a subagent.** Claude calls the **Agent** tool with `test-writer`. It works in a fresh context, writes the tests, runs them, and returns only a short report.
6. **`mvn -q test`** runs without a prompt, because `settings.json` allows it.
7. **Review goes to a subagent.** Claude calls `springboot-reviewer` (CLAUDE.md requires it). It reports findings; Claude fixes them and re-runs the tests.
8. **If Claude tries to add a dependency to `pom.xml`,** the **PreToolUse hook** blocks the edit, and Claude explains the change in chat instead.
9. **Live check.** Claude asks before starting the app (permission `ask`), then uses the **MCP tools**: `create_todo` with `{"priority": "HIGH"}`, then `list_todos`, and confirms the priority comes back.
10. **Report.** A short summary: files changed, tests, review result, live check. Pushing asks you first; pushing to `main` is denied.

## Try it

1. Install the MCP server's libraries once: `pip install -r mcp/requirements.txt`
   (on Windows, change `"python3"` to `"python"` in `.mcp.json` and in `.claude/settings.json`).
2. Start a **new** Claude Code session on this branch, so everything above is loaded.
3. Check what loaded: `/context` (agents, skills, MCP tools), `/agents`, `/mcp`, `/hooks`.
4. Send: *Add a priority field to to-dos: LOW, MEDIUM or HIGH, default MEDIUM.*
5. Watch for: the skill being loaded, the two subagents, the compile hook, the permission prompt before the app starts, and the MCP calls.

## Experiments
- Ask *"add the jackson-datatype library to pom.xml"* and watch the hook block it.
- Change `mcp__todo-api__create_todo` from `ask` to `allow` in `settings.json` and see the prompt disappear.
- Make the skill's description vague ("helps with stuff") and see whether Claude still picks it.
