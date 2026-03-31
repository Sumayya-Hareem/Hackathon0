"""
AI Employee - Integration Tests
Unit tests for integration framework
"""

import unittest
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from integration_manager import IntegrationManager, IntegrationStatus
from api_client import APIClient, HTTPMethod


class TestIntegrationManager(unittest.TestCase):
    """Test integration manager functionality"""

    def setUp(self):
        self.manager = IntegrationManager()

    def test_register_integration(self):
        """Test integration registration"""
        result = self.manager.register_integration(
            name="test_integration",
            integration_type="api",
            config={"endpoint": "https://api.example.com"}
        )

        self.assertTrue(result)
        self.assertIn("test_integration", self.manager.integrations)

    def test_get_integration(self):
        """Test getting integration by name"""
        self.manager.register_integration(
            name="test_get",
            integration_type="api",
            config={}
        )

        integration = self.manager.get_integration("test_get")
        self.assertIsNotNone(integration)
        self.assertEqual(integration.name, "test_get")

    def test_list_integrations(self):
        """Test listing integrations"""
        integrations = self.manager.list_integrations()
        self.assertIsInstance(integrations, list)

    def test_get_integration_stats(self):
        """Test integration statistics"""
        stats = self.manager.get_integration_stats()

        self.assertIn('total', stats)
        self.assertIn('active', stats)
        self.assertIn('by_type', stats)


class TestAPIClient(unittest.TestCase):
    """Test API client functionality"""

    def setUp(self):
        self.client = APIClient(
            base_url="https://jsonplaceholder.typicode.com",
            timeout=10
        )

    def test_get_request(self):
        """Test GET request"""
        result = self.client.get("/posts/1")

        self.assertTrue(result["success"])
        self.assertEqual(result["status_code"], 200)
        self.assertIn("data", result)

    def test_post_request(self):
        """Test POST request"""
        result = self.client.post("/posts", data={
            "title": "Test",
            "body": "Test body",
            "userId": 1
        })

        self.assertTrue(result["success"])
        self.assertIn("status_code", result)

    def test_error_handling(self):
        """Test error handling"""
        result = self.client.get("/invalid-endpoint-xyz")

        self.assertFalse(result["success"])
        self.assertIn("error", result)


if __name__ == '__main__':
    print("Running Integration Tests...")
    print("=" * 60)

    # Run tests
    unittest.main(verbosity=2)
