"""
AI Employee - Integration Manager
Orchestrates external API integrations and manages connections
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from enum import Enum

from config import settings, logger


class IntegrationStatus(Enum):
    """Integration status enumeration"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    ERROR = "error"
    PENDING = "pending"


class Integration:
    """Base integration class"""

    def __init__(self, name: str, config: Dict[str, Any]):
        self.name = name
        self.config = config
        self.status = IntegrationStatus.PENDING
        self.last_sync = None
        self.error_count = 0

    def to_dict(self) -> Dict[str, Any]:
        """Convert integration to dictionary"""
        return {
            "name": self.name,
            "status": self.status.value,
            "last_sync": self.last_sync.isoformat() if self.last_sync else None,
            "error_count": self.error_count,
            "config": {k: v for k, v in self.config.items() if k not in ["api_key", "password", "token"]}
        }


class IntegrationManager:
    """
    Manages all external integrations and API connections
    """

    def __init__(self):
        self.integrations_dir = settings.GOLD_INTEGRATIONS
        self.integrations_file = self.integrations_dir / "integrations.json"
        self.integrations: Dict[str, Integration] = {}
        self._load_integrations()
        logger.info("Integration manager initialized")

    def _load_integrations(self):
        """Load integrations from file"""
        try:
            if self.integrations_file.exists():
                with open(self.integrations_file, 'r') as f:
                    data = json.load(f)
                    for name, config in data.get("integrations", {}).items():
                        self.integrations[name] = Integration(name, config)
                logger.info(f"Loaded {len(self.integrations)} integrations")
        except Exception as e:
            logger.error(f"Failed to load integrations: {e}")

    def _save_integrations(self):
        """Save integrations to file"""
        try:
            self.integrations_dir.mkdir(parents=True, exist_ok=True)

            data = {
                "last_updated": datetime.now().isoformat(),
                "integrations": {
                    name: integration.to_dict()
                    for name, integration in self.integrations.items()
                }
            }

            with open(self.integrations_file, 'w') as f:
                json.dump(data, f, indent=2)

            logger.debug("Integrations saved")
        except Exception as e:
            logger.error(f"Failed to save integrations: {e}")

    def register_integration(
        self,
        name: str,
        integration_type: str,
        config: Dict[str, Any]
    ) -> bool:
        """
        Register a new integration

        Args:
            name: Integration name
            integration_type: Type (gmail, linkedin, webhook, api)
            config: Integration configuration

        Returns:
            True if successful
        """
        try:
            config["type"] = integration_type
            config["registered_at"] = datetime.now().isoformat()

            integration = Integration(name, config)
            integration.status = IntegrationStatus.ACTIVE

            self.integrations[name] = integration
            self._save_integrations()

            logger.info(f"Integration registered: {name} ({integration_type})")
            return True

        except Exception as e:
            logger.error(f"Failed to register integration {name}: {e}")
            return False

    def get_integration(self, name: str) -> Optional[Integration]:
        """
        Get integration by name

        Args:
            name: Integration name

        Returns:
            Integration object or None
        """
        return self.integrations.get(name)

    def list_integrations(self, status: Optional[IntegrationStatus] = None) -> List[Integration]:
        """
        List all integrations

        Args:
            status: Filter by status (optional)

        Returns:
            List of integrations
        """
        integrations = list(self.integrations.values())

        if status:
            integrations = [i for i in integrations if i.status == status]

        return integrations

    def update_integration_status(
        self,
        name: str,
        status: IntegrationStatus,
        error_message: Optional[str] = None
    ):
        """
        Update integration status

        Args:
            name: Integration name
            status: New status
            error_message: Error message if status is ERROR
        """
        integration = self.get_integration(name)
        if not integration:
            logger.warning(f"Integration not found: {name}")
            return

        integration.status = status

        if status == IntegrationStatus.ERROR:
            integration.error_count += 1
            if error_message:
                integration.config["last_error"] = error_message
                integration.config["last_error_time"] = datetime.now().isoformat()

        if status == IntegrationStatus.ACTIVE:
            integration.last_sync = datetime.now()

        self._save_integrations()
        logger.info(f"Integration {name} status updated: {status.value}")

    def test_integration(self, name: str) -> Dict[str, Any]:
        """
        Test an integration connection

        Args:
            name: Integration name

        Returns:
            Test result dictionary
        """
        integration = self.get_integration(name)
        if not integration:
            return {
                "success": False,
                "error": f"Integration not found: {name}"
            }

        try:
            # Test based on integration type
            integration_type = integration.config.get("type")

            if integration_type == "gmail":
                result = self._test_gmail(integration)
            elif integration_type == "linkedin":
                result = self._test_linkedin(integration)
            elif integration_type == "webhook":
                result = self._test_webhook(integration)
            elif integration_type == "api":
                result = self._test_api(integration)
            else:
                result = {"success": False, "error": f"Unknown type: {integration_type}"}

            # Update status based on result
            if result["success"]:
                self.update_integration_status(name, IntegrationStatus.ACTIVE)
            else:
                self.update_integration_status(name, IntegrationStatus.ERROR, result.get("error"))

            return result

        except Exception as e:
            logger.error(f"Integration test failed for {name}: {e}")
            self.update_integration_status(name, IntegrationStatus.ERROR, str(e))
            return {"success": False, "error": str(e)}

    def _test_gmail(self, integration: Integration) -> Dict[str, Any]:
        """Test Gmail integration"""
        # Check if credentials are configured
        if not settings.GMAIL_USER or not settings.GMAIL_APP_PASSWORD:
            return {"success": False, "error": "Gmail credentials not configured"}

        return {"success": True, "message": "Gmail credentials configured"}

    def _test_linkedin(self, integration: Integration) -> Dict[str, Any]:
        """Test LinkedIn integration"""
        # Check if token is configured
        if not settings.LINKEDIN_ACCESS_TOKEN:
            return {"success": False, "error": "LinkedIn token not configured"}

        return {"success": True, "message": "LinkedIn token configured"}

    def _test_webhook(self, integration: Integration) -> Dict[str, Any]:
        """Test webhook integration"""
        # Verify webhook URL is configured
        webhook_url = integration.config.get("url")
        if not webhook_url:
            return {"success": False, "error": "Webhook URL not configured"}

        return {"success": True, "message": f"Webhook configured: {webhook_url}"}

    def _test_api(self, integration: Integration) -> Dict[str, Any]:
        """Test API integration"""
        # Verify API endpoint is configured
        api_endpoint = integration.config.get("endpoint")
        if not api_endpoint:
            return {"success": False, "error": "API endpoint not configured"}

        return {"success": True, "message": f"API endpoint configured: {api_endpoint}"}

    def get_integration_stats(self) -> Dict[str, Any]:
        """
        Get integration statistics

        Returns:
            Statistics dictionary
        """
        stats = {
            "total": len(self.integrations),
            "active": len([i for i in self.integrations.values() if i.status == IntegrationStatus.ACTIVE]),
            "inactive": len([i for i in self.integrations.values() if i.status == IntegrationStatus.INACTIVE]),
            "error": len([i for i in self.integrations.values() if i.status == IntegrationStatus.ERROR]),
            "by_type": {}
        }

        # Count by type
        for integration in self.integrations.values():
            integration_type = integration.config.get("type", "unknown")
            stats["by_type"][integration_type] = stats["by_type"].get(integration_type, 0) + 1

        return stats


if __name__ == "__main__":
    # Test integration manager
    print("Testing Integration Manager...")
    print("=" * 60)

    manager = IntegrationManager()

    # Register test integrations
    print("\n[1] Registering integrations...")

    manager.register_integration(
        name="gmail_primary",
        integration_type="gmail",
        config={
            "description": "Primary Gmail account",
            "user": settings.GMAIL_USER
        }
    )

    manager.register_integration(
        name="linkedin_main",
        integration_type="linkedin",
        config={
            "description": "Main LinkedIn account"
        }
    )

    manager.register_integration(
        name="webhook_notifications",
        integration_type="webhook",
        config={
            "description": "Notification webhook",
            "url": "https://example.com/webhook"
        }
    )

    print(f"  Registered: {len(manager.integrations)} integrations")

    # List integrations
    print("\n[2] Listing integrations:")
    for integration in manager.list_integrations():
        print(f"  - {integration.name} ({integration.config.get('type')}) - {integration.status.value}")

    # Test integrations
    print("\n[3] Testing integrations:")
    for name in manager.integrations.keys():
        result = manager.test_integration(name)
        status = "[OK]" if result["success"] else "[ERROR]"
        print(f"  {status} {name}: {result.get('message', result.get('error'))}")

    # Get stats
    print("\n[4] Integration statistics:")
    stats = manager.get_integration_stats()
    print(f"  Total: {stats['total']}")
    print(f"  Active: {stats['active']}")
    print(f"  Error: {stats['error']}")
    print(f"  By type: {stats['by_type']}")

    print("\n" + "=" * 60)
    print("[OK] Integration Manager test complete")
    print(f"\nIntegrations saved to: {manager.integrations_file}")
