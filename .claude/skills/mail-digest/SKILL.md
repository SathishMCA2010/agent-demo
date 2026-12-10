---
name: mail-digest
description: Build today's mail digest from Gmail (Microsoft and Amazon mail only, today and yesterday) and write it as a Markdown file in mail-digests/. Use when asked for the mail digest, mail summary or /mail-digest.
---
# Mail digest

1. **Read mail with two subagents, in parallel** (two Agent calls in the same message):
   - `mail-reader-today`: "Read today's Microsoft and Amazon mail."
   - `mail-reader-yesterday`: "Read yesterday's Microsoft and Amazon mail."
   Each returns a JSON list. Do not search Gmail yourself.
2. **Split** the entries by `vendor`.
3. **Format** each part with its skill:
   - Microsoft entries → the `microsoft-mail-format` skill.
   - Amazon entries → the `amazon-mail-format` skill.
4. **Write** `mail-digests/YYYY-MM-DD.md` (today's date) with this shape:

   ```markdown
   # Mail digest — YYYY-MM-DD
   _Today: N mails · Yesterday: M mails · Microsoft: X · Amazon: Y_

   ## ⚡ Needs your action
   - (every entry whose action is not "none", newest first; "Nothing to do" if empty)

   ## Today
   ### Microsoft
   (microsoft-mail-format output)
   ### Amazon
   (amazon-mail-format output)

   ## Yesterday
   ### Microsoft
   ### Amazon
   ```
5. **Never** write amounts, prices, card or account numbers, or anything about banks or payments,
   even if a subagent returned it. Never commit or push the digest: it holds private mail.
6. **Reply** with 3 lines at most: the file path, the counts, and the action items. This reply is
   what a scheduled run sends as the notification.
