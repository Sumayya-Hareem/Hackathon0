"""
AI Employee - Workflow Engine
Orchestrates multi-step workflows with state management
"""

import json
import yaml
from datetime import datetime
from typing import Dict, Any, List, Callable, Optional
from pathlib import Path
from enum import Enum

from config import settings, logger
from rule_engine import RuleEngine, Rule
from task_scheduler import TaskScheduler, TaskPriority


class WorkflowStatus(Enum):
    """Workflow execution status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"
    CANCELLED = "cancelled"


class StepStatus(Enum):
    """Workflow step status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class WorkflowStep:
    """
    Single workflow step
    """

    def __init__(
        self,
        step_id: str,
        name: str,
        action: str,
        params: Dict[str, Any] = None,
        condition: str = None,
        on_error: str = "fail"
    ):
        """
        Initialize workflow step

        Args:
            step_id: Step identifier
            name: Step name
            action: Action to execute
            params: Action parameters
            condition: Condition for execution
            on_error: Error handling (fail, continue, retry)
        """
        self.step_id = step_id
        self.name = name
        self.action = action
        self.params = params or {}
        self.condition = condition
        self.on_error = on_error

        self.status = StepStatus.PENDING
        self.started_at = None
        self.completed_at = None
        self.result = None
        self.error = None
        self.retry_count = 0

    def to_dict(self) -> Dict[str, Any]:
        """Convert step to dictionary"""
        return {
            "step_id": self.step_id,
            "name": self.name,
            "action": self.action,
            "status": self.status.value,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "result": self.result,
            "error": self.error,
            "retry_count": self.retry_count
        }


class Workflow:
    """
    Multi-step workflow with state management
    """

    def __init__(
        self,
        workflow_id: str,
        name: str,
        description: str = "",
        steps: List[WorkflowStep] = None,
        trigger: Dict[str, Any] = None,
        max_retries: int = 3
    ):
        """
        Initialize workflow

        Args:
            workflow_id: Workflow identifier
            name: Workflow name
            description: Workflow description
            steps: List of workflow steps
            trigger: Trigger configuration
            max_retries: Maximum retry attempts per step
        """
        self.workflow_id = workflow_id
        self.name = name
        self.description = description
        self.steps = steps or []
        self.trigger = trigger or {}
        self.max_retries = max_retries

        self.status = WorkflowStatus.PENDING
        self.created_at = datetime.now()
        self.started_at = None
        self.completed_at = None
        self.current_step_index = 0
        self.context: Dict[str, Any] = {}
        self.execution_log: List[Dict[str, Any]] = []

    def add_step(self, step: WorkflowStep):
        """Add step to workflow"""
        self.steps.append(step)

    def get_current_step(self) -> Optional[WorkflowStep]:
        """Get current step"""
        if 0 <= self.current_step_index < len(self.steps):
            return self.steps[self.current_step_index]
        return None

    def to_dict(self) -> Dict[str, Any]:
        """Convert workflow to dictionary"""
        return {
            "workflow_id": self.workflow_id,
            "name": self.name,
            "description": self.description,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "current_step": self.current_step_index,
            "total_steps": len(self.steps),
            "steps": [step.to_dict() for step in self.steps],
            "context": self.context
        }


class WorkflowEngine:
    """
    Workflow orchestration engine
    """

    def __init__(self):
        """Initialize workflow engine"""
        self.workflows: Dict[str, Workflow] = {}
        self.actions: Dict[str, Callable] = {}
        self.rule_engine = RuleEngine()
        self.workflow_dir = settings.GOLD_WORKFLOWS
        self.state_file = self.workflow_dir / "workflow_state.json"

        # Register built-in actions
        self._register_builtin_actions()

        logger.info("Workflow engine initialized")

    def _register_builtin_actions(self):
        """Register built-in workflow actions"""
        self.register_action("log", self._action_log)
        self.register_action("set_variable", self._action_set_variable)
        self.register_action("wait", self._action_wait)
        self.register_action("notify", self._action_notify)

    def register_action(self, action_name: str, action_func: Callable):
        """
        Register workflow action

        Args:
            action_name: Action name
            action_func: Action function
        """
        self.actions[action_name] = action_func
        logger.info(f"Action registered: {action_name}")

    def load_workflow_from_yaml(self, yaml_path: Path) -> Optional[Workflow]:
        """
        Load workflow from YAML file

        Args:
            yaml_path: Path to YAML file

        Returns:
            Workflow instance or None
        """
        try:
            with open(yaml_path, 'r') as f:
                data = yaml.safe_load(f)

            workflow = Workflow(
                workflow_id=data.get("id", yaml_path.stem),
                name=data.get("name", "Unnamed Workflow"),
                description=data.get("description", ""),
                trigger=data.get("trigger", {}),
                max_retries=data.get("max_retries", 3)
            )

            # Load steps
            for step_data in data.get("steps", []):
                step = WorkflowStep(
                    step_id=step_data.get("id"),
                    name=step_data.get("name"),
                    action=step_data.get("action"),
                    params=step_data.get("params", {}),
                    condition=step_data.get("condition"),
                    on_error=step_data.get("on_error", "fail")
                )
                workflow.add_step(step)

            logger.info(f"Workflow loaded: {workflow.name} ({len(workflow.steps)} steps)")
            return workflow

        except Exception as e:
            logger.error(f"Failed to load workflow from {yaml_path}: {e}")
            return None

    def register_workflow(self, workflow: Workflow) -> bool:
        """
        Register workflow

        Args:
            workflow: Workflow to register

        Returns:
            True if registered successfully
        """
        try:
            self.workflows[workflow.workflow_id] = workflow
            logger.info(f"Workflow registered: {workflow.name}")
            return True

        except Exception as e:
            logger.error(f"Failed to register workflow: {e}")
            return False

    def execute_workflow(self, workflow_id: str, initial_context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute workflow

        Args:
            workflow_id: Workflow identifier
            initial_context: Initial context data

        Returns:
            Execution result
        """
        workflow = self.workflows.get(workflow_id)
        if not workflow:
            return {"success": False, "error": f"Workflow not found: {workflow_id}"}

        try:
            workflow.status = WorkflowStatus.RUNNING
            workflow.started_at = datetime.now()
            workflow.context = initial_context or {}

            logger.info(f"Executing workflow: {workflow.name}")

            # Execute steps sequentially
            for i, step in enumerate(workflow.steps):
                workflow.current_step_index = i

                # Check condition
                if step.condition and not self._evaluate_condition(step.condition, workflow.context):
                    step.status = StepStatus.SKIPPED
                    logger.info(f"Step skipped: {step.name} (condition not met)")
                    continue

                # Execute step
                step_result = self._execute_step(step, workflow)

                if not step_result["success"]:
                    # Handle error based on on_error strategy
                    if step.on_error == "fail":
                        workflow.status = WorkflowStatus.FAILED
                        logger.error(f"Workflow failed at step: {step.name}")
                        return {
                            "success": False,
                            "workflow_id": workflow_id,
                            "failed_step": step.name,
                            "error": step_result.get("error")
                        }
                    elif step.on_error == "continue":
                        logger.warning(f"Step failed but continuing: {step.name}")
                        continue
                    elif step.on_error == "retry":
                        # Retry logic handled in _execute_step
                        pass

            # Workflow completed
            workflow.status = WorkflowStatus.COMPLETED
            workflow.completed_at = datetime.now()

            logger.info(f"Workflow completed: {workflow.name}")

            # Save state
            self._save_workflow_state(workflow)

            return {
                "success": True,
                "workflow_id": workflow_id,
                "execution_time": (workflow.completed_at - workflow.started_at).total_seconds(),
                "steps_completed": sum(1 for s in workflow.steps if s.status == StepStatus.COMPLETED),
                "context": workflow.context
            }

        except Exception as e:
            workflow.status = WorkflowStatus.FAILED
            logger.error(f"Workflow execution error: {e}")
            return {
                "success": False,
                "workflow_id": workflow_id,
                "error": str(e)
            }

    def _execute_step(self, step: WorkflowStep, workflow: Workflow) -> Dict[str, Any]:
        """Execute single workflow step"""
        step.status = StepStatus.RUNNING
        step.started_at = datetime.now()

        logger.info(f"Executing step: {step.name} (action: {step.action})")

        # Get action function
        action_func = self.actions.get(step.action)
        if not action_func:
            step.status = StepStatus.FAILED
            step.error = f"Unknown action: {step.action}"
            return {"success": False, "error": step.error}

        # Execute with retry logic
        max_attempts = workflow.max_retries if step.on_error == "retry" else 1

        for attempt in range(max_attempts):
            try:
                # Execute action
                result = action_func(step.params, workflow.context)

                step.status = StepStatus.COMPLETED
                step.completed_at = datetime.now()
                step.result = result

                logger.info(f"Step completed: {step.name}")
                return {"success": True, "result": result}

            except Exception as e:
                step.retry_count = attempt + 1
                step.error = str(e)

                if attempt < max_attempts - 1:
                    logger.warning(f"Step failed, retrying ({attempt + 1}/{max_attempts}): {step.name}")
                else:
                    step.status = StepStatus.FAILED
                    logger.error(f"Step failed after {max_attempts} attempts: {step.name}")
                    return {"success": False, "error": str(e)}

        return {"success": False, "error": "Max retries exceeded"}

    def _evaluate_condition(self, condition: str, context: Dict[str, Any]) -> bool:
        """Evaluate step condition"""
        try:
            # Simple condition evaluation (can be extended)
            return eval(condition, {"context": context})
        except Exception as e:
            logger.error(f"Failed to evaluate condition: {e}")
            return False

    def _save_workflow_state(self, workflow: Workflow):
        """Save workflow state to file"""
        try:
            # Load existing states
            if self.state_file.exists():
                with open(self.state_file, 'r') as f:
                    states = json.load(f)
            else:
                states = {"workflows": []}

            # Add/update workflow state
            workflow_dict = workflow.to_dict()
            states["workflows"] = [
                w for w in states["workflows"]
                if w["workflow_id"] != workflow.workflow_id
            ]
            states["workflows"].append(workflow_dict)

            # Keep only last 100 workflows
            states["workflows"] = states["workflows"][-100:]

            # Save
            self.state_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.state_file, 'w') as f:
                json.dump(states, f, indent=2)

        except Exception as e:
            logger.error(f"Failed to save workflow state: {e}")

    # Built-in actions
    def _action_log(self, params: Dict[str, Any], context: Dict[str, Any]) -> str:
        """Log message action"""
        message = params.get("message", "")
        logger.info(f"Workflow log: {message}")
        return message

    def _action_set_variable(self, params: Dict[str, Any], context: Dict[str, Any]) -> Any:
        """Set context variable action"""
        var_name = params.get("name")
        var_value = params.get("value")
        context[var_name] = var_value
        return var_value

    def _action_wait(self, params: Dict[str, Any], context: Dict[str, Any]) -> str:
        """Wait action"""
        import time
        seconds = params.get("seconds", 1)
        time.sleep(seconds)
        return f"Waited {seconds} seconds"

    def _action_notify(self, params: Dict[str, Any], context: Dict[str, Any]) -> str:
        """Notification action"""
        message = params.get("message", "")
        logger.info(f"Notification: {message}")
        return f"Notified: {message}"

    def list_workflows(self) -> List[Dict[str, Any]]:
        """List all workflows"""
        return [
            {
                "workflow_id": wf.workflow_id,
                "name": wf.name,
                "description": wf.description,
                "status": wf.status.value,
                "steps": len(wf.steps)
            }
            for wf in self.workflows.values()
        ]

    def get_workflow_status(self, workflow_id: str) -> Optional[Dict[str, Any]]:
        """Get workflow status"""
        workflow = self.workflows.get(workflow_id)
        if workflow:
            return workflow.to_dict()
        return None


if __name__ == "__main__":
    # Test workflow engine
    print("Testing Workflow Engine...")
    print("=" * 60)

    # Create engine
    engine = WorkflowEngine()

    # Test 1: Create simple workflow
    print("\n[1] Creating simple workflow...")
    workflow = Workflow(
        workflow_id="test_workflow_1",
        name="Test Workflow",
        description="Simple test workflow"
    )

    # Add steps
    workflow.add_step(WorkflowStep(
        step_id="step1",
        name="Log Start",
        action="log",
        params={"message": "Workflow started"}
    ))

    workflow.add_step(WorkflowStep(
        step_id="step2",
        name="Set Variable",
        action="set_variable",
        params={"name": "test_var", "value": "test_value"}
    ))

    workflow.add_step(WorkflowStep(
        step_id="step3",
        name="Log End",
        action="log",
        params={"message": "Workflow completed"}
    ))

    engine.register_workflow(workflow)
    print(f"  Workflow created: {workflow.name} ({len(workflow.steps)} steps)")

    # Test 2: Execute workflow
    print("\n[2] Executing workflow...")
    result = engine.execute_workflow("test_workflow_1")
    if result["success"]:
        print(f"  [OK] Workflow completed in {result['execution_time']:.2f}s")
        print(f"  Steps completed: {result['steps_completed']}")
    else:
        print(f"  [ERROR] {result.get('error')}")

    # Test 3: Workflow with condition
    print("\n[3] Creating workflow with conditional step...")
    workflow2 = Workflow(
        workflow_id="test_workflow_2",
        name="Conditional Workflow",
        description="Workflow with conditional execution"
    )

    workflow2.add_step(WorkflowStep(
        step_id="step1",
        name="Set Flag",
        action="set_variable",
        params={"name": "should_notify", "value": True}
    ))

    workflow2.add_step(WorkflowStep(
        step_id="step2",
        name="Conditional Notify",
        action="notify",
        params={"message": "Condition met!"},
        condition="context.get('should_notify', False)"
    ))

    engine.register_workflow(workflow2)
    result = engine.execute_workflow("test_workflow_2")
    print(f"  Workflow result: {'Success' if result['success'] else 'Failed'}")

    # Test 4: List workflows
    print("\n[4] Listing all workflows:")
    for wf_info in engine.list_workflows():
        print(f"  - {wf_info['name']}: {wf_info['status']} ({wf_info['steps']} steps)")

    print("\n" + "=" * 60)
    print("[OK] Workflow Engine test complete")
    print(f"\nWorkflow state: {engine.state_file}")
