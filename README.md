# AI Employee Automation

Automated system for file monitoring, Gmail integration, and LinkedIn interactions.

## Quick Start

1. Install UV: `pip install uv`
2. Initialize project: `uv init`
3. Create virtual environment: `uv venv`
4. Activate environment: `source .venv/bin/activate` (Linux/Mac) or `.venv\Scripts\activate` (Windows)
5. Install dependencies: `uv add watchdog requests`
6. Copy `.env.example` to `.env` and configure
7. Run: `python main.py`

## Features

- **File Monitoring**: Watches directories for changes using watchdog
- **Gmail Integration**: Sends emails via SMTP (requires app password)
- **LinkedIn API**: Makes authenticated requests to LinkedIn

## Gmail Setup

1. Enable 2-factor authentication on your Google account
2. Generate an App Password: https://myaccount.google.com/apppasswords
3. Use the app password in `.env` file

## Dependencies

- `watchdog`: File system monitoring
- `requests`: HTTP requests for LinkedIn API
- `smtplib`: Built-in email functionality

## Usage

```python
python main.py
```

Press Ctrl+C to stop the automation.
