---
name: microsoft-mail-format
description: The required Markdown format for Microsoft mail in the mail digest. Use whenever Microsoft mail entries are written into a digest.
---
# Microsoft mail format

Order the groups: Security, Account, Subscription, Developer, Product updates, Other.
Leave out a group with no mail. Security comes first because it may need action now.

```markdown
#### 🔐 Security
| Time | Subject | What happened | Action |
|------|---------|---------------|--------|
| 09:12 | Unusual sign-in activity | Sign-in from a new device in Chennai | Check it was you |

#### 👤 Account
| Time | Subject | What happened | Action |
|------|---------|---------------|--------|

#### 📦 Subscription
| Time | Subject | What happened | Action |
|------|---------|---------------|--------|

#### 🛠 Developer (Azure, DevOps, Visual Studio)
| Time | Subject | What happened | Action |
|------|---------|---------------|--------|

#### 📰 Product updates
- **Subject** — one line (no table; these rarely need action)

#### Other
- **Subject** — one line
```

Rules:
- "What happened" is at most 12 words. "Action" is `—` when there is none.
- Subscription rows say what changes (renewal date, plan, seats), never an amount or price.
- Never copy security codes, verification codes or links into the digest.
- If there is no Microsoft mail: `_No Microsoft mail._`
