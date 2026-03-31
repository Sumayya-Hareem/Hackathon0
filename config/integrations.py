"""
AI Employee - Integration Configuration
Configuration for external integrations
"""

from typing import Dict, Any


# Gmail Integration Config
GMAIL_CONFIG = {
    "name": "Gmail",
    "type": "email",
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "use_tls": True,
    "description": "Gmail SMTP integration for sending emails"
}

# LinkedIn Integration Config
LINKEDIN_CONFIG = {
    "name": "LinkedIn",
    "type": "social",
    "api_base_url": "https://api.linkedin.com/v2",
    "scopes": ["r_liteprofile", "w_member_social"],
    "description": "LinkedIn API integration for posting content"
}

# Webhook Integration Config
WEBHOOK_CONFIG = {
    "name": "Webhooks",
    "type": "webhook",
    "default_port": 8080,
    "endpoints": {
        "/notifications": "Handle notification webhooks",
        "/tasks": "Handle task creation webhooks",
        "/alerts": "Handle alert webhooks"
    },
    "description": "Webhook server for receiving external events"
}

# Custom API Integration Template
API_TEMPLATE = {
    "name": "Custom API",
    "type": "api",
    "base_url": "https://api.example.com",
    "auth_type": "bearer",  # bearer, basic, api_key
    "timeout": 30,
    "max_retries": 3,
    "description": "Template for custom API integrations"
}

# Integration Registry
INTEGRATION_REGISTRY: Dict[str, Dict[str, Any]] = {
    "gmail": GMAIL_CONFIG,
    "linkedin": LINKEDIN_CONFIG,
    "webhook": WEBHOOK_CONFIG,
    "api_template": API_TEMPLATE
}


def get_integration_config(integration_type: str) -> Dict[str, Any]:
    """
    Get configuration for integration type

    Args:
        integration_type: Type of integration

    Returns:
        Configuration dictionary
    """
    return INTEGRATION_REGISTRY.get(integration_type, {})


def list_available_integrations() -> list:
    """
    List all available integration types

    Returns:
        List of integration type names
    """
    return list(INTEGRATION_REGISTRY.keys())


if __name__ == "__main__":
    # Display available integrations
    print("Available Integrations:")
    print("=" * 60)

    for integration_type in list_available_integrations():
        config = get_integration_config(integration_type)
        print(f"\n{config['name']} ({integration_type})")
        print(f"  Type: {config['type']}")
        print(f"  Description: {config['description']}")
