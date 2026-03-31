"""
AI Employee - Monitoring Tests
Unit tests for health check and metrics collection
"""

import unittest
from pathlib import Path
import sys
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from health_check import HealthCheck, HealthStatus
from metrics_collector import MetricsCollector


class TestHealthCheck(unittest.TestCase):
    """Test health check functionality"""

    def setUp(self):
        self.health = HealthCheck()

    def test_run_single_check(self):
        """Test running single health check"""
        result = self.health.run_check("disk_space")

        self.assertIn("check", result)
        self.assertIn("status", result)
        self.assertIn("message", result)
        self.assertIn("details", result)
        self.assertIn("timestamp", result)

    def test_run_all_checks(self):
        """Test running all health checks"""
        report = self.health.run_all_checks()

        self.assertIn("overall_status", report)
        self.assertIn("health_score", report)
        self.assertIn("checks", report)
        self.assertIn("summary", report)

        # Verify summary
        summary = report["summary"]
        self.assertIn("total_checks", summary)
        self.assertIn("healthy", summary)
        self.assertIn("degraded", summary)
        self.assertIn("unhealthy", summary)

    def test_health_score_calculation(self):
        """Test health score calculation"""
        report = self.health.run_all_checks()
        score = report["health_score"]

        self.assertIsInstance(score, int)
        self.assertGreaterEqual(score, 0)
        self.assertLessEqual(score, 100)

    def test_disk_space_check(self):
        """Test disk space check"""
        result = self.health.run_check("disk_space")

        self.assertEqual(result["check"], "disk_space")
        self.assertIn(result["status"], [s.value for s in HealthStatus])
        self.assertIn("total_gb", result["details"])
        self.assertIn("free_gb", result["details"])
        self.assertIn("percent_used", result["details"])

    def test_memory_check(self):
        """Test memory check"""
        result = self.health.run_check("memory")

        self.assertEqual(result["check"], "memory")
        self.assertIn("total_gb", result["details"])
        self.assertIn("available_gb", result["details"])
        self.assertIn("percent_used", result["details"])

    def test_cpu_check(self):
        """Test CPU check"""
        result = self.health.run_check("cpu")

        self.assertEqual(result["check"], "cpu")
        self.assertIn("cpu_percent", result["details"])
        self.assertIn("cpu_count", result["details"])

    def test_vault_structure_check(self):
        """Test vault structure check"""
        result = self.health.run_check("vault_structure")

        self.assertEqual(result["check"], "vault_structure")
        self.assertIn("total_folders", result["details"])
        self.assertIn("missing_folders", result["details"])

    def test_config_files_check(self):
        """Test config files check"""
        result = self.health.run_check("config_files")

        self.assertEqual(result["check"], "config_files")
        self.assertIn("total_files", result["details"])
        self.assertIn("missing_files", result["details"])

    def test_get_latest_report(self):
        """Test getting latest report"""
        # Run checks to generate report
        self.health.run_all_checks()

        # Get latest report
        report = self.health.get_latest_report()

        self.assertIsNotNone(report)
        self.assertIn("overall_status", report)
        self.assertIn("health_score", report)

    def test_health_summary(self):
        """Test health summary generation"""
        summary = self.health.get_health_summary()

        self.assertIsInstance(summary, str)
        self.assertIn("System Health Report", summary)
        self.assertIn("Status:", summary)
        self.assertIn("Score:", summary)


class TestMetricsCollector(unittest.TestCase):
    """Test metrics collector functionality"""

    def setUp(self):
        self.collector = MetricsCollector(max_history=100)

    def test_record_metric(self):
        """Test recording metric"""
        self.collector.record("test_metric", 42.5)

        latest = self.collector.get_latest("test_metric")
        self.assertIsNotNone(latest)
        self.assertEqual(latest["value"], 42.5)

    def test_get_latest(self):
        """Test getting latest value"""
        self.collector.record("test_latest", 10)
        self.collector.record("test_latest", 20)
        self.collector.record("test_latest", 30)

        latest = self.collector.get_latest("test_latest")
        self.assertEqual(latest["value"], 30)

    def test_get_history(self):
        """Test getting metric history"""
        for i in range(5):
            self.collector.record("test_history", i * 10)

        history = self.collector.get_history("test_history")
        self.assertEqual(len(history), 5)

    def test_get_history_with_limit(self):
        """Test getting history with limit"""
        for i in range(10):
            self.collector.record("test_limit", i)

        history = self.collector.get_history("test_limit", limit=5)
        self.assertEqual(len(history), 5)

    def test_get_average(self):
        """Test calculating average"""
        values = [10, 20, 30, 40, 50]
        for value in values:
            self.collector.record("test_avg", value)

        avg = self.collector.get_average("test_avg")
        self.assertEqual(avg, 30.0)

    def test_get_min_max(self):
        """Test getting min and max"""
        values = [10, 50, 30, 20, 40]
        for value in values:
            self.collector.record("test_minmax", value)

        min_max = self.collector.get_min_max("test_minmax")
        self.assertEqual(min_max["min"], 10)
        self.assertEqual(min_max["max"], 50)
        self.assertEqual(min_max["range"], 40)

    def test_get_trend_up(self):
        """Test detecting upward trend"""
        # Record increasing values
        for i in range(10):
            self.collector.record("test_trend_up", i * 10)

        trend = self.collector.get_trend("test_trend_up")
        self.assertEqual(trend, "up")

    def test_get_trend_down(self):
        """Test detecting downward trend"""
        # Record decreasing values
        for i in range(10):
            self.collector.record("test_trend_down", 100 - i * 10)

        trend = self.collector.get_trend("test_trend_down")
        self.assertEqual(trend, "down")

    def test_get_trend_stable(self):
        """Test detecting stable trend"""
        # Record stable values
        for i in range(10):
            self.collector.record("test_trend_stable", 50)

        trend = self.collector.get_trend("test_trend_stable")
        self.assertEqual(trend, "stable")

    def test_get_percentile(self):
        """Test calculating percentile"""
        values = list(range(1, 101))  # 1 to 100
        for value in values:
            self.collector.record("test_percentile", value)

        p50 = self.collector.get_percentile("test_percentile", 50)
        p95 = self.collector.get_percentile("test_percentile", 95)

        self.assertAlmostEqual(p50, 50, delta=5)
        self.assertAlmostEqual(p95, 95, delta=5)

    def test_get_summary(self):
        """Test getting metric summary"""
        for i in range(10):
            self.collector.record("test_summary", i * 10)

        summary = self.collector.get_summary("test_summary")

        self.assertIsNotNone(summary)
        self.assertIn("metric_name", summary)
        self.assertIn("latest", summary)
        self.assertIn("average", summary)
        self.assertIn("min", summary)
        self.assertIn("max", summary)
        self.assertIn("trend", summary)

    def test_list_metrics(self):
        """Test listing metrics"""
        self.collector.record("metric1", 10)
        self.collector.record("metric2", 20)
        self.collector.record("metric3", 30)

        metrics = self.collector.list_metrics()
        self.assertIn("metric1", metrics)
        self.assertIn("metric2", metrics)
        self.assertIn("metric3", metrics)

    def test_clear_metric(self):
        """Test clearing metric"""
        self.collector.record("test_clear", 42)
        self.assertTrue("test_clear" in self.collector.list_metrics())

        result = self.collector.clear_metric("test_clear")
        self.assertTrue(result)
        self.assertFalse("test_clear" in self.collector.list_metrics())

    def test_get_stats(self):
        """Test getting collector statistics"""
        self.collector.record("stat1", 10)
        self.collector.record("stat2", 20)

        stats = self.collector.get_stats()

        self.assertIn("total_metrics", stats)
        self.assertIn("total_data_points", stats)
        self.assertIn("max_history", stats)
        self.assertGreaterEqual(stats["total_metrics"], 2)

    def test_max_history_limit(self):
        """Test max history limit"""
        collector = MetricsCollector(max_history=5)

        # Record more than max_history
        for i in range(10):
            collector.record("test_limit", i)

        history = collector.get_history("test_limit")
        self.assertEqual(len(history), 5)

    def test_record_with_metadata(self):
        """Test recording with metadata"""
        self.collector.record(
            "test_metadata",
            42,
            metadata={"source": "test", "tag": "important"}
        )

        latest = self.collector.get_latest("test_metadata")
        self.assertIn("metadata", latest)
        self.assertEqual(latest["metadata"]["source"], "test")


if __name__ == '__main__':
    print("Running Monitoring System Tests...")
    print("=" * 60)

    # Run tests
    unittest.main(verbosity=2)
