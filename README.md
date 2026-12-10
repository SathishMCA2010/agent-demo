# agent-demo

A simple Spring Boot app for learning **Claude Code agents**.

## The app

A to-do REST API (Java 21, Spring Boot 3.5, Maven). Data is kept in memory.

```bash
mvn spring-boot:run
```

| Method | Path | What it does |
|---|---|---|
| GET | `/api/todos` | List all to-dos |
| GET | `/api/todos/{id}` | Get one to-do |
| POST | `/api/todos` | Create a to-do: `{"title":"Learn agents","done":false}` |
| DELETE | `/api/todos/{id}` | Delete a to-do |

Run the tests:

```bash
mvn test
```

## The agent

`.claude/agents/springboot-reviewer.md` is a custom Claude Code agent (subagent).

An agent file has two parts:

1. **Settings** between the `---` lines:
   - `name`: the agent's ID
   - `description`: when Claude should use it
   - `tools`: what it may do (here it can read and run commands, but not edit files)
   - `model`: which Claude model runs it
2. **Instructions** below: the agent's own system prompt.

Use it in Claude Code by asking: *"Use the springboot-reviewer agent to review my code."*

## Claude Code setup

This repository is also a working example of a full Claude Code setup: CLAUDE.md, a skill,
two subagents, permissions, two hooks and an MCP server. See [USECASE.md](USECASE.md).
