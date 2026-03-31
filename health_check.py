"""
AI Employee - Health Check System
System health monitoring and status reporting
"""

import psutil
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path
from enum import Enum

from config import settings, logger


class HealthStatus(Enum):
    """Health status levels"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


class HealthCheck:
    """
    System health monitoring
    """

    def __init__(self):
        """Initialize health check system"""
        self.health_file = settings.GOLD_ANALYTICS / "system_health.json"
        self.checks: Dict[str, callable] = {}

        # Register built-in checks
        self._register_builtin_checks()

        logger.info("Health check system initialized")

    def _register_builtin_checks(self):
        """Register built-in health checks"""
        self.register_check("disk_space", self._check_disk_space)
        self.register_check("memory", self._check_memory)
        self.register_check("cpu", self._check_cpu)
        self.register_check("vault_structure", self._check_vault_structure)
        self.register_check("config_files", self._check_config_files)

    def register_check(self, name: str, check_func: callable):
        """
        Register health check

        Args:
            name: Check name
            check_func: Check function that returns (status, message, details)
        """
        self.checks[name] = check_func
        logger.info(f"Health check registered: {name}")

    def _check_disk_space(self) -> tuple:
        """Check disk space availability"""
        try:
            usage = psutil.disk_usage(str(settings.PROJECT_ROOT))
            percent_used = usage.percent

            if percent_used < 80:
                status = HealthStatus.HEALTHY
                message = f"Disk space healthy ({percent_used}% used)"
            elif percent_used < 90:
                status = HealthStatus.DEGRADED
                message = f"Disk space getting low ({percent_used}% used)"
            else:
                status = HealthStatus.UNHEALTHY
                message = f"Disk space critical ({percent_used}% used)"

            details = {
                "total_gb": round(usage.total / (1024**3), 2),
                "used_gb": round(usage.used / (1024**3), 2),
                "free_gb": round(usage.free / (1024**3), 2),
                "percent_used": percent_used
            }

            return status, message, details

        except Exception as e:
            return HealthStatus.UNKNOWN, f"Failed to check disk space: {e}", {}

    def _check_memory(self) -> tuple:
        """Check memory usage"""
        try:
            memory = psutil.virtual_memory()
            percent_used = memory.percent

            if percent_used < 80:
                status = HealthStatus.HEALTHY
                message = f"Memory healthy ({percent_used}% used)"
            elif percent_used < 90:
                status = HealthStatus.DEGRADED
                message = f"Memory usage high ({percent_used}% used)"
            else:
                status = HealthStatus.UNHEALTHY
                message = f"Memory critical ({percent_used}% used)"

            details = {
                "total_gb": round(memory.total / (1024**3), 2),
                "available_gb": round(memory.available / (1024**3), 2),
                "used_gb": round(memory.used / (1024**3), 2),
                "percent_used": percent_used
            }

            return status, message, details

        except Exception as e:
            return HealthStatus.UNKNOWN, f"Failed to check memory: {e}", {}

    def _check_cpu(self) -> tuple:
        """Check CPU usage"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)

            if cpu_percent < 70:
                status = HealthStatus.HEALTHY
                message = f"CPU healthy ({cpu_percent}% used)"
            elif cpu_percent < 85:
                status = HealthStatus.DEGRADED
                message = f"CPU usage high ({cpu_percent}% used)"
            else:
                status = HealthStatus.UNHEALTHY
                message = f"CPU critical ({cpu_percent}% used)"

            details = {
                "cpu_percent": cpu_percent,
                "cpu_count": psutil.cpu_count(),
                "cpu_freq_mhz": psutil.cpu_freq().current if psutil.cpu_freq() else None
            }

            return status, message, details

        except Exception as e:
            return HealthStatus.UNKNOWN, f"Failed to check CPU: {e}", {}

    def _check_vault_structure(self) -> tuple:
        """Check vault folder structure"""
        try:
            required_folders = [
                settings.BRONZE_INBOX,
                settings.BRONZE_NEEDS_ACTION,
                settings.BRONZE_DONE,
                settings.GOLD_ANALYTICS,
                settings.GOLD_INTEGRATIONS,
                settings.GOLD_WORKFLOWS,
                settings.GOLD_TEMPLATES
            ]

            missing = []
            for folder in required_folders:
                if not folder.exists():
                    missing.append(str(folder))

            if not missing:
                status = HealthStatus.HEALTHY
                message = "All vault folders present"
            else:
                status = HealthStatus.UNHEALTHY
                message = f"Missing {len(missing)} vault folders"

            details = {
                "total_folders": len(required_folders),
                "missing_folders": missing,
                "vault_path": str(settings.VAULT_PATH)
            }

            return status, message, details

        except Exception as e:
            return HealthStatus.UNKNOWN, f"Failed to check vault structure: {e}", {}

    def _check_config_files(self) -> tuple:
        """Check configuration files"""
        try:
            config_files = [
                settings.PROJECT_ROOT / "config" / "settings.py",
                settings.PROJECT_ROOT / "config" / "logging_config.py"
            ]

            missing = []
            for file in config_files:
                if not file.exists():
                    missing.append(str(file))

            if not missing:
                status = HealthStatus.HEALTHY
                message = "All config files present"
            else:
                status = HealthStatus.UNHEALTHY
                message = f"Missing {len(missing)} config files"

            details = {
                "total_files": len(config_files),
                "missing_files": missing
            }

            return status, message, details

        except Exception as e:
            return HealthStatus.UNKNOWN, f"Failed to check config files: {e}", {}

    def run_check(self, check_name: str) -> Dict[str, Any]:
        """
        Run single health check

        Args:
            check_name: Name of check to run

        Returns:
            Check result dictionary
        """
        if check_name not in self.checks:
            return {
                "check": check_name,
                "status": HealthStatus.UNKNOWN.value,
                "message": "Check not found",
                "details": {},
                "timestamp": datetime.now().isoformat()
            }

        try:
            check_func = self.checks[check_name]
            status, message, details = check_func()

            return {
                "check": check_name,
                "status": status.value,
                "message": message,
                "details": details,
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Health check failed: {check_name} - {e}")
            return {
                "check": check_name,
                "status": HealthStatus.UNKNOWN.value,
                "message": f"Check error: {e}",
                "details": {},
                "timestamp": datetime.now().isoformat()
            }

    def run_all_checks(self) -> Dict[str, Any]:
        """
        Run all health checks

        Returns:
            Complete health report
        """
        results = []

        for check_name in self.checks.keys():
            result = self.run_check(check_name)
            results.append(result)

        # Calculate overall health
        overall_status = self._calculate_overall_status(results)
        health_score = self._calculate_health_score(results)

        report = {
            "timestamp": datetime.now().isoformat(),
            "overall_status": overall_status.value,
            "health_score": health_score,
            "checks": results,
            "summary": {
                "total_checks": len(results),
                "healthy": sum(1 for r in results if r["status"] == HealthStatus.HEALTHY.value),
                "degraded": sum(1 for r in results if r["status"] == HealthStatus.DEGRADED.value),
                "unhealthy": sum(1 for r in results if r["status"] == HealthStatus.UNHEALTHY.value),
                "unknown": sum(1 for r in results if r["status"] == HealthStatus.UNKNOWN.value)
            }
        }

        # Save report
        self._save_health_report(report)

        logger.info(f"Health check complete: {overall_status.value} (score: {health_score})")
        return report

    def _calculate_overall_status(self, results: List[Dict]) -> HealthStatus:
        """Calculate overall health status"""
        statuses = [r["status"] for r in results]

        if HealthStatus.UNHEALTHY.value in statuses:
            return HealthStatus.UNHEALTHY
        elif HealthStatus.DEGRADED.value in statuses:
            return HealthStatus.DEGRADED
        elif HealthStatus.UNKNOWN.value in statuses:
            return HealthStatus.DEGRADED
        else:
            return HealthStatus.HEALTHY

    def _calculate_health_score(self, results: List[Dict]) -> int:
        """
        Calculate health score (0-100)

        Returns:
            Health score
        """
        if not results:
            return 0

        score = 0
        for result in results:
            status = result["status"]
            if status == HealthStatus.HEALTHY.value:
                score += 100
            elif status == HealthStatus.DEGRADED.value:
                score += 50
            elif status == HealthStatus.UNHEALTHY.value:
                score += 0
            else:  # UNKNOWN
                score += 25

        return round(score / len(results))

    def _save_health_report(self, report: Dict[str, Any]):
        """Save health report to file"""
        try:
            self.health_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.health_file, 'w') as f:
                json.dump(report, f, indent=2)

        except Exception as e:
            logger.error(f"Failed to save health report: {e}")

    def get_latest_report(self) -> Optional[Dict[str, Any]]:
        """
        Get latest health report

        Returns:
            Latest report or None
        """
        try:
            if self.health_file.exists():
                with open(self.health_file, 'r') as f:
                    return json.load(f)
            return None

        except Exception as e:
            logger.error(f"Failed to load health report: {e}")
            return None

    def get_health_summary(self) -> str:
        """
        Get human-readable health summary

        Returns:
            Health summary string
        """
        report = self.run_all_checks()

        summary = f"""
System Health Report
====================
Status: {report['overall_status'].upper()}
Score: {report['health_score']}/100
Timestamp: {report['timestamp']}

Checks Summary:
- Healthy: {report['summary']['healthy']}
- Degraded: {report['summary']['degraded']}
- Unhealthy: {report['summary']['unhealthy']}
- Unknown: {report['summary']['unknown']}

Individual Checks:
"""

        for check in report['checks']:
            summary += f"\n[{check['status'].upper()}] {check['check']}: {check['message']}"

        return summary


if __name__ == "__main__":
    # Test health check system
    print("Testing Health Check System...")
    print("=" * 60)

    # Create health checker
    health = HealthCheck()

    # Test 1: Run single check
    print("\n[1] Running disk space check...")
    result = health.run_check("disk_space")
    print(f"  Status: {result['status']}")
    print(f"  Message: {result['message']}")
    print(f"  Details: {result['details']}")

    # Test 2: Run all checks
    print("\n[2] Running all health checks...")
    report = health.run_all_checks()
    print(f"  Overall Status: {report['overall_status']}")
    print(f"  Health Score: {report['health_score']}/100")
    print(f"  Total Checks: {report['summary']['total_checks']}")
    print(f"  Healthy: {report['summary']['healthy']}")
    print(f"  Degraded: {report['summary']['degraded']}")
    print(f"  Unhealthy: {report['summary']['unhealthy']}")

    # Test 3: Get health summary
    print("\n[3] Health summary:")
    summary = health.get_health_summary()
    print(summary)

    # Test 4: Get latest report
    print("\n[4] Loading latest report...")
    latest = health.get_latest_report()
    if latest:
        print(f"  Report timestamp: {latest['timestamp']}")
        print(f"  Overall status: {latest['overall_status']}")

    print("\n" + "=" * 60)
    print("[OK] Health Check System test complete")
    print(f"\nHealth report: {health.health_file}")
