"""
AI Employee - Secure Approval System
Requires human approval for sensitive actions and logs all operations
"""

import json
import hashlib
from datetime import datetime
from pathlib import Path
from obsidian_automation import ObsidianVaultManager


class ActionLogger:
    """Logs all system actions to vault"""

    def __init__(self, vault_manager):
        self.vault = vault_manager
        self.log_folder = self.vault.vault_path / "Silver" / "Watchers"
        self.log_file = self.log_folder / "action_log.json"
        self.logs = self.load_logs()

    def load_logs(self):
        """Load existing action logs"""
        if self.log_file.exists():
            with open(self.log_file, 'r') as f:
                return json.load(f)
        return {"actions": [], "total_count": 0}

    def save_logs(self):
        """Save action logs to file"""
        with open(self.log_file, 'w') as f:
            json.dump(self.logs, f, indent=2)

    def log_action(self, action_type, description, status, details=None):
        """Log an action with timestamp and details"""
        log_entry = {
            "id": self.logs["total_count"] + 1,
            "timestamp": datetime.now().isoformat(),
            "action_type": action_type,
            "description": description,
            "status": status,
            "details": details or {}
        }

        self.logs["actions"].append(log_entry)
        self.logs["total_count"] += 1
        self.save_logs()

        print(f"[LOG] Action #{log_entry['id']}: {action_type} - {status}")
        return log_entry["id"]

    def get_recent_logs(self, count=10):
        """Get recent action logs"""
        return self.logs["actions"][-count:]


class ApprovalSystem:
    """Manages human approval for sensitive actions"""

    def __init__(self, vault_manager):
        self.vault = vault_manager
        self.logger = ActionLogger(vault_manager)
        self.pending_folder = self.vault.vault_path / "Silver" / "Pending_Approval"
        self.approved_folder = self.vault.vault_path / "Silver" / "Approved"
        self.rejected_folder = self.vault.vault_path / "Silver" / "Rejected"

        # Define sensitive action types
        self.sensitive_actions = [
            "send_email",
            "post_linkedin",
            "delete_file",
            "move_to_done",
            "external_api_call",
            "modify_system_config"
        ]

    def is_sensitive(self, action_type):
        """Check if action requires approval"""
        return action_type in self.sensitive_actions

    def request_approval(self, action_type, description, details):
        """Create approval request and wait for human decision"""

        # Log the approval request
        log_id = self.logger.log_action(
            action_type,
            description,
            "PENDING_APPROVAL",
            details
        )

        # Create approval request document
        timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        filename = f"Approval_Request_{log_id}_{timestamp}.md"
        filepath = self.pending_folder / filename

        # Generate unique request ID
        request_id = hashlib.md5(f"{log_id}{timestamp}".encode()).hexdigest()[:8]

        approval_content = f"""# Approval Request #{log_id}

**Request ID:** {request_id}
**Created:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Status:** PENDING APPROVAL
**Action Type:** {action_type}

---

## Description

{description}

---

## Details

"""

        for key, value in details.items():
            approval_content += f"- **{key}:** {value}\n"

        approval_content += """
---

## Risk Assessment

**Sensitivity Level:** HIGH
**Requires Approval:** YES
**Reversible:** """

        # Assess reversibility
        reversible = action_type not in ["send_email", "post_linkedin", "delete_file"]
        approval_content += "YES" if reversible else "NO"

        approval_content += f"""

---

## Approval Decision

**Instructions:**
1. Review the action details above
2. Assess risks and implications
3. Make your decision:
   - To APPROVE: Move this file to Silver/Approved/
   - To REJECT: Move this file to Silver/Rejected/

**Note:** Action will NOT execute until approved.

---

## Action Log

- Request created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- Log ID: {log_id}
- Request ID: {request_id}

---

*This is an automated approval request from AI Employee System*
"""

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(approval_content)

        print(f"\n[APPROVAL REQUIRED]")
        print(f"Action: {action_type}")
        print(f"Description: {description}")
        print(f"Request ID: {request_id}")
        print(f"Location: Silver/Pending_Approval/{filename}")
        print(f"\nWaiting for human approval...")
        print(f"Move file to Approved/ or Rejected/ folder to proceed.\n")

        return {
            "request_id": request_id,
            "log_id": log_id,
            "filepath": filepath,
            "status": "pending"
        }

    def check_approval_status(self, request_id):
        """Check if approval request has been approved or rejected"""

        # Check approved folder
        for file in self.approved_folder.glob("*.md"):
            if request_id in file.read_text():
                return "approved"

        # Check rejected folder
        for file in self.rejected_folder.glob("*.md"):
            if request_id in file.read_text():
                return "rejected"

        return "pending"

    def execute_with_approval(self, action_type, description, details, action_function):
        """Execute action with approval workflow"""

        print(f"\n{'='*60}")
        print(f"ACTION REQUEST: {action_type}")
        print(f"{'='*60}")

        # Check if action is sensitive
        if self.is_sensitive(action_type):
            print(f"[SECURITY] This is a sensitive action requiring approval")

            # Request approval
            approval_request = self.request_approval(action_type, description, details)

            # In production, this would wait for approval
            # For now, we'll prompt the user
            print(f"\n[PROMPT] Approve this action? (yes/no): ", end="")
            user_input = input().strip().lower()

            if user_input == "yes":
                print(f"[APPROVED] Action approved by user")

                # Log approval
                self.logger.log_action(
                    action_type,
                    description,
                    "APPROVED",
                    details
                )

                # Execute action
                try:
                    result = action_function()

                    # Log success
                    self.logger.log_action(
                        action_type,
                        description,
                        "EXECUTED_SUCCESS",
                        {"result": str(result)}
                    )

                    print(f"[SUCCESS] Action executed successfully")
                    return {"status": "success", "result": result}

                except Exception as e:
                    # Log failure
                    self.logger.log_action(
                        action_type,
                        description,
                        "EXECUTED_FAILED",
                        {"error": str(e)}
                    )

                    print(f"[ERROR] Action failed: {e}")
                    return {"status": "error", "error": str(e)}

            else:
                print(f"[REJECTED] Action rejected by user")

                # Log rejection
                self.logger.log_action(
                    action_type,
                    description,
                    "REJECTED",
                    {"reason": "User rejected"}
                )

                return {"status": "rejected", "reason": "User rejected"}

        else:
            # Non-sensitive action, execute directly
            print(f"[INFO] Non-sensitive action, executing directly")

            try:
                result = action_function()

                # Log success
                self.logger.log_action(
                    action_type,
                    description,
                    "EXECUTED_SUCCESS",
                    {"result": str(result)}
                )

                print(f"[SUCCESS] Action executed successfully")
                return {"status": "success", "result": result}

            except Exception as e:
                # Log failure
                self.logger.log_action(
                    action_type,
                    description,
                    "EXECUTED_FAILED",
                    {"error": str(e)}
                )

                print(f"[ERROR] Action failed: {e}")
                return {"status": "error", "error": str(e)}


def demo_sensitive_actions():
    """Demo the approval system with sample actions"""

    vault = ObsidianVaultManager()
    approval_system = ApprovalSystem(vault)

    print("="*60)
    print("AI EMPLOYEE - SECURE APPROVAL SYSTEM DEMO")
    print("="*60)

    # Example 1: Send email (sensitive)
    def send_email_action():
        return "Email sent to client@example.com"

    result1 = approval_system.execute_with_approval(
        action_type="send_email",
        description="Send summary email to client",
        details={
            "recipient": "client@example.com",
            "subject": "Weekly Summary",
            "content_preview": "This week's accomplishments..."
        },
        action_function=send_email_action
    )

    print(f"\nResult 1: {result1}")

    # Example 2: Update dashboard (non-sensitive)
    def update_dashboard_action():
        vault.update_dashboard()
        return "Dashboard updated"

    result2 = approval_system.execute_with_approval(
        action_type="update_dashboard",
        description="Update vault dashboard with current stats",
        details={
            "action": "refresh_metrics"
        },
        action_function=update_dashboard_action
    )

    print(f"\nResult 2: {result2}")

    # Show recent logs
    print(f"\n{'='*60}")
    print("RECENT ACTION LOGS")
    print(f"{'='*60}")

    recent_logs = approval_system.logger.get_recent_logs(5)
    for log in recent_logs:
        print(f"\n[{log['id']}] {log['timestamp']}")
        print(f"    Type: {log['action_type']}")
        print(f"    Status: {log['status']}")
        print(f"    Description: {log['description']}")


if __name__ == "__main__":
    demo_sensitive_actions()
