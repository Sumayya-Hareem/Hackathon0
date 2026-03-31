"""
Test script for AI Employee Agent
Creates sample inbox files and tests classification
"""

from pathlib import Path
from datetime import datetime
from obsidian_automation import ObsidianVaultManager
import time


def create_test_files():
    """Create sample files in Inbox for testing"""
    vault = ObsidianVaultManager()

    test_cases = [
        {
            "title": "Urgent Client Request",
            "content": "Client needs urgent response about feature X. Please review and reply by EOD.",
            "expected": "Needs_Action"
        },
        {
            "title": "Meeting Notes FYI",
            "content": "FYI - Meeting notes from today's standup. No action required, just for your information.",
            "expected": "Done"
        },
        {
            "title": "Task Follow Up",
            "content": "TODO: Follow up with team about the deployment. Deadline is Friday.",
            "expected": "Needs_Action"
        },
        {
            "title": "Completed Report",
            "content": "Report completed and submitted. All tasks are done and resolved.",
            "expected": "Done"
        },
        {
            "title": "Question About API",
            "content": "Quick question - how do we handle authentication in the new API? Need help understanding this.",
            "expected": "Needs_Action"
        }
    ]

    print("Creating test files in Inbox...")
    print("=" * 50)

    for i, test in enumerate(test_cases, 1):
        filepath = vault.create_note(
            vault.inbox,
            test["title"],
            test["content"],
            tags=["test"]
        )
        print(f"{i}. {test['title']}")
        print(f"   Expected: {test['expected']}")
        time.sleep(0.2)  # Small delay between files

    print("\n" + "=" * 50)
    print(f"Created {len(test_cases)} test files")
    print("\nRun: python ai_employee_agent.py")
    print("=" * 50)


if __name__ == "__main__":
    create_test_files()
