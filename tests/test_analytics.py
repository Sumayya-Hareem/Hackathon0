"""
AI Employee - Analytics Tests
Unit tests for analytics engine, report generator, and performance tracker
"""

import unittest
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from analytics_engine import AnalyticsEngine
from report_generator import ReportGenerator
from performance_tracker import PerformanceTracker


class TestAnalyticsEngine(unittest.TestCase):
    """Test analytics engine functionality"""

    def setUp(self):
        self.engine = AnalyticsEngine()

    def test_get_vault_statistics(self):
        """Test vault statistics calculation"""
        stats = self.engine.get_vault_statistics()

        self.assertIn('grand_total', stats)
        self.assertIn('bronze_total', stats)
        self.assertIn('silver_total', stats)
        self.assertIn('gold_total', stats)
        self.assertIsInstance(stats['grand_total'], int)

    def test_calculate_completion_rate(self):
        """Test completion rate calculation"""
        rate = self.engine.calculate_completion_rate()

        self.assertIsInstance(rate, float)
        self.assertGreaterEqual(rate, 0.0)
        self.assertLessEqual(rate, 100.0)

    def test_get_action_metrics(self):
        """Test action metrics retrieval"""
        metrics = self.engine.get_action_metrics(days=7)

        self.assertIn('total_actions', metrics)
        self.assertIn('success_rate', metrics)
        self.assertIn('by_status', metrics)
        self.assertIn('by_type', metrics)

    def test_get_productivity_metrics(self):
        """Test productivity metrics"""
        metrics = self.engine.get_productivity_metrics()

        self.assertIn('completion_rate', metrics)
        self.assertIn('active_tasks', metrics)
        self.assertIn('completed_tasks', metrics)

    def test_generate_summary(self):
        """Test summary generation"""
        summary = self.engine.generate_summary()

        self.assertIn('generated_at', summary)
        self.assertIn('vault_statistics', summary)
        self.assertIn('productivity_metrics', summary)


class TestReportGenerator(unittest.TestCase):
    """Test report generator functionality"""

    def setUp(self):
        self.generator = ReportGenerator()

    def test_generate_daily_report(self):
        """Test daily report generation"""
        report_path = self.generator.generate_daily_report()

        self.assertTrue(report_path.exists())
        self.assertTrue(report_path.name.startswith('Daily_Report_'))
        self.assertEqual(report_path.suffix, '.md')

    def test_generate_weekly_report(self):
        """Test weekly report generation"""
        report_path = self.generator.generate_weekly_report()

        self.assertTrue(report_path.exists())
        self.assertTrue(report_path.name.startswith('Weekly_Report_'))
        self.assertEqual(report_path.suffix, '.md')


class TestPerformanceTracker(unittest.TestCase):
    """Test performance tracker functionality"""

    def setUp(self):
        self.tracker = PerformanceTracker()

    def test_capture_snapshot(self):
        """Test snapshot capture"""
        snapshot = self.tracker.capture_snapshot()

        self.assertIn('timestamp', snapshot)
        self.assertIn('completion_rate', snapshot)
        self.assertIn('success_rate', snapshot)

    def test_get_kpi_summary(self):
        """Test KPI summary"""
        kpis = self.tracker.get_kpi_summary()

        self.assertIn('completion_rate', kpis)
        self.assertIn('success_rate', kpis)
        self.assertIn('active_tasks', kpis)
        self.assertIn('weekly_actions', kpis)

    def test_get_performance_score(self):
        """Test performance score calculation"""
        score = self.tracker.get_performance_score()

        self.assertIn('overall_score', score)
        self.assertIn('grade', score)
        self.assertGreaterEqual(score['overall_score'], 0)
        self.assertLessEqual(score['overall_score'], 100)


if __name__ == '__main__':
    print("Running Analytics Tests...")
    print("=" * 60)

    # Run tests
    unittest.main(verbosity=2)
