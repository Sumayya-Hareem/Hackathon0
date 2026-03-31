# Workflows

**Tier:** Gold
**Purpose:** Automated workflow definitions and orchestration

---

## Overview

This folder contains workflow definitions that automate complex multi-step processes.

---

## Workflow Types

- Sequential workflows (step-by-step)
- Parallel workflows (concurrent tasks)
- Conditional workflows (if-then logic)
- Scheduled workflows (time-based)
- Event-driven workflows (trigger-based)

---

## Workflow Format

Workflows are defined in YAML format for readability and maintainability.

**Example:**
```yaml
name: Daily Summary Workflow
trigger: schedule
schedule: "0 17 * * *"
steps:
  - action: generate_report
  - action: send_email
  - action: update_dashboard
```

---

## Execution

Workflows are executed by the workflow engine and logged in action_log.json.

---

*Gold Tier - Workflow Automation*
