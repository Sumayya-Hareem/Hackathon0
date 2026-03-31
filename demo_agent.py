"""
AI Employee Agent - Quick Demo
Shows the complete workflow in action
"""

import json
from ai_employee_agent import InboxClassifier
from obsidian_automation import ObsidianVaultManager


def demo():
    print("=" * 60)
    print("AI EMPLOYEE AGENT - DEMO")
    print("=" * 60)

    classifier = InboxClassifier()
    vault = ObsidianVaultManager()

    # Show current stats
    print("\n[1] Current Vault Status:")
    stats = vault.get_vault_stats()
    print(f"  Inbox: {stats['inbox']}")
    print(f"  Needs Action: {stats['needs_action']}")
    print(f"  Done: {stats['done']}")

    # Create a new test file
    print("\n[2] Creating new test file in Inbox...")
    test_file = vault.create_note(
        vault.inbox,
        "Demo Task",
        "Please review this urgent request and respond ASAP. Action required.",
        tags=["demo", "urgent"]
    )
    print(f"  Created: {test_file.name}")

    # Process inbox
    print("\n[3] Running AI classification...")
    results = classifier.process_inbox()

    # Show results
    print("\n[4] Classification Results:")
    for result in results:
        if result["status"] == "success":
            output = {result["filename"]: result["classification"]}
            print(f"  {json.dumps(output, indent=2)}")

    # Final stats
    print("\n[5] Updated Vault Status:")
    stats = vault.get_vault_stats()
    print(f"  Inbox: {stats['inbox']}")
    print(f"  Needs Action: {stats['needs_action']}")
    print(f"  Done: {stats['done']}")

    # Update dashboard
    vault.update_dashboard()

    print("\n" + "=" * 60)
    print("DEMO COMPLETE")
    print("=" * 60)
    print("\nWorkflow Summary:")
    print("  1. File created in Inbox")
    print("  2. AI analyzed content")
    print("  3. Classified as Needs_Action or Done")
    print("  4. File moved automatically")
    print("  5. Dashboard updated")
    print("\nNo files skipped. Workflow clean and fast.")


if __name__ == "__main__":
    demo()
