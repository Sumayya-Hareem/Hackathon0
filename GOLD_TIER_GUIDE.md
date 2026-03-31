# Gold Tier User Guide

**AI Employee Automation System - Gold Tier**
**Version:** 1.0
**Last Updated:** 2026-03-31

---

## Table of Contents

1. [Introduction](#introduction)
2. [Getting Started](#getting-started)
3. [Core Components](#core-components)
4. [Analytics Engine](#analytics-engine)
5. [Integration Framework](#integration-framework)
6. [Workflow Automation](#workflow-automation)
7. [Template System](#template-system)
8. [Monitoring & Health](#monitoring--health)
9. [Configuration](#configuration)
10. [Best Practices](#best-practices)
11. [Troubleshooting](#troubleshooting)

---

## Introduction

The Gold Tier is the advanced automation layer of the AI Employee system, providing enterprise-grade features for analytics, integrations, workflows, templates, and monitoring.

### Key Features

- **Analytics Engine:** Real-time performance metrics and automated reporting
- **Integration Framework:** Connect with external services (Gmail, LinkedIn, webhooks, APIs)
- **Workflow Automation:** Rule-based workflows with conditional logic and scheduling
- **Template System:** Jinja2-powered templates for emails, posts, and reports
- **Monitoring & Health:** System health checks and time-series metrics collection

### Architecture

```
AI_Employee_Vault/Gold/
├── Analytics/       # Performance reports and metrics
├── Integrations/    # External service configurations
├── Workflows/       # Workflow definitions and state
├── Templates/       # Content templates
└── Archive/         # Historical data
```

---

## Getting Started

### Prerequisites

- Python 3.11+
- Required packages: `pyyaml`, `jinja2`, `psutil`, `requests`
- Existing Bronze and Silver tier setup

### Installation

```bash
# Install dependencies
pip install pyyaml jinja2 psutil requests

# Verify installation
python -c "from config import settings; print('Gold Tier Ready')"
```

### Quick Start

```python
# 1. Generate analytics report
from analytics_engine import AnalyticsEngine
engine = AnalyticsEngine()
summary = engine.generate_summary()
print(summary)

# 2. Run health check
from health_check import HealthCheck
health = HealthCheck()
report = health.run_all_checks()
print(f"Health Score: {report['health_score']}/100")

# 3. Render template
from template_renderer import TemplateRenderer
renderer = TemplateRenderer()
content = renderer.render("daily_summary_email", {
    "date": "2026-03-31",
    "total_tasks": 50,
    "completed_tasks": 35
})
```

---

## Core Components

### Analytics Engine

**Purpose:** Calculate performance metrics and generate automated reports.

**Key Classes:**
- `AnalyticsEngine`: Core metrics calculation
- `ReportGenerator`: Automated report creation
- `PerformanceTracker`: KPI monitoring and trends

**Usage:**

```python
from analytics_engine import AnalyticsEngine

engine = AnalyticsEngine()

# Get vault statistics
stats = engine.get_vault_statistics()
print(f"Inbox: {stats['bronze_inbox']} items")

# Calculate completion rate
rate = engine.calculate_completion_rate()
print(f"Completion Rate: {rate:.1f}%")

# Generate full summary
summary = engine.generate_summary()
```

**Generated Reports:**
- Daily Performance Report
- Weekly Performance Report
- Performance metrics JSON

---

## Integration Framework

**Purpose:** Connect with external services and handle webhooks.

**Key Classes:**
- `IntegrationManager`: Manage integrations
- `WebhookServer`: Handle incoming webhooks
- `APIClient`: Make external API calls

**Supported Integrations:**
- Gmail (SMTP)
- LinkedIn API
- Webhooks (HTTP server)
- Custom APIs

**Usage:**

```python
from integration_manager import IntegrationManager

manager = IntegrationManager()

# Register integration
manager.register_integration(
    name="my_api",
    integration_type="api",
    config={
        "base_url": "https://api.example.com",
        "api_key": "your_key"
    }
)

# Test integration
result = manager.test_integration("my_api")
print(f"Status: {result['status']}")
```

**Webhook Server:**

```python
from webhook_handler import WebhookServer

server = WebhookServer(port=8080)

# Register webhook
def handle_notification(data):
    print(f"Received: {data}")
    return "Processed"

server.register_webhook("/notifications", handle_notification)
server.start()
```

---

## Workflow Automation

**Purpose:** Automate multi-step processes with conditional logic.

**Key Classes:**
- `WorkflowEngine`: Execute workflows
- `RuleEngine`: Conditional logic
- `TaskScheduler`: Schedule tasks

**Workflow Definition (YAML):**

```yaml
id: my_workflow
name: My Workflow
description: Example workflow

steps:
  - id: step1
    name: Check Condition
    action: check_threshold
    params:
      field: completion_rate
      threshold: 80
    on_error: continue

  - id: step2
    name: Send Alert
    action: send_alert
    params:
      message: "Threshold exceeded"
    condition: context.get('threshold_met', False)
    on_error: retry
```

**Usage:**

```python
from workflow_engine import WorkflowEngine

engine = WorkflowEngine()

# Load workflow from YAML
workflow = engine.load_workflow_from_yaml("my_workflow.yaml")
engine.register_workflow(workflow)

# Execute workflow
result = engine.execute_workflow("my_workflow", {
    "completion_rate": 85
})

print(f"Success: {result['success']}")
```

**Rule Engine:**

```python
from rule_engine import RuleEngine, Rule, RuleCondition, RuleOperator

engine = RuleEngine()

# Create rule
rule = Rule(
    name="high_priority",
    conditions=[
        RuleCondition("priority", RuleOperator.EQUALS, "urgent"),
        RuleCondition("status", RuleOperator.EQUALS, "pending")
    ],
    logic="AND"
)

engine.add_rule(rule)

# Evaluate
context = {"priority": "urgent", "status": "pending"}
matched = engine.evaluate_rules(context)
```

**Task Scheduler:**

```python
from task_scheduler import TaskScheduler, TaskPriority

scheduler = TaskScheduler()

# Schedule task
def my_task():
    print("Task executed")
    return "Done"

scheduler.schedule_task(
    task_id="daily_report",
    name="Daily Report",
    function=my_task,
    schedule="daily 09:00",
    priority=TaskPriority.HIGH
)

scheduler.start()
```

---

## Template System

**Purpose:** Generate dynamic content from templates.

**Key Classes:**
- `TemplateManager`: Manage templates
- `TemplateRenderer`: Render templates with Jinja2

**Template Types:**
- Email (daily summaries, alerts)
- LinkedIn (posts, updates)
- Reports (daily, weekly)
- Custom

**Usage:**

```python
from template_manager import TemplateManager, TemplateType
from template_renderer import TemplateRenderer

# Create template
manager = TemplateManager()
manager.create_template(
    template_id="my_email",
    name="My Email Template",
    template_type=TemplateType.EMAIL,
    content="""
Subject: Hello {{name}}

You have {{count}} new messages.

{% if urgent %}
URGENT: Please respond immediately.
{% endif %}
""",
    variables=["name", "count", "urgent"]
)

# Render template
renderer = TemplateRenderer(manager)
content = renderer.render("my_email", {
    "name": "John",
    "count": 5,
    "urgent": True
})

print(content)
```

**Custom Filters:**

```python
# Available filters
{{date|format_date('%Y-%m-%d')}}
{{value|format_number(2)}}
{{rate|percentage}}
{{text|truncate(50)}}
{{title|title_case}}
{{items|join_list(', ')}}
```

---

## Monitoring & Health

**Purpose:** Monitor system health and collect metrics.

**Key Classes:**
- `HealthCheck`: System health monitoring
- `MetricsCollector`: Time-series metrics

**Health Checks:**

```python
from health_check import HealthCheck

health = HealthCheck()

# Run all checks
report = health.run_all_checks()
print(f"Status: {report['overall_status']}")
print(f"Score: {report['health_score']}/100")

# Run single check
result = health.run_check("disk_space")
print(f"Disk: {result['message']}")

# Get summary
summary = health.get_health_summary()
print(summary)
```

**Metrics Collection:**

```python
from metrics_collector import MetricsCollector

collector = MetricsCollector()

# Record metrics
collector.record("cpu_usage", 65.5)
collector.record("task_count", 42)

# Get statistics
avg = collector.get_average("cpu_usage")
trend = collector.get_trend("cpu_usage")
summary = collector.get_summary("cpu_usage")

print(f"Average: {avg:.1f}%")
print(f"Trend: {trend}")
```

---

## Configuration

### Environment Variables

```bash
# Email configuration
export GMAIL_USER="your_email@gmail.com"
export GMAIL_APP_PASSWORD="your_app_password"

# LinkedIn configuration
export LINKEDIN_ACCESS_TOKEN="your_token"

# API configuration
export API_TIMEOUT=30
export MAX_RETRIES=3

# Webhook configuration
export WEBHOOK_PORT=8080
```

### Settings File

Edit `config/settings.py` to customize paths and defaults:

```python
# Vault paths
VAULT_PATH = PROJECT_ROOT / "AI_Employee_Vault"
GOLD_ANALYTICS = VAULT_PATH / "Gold" / "Analytics"

# API settings
API_TIMEOUT = int(os.getenv("API_TIMEOUT", "30"))
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))

# Webhook settings
WEBHOOK_PORT = int(os.getenv("WEBHOOK_PORT", "8080"))
```

---

## Best Practices

### Analytics

1. **Run reports daily:** Schedule daily report generation
2. **Monitor trends:** Track completion rates and productivity
3. **Archive old reports:** Keep last 30 days in Analytics folder

### Integrations

1. **Test before production:** Always test integrations before deploying
2. **Use environment variables:** Never hardcode credentials
3. **Monitor webhook logs:** Check webhook activity regularly
4. **Implement retry logic:** Use exponential backoff for API calls

### Workflows

1. **Start simple:** Begin with basic workflows, add complexity gradually
2. **Use error handling:** Specify on_error strategy for each step
3. **Test workflows:** Test with sample data before production
4. **Monitor execution:** Check workflow_state.json for status

### Templates

1. **Use variables:** Make templates reusable with variables
2. **Test rendering:** Preview templates before using
3. **Version templates:** Keep backup copies of important templates
4. **Use filters:** Leverage custom filters for formatting

### Monitoring

1. **Check health daily:** Run health checks at least once per day
2. **Set up alerts:** Configure alerts for degraded/unhealthy status
3. **Track key metrics:** Monitor CPU, memory, disk space
4. **Review trends:** Analyze metric trends weekly

---

## Troubleshooting

### Common Issues

**Issue:** Health check shows degraded status

**Solution:**
```python
# Check individual components
health = HealthCheck()
for check_name in ["disk_space", "memory", "cpu"]:
    result = health.run_check(check_name)
    if result["status"] != "healthy":
        print(f"{check_name}: {result['message']}")
```

**Issue:** Workflow execution fails

**Solution:**
```python
# Check workflow status
engine = WorkflowEngine()
status = engine.get_workflow_status("workflow_id")
print(f"Status: {status['status']}")
print(f"Current step: {status['current_step']}")

# Check logs
# Review logs/ai_employee.log for errors
```

**Issue:** Template rendering error

**Solution:**
```python
# Test render with validation
renderer = TemplateRenderer()
result = renderer.test_render("template_id", variables)
if not result["success"]:
    print(f"Error: {result['error']}")
    print(f"Missing: {result['missing_variables']}")
```

**Issue:** Integration test fails

**Solution:**
```python
# Test integration
manager = IntegrationManager()
result = manager.test_integration("integration_name")
print(f"Status: {result['status']}")
print(f"Message: {result['message']}")

# Check configuration
integration = manager.get_integration("integration_name")
print(f"Config: {integration.config}")
```

---

## Support

For issues or questions:
1. Check logs in `logs/ai_employee.log`
2. Review generated reports in `AI_Employee_Vault/Gold/Analytics/`
3. Verify configuration in `config/settings.py`
4. Run health check: `python health_check.py`

---

**End of Gold Tier User Guide**
