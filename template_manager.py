"""
AI Employee - Template Manager
Manages content templates for emails, LinkedIn posts, reports, and alerts
"""

import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path
from enum import Enum

from config import settings, logger


class TemplateType(Enum):
    """Template type enumeration"""
    EMAIL = "email"
    LINKEDIN = "linkedin"
    REPORT = "report"
    ALERT = "alert"
    NOTIFICATION = "notification"
    CUSTOM = "custom"


class Template:
    """
    Content template
    """

    def __init__(
        self,
        template_id: str,
        name: str,
        template_type: TemplateType,
        content: str,
        description: str = "",
        variables: List[str] = None,
        metadata: Dict[str, Any] = None
    ):
        """
        Initialize template

        Args:
            template_id: Unique template identifier
            name: Template name
            template_type: Template type
            content: Template content with variables
            description: Template description
            variables: List of variable names used in template
            metadata: Additional metadata
        """
        self.template_id = template_id
        self.name = name
        self.template_type = template_type
        self.content = content
        self.description = description
        self.variables = variables or []
        self.metadata = metadata or {}
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
        self.usage_count = 0

    def to_dict(self) -> Dict[str, Any]:
        """Convert template to dictionary"""
        return {
            "template_id": self.template_id,
            "name": self.name,
            "template_type": self.template_type.value,
            "content": self.content,
            "description": self.description,
            "variables": self.variables,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "usage_count": self.usage_count
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Template':
        """Create template from dictionary"""
        template = cls(
            template_id=data["template_id"],
            name=data["name"],
            template_type=TemplateType(data["template_type"]),
            content=data["content"],
            description=data.get("description", ""),
            variables=data.get("variables", []),
            metadata=data.get("metadata", {})
        )

        # Restore timestamps
        if "created_at" in data:
            template.created_at = datetime.fromisoformat(data["created_at"])
        if "updated_at" in data:
            template.updated_at = datetime.fromisoformat(data["updated_at"])
        if "usage_count" in data:
            template.usage_count = data["usage_count"]

        return template


class TemplateManager:
    """
    Template storage and retrieval system
    """

    def __init__(self):
        """Initialize template manager"""
        self.templates: Dict[str, Template] = {}
        self.templates_dir = settings.GOLD_TEMPLATES
        self.templates_file = self.templates_dir / "templates.json"

        # Load existing templates
        self._load_templates()

        logger.info("Template manager initialized")

    def _load_templates(self):
        """Load templates from file"""
        try:
            if self.templates_file.exists():
                with open(self.templates_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                for template_data in data.get("templates", []):
                    template = Template.from_dict(template_data)
                    self.templates[template.template_id] = template

                logger.info(f"Loaded {len(self.templates)} templates")
            else:
                logger.info("No existing templates found")

        except Exception as e:
            logger.error(f"Failed to load templates: {e}")

    def _save_templates(self):
        """Save templates to file"""
        try:
            data = {
                "templates": [template.to_dict() for template in self.templates.values()],
                "last_updated": datetime.now().isoformat()
            }

            self.templates_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.templates_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            logger.info(f"Saved {len(self.templates)} templates")

        except Exception as e:
            logger.error(f"Failed to save templates: {e}")

    def create_template(
        self,
        template_id: str,
        name: str,
        template_type: TemplateType,
        content: str,
        description: str = "",
        variables: List[str] = None,
        metadata: Dict[str, Any] = None
    ) -> bool:
        """
        Create new template

        Args:
            template_id: Unique template identifier
            name: Template name
            template_type: Template type
            content: Template content
            description: Template description
            variables: List of variable names
            metadata: Additional metadata

        Returns:
            True if created successfully
        """
        try:
            if template_id in self.templates:
                logger.warning(f"Template already exists: {template_id}")
                return False

            template = Template(
                template_id=template_id,
                name=name,
                template_type=template_type,
                content=content,
                description=description,
                variables=variables,
                metadata=metadata
            )

            self.templates[template_id] = template
            self._save_templates()

            logger.info(f"Template created: {name} ({template_id})")
            return True

        except Exception as e:
            logger.error(f"Failed to create template: {e}")
            return False

    def get_template(self, template_id: str) -> Optional[Template]:
        """
        Get template by ID

        Args:
            template_id: Template identifier

        Returns:
            Template or None
        """
        template = self.templates.get(template_id)

        if template:
            template.usage_count += 1
            template.updated_at = datetime.now()
            self._save_templates()

        return template

    def update_template(
        self,
        template_id: str,
        content: str = None,
        name: str = None,
        description: str = None,
        variables: List[str] = None,
        metadata: Dict[str, Any] = None
    ) -> bool:
        """
        Update existing template

        Args:
            template_id: Template identifier
            content: New content
            name: New name
            description: New description
            variables: New variables list
            metadata: New metadata

        Returns:
            True if updated successfully
        """
        try:
            template = self.templates.get(template_id)
            if not template:
                logger.warning(f"Template not found: {template_id}")
                return False

            if content is not None:
                template.content = content
            if name is not None:
                template.name = name
            if description is not None:
                template.description = description
            if variables is not None:
                template.variables = variables
            if metadata is not None:
                template.metadata.update(metadata)

            template.updated_at = datetime.now()
            self._save_templates()

            logger.info(f"Template updated: {template_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to update template: {e}")
            return False

    def delete_template(self, template_id: str) -> bool:
        """
        Delete template

        Args:
            template_id: Template identifier

        Returns:
            True if deleted successfully
        """
        if template_id in self.templates:
            del self.templates[template_id]
            self._save_templates()
            logger.info(f"Template deleted: {template_id}")
            return True

        return False

    def list_templates(
        self,
        template_type: TemplateType = None
    ) -> List[Dict[str, Any]]:
        """
        List all templates

        Args:
            template_type: Filter by template type

        Returns:
            List of template summaries
        """
        templates = self.templates.values()

        if template_type:
            templates = [t for t in templates if t.template_type == template_type]

        return [
            {
                "template_id": t.template_id,
                "name": t.name,
                "template_type": t.template_type.value,
                "description": t.description,
                "variables": t.variables,
                "usage_count": t.usage_count,
                "updated_at": t.updated_at.isoformat()
            }
            for t in templates
        ]

    def search_templates(self, query: str) -> List[Dict[str, Any]]:
        """
        Search templates by name or description

        Args:
            query: Search query

        Returns:
            List of matching templates
        """
        query_lower = query.lower()
        matches = []

        for template in self.templates.values():
            if (query_lower in template.name.lower() or
                query_lower in template.description.lower()):
                matches.append({
                    "template_id": template.template_id,
                    "name": template.name,
                    "template_type": template.template_type.value,
                    "description": template.description
                })

        return matches

    def get_stats(self) -> Dict[str, Any]:
        """
        Get template statistics

        Returns:
            Statistics dictionary
        """
        total_templates = len(self.templates)
        by_type = {}
        total_usage = 0

        for template in self.templates.values():
            template_type = template.template_type.value
            by_type[template_type] = by_type.get(template_type, 0) + 1
            total_usage += template.usage_count

        # Most used templates
        most_used = sorted(
            self.templates.values(),
            key=lambda t: t.usage_count,
            reverse=True
        )[:5]

        return {
            "total_templates": total_templates,
            "by_type": by_type,
            "total_usage": total_usage,
            "most_used": [
                {
                    "name": t.name,
                    "template_type": t.template_type.value,
                    "usage_count": t.usage_count
                }
                for t in most_used
            ]
        }

    def export_template(self, template_id: str, output_path: Path) -> bool:
        """
        Export template to file

        Args:
            template_id: Template identifier
            output_path: Output file path

        Returns:
            True if exported successfully
        """
        try:
            template = self.templates.get(template_id)
            if not template:
                return False

            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(template.to_dict(), f, indent=2, ensure_ascii=False)

            logger.info(f"Template exported: {template_id} -> {output_path}")
            return True

        except Exception as e:
            logger.error(f"Failed to export template: {e}")
            return False

    def import_template(self, input_path: Path) -> bool:
        """
        Import template from file

        Args:
            input_path: Input file path

        Returns:
            True if imported successfully
        """
        try:
            with open(input_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            template = Template.from_dict(data)
            self.templates[template.template_id] = template
            self._save_templates()

            logger.info(f"Template imported: {template.template_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to import template: {e}")
            return False


if __name__ == "__main__":
    # Test template manager
    print("Testing Template Manager...")
    print("=" * 60)

    # Create manager
    manager = TemplateManager()

    # Test 1: Create email template
    print("\n[1] Creating email template...")
    result = manager.create_template(
        template_id="daily_summary_email",
        name="Daily Summary Email",
        template_type=TemplateType.EMAIL,
        content="""Subject: Daily AI Employee Summary - {{date}}

Hello,

Here's your daily summary:

- Total Tasks: {{total_tasks}}
- Completed: {{completed_tasks}}
- Pending: {{pending_tasks}}
- Completion Rate: {{completion_rate}}%

{{#if urgent_tasks}}
Urgent Tasks:
{{#each urgent_tasks}}
- {{this}}
{{/each}}
{{/if}}

Best regards,
AI Employee""",
        description="Daily summary email template",
        variables=["date", "total_tasks", "completed_tasks", "pending_tasks", "completion_rate", "urgent_tasks"]
    )
    print(f"  Created: {result}")

    # Test 2: Create LinkedIn template
    print("\n[2] Creating LinkedIn template...")
    result = manager.create_template(
        template_id="weekly_achievement",
        name="Weekly Achievement Post",
        template_type=TemplateType.LINKEDIN,
        content="""🎯 Weekly Productivity Update

This week I accomplished:
✓ {{completed_tasks}} tasks completed
✓ {{success_rate}}% success rate
✓ {{key_achievement}}

{{#if milestone}}
🎉 Milestone: {{milestone}}
{{/if}}

#productivity #automation #aiemployee""",
        description="Weekly achievement LinkedIn post",
        variables=["completed_tasks", "success_rate", "key_achievement", "milestone"]
    )
    print(f"  Created: {result}")

    # Test 3: List templates
    print("\n[3] Listing all templates:")
    templates = manager.list_templates()
    for template in templates:
        print(f"  - {template['name']} ({template['template_type']})")
        print(f"    Variables: {', '.join(template['variables'])}")

    # Test 4: Get template
    print("\n[4] Getting template...")
    template = manager.get_template("daily_summary_email")
    if template:
        print(f"  Template: {template.name}")
        print(f"  Type: {template.template_type.value}")
        print(f"  Usage count: {template.usage_count}")

    # Test 5: Update template
    print("\n[5] Updating template...")
    result = manager.update_template(
        template_id="daily_summary_email",
        description="Updated daily summary email template with enhanced formatting"
    )
    print(f"  Updated: {result}")

    # Test 6: Search templates
    print("\n[6] Searching templates...")
    results = manager.search_templates("daily")
    print(f"  Found {len(results)} templates matching 'daily'")
    for result in results:
        print(f"  - {result['name']}")

    # Test 7: Get statistics
    print("\n[7] Template statistics:")
    stats = manager.get_stats()
    print(f"  Total templates: {stats['total_templates']}")
    print(f"  By type: {stats['by_type']}")
    print(f"  Total usage: {stats['total_usage']}")

    print("\n" + "=" * 60)
    print("[OK] Template Manager test complete")
    print(f"\nTemplates file: {manager.templates_file}")
