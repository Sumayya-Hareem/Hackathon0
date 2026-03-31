# Templates

**Tier:** Gold
**Purpose:** Reusable content templates

---

## Overview

This folder contains templates for emails, reports, posts, and other content types.

---

## Template Types

- Email templates (notifications, summaries)
- LinkedIn post templates (various formats)
- Report templates (analytics, status)
- Document templates (plans, proposals)
- Approval request templates

---

## Template Format

Templates use Markdown with variable placeholders.

**Example:**
```markdown
# {{title}}

Dear {{recipient}},

{{content}}

Best regards,
{{sender}}
```

---

## Variables

Templates support dynamic variables that are replaced at render time:
- `{{date}}` - Current date
- `{{stats.*}}` - Vault statistics
- `{{user.*}}` - User information
- Custom variables as needed

---

*Gold Tier - Template Management*
