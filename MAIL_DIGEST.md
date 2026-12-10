# Mail digest with Claude Code

One command, `/mail-digest`, reads today's and yesterday's Microsoft and Amazon mail and writes
`mail-digests/YYYY-MM-DD.md`. It runs on your Claude subscription: no API key and no framework
other than Claude Code.

| Piece | File | Job |
|---|---|---|
| CLAUDE.md | `CLAUDE.md` | Rules in every turn |
| Skill (recipe) | `.claude/skills/mail-digest/` | The steps; also the `/mail-digest` command |
| Skill (format) | `.claude/skills/microsoft-mail-format/` | Required layout for Microsoft mail |
| Skill (format) | `.claude/skills/amazon-mail-format/` | Required layout for Amazon mail |
| Subagent | `.claude/agents/mail-reader-today.md` | Reads today's mail in its own context |
| Subagent | `.claude/agents/mail-reader-yesterday.md` | Reads yesterday's mail in its own context |
| Hooks (guardrail) | `.claude/settings.json` + `.claude/hooks/gmail_guard.py` | Checks every Gmail call |
| Connector | Gmail, from claude.ai | The Gmail tools |

## Flow
```
/mail-digest → skill text enters the conversation
  ├─ Agent: mail-reader-today ─┐  (in parallel, each with a fresh context)
  ├─ Agent: mail-reader-yesterday ┘
  │     each: Gmail search → PreToolUse hook checks the query
  │                        → PostToolUse hook records the returned ids
  │           Gmail get    → PreToolUse hook: id must come from an approved search
  │                        → PostToolUse hook: withholds bank/payment content
  │     returns a JSON list (only the list reaches the main conversation)
  ├─ Skill: microsoft-mail-format, Skill: amazon-mail-format
  └─ Write mail-digests/2026-12-10.md → 3-line reply (the notification)
```

## Guardrails: two layers
- **Instructions** (CLAUDE.md, agent prompts): the model is told the rules. It usually obeys.
- **Hooks**: code Claude Code runs on every Gmail call. The model cannot skip them.
  A search must be `from:(<Microsoft/Amazon domains>)` + the finance-exclusion clause + date
  filters only. Anything else (drafts, sending, labels, other senders, `OR` tricks) exits 2 and
  is blocked. Every call is logged to `.claude/state/mail_audit.jsonl`.

## Set up
1. Connect **Gmail** at claude.ai → Customize → Connectors.
2. Start a **new** Claude Code session on this repository, branch `gmail-digest`.
3. Check `/mcp` (Gmail is listed), `/agents`, `/hooks`.
4. Type `/mail-digest`.

## Automate it
A scheduled task can run `/mail-digest` every morning in a fresh cloud session with the Gmail
connector and push a notification to your phone with the 3-line reply.
