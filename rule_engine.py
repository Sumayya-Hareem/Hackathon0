"""
AI Employee - Rule Engine
Conditional logic engine for workflow automation
"""

import re
from typing import Dict, Any, List, Callable, Optional
from datetime import datetime
from pathlib import Path
from enum import Enum

from config import settings, logger


class RuleOperator(Enum):
    """Rule comparison operators"""
    EQUALS = "equals"
    NOT_EQUALS = "not_equals"
    CONTAINS = "contains"
    NOT_CONTAINS = "not_contains"
    GREATER_THAN = "greater_than"
    LESS_THAN = "less_than"
    REGEX_MATCH = "regex_match"
    IN_LIST = "in_list"
    NOT_IN_LIST = "not_in_list"


class RuleCondition:
    """
    Single rule condition
    """

    def __init__(
        self,
        field: str,
        operator: RuleOperator,
        value: Any,
        case_sensitive: bool = False
    ):
        """
        Initialize rule condition

        Args:
            field: Field name to evaluate
            operator: Comparison operator
            value: Value to compare against
            case_sensitive: Whether comparison is case-sensitive
        """
        self.field = field
        self.operator = operator
        self.value = value
        self.case_sensitive = case_sensitive

    def evaluate(self, context: Dict[str, Any]) -> bool:
        """
        Evaluate condition against context

        Args:
            context: Context dictionary with field values

        Returns:
            True if condition matches, False otherwise
        """
        try:
            # Get field value from context
            field_value = self._get_field_value(context, self.field)

            if field_value is None:
                return False

            # Apply case sensitivity
            if not self.case_sensitive and isinstance(field_value, str):
                field_value = field_value.lower()
                compare_value = self.value.lower() if isinstance(self.value, str) else self.value
            else:
                compare_value = self.value

            # Evaluate based on operator
            if self.operator == RuleOperator.EQUALS:
                return field_value == compare_value

            elif self.operator == RuleOperator.NOT_EQUALS:
                return field_value != compare_value

            elif self.operator == RuleOperator.CONTAINS:
                return compare_value in str(field_value)

            elif self.operator == RuleOperator.NOT_CONTAINS:
                return compare_value not in str(field_value)

            elif self.operator == RuleOperator.GREATER_THAN:
                return field_value > compare_value

            elif self.operator == RuleOperator.LESS_THAN:
                return field_value < compare_value

            elif self.operator == RuleOperator.REGEX_MATCH:
                return bool(re.search(compare_value, str(field_value)))

            elif self.operator == RuleOperator.IN_LIST:
                return field_value in compare_value

            elif self.operator == RuleOperator.NOT_IN_LIST:
                return field_value not in compare_value

            return False

        except Exception as e:
            logger.error(f"Error evaluating condition: {e}")
            return False

    def _get_field_value(self, context: Dict[str, Any], field: str) -> Any:
        """
        Get field value from context (supports nested fields)

        Args:
            context: Context dictionary
            field: Field name (supports dot notation)

        Returns:
            Field value or None
        """
        try:
            # Support dot notation for nested fields
            parts = field.split('.')
            value = context

            for part in parts:
                if isinstance(value, dict):
                    value = value.get(part)
                else:
                    return None

            return value

        except Exception:
            return None


class Rule:
    """
    Rule with multiple conditions and actions
    """

    def __init__(
        self,
        name: str,
        conditions: List[RuleCondition],
        logic: str = "AND",
        enabled: bool = True
    ):
        """
        Initialize rule

        Args:
            name: Rule name
            conditions: List of conditions
            logic: Logic operator (AND/OR)
            enabled: Whether rule is enabled
        """
        self.name = name
        self.conditions = conditions
        self.logic = logic.upper()
        self.enabled = enabled
        self.execution_count = 0
        self.last_executed = None

    def evaluate(self, context: Dict[str, Any]) -> bool:
        """
        Evaluate all conditions

        Args:
            context: Context dictionary

        Returns:
            True if rule matches, False otherwise
        """
        if not self.enabled:
            return False

        if not self.conditions:
            return False

        try:
            results = [condition.evaluate(context) for condition in self.conditions]

            if self.logic == "AND":
                return all(results)
            elif self.logic == "OR":
                return any(results)
            else:
                logger.warning(f"Unknown logic operator: {self.logic}")
                return False

        except Exception as e:
            logger.error(f"Error evaluating rule '{self.name}': {e}")
            return False

    def execute(self, context: Dict[str, Any]) -> bool:
        """
        Execute rule (evaluate and track)

        Args:
            context: Context dictionary

        Returns:
            True if rule matched, False otherwise
        """
        matched = self.evaluate(context)

        if matched:
            self.execution_count += 1
            self.last_executed = datetime.now()
            logger.info(f"Rule '{self.name}' matched (executions: {self.execution_count})")

        return matched


class RuleEngine:
    """
    Rule engine for conditional workflow execution
    """

    def __init__(self):
        """Initialize rule engine"""
        self.rules: Dict[str, Rule] = {}
        logger.info("Rule engine initialized")

    def add_rule(self, rule: Rule) -> bool:
        """
        Add rule to engine

        Args:
            rule: Rule to add

        Returns:
            True if added successfully
        """
        try:
            self.rules[rule.name] = rule
            logger.info(f"Rule added: {rule.name}")
            return True

        except Exception as e:
            logger.error(f"Failed to add rule: {e}")
            return False

    def remove_rule(self, name: str) -> bool:
        """
        Remove rule from engine

        Args:
            name: Rule name

        Returns:
            True if removed successfully
        """
        if name in self.rules:
            del self.rules[name]
            logger.info(f"Rule removed: {name}")
            return True

        return False

    def enable_rule(self, name: str) -> bool:
        """Enable rule"""
        if name in self.rules:
            self.rules[name].enabled = True
            logger.info(f"Rule enabled: {name}")
            return True
        return False

    def disable_rule(self, name: str) -> bool:
        """Disable rule"""
        if name in self.rules:
            self.rules[name].enabled = False
            logger.info(f"Rule disabled: {name}")
            return True
        return False

    def evaluate_rules(self, context: Dict[str, Any]) -> List[str]:
        """
        Evaluate all rules against context

        Args:
            context: Context dictionary

        Returns:
            List of matched rule names
        """
        matched_rules = []

        for rule_name, rule in self.rules.items():
            if rule.execute(context):
                matched_rules.append(rule_name)

        return matched_rules

    def get_rule(self, name: str) -> Optional[Rule]:
        """Get rule by name"""
        return self.rules.get(name)

    def list_rules(self) -> List[Dict[str, Any]]:
        """
        List all rules

        Returns:
            List of rule summaries
        """
        return [
            {
                "name": rule.name,
                "enabled": rule.enabled,
                "conditions": len(rule.conditions),
                "logic": rule.logic,
                "execution_count": rule.execution_count,
                "last_executed": rule.last_executed.isoformat() if rule.last_executed else None
            }
            for rule in self.rules.values()
        ]

    def get_stats(self) -> Dict[str, Any]:
        """
        Get rule engine statistics

        Returns:
            Statistics dictionary
        """
        total_rules = len(self.rules)
        enabled_rules = sum(1 for rule in self.rules.values() if rule.enabled)
        total_executions = sum(rule.execution_count for rule in self.rules.values())

        return {
            "total_rules": total_rules,
            "enabled_rules": enabled_rules,
            "disabled_rules": total_rules - enabled_rules,
            "total_executions": total_executions
        }


# Helper functions for creating common rules
def create_file_rule(
    name: str,
    file_pattern: str,
    folder: str = None,
    operator: RuleOperator = RuleOperator.REGEX_MATCH
) -> Rule:
    """
    Create rule for file matching

    Args:
        name: Rule name
        file_pattern: File pattern (regex)
        folder: Folder to check
        operator: Comparison operator

    Returns:
        Rule instance
    """
    conditions = [
        RuleCondition("file_name", operator, file_pattern)
    ]

    if folder:
        conditions.append(
            RuleCondition("folder", RuleOperator.EQUALS, folder)
        )

    return Rule(name, conditions, logic="AND")


def create_content_rule(
    name: str,
    keywords: List[str],
    logic: str = "OR"
) -> Rule:
    """
    Create rule for content matching

    Args:
        name: Rule name
        keywords: Keywords to match
        logic: Logic operator (AND/OR)

    Returns:
        Rule instance
    """
    conditions = [
        RuleCondition("content", RuleOperator.CONTAINS, keyword)
        for keyword in keywords
    ]

    return Rule(name, conditions, logic=logic)


def create_threshold_rule(
    name: str,
    field: str,
    threshold: float,
    operator: RuleOperator = RuleOperator.GREATER_THAN
) -> Rule:
    """
    Create rule for threshold checking

    Args:
        name: Rule name
        field: Field to check
        threshold: Threshold value
        operator: Comparison operator

    Returns:
        Rule instance
    """
    conditions = [
        RuleCondition(field, operator, threshold)
    ]

    return Rule(name, conditions)


if __name__ == "__main__":
    # Test rule engine
    print("Testing Rule Engine...")
    print("=" * 60)

    # Create engine
    engine = RuleEngine()

    # Test 1: Simple equality rule
    print("\n[1] Testing equality rule...")
    rule1 = Rule(
        name="urgent_task",
        conditions=[
            RuleCondition("priority", RuleOperator.EQUALS, "urgent")
        ]
    )
    engine.add_rule(rule1)

    context1 = {"priority": "urgent", "title": "Fix bug"}
    matched = engine.evaluate_rules(context1)
    print(f"  Context: {context1}")
    print(f"  Matched rules: {matched}")

    # Test 2: Multiple conditions with AND
    print("\n[2] Testing AND logic...")
    rule2 = Rule(
        name="high_priority_inbox",
        conditions=[
            RuleCondition("folder", RuleOperator.EQUALS, "Inbox"),
            RuleCondition("priority", RuleOperator.EQUALS, "high")
        ],
        logic="AND"
    )
    engine.add_rule(rule2)

    context2 = {"folder": "Inbox", "priority": "high"}
    matched = engine.evaluate_rules(context2)
    print(f"  Context: {context2}")
    print(f"  Matched rules: {matched}")

    # Test 3: Content matching with OR
    print("\n[3] Testing OR logic with content...")
    rule3 = create_content_rule(
        name="urgent_keywords",
        keywords=["urgent", "asap", "critical"],
        logic="OR"
    )
    engine.add_rule(rule3)

    context3 = {"content": "This is an urgent task that needs attention"}
    matched = engine.evaluate_rules(context3)
    print(f"  Context: {context3}")
    print(f"  Matched rules: {matched}")

    # Test 4: Threshold rule
    print("\n[4] Testing threshold rule...")
    rule4 = create_threshold_rule(
        name="high_completion_rate",
        field="completion_rate",
        threshold=80.0,
        operator=RuleOperator.GREATER_THAN
    )
    engine.add_rule(rule4)

    context4 = {"completion_rate": 85.5}
    matched = engine.evaluate_rules(context4)
    print(f"  Context: {context4}")
    print(f"  Matched rules: {matched}")

    # Test 5: Regex matching
    print("\n[5] Testing regex matching...")
    rule5 = create_file_rule(
        name="markdown_files",
        file_pattern=r".*\.md$",
        operator=RuleOperator.REGEX_MATCH
    )
    engine.add_rule(rule5)

    context5 = {"file_name": "task_123.md"}
    matched = engine.evaluate_rules(context5)
    print(f"  Context: {context5}")
    print(f"  Matched rules: {matched}")

    # Get statistics
    print("\n[6] Rule engine statistics:")
    stats = engine.get_stats()
    print(f"  Total rules: {stats['total_rules']}")
    print(f"  Enabled rules: {stats['enabled_rules']}")
    print(f"  Total executions: {stats['total_executions']}")

    # List all rules
    print("\n[7] All rules:")
    for rule_info in engine.list_rules():
        print(f"  - {rule_info['name']}: {rule_info['conditions']} conditions, "
              f"executed {rule_info['execution_count']} times")

    print("\n" + "=" * 60)
    print("[OK] Rule Engine test complete")
