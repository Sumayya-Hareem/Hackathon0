"""
AI Employee - Workflow Tests
Unit tests for workflow automation components
"""

import unittest
import time
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from rule_engine import RuleEngine, Rule, RuleCondition, RuleOperator
from task_scheduler import TaskScheduler, TaskPriority, ScheduledTask
from workflow_engine import WorkflowEngine, Workflow, WorkflowStep


class TestRuleEngine(unittest.TestCase):
    """Test rule engine functionality"""

    def setUp(self):
        self.engine = RuleEngine()

    def test_simple_rule(self):
        """Test simple equality rule"""
        rule = Rule(
            name="test_rule",
            conditions=[
                RuleCondition("status", RuleOperator.EQUALS, "active")
            ]
        )
        self.engine.add_rule(rule)

        context = {"status": "active"}
        matched = self.engine.evaluate_rules(context)
        self.assertIn("test_rule", matched)

    def test_and_logic(self):
        """Test AND logic with multiple conditions"""
        rule = Rule(
            name="and_rule",
            conditions=[
                RuleCondition("priority", RuleOperator.EQUALS, "high"),
                RuleCondition("status", RuleOperator.EQUALS, "pending")
            ],
            logic="AND"
        )
        self.engine.add_rule(rule)

        # Both conditions met
        context1 = {"priority": "high", "status": "pending"}
        matched1 = self.engine.evaluate_rules(context1)
        self.assertIn("and_rule", matched1)

        # Only one condition met
        context2 = {"priority": "high", "status": "completed"}
        matched2 = self.engine.evaluate_rules(context2)
        self.assertNotIn("and_rule", matched2)

    def test_or_logic(self):
        """Test OR logic with multiple conditions"""
        rule = Rule(
            name="or_rule",
            conditions=[
                RuleCondition("content", RuleOperator.CONTAINS, "urgent"),
                RuleCondition("content", RuleOperator.CONTAINS, "critical")
            ],
            logic="OR"
        )
        self.engine.add_rule(rule)

        context = {"content": "This is an urgent task"}
        matched = self.engine.evaluate_rules(context)
        self.assertIn("or_rule", matched)

    def test_greater_than(self):
        """Test greater than operator"""
        rule = Rule(
            name="threshold_rule",
            conditions=[
                RuleCondition("score", RuleOperator.GREATER_THAN, 80)
            ]
        )
        self.engine.add_rule(rule)

        context1 = {"score": 85}
        matched1 = self.engine.evaluate_rules(context1)
        self.assertIn("threshold_rule", matched1)

        context2 = {"score": 75}
        matched2 = self.engine.evaluate_rules(context2)
        self.assertNotIn("threshold_rule", matched2)

    def test_regex_match(self):
        """Test regex matching"""
        rule = Rule(
            name="regex_rule",
            conditions=[
                RuleCondition("filename", RuleOperator.REGEX_MATCH, r".*\.md$")
            ]
        )
        self.engine.add_rule(rule)

        context1 = {"filename": "test.md"}
        matched1 = self.engine.evaluate_rules(context1)
        self.assertIn("regex_rule", matched1)

        context2 = {"filename": "test.txt"}
        matched2 = self.engine.evaluate_rules(context2)
        self.assertNotIn("regex_rule", matched2)

    def test_enable_disable_rule(self):
        """Test enabling and disabling rules"""
        rule = Rule(
            name="toggle_rule",
            conditions=[
                RuleCondition("status", RuleOperator.EQUALS, "active")
            ]
        )
        self.engine.add_rule(rule)

        # Disable rule
        self.engine.disable_rule("toggle_rule")
        context = {"status": "active"}
        matched = self.engine.evaluate_rules(context)
        self.assertNotIn("toggle_rule", matched)

        # Enable rule
        self.engine.enable_rule("toggle_rule")
        matched = self.engine.evaluate_rules(context)
        self.assertIn("toggle_rule", matched)

    def test_get_stats(self):
        """Test rule engine statistics"""
        rule1 = Rule("rule1", [RuleCondition("a", RuleOperator.EQUALS, 1)])
        rule2 = Rule("rule2", [RuleCondition("b", RuleOperator.EQUALS, 2)])

        self.engine.add_rule(rule1)
        self.engine.add_rule(rule2)

        stats = self.engine.get_stats()
        self.assertEqual(stats["total_rules"], 2)
        self.assertEqual(stats["enabled_rules"], 2)


class TestTaskScheduler(unittest.TestCase):
    """Test task scheduler functionality"""

    def setUp(self):
        self.scheduler = TaskScheduler()

    def test_schedule_immediate_task(self):
        """Test scheduling immediate task"""
        def test_func():
            return "completed"

        result = self.scheduler.schedule_task(
            task_id="test_task",
            name="Test Task",
            function=test_func,
            priority=TaskPriority.HIGH
        )

        self.assertTrue(result)
        self.assertIn("test_task", self.scheduler.tasks)

    def test_schedule_delayed_task(self):
        """Test scheduling delayed task"""
        def test_func():
            return "completed"

        result = self.scheduler.schedule_task(
            task_id="delayed_task",
            name="Delayed Task",
            function=test_func,
            delay_seconds=2
        )

        self.assertTrue(result)
        task = self.scheduler.get_task("delayed_task")
        self.assertIsNotNone(task.next_run)

    def test_cancel_task(self):
        """Test cancelling task"""
        def test_func():
            return "completed"

        self.scheduler.schedule_task(
            task_id="cancel_task",
            name="Cancel Task",
            function=test_func
        )

        result = self.scheduler.cancel_task("cancel_task")
        self.assertTrue(result)

        task = self.scheduler.get_task("cancel_task")
        self.assertEqual(task.status.value, "cancelled")

    def test_list_tasks(self):
        """Test listing tasks"""
        def test_func():
            return "completed"

        self.scheduler.schedule_task("task1", "Task 1", test_func)
        self.scheduler.schedule_task("task2", "Task 2", test_func)

        tasks = self.scheduler.list_tasks()
        self.assertEqual(len(tasks), 2)

    def test_get_stats(self):
        """Test scheduler statistics"""
        def test_func():
            return "completed"

        self.scheduler.schedule_task("task1", "Task 1", test_func, priority=TaskPriority.HIGH)
        self.scheduler.schedule_task("task2", "Task 2", test_func, priority=TaskPriority.LOW)

        stats = self.scheduler.get_stats()
        self.assertEqual(stats["total_tasks"], 2)
        self.assertIn("HIGH", stats["by_priority"])
        self.assertIn("LOW", stats["by_priority"])


class TestWorkflowEngine(unittest.TestCase):
    """Test workflow engine functionality"""

    def setUp(self):
        self.engine = WorkflowEngine()

    def test_register_workflow(self):
        """Test workflow registration"""
        workflow = Workflow(
            workflow_id="test_workflow",
            name="Test Workflow",
            description="Test workflow"
        )

        result = self.engine.register_workflow(workflow)
        self.assertTrue(result)
        self.assertIn("test_workflow", self.engine.workflows)

    def test_simple_workflow_execution(self):
        """Test simple workflow execution"""
        workflow = Workflow(
            workflow_id="simple_workflow",
            name="Simple Workflow"
        )

        workflow.add_step(WorkflowStep(
            step_id="step1",
            name="Log Step",
            action="log",
            params={"message": "Test message"}
        ))

        self.engine.register_workflow(workflow)
        result = self.engine.execute_workflow("simple_workflow")

        self.assertTrue(result["success"])
        self.assertEqual(result["steps_completed"], 1)

    def test_workflow_with_context(self):
        """Test workflow with context variables"""
        workflow = Workflow(
            workflow_id="context_workflow",
            name="Context Workflow"
        )

        workflow.add_step(WorkflowStep(
            step_id="step1",
            name="Set Variable",
            action="set_variable",
            params={"name": "test_var", "value": "test_value"}
        ))

        self.engine.register_workflow(workflow)
        result = self.engine.execute_workflow("context_workflow")

        self.assertTrue(result["success"])
        self.assertIn("test_var", result["context"])
        self.assertEqual(result["context"]["test_var"], "test_value")

    def test_workflow_with_condition(self):
        """Test workflow with conditional step"""
        workflow = Workflow(
            workflow_id="conditional_workflow",
            name="Conditional Workflow"
        )

        workflow.add_step(WorkflowStep(
            step_id="step1",
            name="Set Flag",
            action="set_variable",
            params={"name": "should_execute", "value": True}
        ))

        workflow.add_step(WorkflowStep(
            step_id="step2",
            name="Conditional Step",
            action="log",
            params={"message": "Condition met"},
            condition="context.get('should_execute', False)"
        ))

        self.engine.register_workflow(workflow)
        result = self.engine.execute_workflow("conditional_workflow")

        self.assertTrue(result["success"])
        self.assertEqual(result["steps_completed"], 2)

    def test_list_workflows(self):
        """Test listing workflows"""
        workflow1 = Workflow("wf1", "Workflow 1")
        workflow2 = Workflow("wf2", "Workflow 2")

        self.engine.register_workflow(workflow1)
        self.engine.register_workflow(workflow2)

        workflows = self.engine.list_workflows()
        self.assertEqual(len(workflows), 2)

    def test_get_workflow_status(self):
        """Test getting workflow status"""
        workflow = Workflow("status_test", "Status Test")
        workflow.add_step(WorkflowStep("step1", "Step 1", "log", {"message": "test"}))

        self.engine.register_workflow(workflow)
        self.engine.execute_workflow("status_test")

        status = self.engine.get_workflow_status("status_test")
        self.assertIsNotNone(status)
        self.assertEqual(status["status"], "completed")


if __name__ == '__main__':
    print("Running Workflow Automation Tests...")
    print("=" * 60)

    # Run tests
    unittest.main(verbosity=2)
