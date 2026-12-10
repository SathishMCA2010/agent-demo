---
name: amazon-mail-format
description: The required Markdown format for Amazon mail in the mail digest. Use whenever Amazon mail entries are written into a digest.
---
# Amazon mail format

Orders first, as one table with one row per item (merge several mails about the same item into
one row with its latest status). Then account mail. Deals last, as a single count.

```markdown
#### 📦 Orders and deliveries
| Item | Status | Date | Action |
|------|--------|------|--------|
| USB-C cable | 🚚 Out for delivery | Today | Keep phone handy for OTP |
| Desk lamp | ✅ Delivered | 9 Dec | — |

#### 👤 Account
- **Subject** — one line

#### 🏷 Deals
_3 promotional mails skipped._
```

Status icons: 🛒 Ordered · 📤 Shipped · 🚚 Out for delivery · ✅ Delivered · ↩️ Returned · ❔ Other.

Rules:
- Item names are shortened to at most 6 words.
- Never write prices, totals, payment methods, card digits, refund amounts or delivery OTPs.
- Return mails show the return status only, not the refund.
- If there is no Amazon mail: `_No Amazon mail._`
