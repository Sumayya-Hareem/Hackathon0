"""
AI Employee - Task Scheduler
Advanced task scheduling with cron-like patterns and priority queues
"""

import time
import threading
from datetime import datetime, timedelta
from typing import Dict, Any, List, Callable, Optional
from enum import Enum
from queue import PriorityQueue
import json
from pathlib import Path

from config import settings, logger


class TaskPriority(Enum):
    """Task priority levels"""
    CRITICAL = 1
    HIGH = 2
    NORMAL = 3
    LOW = 4


class TaskStatus(Enum):
    """Task execution status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ScheduledTask:
    """
    Scheduled task with execution details
    """

    def __init__(
        self,
        task_id: str,
        name: str,
        function: Callable,
        schedule: str = None,
        priority: TaskPriority = TaskPriority.NORMAL,
        args: tuple = None,
        kwargs: dict = None,
        max_retries: int = 3
    ):
        """
        Initialize scheduled task

        Args:
            task_id: Unique task identifier
            name: Task name
            function: Function to execute
            schedule: Cron-like schedule pattern
            priority: Task priority
            args: Function arguments
            kwargs: Function keyword arguments
            max_retries: Maximum retry attempts
        """
        self.task_id = task_id
        self.name = name
        self.function = function
        self.schedule = schedule
        self.priority = priority
        self.args = args or ()
        self.kwargs = kwargs or {}
        self.max_retries = max_retries

        self.status = TaskStatus.PENDING
        self.created_at = datetime.now()
        self.next_run = None
        self.last_run = None
        self.run_count = 0
        self.retry_count = 0
        self.last_error = None

    def __lt__(self, other):
        """Compare tasks by priority for queue ordering"""
        return self.priority.value < other.priority.value

    def execute(self) -> Dict[str, Any]:
        """
        Execute task

        Returns:
            Execution result dictionary
        """
        self.status = TaskStatus.RUNNING
        self.last_run = datetime.now()

        try:
            logger.info(f"Executing task: {self.name} (ID: {self.task_id})")
            result = self.function(*self.args, **self.kwargs)

            self.status = TaskStatus.COMPLETED
            self.run_count += 1
            self.retry_count = 0
            self.last_error = None

            logger.info(f"Task completed: {self.name}")
            return {
                "success": True,
                "task_id": self.task_id,
                "result": result,
                "execution_time": (datetime.now() - self.last_run).total_seconds()
            }

        except Exception as e:
            self.status = TaskStatus.FAILED
            self.last_error = str(e)
            self.retry_count += 1

            logger.error(f"Task failed: {self.name} - {e}")
            return {
                "success": False,
                "task_id": self.task_id,
                "error": str(e),
                "retry_count": self.retry_count
            }

    def should_retry(self) -> bool:
        """Check if task should be retried"""
        return (
            self.status == TaskStatus.FAILED and
            self.retry_count < self.max_retries
        )

    def calculate_next_run(self) -> Optional[datetime]:
        """
        Calculate next run time based on schedule

        Returns:
            Next run datetime or None
        """
        if not self.schedule:
            return None

        try:
            # Parse simple schedule patterns
            if self.schedule.startswith("every "):
                parts = self.schedule.split()
                if len(parts) >= 2:
                    interval = int(parts[1])
                    unit = parts[2] if len(parts) > 2 else "minutes"

                    if unit.startswith("second"):
                        delta = timedelta(seconds=interval)
                    elif unit.startswith("minute"):
                        delta = timedelta(minutes=interval)
                    elif unit.startswith("hour"):
                        delta = timedelta(hours=interval)
                    elif unit.startswith("day"):
                        delta = timedelta(days=interval)
                    else:
                        return None

                    base_time = self.last_run or datetime.now()
                    return base_time + delta

            # Daily at specific time (e.g., "daily 09:00")
            elif self.schedule.startswith("daily "):
                time_str = self.schedule.split()[1]
                hour, minute = map(int, time_str.split(":"))

                next_run = datetime.now().replace(hour=hour, minute=minute, second=0, microsecond=0)
                if next_run <= datetime.now():
                    next_run += timedelta(days=1)

                return next_run

            # Weekly on specific day (e.g., "weekly monday 09:00")
            elif self.schedule.startswith("weekly "):
                parts = self.schedule.split()
                day_name = parts[1].lower()
                time_str = parts[2]

                days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
                target_day = days.index(day_name)

                hour, minute = map(int, time_str.split(":"))
                now = datetime.now()
                current_day = now.weekday()

                days_ahead = target_day - current_day
                if days_ahead <= 0:
                    days_ahead += 7

                next_run = now + timedelta(days=days_ahead)
                next_run = next_run.replace(hour=hour, minute=minute, second=0, microsecond=0)

                return next_run

        except Exception as e:
            logger.error(f"Failed to calculate next run for task {self.name}: {e}")

        return None


class TaskScheduler:
    """
    Advanced task scheduler with priority queues and recurring tasks
    """

    def __init__(self):
        """Initialize task scheduler"""
        self.tasks: Dict[str, ScheduledTask] = {}
        self.task_queue = PriorityQueue()
        self.running = False
        self.scheduler_thread = None
        self.history_file = settings.GOLD_WORKFLOWS / "task_history.json"
        logger.info("Task scheduler initialized")

    def schedule_task(
        self,
        task_id: str,
        name: str,
        function: Callable,
        schedule: str = None,
        priority: TaskPriority = TaskPriority.NORMAL,
        args: tuple = None,
        kwargs: dict = None,
        delay_seconds: int = 0
    ) -> bool:
        """
        Schedule a task

        Args:
            task_id: Unique task identifier
            name: Task name
            function: Function to execute
            schedule: Schedule pattern (e.g., "every 5 minutes", "daily 09:00")
            priority: Task priority
            args: Function arguments
            kwargs: Function keyword arguments
            delay_seconds: Delay before first execution

        Returns:
            True if scheduled successfully
        """
        try:
            task = ScheduledTask(
                task_id=task_id,
                name=name,
                function=function,
                schedule=schedule,
                priority=priority,
                args=args,
                kwargs=kwargs
            )

            # Calculate next run time
            if delay_seconds > 0:
                task.next_run = datetime.now() + timedelta(seconds=delay_seconds)
            elif schedule:
                task.next_run = task.calculate_next_run()
            else:
                task.next_run = datetime.now()

            self.tasks[task_id] = task
            self.task_queue.put((task.next_run, task))

            logger.info(f"Task scheduled: {name} (ID: {task_id}, next run: {task.next_run})")
            return True

        except Exception as e:
            logger.error(f"Failed to schedule task: {e}")
            return False

    def cancel_task(self, task_id: str) -> bool:
        """
        Cancel a scheduled task

        Args:
            task_id: Task identifier

        Returns:
            True if cancelled successfully
        """
        if task_id in self.tasks:
            task = self.tasks[task_id]
            task.status = TaskStatus.CANCELLED
            logger.info(f"Task cancelled: {task.name}")
            return True

        return False

    def get_task(self, task_id: str) -> Optional[ScheduledTask]:
        """Get task by ID"""
        return self.tasks.get(task_id)

    def list_tasks(self) -> List[Dict[str, Any]]:
        """
        List all tasks

        Returns:
            List of task summaries
        """
        return [
            {
                "task_id": task.task_id,
                "name": task.name,
                "status": task.status.value,
                "priority": task.priority.name,
                "schedule": task.schedule,
                "next_run": task.next_run.isoformat() if task.next_run else None,
                "last_run": task.last_run.isoformat() if task.last_run else None,
                "run_count": task.run_count,
                "retry_count": task.retry_count
            }
            for task in self.tasks.values()
        ]

    def start(self):
        """Start the scheduler"""
        if self.running:
            logger.warning("Scheduler already running")
            return

        self.running = True
        self.scheduler_thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.scheduler_thread.start()
        logger.info("Task scheduler started")

    def stop(self):
        """Stop the scheduler"""
        self.running = False
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=5)
        logger.info("Task scheduler stopped")

    def _run_scheduler(self):
        """Main scheduler loop"""
        while self.running:
            try:
                # Check for tasks ready to run
                now = datetime.now()
                tasks_to_run = []

                # Collect tasks ready for execution
                temp_queue = PriorityQueue()
                while not self.task_queue.empty():
                    next_run, task = self.task_queue.get()

                    if task.status == TaskStatus.CANCELLED:
                        continue

                    if next_run <= now:
                        tasks_to_run.append(task)
                    else:
                        temp_queue.put((next_run, task))

                # Restore queue
                self.task_queue = temp_queue

                # Execute ready tasks
                for task in tasks_to_run:
                    result = task.execute()
                    self._save_task_history(task, result)

                    # Reschedule recurring tasks
                    if task.schedule and task.status == TaskStatus.COMPLETED:
                        task.next_run = task.calculate_next_run()
                        if task.next_run:
                            task.status = TaskStatus.PENDING
                            self.task_queue.put((task.next_run, task))

                    # Retry failed tasks
                    elif task.should_retry():
                        retry_delay = 2 ** task.retry_count  # Exponential backoff
                        task.next_run = datetime.now() + timedelta(seconds=retry_delay)
                        task.status = TaskStatus.PENDING
                        self.task_queue.put((task.next_run, task))
                        logger.info(f"Retrying task {task.name} in {retry_delay}s")

                # Sleep briefly
                time.sleep(1)

            except Exception as e:
                logger.error(f"Scheduler error: {e}")
                time.sleep(5)

    def _save_task_history(self, task: ScheduledTask, result: Dict[str, Any]):
        """Save task execution history"""
        try:
            # Load existing history
            if self.history_file.exists():
                with open(self.history_file, 'r') as f:
                    history = json.load(f)
            else:
                history = {"executions": []}

            # Add new entry
            entry = {
                "timestamp": datetime.now().isoformat(),
                "task_id": task.task_id,
                "task_name": task.name,
                "status": task.status.value,
                "result": result
            }

            history["executions"].append(entry)

            # Keep only last 1000 entries
            history["executions"] = history["executions"][-1000:]

            # Save history
            self.history_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.history_file, 'w') as f:
                json.dump(history, f, indent=2)

        except Exception as e:
            logger.error(f"Failed to save task history: {e}")

    def get_stats(self) -> Dict[str, Any]:
        """
        Get scheduler statistics

        Returns:
            Statistics dictionary
        """
        total_tasks = len(self.tasks)
        by_status = {}
        by_priority = {}

        for task in self.tasks.values():
            status = task.status.value
            priority = task.priority.name

            by_status[status] = by_status.get(status, 0) + 1
            by_priority[priority] = by_priority.get(priority, 0) + 1

        total_executions = sum(task.run_count for task in self.tasks.values())

        return {
            "total_tasks": total_tasks,
            "by_status": by_status,
            "by_priority": by_priority,
            "total_executions": total_executions,
            "running": self.running
        }


if __name__ == "__main__":
    # Test task scheduler
    print("Testing Task Scheduler...")
    print("=" * 60)

    # Create scheduler
    scheduler = TaskScheduler()

    # Test functions
    def test_task_1():
        print("  [Task 1] Executing...")
        return "Task 1 completed"

    def test_task_2(message):
        print(f"  [Task 2] Message: {message}")
        return f"Task 2 completed with: {message}"

    def test_task_3():
        print("  [Task 3] This will fail")
        raise Exception("Intentional failure for testing")

    # Test 1: Schedule immediate task
    print("\n[1] Scheduling immediate task...")
    scheduler.schedule_task(
        task_id="task_1",
        name="Immediate Task",
        function=test_task_1,
        priority=TaskPriority.HIGH
    )

    # Test 2: Schedule delayed task
    print("\n[2] Scheduling delayed task (3 seconds)...")
    scheduler.schedule_task(
        task_id="task_2",
        name="Delayed Task",
        function=test_task_2,
        args=("Hello from delayed task",),
        delay_seconds=3,
        priority=TaskPriority.NORMAL
    )

    # Test 3: Schedule recurring task
    print("\n[3] Scheduling recurring task (every 5 seconds)...")
    scheduler.schedule_task(
        task_id="task_recurring",
        name="Recurring Task",
        function=test_task_1,
        schedule="every 5 seconds",
        priority=TaskPriority.LOW
    )

    # Test 4: Schedule task that will fail and retry
    print("\n[4] Scheduling task with failure (will retry)...")
    scheduler.schedule_task(
        task_id="task_fail",
        name="Failing Task",
        function=test_task_3,
        priority=TaskPriority.CRITICAL
    )

    # Start scheduler
    print("\n[5] Starting scheduler...")
    scheduler.start()

    # Let it run for 10 seconds
    print("  Running for 10 seconds...")
    time.sleep(10)

    # Get statistics
    print("\n[6] Scheduler statistics:")
    stats = scheduler.get_stats()
    print(f"  Total tasks: {stats['total_tasks']}")
    print(f"  By status: {stats['by_status']}")
    print(f"  By priority: {stats['by_priority']}")
    print(f"  Total executions: {stats['total_executions']}")

    # List all tasks
    print("\n[7] All tasks:")
    for task_info in scheduler.list_tasks():
        print(f"  - {task_info['name']}: {task_info['status']} "
              f"(runs: {task_info['run_count']}, retries: {task_info['retry_count']})")

    # Stop scheduler
    print("\n[8] Stopping scheduler...")
    scheduler.stop()

    print("\n" + "=" * 60)
    print("[OK] Task Scheduler test complete")
    print(f"\nTask history: {scheduler.history_file}")
