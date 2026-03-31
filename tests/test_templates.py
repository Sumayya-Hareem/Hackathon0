"""
AI Employee - Template Tests
Unit tests for template system
"""

import unittest
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from template_manager import TemplateManager, Template, TemplateType
from template_renderer import TemplateRenderer


class TestTemplateManager(unittest.TestCase):
    """Test template manager functionality"""

    def setUp(self):
        self.manager = TemplateManager()

    def test_create_template(self):
        """Test template creation"""
        result = self.manager.create_template(
            template_id="test_template",
            name="Test Template",
            template_type=TemplateType.EMAIL,
            content="Hello {{name}}",
            variables=["name"]
        )

        self.assertTrue(result)
        self.assertIn("test_template", self.manager.templates)

    def test_get_template(self):
        """Test getting template"""
        self.manager.create_template(
            template_id="test_get",
            name="Test Get",
            template_type=TemplateType.EMAIL,
            content="Test content",
            variables=[]
        )

        template = self.manager.get_template("test_get")
        self.assertIsNotNone(template)
        self.assertEqual(template.name, "Test Get")

    def test_update_template(self):
        """Test updating template"""
        self.manager.create_template(
            template_id="test_update",
            name="Test Update",
            template_type=TemplateType.EMAIL,
            content="Original content",
            variables=[]
        )

        result = self.manager.update_template(
            template_id="test_update",
            content="Updated content"
        )

        self.assertTrue(result)
        template = self.manager.get_template("test_update")
        self.assertEqual(template.content, "Updated content")

    def test_delete_template(self):
        """Test deleting template"""
        self.manager.create_template(
            template_id="test_delete",
            name="Test Delete",
            template_type=TemplateType.EMAIL,
            content="Content",
            variables=[]
        )

        result = self.manager.delete_template("test_delete")
        self.assertTrue(result)
        self.assertNotIn("test_delete", self.manager.templates)

    def test_list_templates(self):
        """Test listing templates"""
        templates = self.manager.list_templates()
        self.assertIsInstance(templates, list)

    def test_list_templates_by_type(self):
        """Test listing templates by type"""
        self.manager.create_template(
            template_id="email_test",
            name="Email Test",
            template_type=TemplateType.EMAIL,
            content="Email content",
            variables=[]
        )

        self.manager.create_template(
            template_id="linkedin_test",
            name="LinkedIn Test",
            template_type=TemplateType.LINKEDIN,
            content="LinkedIn content",
            variables=[]
        )

        email_templates = self.manager.list_templates(template_type=TemplateType.EMAIL)
        self.assertTrue(any(t["template_id"] == "email_test" for t in email_templates))

    def test_search_templates(self):
        """Test searching templates"""
        self.manager.create_template(
            template_id="search_test",
            name="Daily Summary",
            template_type=TemplateType.EMAIL,
            content="Content",
            description="Daily summary email",
            variables=[]
        )

        results = self.manager.search_templates("daily")
        self.assertTrue(len(results) > 0)

    def test_get_stats(self):
        """Test template statistics"""
        stats = self.manager.get_stats()

        self.assertIn("total_templates", stats)
        self.assertIn("by_type", stats)
        self.assertIn("total_usage", stats)


class TestTemplateRenderer(unittest.TestCase):
    """Test template renderer functionality"""

    def setUp(self):
        self.manager = TemplateManager()
        self.renderer = TemplateRenderer(self.manager)

        # Create test template
        self.manager.create_template(
            template_id="render_test",
            name="Render Test",
            template_type=TemplateType.EMAIL,
            content="Hello {{name}}, you have {{count}} messages.",
            variables=["name", "count"]
        )

    def test_render_template(self):
        """Test rendering template"""
        rendered = self.renderer.render(
            "render_test",
            {"name": "John", "count": 5}
        )

        self.assertIsNotNone(rendered)
        self.assertIn("John", rendered)
        self.assertIn("5", rendered)

    def test_render_string(self):
        """Test rendering template string"""
        rendered = self.renderer.render_string(
            "Hello {{name}}",
            {"name": "Alice"}
        )

        self.assertIsNotNone(rendered)
        self.assertEqual(rendered, "Hello Alice")

    def test_render_with_missing_variables(self):
        """Test rendering with missing variables"""
        result = self.renderer.test_render(
            "render_test",
            {"name": "John"}
        )

        self.assertIn("missing_variables", result)
        self.assertIn("count", result["missing_variables"])

    def test_custom_filters(self):
        """Test custom Jinja2 filters"""
        from datetime import datetime

        # Test format_date filter
        rendered = self.renderer.render_string(
            "Date: {{date|format_date('%Y-%m-%d')}}",
            {"date": datetime(2026, 3, 31)}
        )
        self.assertIn("2026-03-31", rendered)

        # Test format_number filter
        rendered = self.renderer.render_string(
            "Value: {{value|format_number(2)}}",
            {"value": 123.456}
        )
        self.assertIn("123.46", rendered)

        # Test percentage filter
        rendered = self.renderer.render_string(
            "Rate: {{rate|percentage}}",
            {"rate": 85.5}
        )
        self.assertIn("85.5%", rendered)

    def test_conditional_rendering(self):
        """Test conditional rendering"""
        self.manager.create_template(
            template_id="conditional_test",
            name="Conditional Test",
            template_type=TemplateType.EMAIL,
            content="{% if show %}Visible{% endif %}",
            variables=["show"]
        )

        # Test with condition true
        rendered = self.renderer.render(
            "conditional_test",
            {"show": True}
        )
        self.assertIn("Visible", rendered)

        # Test with condition false
        rendered = self.renderer.render(
            "conditional_test",
            {"show": False}
        )
        self.assertNotIn("Visible", rendered)

    def test_loop_rendering(self):
        """Test loop rendering"""
        self.manager.create_template(
            template_id="loop_test",
            name="Loop Test",
            template_type=TemplateType.EMAIL,
            content="{% for item in items %}{{item}}\n{% endfor %}",
            variables=["items"]
        )

        rendered = self.renderer.render(
            "loop_test",
            {"items": ["A", "B", "C"]}
        )

        self.assertIn("A", rendered)
        self.assertIn("B", rendered)
        self.assertIn("C", rendered)

    def test_preview(self):
        """Test template preview"""
        preview = self.renderer.preview("render_test")
        self.assertIsNotNone(preview)

    def test_batch_render(self):
        """Test batch rendering"""
        variables_list = [
            {"name": "User1", "count": 5},
            {"name": "User2", "count": 10}
        ]

        results = self.renderer.batch_render("render_test", variables_list)

        self.assertEqual(len(results), 2)
        self.assertIn("User1", results[0])
        self.assertIn("User2", results[1])

    def test_get_template_variables(self):
        """Test getting template variables"""
        variables = self.renderer.get_template_variables("render_test")

        self.assertIsNotNone(variables)
        self.assertIn("name", variables)
        self.assertIn("count", variables)


class TestTemplate(unittest.TestCase):
    """Test Template class"""

    def test_template_creation(self):
        """Test creating template object"""
        template = Template(
            template_id="test",
            name="Test",
            template_type=TemplateType.EMAIL,
            content="Content",
            variables=["var1"]
        )

        self.assertEqual(template.template_id, "test")
        self.assertEqual(template.name, "Test")
        self.assertEqual(template.template_type, TemplateType.EMAIL)

    def test_template_to_dict(self):
        """Test converting template to dictionary"""
        template = Template(
            template_id="test",
            name="Test",
            template_type=TemplateType.EMAIL,
            content="Content",
            variables=["var1"]
        )

        data = template.to_dict()

        self.assertIn("template_id", data)
        self.assertIn("name", data)
        self.assertIn("template_type", data)
        self.assertIn("content", data)

    def test_template_from_dict(self):
        """Test creating template from dictionary"""
        data = {
            "template_id": "test",
            "name": "Test",
            "template_type": "email",
            "content": "Content",
            "variables": ["var1"]
        }

        template = Template.from_dict(data)

        self.assertEqual(template.template_id, "test")
        self.assertEqual(template.name, "Test")
        self.assertEqual(template.template_type, TemplateType.EMAIL)


if __name__ == '__main__':
    print("Running Template System Tests...")
    print("=" * 60)

    # Run tests
    unittest.main(verbosity=2)
