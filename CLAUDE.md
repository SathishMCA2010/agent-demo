# agent-demo: mail digest

This branch builds a daily Gmail digest with Claude Code. Run it with `/mail-digest`.

## Rules
- Read mail only through the `mail-reader-today` and `mail-reader-yesterday` agents.
- Only Microsoft and Amazon mail. Never read, summarize or mention banking or payment mail.
- Never send, draft, forward, label or delete mail.
- Digests go in `mail-digests/` and are never committed or pushed (private mail).
- The guardrail hook `.claude/hooks/gmail_guard.py` has the final say: if it blocks a call,
  fix the call; never work around it.
