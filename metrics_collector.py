"""
AI Employee - Metrics Collector
Real-time metrics collection and time-series data management
"""

import json
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from pathlib import Path
from collections import deque

from config import settings, logger


class MetricsCollector:
    """
    Real-time metrics collection system
    """

    def __init__(self, max_history: int = 1000):
        """
        Initialize metrics collector

        Args:
            max_history: Maximum number of data points to keep in memory
        """
        self.max_history = max_history
        self.metrics: Dict[str, deque] = {}
        self.metrics_file = settings.GOLD_ANALYTICS / "metrics_timeseries.json"

        # Load existing metrics
        self._load_metrics()

        logger.info("Metrics collector initialized")

    def _load_metrics(self):
        """Load metrics from file"""
        try:
            if self.metrics_file.exists():
                with open(self.metrics_file, 'r') as f:
                    data = json.load(f)

                for metric_name, values in data.get("metrics", {}).items():
                    self.metrics[metric_name] = deque(values, maxlen=self.max_history)

                logger.info(f"Loaded {len(self.metrics)} metric series")
            else:
                logger.info("No existing metrics found")

        except Exception as e:
            logger.error(f"Failed to load metrics: {e}")

    def _save_metrics(self):
        """Save metrics to file"""
        try:
            data = {
                "metrics": {
                    name: list(values)
                    for name, values in self.metrics.items()
                },
                "last_updated": datetime.now().isoformat()
            }

            self.metrics_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.metrics_file, 'w') as f:
                json.dump(data, f, indent=2)

        except Exception as e:
            logger.error(f"Failed to save metrics: {e}")

    def record(
        self,
        metric_name: str,
        value: float,
        timestamp: datetime = None,
        metadata: Dict[str, Any] = None
    ):
        """
        Record metric value

        Args:
            metric_name: Metric name
            value: Metric value
            timestamp: Timestamp (defaults to now)
            metadata: Additional metadata
        """
        try:
            if metric_name not in self.metrics:
                self.metrics[metric_name] = deque(maxlen=self.max_history)

            data_point = {
                "timestamp": (timestamp or datetime.now()).isoformat(),
                "value": value
            }

            if metadata:
                data_point["metadata"] = metadata

            self.metrics[metric_name].append(data_point)

            logger.debug(f"Metric recorded: {metric_name} = {value}")

        except Exception as e:
            logger.error(f"Failed to record metric: {e}")

    def get_latest(self, metric_name: str) -> Optional[Dict[str, Any]]:
        """
        Get latest value for metric

        Args:
            metric_name: Metric name

        Returns:
            Latest data point or None
        """
        if metric_name in self.metrics and self.metrics[metric_name]:
            return self.metrics[metric_name][-1]
        return None

    def get_history(
        self,
        metric_name: str,
        limit: int = None,
        since: datetime = None
    ) -> List[Dict[str, Any]]:
        """
        Get metric history

        Args:
            metric_name: Metric name
            limit: Maximum number of points to return
            since: Only return points after this timestamp

        Returns:
            List of data points
        """
        if metric_name not in self.metrics:
            return []

        points = list(self.metrics[metric_name])

        # Filter by timestamp
        if since:
            points = [
                p for p in points
                if datetime.fromisoformat(p["timestamp"]) >= since
            ]

        # Apply limit
        if limit:
            points = points[-limit:]

        return points

    def get_average(
        self,
        metric_name: str,
        window_minutes: int = None
    ) -> Optional[float]:
        """
        Get average value for metric

        Args:
            metric_name: Metric name
            window_minutes: Time window in minutes (None = all time)

        Returns:
            Average value or None
        """
        if metric_name not in self.metrics:
            return None

        points = list(self.metrics[metric_name])

        # Filter by time window
        if window_minutes:
            cutoff = datetime.now() - timedelta(minutes=window_minutes)
            points = [
                p for p in points
                if datetime.fromisoformat(p["timestamp"]) >= cutoff
            ]

        if not points:
            return None

        values = [p["value"] for p in points]
        return sum(values) / len(values)

    def get_min_max(
        self,
        metric_name: str,
        window_minutes: int = None
    ) -> Optional[Dict[str, float]]:
        """
        Get min and max values for metric

        Args:
            metric_name: Metric name
            window_minutes: Time window in minutes

        Returns:
            Dictionary with min and max values
        """
        if metric_name not in self.metrics:
            return None

        points = list(self.metrics[metric_name])

        # Filter by time window
        if window_minutes:
            cutoff = datetime.now() - timedelta(minutes=window_minutes)
            points = [
                p for p in points
                if datetime.fromisoformat(p["timestamp"]) >= cutoff
            ]

        if not points:
            return None

        values = [p["value"] for p in points]
        return {
            "min": min(values),
            "max": max(values),
            "range": max(values) - min(values)
        }

    def get_trend(
        self,
        metric_name: str,
        window_minutes: int = 60
    ) -> Optional[str]:
        """
        Get trend direction for metric

        Args:
            metric_name: Metric name
            window_minutes: Time window in minutes

        Returns:
            Trend direction: "up", "down", "stable", or None
        """
        if metric_name not in self.metrics:
            return None

        points = list(self.metrics[metric_name])

        # Filter by time window
        cutoff = datetime.now() - timedelta(minutes=window_minutes)
        points = [
            p for p in points
            if datetime.fromisoformat(p["timestamp"]) >= cutoff
        ]

        if len(points) < 2:
            return "stable"

        # Compare first half vs second half
        mid = len(points) // 2
        first_half = [p["value"] for p in points[:mid]]
        second_half = [p["value"] for p in points[mid:]]

        avg_first = sum(first_half) / len(first_half)
        avg_second = sum(second_half) / len(second_half)

        # Calculate percentage change
        if avg_first == 0:
            return "stable"

        change_percent = ((avg_second - avg_first) / avg_first) * 100

        if change_percent > 5:
            return "up"
        elif change_percent < -5:
            return "down"
        else:
            return "stable"

    def get_percentile(
        self,
        metric_name: str,
        percentile: float,
        window_minutes: int = None
    ) -> Optional[float]:
        """
        Get percentile value for metric

        Args:
            metric_name: Metric name
            percentile: Percentile (0-100)
            window_minutes: Time window in minutes

        Returns:
            Percentile value or None
        """
        if metric_name not in self.metrics:
            return None

        points = list(self.metrics[metric_name])

        # Filter by time window
        if window_minutes:
            cutoff = datetime.now() - timedelta(minutes=window_minutes)
            points = [
                p for p in points
                if datetime.fromisoformat(p["timestamp"]) >= cutoff
            ]

        if not points:
            return None

        values = sorted([p["value"] for p in points])
        index = int((percentile / 100) * len(values))
        index = min(index, len(values) - 1)

        return values[index]

    def get_summary(self, metric_name: str) -> Optional[Dict[str, Any]]:
        """
        Get comprehensive summary for metric

        Args:
            metric_name: Metric name

        Returns:
            Summary dictionary
        """
        if metric_name not in self.metrics:
            return None

        latest = self.get_latest(metric_name)
        avg = self.get_average(metric_name)
        min_max = self.get_min_max(metric_name)
        trend = self.get_trend(metric_name)
        p50 = self.get_percentile(metric_name, 50)
        p95 = self.get_percentile(metric_name, 95)

        return {
            "metric_name": metric_name,
            "latest": latest,
            "average": avg,
            "min": min_max["min"] if min_max else None,
            "max": min_max["max"] if min_max else None,
            "p50": p50,
            "p95": p95,
            "trend": trend,
            "data_points": len(self.metrics[metric_name])
        }

    def list_metrics(self) -> List[str]:
        """
        List all metric names

        Returns:
            List of metric names
        """
        return list(self.metrics.keys())

    def clear_metric(self, metric_name: str) -> bool:
        """
        Clear metric history

        Args:
            metric_name: Metric name

        Returns:
            True if cleared
        """
        if metric_name in self.metrics:
            del self.metrics[metric_name]
            self._save_metrics()
            logger.info(f"Metric cleared: {metric_name}")
            return True
        return False

    def save(self):
        """Save all metrics to file"""
        self._save_metrics()
        logger.info("Metrics saved")

    def get_stats(self) -> Dict[str, Any]:
        """
        Get collector statistics

        Returns:
            Statistics dictionary
        """
        total_points = sum(len(values) for values in self.metrics.values())

        return {
            "total_metrics": len(self.metrics),
            "total_data_points": total_points,
            "max_history": self.max_history,
            "metrics": list(self.metrics.keys())
        }


if __name__ == "__main__":
    # Test metrics collector
    print("Testing Metrics Collector...")
    print("=" * 60)

    # Create collector
    collector = MetricsCollector(max_history=100)

    # Test 1: Record metrics
    print("\n[1] Recording metrics...")
    for i in range(10):
        collector.record("cpu_usage", 50 + i * 2)
        collector.record("memory_usage", 70 + i)
        collector.record("task_count", 100 - i * 5)
    print(f"  Recorded 30 data points across 3 metrics")

    # Test 2: Get latest values
    print("\n[2] Getting latest values...")
    for metric in ["cpu_usage", "memory_usage", "task_count"]:
        latest = collector.get_latest(metric)
        if latest:
            print(f"  {metric}: {latest['value']}")

    # Test 3: Get averages
    print("\n[3] Getting averages...")
    for metric in ["cpu_usage", "memory_usage", "task_count"]:
        avg = collector.get_average(metric)
        print(f"  {metric}: {avg:.2f}")

    # Test 4: Get min/max
    print("\n[4] Getting min/max...")
    for metric in ["cpu_usage", "memory_usage"]:
        min_max = collector.get_min_max(metric)
        if min_max:
            print(f"  {metric}: min={min_max['min']}, max={min_max['max']}, range={min_max['range']}")

    # Test 5: Get trends
    print("\n[5] Getting trends...")
    for metric in ["cpu_usage", "memory_usage", "task_count"]:
        trend = collector.get_trend(metric, window_minutes=60)
        print(f"  {metric}: {trend}")

    # Test 6: Get percentiles
    print("\n[6] Getting percentiles...")
    metric = "cpu_usage"
    p50 = collector.get_percentile(metric, 50)
    p95 = collector.get_percentile(metric, 95)
    print(f"  {metric}: p50={p50}, p95={p95}")

    # Test 7: Get summary
    print("\n[7] Getting metric summary...")
    summary = collector.get_summary("cpu_usage")
    if summary:
        print(f"  Metric: {summary['metric_name']}")
        print(f"  Latest: {summary['latest']['value']}")
        print(f"  Average: {summary['average']:.2f}")
        print(f"  Min: {summary['min']}, Max: {summary['max']}")
        print(f"  Trend: {summary['trend']}")
        print(f"  Data points: {summary['data_points']}")

    # Test 8: List metrics
    print("\n[8] Listing all metrics...")
    metrics = collector.list_metrics()
    print(f"  Total metrics: {len(metrics)}")
    for metric in metrics:
        print(f"  - {metric}")

    # Test 9: Get statistics
    print("\n[9] Collector statistics...")
    stats = collector.get_stats()
    print(f"  Total metrics: {stats['total_metrics']}")
    print(f"  Total data points: {stats['total_data_points']}")
    print(f"  Max history: {stats['max_history']}")

    # Test 10: Save metrics
    print("\n[10] Saving metrics...")
    collector.save()
    print(f"  Metrics saved to: {collector.metrics_file}")

    print("\n" + "=" * 60)
    print("[OK] Metrics Collector test complete")
