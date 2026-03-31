"""
AI Employee - Analytics Engine
Calculates metrics and generates insights from vault data
"""

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any
from collections import defaultdict

from config import settings, logger


class AnalyticsEngine:
    """
    Analytics engine for calculating metrics and generating insights
    """

    def __init__(self):
        self.vault_path = settings.VAULT_PATH
        self.action_log_path = settings.SILVER_WATCHERS / "action_log.json"
        logger.info("Analytics engine initialized")

    def load_action_log(self) -> Dict[str, Any]:
        """Load action log from Silver/Watchers"""
        try:
            if self.action_log_path.exists():
                with open(self.action_log_path, 'r') as f:
                    return json.load(f)
            return {"actions": [], "total_count": 0}
        except Exception as e:
            logger.error(f"Failed to load action log: {e}")
            return {"actions": [], "total_count": 0}

    def get_vault_statistics(self) -> Dict[str, int]:
        """
        Get current vault statistics

        Returns:
            Dictionary with file counts per folder
        """
        stats = {}

        # Bronze tier
        for folder_name in ["Inbox", "Needs_Action", "Done"]:
            folder_path = settings.VAULT_PATH / "Bronze" / folder_name
            count = len([f for f in folder_path.glob("*.md") if f.name != "README.md"])
            stats[f"bronze_{folder_name.lower()}"] = count

        # Silver tier
        for folder_name in ["Pending_Approval", "Approved", "Rejected", "Plans"]:
            folder_path = settings.VAULT_PATH / "Silver" / folder_name
            count = len([f for f in folder_path.glob("*.md") if f.name != "README.md"])
            stats[f"silver_{folder_name.lower()}"] = count

        # Gold tier
        for folder_name in ["Analytics", "Integrations", "Workflows", "Templates"]:
            folder_path = settings.VAULT_PATH / "Gold" / folder_name
            count = len([f for f in folder_path.glob("*.md") if f.name != "README.md"])
            stats[f"gold_{folder_name.lower()}"] = count

        # Totals
        stats["bronze_total"] = sum(v for k, v in stats.items() if k.startswith("bronze_"))
        stats["silver_total"] = sum(v for k, v in stats.items() if k.startswith("silver_"))
        stats["gold_total"] = sum(v for k, v in stats.items() if k.startswith("gold_"))
        stats["grand_total"] = stats["bronze_total"] + stats["silver_total"] + stats["gold_total"]

        logger.debug(f"Vault statistics calculated: {stats['grand_total']} total files")
        return stats

    def calculate_completion_rate(self) -> float:
        """
        Calculate task completion rate

        Returns:
            Completion rate as percentage (0-100)
        """
        stats = self.get_vault_statistics()
        total_tasks = stats["bronze_needs_action"] + stats["bronze_done"]

        if total_tasks == 0:
            return 0.0

        completion_rate = (stats["bronze_done"] / total_tasks) * 100
        logger.debug(f"Completion rate: {completion_rate:.1f}%")
        return completion_rate

    def get_action_metrics(self, days: int = 7) -> Dict[str, Any]:
        """
        Get action metrics for the last N days

        Args:
            days: Number of days to analyze

        Returns:
            Dictionary with action metrics
        """
        action_log = self.load_action_log()
        cutoff_date = datetime.now() - timedelta(days=days)

        # Filter actions by date
        recent_actions = [
            action for action in action_log.get("actions", [])
            if datetime.fromisoformat(action["timestamp"]) > cutoff_date
        ]

        # Count by status
        status_counts = defaultdict(int)
        for action in recent_actions:
            status_counts[action["status"]] += 1

        # Count by type
        type_counts = defaultdict(int)
        for action in recent_actions:
            type_counts[action["action_type"]] += 1

        metrics = {
            "period_days": days,
            "total_actions": len(recent_actions),
            "by_status": dict(status_counts),
            "by_type": dict(type_counts),
            "success_rate": self._calculate_success_rate(recent_actions)
        }

        logger.info(f"Action metrics calculated for last {days} days: {metrics['total_actions']} actions")
        return metrics

    def _calculate_success_rate(self, actions: List[Dict]) -> float:
        """Calculate success rate from actions"""
        if not actions:
            return 0.0

        success_count = sum(
            1 for action in actions
            if action["status"] in ["EXECUTED_SUCCESS", "APPROVED"]
        )

        return (success_count / len(actions)) * 100

    def get_productivity_metrics(self) -> Dict[str, Any]:
        """
        Calculate productivity metrics

        Returns:
            Dictionary with productivity metrics
        """
        stats = self.get_vault_statistics()
        action_metrics = self.get_action_metrics(days=7)

        metrics = {
            "completion_rate": self.calculate_completion_rate(),
            "active_tasks": stats["bronze_needs_action"],
            "completed_tasks": stats["bronze_done"],
            "pending_approvals": stats["silver_pending_approval"],
            "weekly_actions": action_metrics["total_actions"],
            "success_rate": action_metrics["success_rate"],
            "total_items_managed": stats["grand_total"]
        }

        logger.info(f"Productivity metrics calculated: {metrics['completion_rate']:.1f}% completion rate")
        return metrics

    def get_trend_analysis(self, days: int = 30) -> Dict[str, Any]:
        """
        Analyze trends over time

        Args:
            days: Number of days to analyze

        Returns:
            Dictionary with trend analysis
        """
        action_log = self.load_action_log()
        cutoff_date = datetime.now() - timedelta(days=days)

        # Filter actions by date
        recent_actions = [
            action for action in action_log.get("actions", [])
            if datetime.fromisoformat(action["timestamp"]) > cutoff_date
        ]

        # Group by day
        daily_counts = defaultdict(int)
        for action in recent_actions:
            date = datetime.fromisoformat(action["timestamp"]).date()
            daily_counts[str(date)] += 1

        # Calculate trend
        dates = sorted(daily_counts.keys())
        if len(dates) >= 2:
            first_half = sum(daily_counts[d] for d in dates[:len(dates)//2])
            second_half = sum(daily_counts[d] for d in dates[len(dates)//2:])
            trend = "increasing" if second_half > first_half else "decreasing" if second_half < first_half else "stable"
        else:
            trend = "insufficient_data"

        analysis = {
            "period_days": days,
            "total_actions": len(recent_actions),
            "daily_average": len(recent_actions) / days if days > 0 else 0,
            "trend": trend,
            "daily_breakdown": dict(daily_counts)
        }

        logger.info(f"Trend analysis: {trend} over {days} days")
        return analysis

    def generate_summary(self) -> Dict[str, Any]:
        """
        Generate comprehensive analytics summary

        Returns:
            Complete analytics summary
        """
        summary = {
            "generated_at": datetime.now().isoformat(),
            "vault_statistics": self.get_vault_statistics(),
            "productivity_metrics": self.get_productivity_metrics(),
            "action_metrics_7d": self.get_action_metrics(days=7),
            "action_metrics_30d": self.get_action_metrics(days=30),
            "trend_analysis": self.get_trend_analysis(days=30)
        }

        logger.info("Analytics summary generated")
        return summary


if __name__ == "__main__":
    # Test analytics engine
    print("Testing Analytics Engine...")
    print("=" * 60)

    engine = AnalyticsEngine()

    # Test vault statistics
    print("\n[1] Vault Statistics:")
    stats = engine.get_vault_statistics()
    print(f"  Total files: {stats['grand_total']}")
    print(f"  Bronze: {stats['bronze_total']}")
    print(f"  Silver: {stats['silver_total']}")
    print(f"  Gold: {stats['gold_total']}")

    # Test completion rate
    print("\n[2] Completion Rate:")
    completion = engine.calculate_completion_rate()
    print(f"  {completion:.1f}%")

    # Test action metrics
    print("\n[3] Action Metrics (7 days):")
    metrics = engine.get_action_metrics(days=7)
    print(f"  Total actions: {metrics['total_actions']}")
    print(f"  Success rate: {metrics['success_rate']:.1f}%")

    # Test productivity metrics
    print("\n[4] Productivity Metrics:")
    productivity = engine.get_productivity_metrics()
    print(f"  Active tasks: {productivity['active_tasks']}")
    print(f"  Completed: {productivity['completed_tasks']}")
    print(f"  Completion rate: {productivity['completion_rate']:.1f}%")

    # Test trend analysis
    print("\n[5] Trend Analysis (30 days):")
    trends = engine.get_trend_analysis(days=30)
    print(f"  Trend: {trends['trend']}")
    print(f"  Daily average: {trends['daily_average']:.1f} actions")

    print("\n" + "=" * 60)
    print("[OK] Analytics Engine test complete")
