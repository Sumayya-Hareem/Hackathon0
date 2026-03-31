"""
AI Employee - Template Renderer
Jinja2-based template rendering with variable substitution
"""

from jinja2 import Environment, BaseLoader, TemplateNotFound, TemplateSyntaxError
from typing import Dict, Any, Optional
from datetime import datetime
import re

from config import settings, logger
from template_manager import TemplateManager, Template


class TemplateRenderer:
    """
    Template rendering engine using Jinja2
    """

    def __init__(self, template_manager: TemplateManager = None):
        """
        Initialize template renderer

        Args:
            template_manager: Template manager instance
        """
        self.template_manager = template_manager or TemplateManager()

        # Create Jinja2 environment
        self.env = Environment(
            loader=BaseLoader(),
            autoescape=False,
            trim_blocks=True,
            lstrip_blocks=True
        )

        # Register custom filters
        self._register_filters()

        logger.info("Template renderer initialized")

    def _register_filters(self):
        """Register custom Jinja2 filters"""

        # Date formatting filter
        def format_date(value, format_string="%Y-%m-%d"):
            """Format datetime object"""
            if isinstance(value, str):
                try:
                    value = datetime.fromisoformat(value)
                except:
                    return value
            if isinstance(value, datetime):
                return value.strftime(format_string)
            return value

        # Number formatting filter
        def format_number(value, decimals=2):
            """Format number with decimals"""
            try:
                return f"{float(value):.{decimals}f}"
            except:
                return value

        # Percentage filter
        def percentage(value, decimals=1):
            """Format as percentage"""
            try:
                return f"{float(value):.{decimals}f}%"
            except:
                return value

        # Truncate filter
        def truncate_text(value, length=50, suffix="..."):
            """Truncate text to length"""
            if len(str(value)) > length:
                return str(value)[:length] + suffix
            return str(value)

        # Title case filter
        def title_case(value):
            """Convert to title case"""
            return str(value).title()

        # List join filter
        def join_list(value, separator=", "):
            """Join list items"""
            if isinstance(value, list):
                return separator.join(str(item) for item in value)
            return value

        # Register filters
        self.env.filters['format_date'] = format_date
        self.env.filters['format_number'] = format_number
        self.env.filters['percentage'] = percentage
        self.env.filters['truncate'] = truncate_text
        self.env.filters['title_case'] = title_case
        self.env.filters['join_list'] = join_list

    def render(
        self,
        template_id: str,
        variables: Dict[str, Any],
        validate: bool = True
    ) -> Optional[str]:
        """
        Render template with variables

        Args:
            template_id: Template identifier
            variables: Variables to substitute
            validate: Whether to validate required variables

        Returns:
            Rendered content or None
        """
        try:
            # Get template
            template = self.template_manager.get_template(template_id)
            if not template:
                logger.error(f"Template not found: {template_id}")
                return None

            # Validate variables
            if validate:
                missing = self._validate_variables(template, variables)
                if missing:
                    logger.warning(f"Missing variables for template {template_id}: {missing}")

            # Render template
            jinja_template = self.env.from_string(template.content)
            rendered = jinja_template.render(**variables)

            logger.info(f"Template rendered: {template_id}")
            return rendered

        except TemplateSyntaxError as e:
            logger.error(f"Template syntax error in {template_id}: {e}")
            return None

        except Exception as e:
            logger.error(f"Failed to render template {template_id}: {e}")
            return None

    def render_string(
        self,
        template_string: str,
        variables: Dict[str, Any]
    ) -> Optional[str]:
        """
        Render template string directly

        Args:
            template_string: Template content
            variables: Variables to substitute

        Returns:
            Rendered content or None
        """
        try:
            jinja_template = self.env.from_string(template_string)
            rendered = jinja_template.render(**variables)
            return rendered

        except Exception as e:
            logger.error(f"Failed to render template string: {e}")
            return None

    def _validate_variables(
        self,
        template: Template,
        variables: Dict[str, Any]
    ) -> list:
        """
        Validate that all required variables are provided

        Args:
            template: Template object
            variables: Provided variables

        Returns:
            List of missing variable names
        """
        missing = []

        for var_name in template.variables:
            if var_name not in variables:
                missing.append(var_name)

        return missing

    def preview(
        self,
        template_id: str,
        sample_variables: Dict[str, Any] = None
    ) -> Optional[str]:
        """
        Preview template with sample data

        Args:
            template_id: Template identifier
            sample_variables: Sample variables (uses defaults if not provided)

        Returns:
            Rendered preview or None
        """
        try:
            template = self.template_manager.get_template(template_id)
            if not template:
                return None

            # Use provided variables or generate sample data
            if sample_variables is None:
                sample_variables = self._generate_sample_data(template)

            return self.render(template_id, sample_variables, validate=False)

        except Exception as e:
            logger.error(f"Failed to preview template: {e}")
            return None

    def _generate_sample_data(self, template: Template) -> Dict[str, Any]:
        """
        Generate sample data for template variables

        Args:
            template: Template object

        Returns:
            Dictionary of sample data
        """
        sample_data = {}

        for var_name in template.variables:
            # Generate appropriate sample data based on variable name
            if 'date' in var_name.lower():
                sample_data[var_name] = datetime.now().strftime("%Y-%m-%d")
            elif 'count' in var_name.lower() or 'total' in var_name.lower():
                sample_data[var_name] = 42
            elif 'rate' in var_name.lower() or 'percentage' in var_name.lower():
                sample_data[var_name] = 85.5
            elif 'name' in var_name.lower():
                sample_data[var_name] = "Sample Name"
            elif 'email' in var_name.lower():
                sample_data[var_name] = "sample@example.com"
            elif 'list' in var_name.lower() or 'tasks' in var_name.lower():
                sample_data[var_name] = ["Item 1", "Item 2", "Item 3"]
            else:
                sample_data[var_name] = f"[{var_name}]"

        return sample_data

    def batch_render(
        self,
        template_id: str,
        variables_list: list[Dict[str, Any]]
    ) -> list[Optional[str]]:
        """
        Render template multiple times with different variables

        Args:
            template_id: Template identifier
            variables_list: List of variable dictionaries

        Returns:
            List of rendered contents
        """
        results = []

        for variables in variables_list:
            rendered = self.render(template_id, variables, validate=False)
            results.append(rendered)

        logger.info(f"Batch rendered {len(results)} templates")
        return results

    def get_template_variables(self, template_id: str) -> Optional[list]:
        """
        Get list of variables used in template

        Args:
            template_id: Template identifier

        Returns:
            List of variable names or None
        """
        template = self.template_manager.get_template(template_id)
        if template:
            return template.variables
        return None

    def test_render(
        self,
        template_id: str,
        variables: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Test render and return detailed results

        Args:
            template_id: Template identifier
            variables: Variables to substitute

        Returns:
            Test results dictionary
        """
        try:
            template = self.template_manager.get_template(template_id)
            if not template:
                return {
                    "success": False,
                    "error": "Template not found"
                }

            # Check for missing variables
            missing = self._validate_variables(template, variables)

            # Attempt render
            rendered = self.render(template_id, variables, validate=False)

            return {
                "success": rendered is not None,
                "rendered": rendered,
                "missing_variables": missing,
                "provided_variables": list(variables.keys()),
                "required_variables": template.variables
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


if __name__ == "__main__":
    # Test template renderer
    print("Testing Template Renderer...")
    print("=" * 60)

    # Create renderer
    renderer = TemplateRenderer()

    # Test 1: Render email template
    print("\n[1] Rendering email template...")
    variables = {
        "date": "2026-03-31",
        "total_tasks": 50,
        "completed_tasks": 35,
        "pending_tasks": 15,
        "completion_rate": 70.0,
        "urgent_tasks": ["Fix bug in login", "Update documentation"]
    }

    rendered = renderer.render("daily_summary_email", variables)
    if rendered:
        print("  [OK] Template rendered successfully")
        print("\n--- Rendered Content ---")
        print(rendered)
        print("--- End ---")
    else:
        print("  [ERROR] Failed to render template")

    # Test 2: Render LinkedIn template
    print("\n[2] Rendering LinkedIn template...")
    variables = {
        "completed_tasks": 25,
        "success_rate": 92.5,
        "key_achievement": "Automated 10 repetitive tasks",
        "milestone": "Reached 100 tasks completed"
    }

    rendered = renderer.render("weekly_achievement", variables)
    if rendered:
        print("  [OK] Template rendered successfully")
        print("\n--- Rendered Content ---")
        print(rendered.encode('utf-8', errors='replace').decode('utf-8'))
        print("--- End ---")
    else:
        print("  [ERROR] Failed to render template")

    # Test 3: Render string directly
    print("\n[3] Rendering template string...")
    template_string = "Hello {{name}}, you have {{count}} new messages."
    rendered = renderer.render_string(template_string, {"name": "User", "count": 5})
    print(f"  Rendered: {rendered}")

    # Test 4: Test custom filters
    print("\n[4] Testing custom filters...")
    template_string = """
Date: {{date|format_date('%B %d, %Y')}}
Number: {{value|format_number(2)}}
Percentage: {{rate|percentage(1)}}
Truncated: {{text|truncate(20)}}
Title: {{title|title_case}}
List: {{items|join_list(' | ')}}
"""
    variables = {
        "date": datetime.now(),
        "value": 1234.5678,
        "rate": 85.5,
        "text": "This is a very long text that needs to be truncated",
        "title": "hello world",
        "items": ["apple", "banana", "cherry"]
    }
    rendered = renderer.render_string(template_string, variables)
    print(rendered)

    # Test 5: Preview with sample data
    print("\n[5] Previewing template with sample data...")
    preview = renderer.preview("daily_summary_email")
    if preview:
        print("  [OK] Preview generated")
        print("\n--- Preview ---")
        print(preview[:200] + "...")
        print("--- End ---")

    # Test 6: Test render with validation
    print("\n[6] Testing render with missing variables...")
    result = renderer.test_render("daily_summary_email", {"date": "2026-03-31"})
    print(f"  Success: {result['success']}")
    print(f"  Missing variables: {result['missing_variables']}")

    # Test 7: Batch render
    print("\n[7] Testing batch render...")
    variables_list = [
        {"name": "User1", "count": 5},
        {"name": "User2", "count": 10},
        {"name": "User3", "count": 3}
    ]
    template_string = "Hello {{name}}, you have {{count}} messages."

    # Create temporary template
    renderer.template_manager.create_template(
        template_id="test_batch",
        name="Test Batch",
        template_type=renderer.template_manager.templates["daily_summary_email"].template_type,
        content=template_string,
        variables=["name", "count"]
    )

    results = renderer.batch_render("test_batch", variables_list)
    print(f"  Rendered {len(results)} templates:")
    for i, result in enumerate(results, 1):
        print(f"    {i}. {result}")

    print("\n" + "=" * 60)
    print("[OK] Template Renderer test complete")
