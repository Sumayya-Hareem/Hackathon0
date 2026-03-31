"""
AI Employee - Configuration Management
Centralized settings for the entire system
"""

import os
from pathlib import Path
from typing import Dict, Any


class Settings:
    """Centralized configuration settings"""

    # Project paths
    PROJECT_ROOT = Path(__file__).parent.parent
    VAULT_PATH = PROJECT_ROOT / "AI_Employee_Vault"

    # Bronze tier paths
    BRONZE_INBOX = VAULT_PATH / "Bronze" / "Inbox"
    BRONZE_NEEDS_ACTION = VAULT_PATH / "Bronze" / "Needs_Action"
    BRONZE_DONE = VAULT_PATH / "Bronze" / "Done"

    # Silver tier paths
    SILVER_PENDING_APPROVAL = VAULT_PATH / "Silver" / "Pending_Approval"
    SILVER_APPROVED = VAULT_PATH / "Silver" / "Approved"
    SILVER_REJECTED = VAULT_PATH / "Silver" / "Rejected"
    SILVER_PLANS = VAULT_PATH / "Silver" / "Plans"
    SILVER_SCHEDULERS = VAULT_PATH / "Silver" / "Schedulers"
    SILVER_MCP_SERVERS = VAULT_PATH / "Silver" / "MCP_Servers"
    SILVER_WATCHERS = VAULT_PATH / "Silver" / "Watchers"

    # Gold tier paths
    GOLD_ANALYTICS = VAULT_PATH / "Gold" / "Analytics"
    GOLD_INTEGRATIONS = VAULT_PATH / "Gold" / "Integrations"
    GOLD_WORKFLOWS = VAULT_PATH / "Gold" / "Workflows"
    GOLD_TEMPLATES = VAULT_PATH / "Gold" / "Templates"
    GOLD_ARCHIVE = VAULT_PATH / "Gold" / "Archive"

    # Email configuration (from environment)
    GMAIL_USER = os.getenv("GMAIL_USER", "")
    GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "")
    NOTIFICATION_EMAIL = os.getenv("NOTIFICATION_EMAIL", GMAIL_USER)

    # LinkedIn configuration (from environment)
    LINKEDIN_ACCESS_TOKEN = os.getenv("LINKEDIN_ACCESS_TOKEN", "")

    # Monitoring configuration
    WATCH_DIRECTORY = os.getenv("WATCH_DIRECTORY", "./watched_folder")
    CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", "300"))  # 5 minutes

    # Analytics configuration
    ANALYTICS_ENABLED = True
    REPORT_GENERATION_HOUR = 17  # 5 PM
    METRICS_RETENTION_DAYS = 90

    # Integration configuration
    WEBHOOK_PORT = int(os.getenv("WEBHOOK_PORT", "8080"))
    API_TIMEOUT = 30  # seconds
    MAX_RETRIES = 3

    # Workflow configuration
    WORKFLOW_MAX_CONCURRENT = 5
    WORKFLOW_TIMEOUT = 300  # 5 minutes
    WORKFLOW_RETRY_DELAY = 60  # 1 minute

    # Template configuration
    TEMPLATE_CACHE_SIZE = 100
    TEMPLATE_RELOAD_ON_CHANGE = True

    # Archive configuration
    ARCHIVE_AFTER_DAYS = 90
    ARCHIVE_COMPRESS = True
    ARCHIVE_RETENTION_DAYS = 365

    # Logging configuration
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = PROJECT_ROOT / "ai_employee.log"
    LOG_MAX_SIZE = 10 * 1024 * 1024  # 10 MB
    LOG_BACKUP_COUNT = 5

    # Security configuration
    SENSITIVE_ACTIONS = [
        "send_email",
        "post_linkedin",
        "delete_file",
        "move_to_done",
        "external_api_call",
        "modify_system_config"
    ]

    # Performance configuration
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
    BATCH_SIZE = 100
    CACHE_TTL = 300  # 5 minutes

    @classmethod
    def get_all(cls) -> Dict[str, Any]:
        """Get all configuration settings as dictionary"""
        return {
            key: getattr(cls, key)
            for key in dir(cls)
            if not key.startswith("_") and not callable(getattr(cls, key))
        }

    @classmethod
    def validate(cls) -> bool:
        """Validate configuration settings"""
        # Check required paths exist
        required_paths = [
            cls.PROJECT_ROOT,
            cls.VAULT_PATH,
            cls.BRONZE_INBOX,
            cls.BRONZE_NEEDS_ACTION,
            cls.BRONZE_DONE
        ]

        for path in required_paths:
            if not path.exists():
                print(f"[WARNING] Path does not exist: {path}")
                return False

        # Check environment variables
        if not cls.GMAIL_USER:
            print("[WARNING] GMAIL_USER not configured")

        if not cls.GMAIL_APP_PASSWORD:
            print("[WARNING] GMAIL_APP_PASSWORD not configured")

        return True


# Singleton instance
settings = Settings()


if __name__ == "__main__":
    # Validate configuration
    print("Validating configuration...")
    if settings.validate():
        print("[OK] Configuration valid")
    else:
        print("[ERROR] Configuration validation failed")

    # Display settings
    print("\nCurrent Settings:")
    for key, value in settings.get_all().items():
        if "PASSWORD" in key or "TOKEN" in key:
            print(f"  {key}: {'*' * 8}")
        else:
            print(f"  {key}: {value}")
