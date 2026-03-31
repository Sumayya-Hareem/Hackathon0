"""
AI Employee - Performance Tracker
Tracks KPIs and performance metrics over time
"""

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any

from config import settings, logger
from analytics_engine import AnalyticsEngine


class PerformanceTracker:
    """
    Tracks key performance indicators (KPIs) over time
    """

    def __init__(self):
        self.analytics = AnalyticsEngine()
        self.metrics_file = settings.GOLD_ANALYTICS / "performance_metrics.json"
        self.metrics_history = self._load_metrics_history()
        logger.info("Performance tracker initialized")

    def _load_metrics_history(self) -> Dict[str, Any]:
        """Load historical metrics from file"""
        try:
            if self.metrics_file.exists():
                with open(self.metrics_file, 'r') as f:
                    return json.load(f)
            return {"snapshots": [], "kpis": {}}
        except Exception as e:
            logger.error(f"Failed to load metrics history: {e}")
            return {"snapshots": [], "kpis": {}}

    def _save_metrics_history(self):
        """Save metrics history to file"""
        try:
            self.metrics_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.metrics_file, 'w') as f:
                json.dump(self.metrics_history, f, indent=2)
            logger.debug("Metrics history saved")
        except Exception as e:
            logger.error(f"Failed to save metrics history: {e}")

    def capture_snapshot(self) -> Dict[str, Any]:
        """
        Capture current performance snapshot

        Returns:
            Performance snapshot with timestamp
        """
        logger.info("Capturing performance snapshot")

        # Get current metrics
        summary = self.analytics.generate_summary()

        snapshot = {
            "timestamp": datetime.now().isoformat(),
            "vault_stats": summary["vault_statistics"],
            "productivity": summary["productivity_metrics"],
            "actions_7d": summary["action_metrics_7d"]["total_actions"],
            "success_rate": summary["action_metrics_7d"]["success_rate"],
            "completion_rate": summary["productivity_metrics"]["completion_rate"]
        }

        # Add to history
        self.metrics_history["snapshots"].append(snapshot)

        # Keep only last 90 days
        cutoff_date = datetime.now() - timedelta(days=settings.METRICS_RETENTION_DAYS)
        self.metrics_history["snapshots"] = [
            s for s in self.metrics_history["snapshots"]
            if datetime.fromisoformat(s["timestamp"]) > cutoff_date
        ]

        # Save to file
        self._save_metrics_history()

        logger.info(f"Snapshot captured: {len(self.metrics_history['snapshots'])} total snapshots")
        return snapshot

    def get_kpi_summary(self) -> Dict[str, Any]:
        """
        Get summary of key performance indicators

        Returns:
            Dictionary with current KPIs
        """
        productivity = self.analytics.get_productivity_metrics()
        actions = self.analytics.get_action_metrics(days=7)

        kpis = {
            "completion_rate": {
                "value": productivity["completion_rate"],
                "unit": "%",
                "target": 80.0,
                "status": "good" if productivity["completion_rate"] >= 80 else "needs_improvement"
            },
            "success_rate": {
                "value": actions["success_rate"],
                "unit": "%",
                "target": 95.0,
                "status": "good" if actions["success_rate"] >= 95 else "needs_improvement"
            },
            "active_tasks": {
                "value": productivity["active_tasks"],
                "unit": "tasks",
                "target": 5,
                "status": "good" if productivity["active_tasks"] <= 10 else "needs_attention"
            },
            "weekly_actions": {
                "value": productivity["weekly_actions"],
                "unit": "actions",
                "target": 20,
                "status": "good" if productivity["weekly_actions"] >= 20 else "low_activity"
            }
        }

        logger.debug(f"KPI summary generated: {len(kpis)} indicators")
        return kpis

    def get_performance_trend(self, days: int = 30) -> Dict[str, Any]:
        """
        Analyze performance trend over time

        Args:
            days: Number of days to analyze

        Returns:
            Performance trend analysis
        """
        cutoff_date = datetime.now() - timedelta(days=days)

        # Filter snapshots
        recent_snapshots = [
            s for s in self.metrics_history["snapshots"]
            if datetime.fromisoformat(s["timestamp"]) > cutoff_date
        ]

        if len(recent_snapshots) < 2:
            return {
                "status": "insufficient_data",
                "snapshots_count": len(recent_snapshots),
                "message": "Need at least 2 snapshots for trend analysis"
            }

        # Calculate trends
        completion_rates = [s["completion_rate"] for s in recent_snapshots]
        success_rates = [s["success_rate"] for s in recent_snapshots]

        trend = {
            "period_days": days,
            "snapshots_analyzed": len(recent_snapshots),
            "completion_rate": {
                "current": completion_rates[-1],
                "average": sum(completion_rates) / len(completion_rates),
                "trend": self._calculate_trend(completion_rates)
            },
            "success_rate": {
                "current": success_rates[-1],
                "average": sum(success_rates) / len(success_rates),
                "trend": self._calculate_trend(success_rates)
            }
        }

        logger.info(f"Performance trend analyzed: {trend['snapshots_analyzed']} snapshots")
        return trend

    def _calculate_trend(self, values: List[float]) -> str:
        """Calculate trend direction from values"""
        if len(values) < 2:
            return "stable"

        first_half = sum(values[:len(values)//2]) / (len(values)//2)
        second_half = sum(values[len(values)//2:]) / (len(values) - len(values)//2)

        if second_half > first_half * 1.1:
            return "improving"
        elif second_half < first_half * 0.9:
            return "declining"
        else:
            return "stable"

    def get_performance_score(self) -> Dict[str, Any]:
        """
        Calculate overall performance score (0-100)

        Returns:
            Performance score with breakdown
        """
        kpis = self.get_kpi_summary()

        # Calculate weighted score
        weights = {
            "completion_rate": 0.3,
            "success_rate": 0.3,
            "active_tasks": 0.2,
            "weekly_actions": 0.2
        }

        score_components = {}
        total_score = 0

        for kpi_name, kpi_data in kpis.items():
            # Normalize to 0-100 scale
            if kpi_name == "active_tasks":
                # Lower is better for active tasks
                component_score = max(0, 100 - (kpi_data["value"] * 10))
            else:
                # Higher is better for rates
                component_score = min(100, kpi_data["value"])

            score_components[kpi_name] = component_score
            total_score += component_score * weights[kpi_name]

        performance = {
            "overall_score": round(total_score, 1),
            "grade": self._get_grade(total_score),
            "components": score_components,
            "weights": weights
        }

        logger.info(f"Performance score: {performance['overall_score']}/100 ({performance['grade']})")
        return performance

    def _get_grade(self, score: float) -> str:
        """Convert score to letter grade"""
        if score >= 90:
            return "A"
        elif score >= 80:
            return "B"
        elif score >= 70:
            return "C"
        elif score >= 60:
            return "D"
        else:
            return "F"


if __name__ == "__main__":
    # Test performance tracker
    print("Testing Performance Tracker...")
    print("=" * 60)

    tracker = PerformanceTracker()

    # Capture snapshot
    print("\n[1] Capturing performance snapshot...")
    snapshot = tracker.capture_snapshot()
    print(f"  Timestamp: {snapshot['timestamp']}")
    print(f"  Completion rate: {snapshot['completion_rate']:.1f}%")
    print(f"  Success rate: {snapshot['success_rate']:.1f}%")

    # Get KPI summary
    print("\n[2] KPI Summary:")
    kpis = tracker.get_kpi_summary()
    for kpi_name, kpi_data in kpis.items():
        print(f"  {kpi_name}: {kpi_data['value']:.1f}{kpi_data['unit']} ({kpi_data['status']})")

    # Get performance score
    print("\n[3] Performance Score:")
    score = tracker.get_performance_score()
    print(f"  Overall: {score['overall_score']}/100 (Grade: {score['grade']})")
    print(f"  Components:")
    for component, value in score['components'].items():
        print(f"    {component}: {value:.1f}")

    # Get performance trend
    print("\n[4] Performance Trend (30 days):")
    trend = tracker.get_performance_trend(days=30)
    if trend.get("status") == "insufficient_data":
        print(f"  {trend['message']}")
    else:
        print(f"  Snapshots analyzed: {trend['snapshots_analyzed']}")
        print(f"  Completion rate trend: {trend['completion_rate']['trend']}")
        print(f"  Success rate trend: {trend['success_rate']['trend']}")

    print("\n" + "=" * 60)
    print("[OK] Performance Tracker test complete")
    print(f"\nMetrics saved to: {tracker.metrics_file}")
