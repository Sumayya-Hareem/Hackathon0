"""
AI Employee - Gmail Notification System
Monitors vault activity and sends automated email summaries
"""

import smtplib
import json
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from pathlib import Path
from obsidian_automation import ObsidianVaultManager


class EmailTracker:
    """Tracks sent emails to prevent duplicates"""

    def __init__(self, tracker_file="email_tracker.json"):
        self.tracker_file = Path(tracker_file)
        self.sent_emails = self.load_tracker()

    def load_tracker(self):
        """Load sent email history"""
        if self.tracker_file.exists():
            with open(self.tracker_file, 'r') as f:
                return json.load(f)
        return {"sent": [], "last_summary": None}

    def save_tracker(self):
        """Save sent email history"""
        with open(self.tracker_file, 'w') as f:
            json.dump(self.sent_emails, f, indent=2)

    def is_duplicate(self, email_id):
        """Check if email was already sent"""
        return email_id in self.sent_emails["sent"]

    def mark_sent(self, email_id):
        """Mark email as sent"""
        self.sent_emails["sent"].append(email_id)
        self.sent_emails["last_summary"] = datetime.now().isoformat()
        self.save_tracker()


class GmailNotifier:
    """Sends Gmail notifications about vault activity"""

    def __init__(self, gmail_user, gmail_password):
        self.gmail_user = gmail_user
        self.gmail_password = gmail_password
        self.vault = ObsidianVaultManager()
        self.tracker = EmailTracker()

    def send_email(self, to_email, subject, body):
        """Send email via Gmail SMTP"""
        try:
            msg = MIMEMultipart()
            msg['From'] = self.gmail_user
            msg['To'] = to_email
            msg['Subject'] = subject

            msg.attach(MIMEText(body, 'plain'))

            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(self.gmail_user, self.gmail_password)
            server.send_message(msg)
            server.quit()

            print(f"[OK] Email sent: {subject}")
            return True

        except Exception as e:
            print(f"[ERROR] Email failed: {e}")
            return False

    def generate_summary(self):
        """Generate vault activity summary"""
        stats = self.vault.get_vault_stats()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

        # Get recent files
        needs_action_files = self.vault.list_notes(self.vault.needs_action)[:5]
        done_files = self.vault.list_notes(self.vault.done)[:3]

        summary = f"""AI Employee Vault Summary
Generated: {timestamp}

=== CURRENT STATUS ===

Bronze Tier (Operations):
  - Inbox: {stats['inbox']} items
  - Needs Action: {stats['needs_action']} items
  - Done: {stats['done']} items

Silver Tier (Strategic):
  - Pending Approval: {stats['pending_approval']} items
  - Approved: {stats['approved']} items
  - Plans: {stats['plans']} items

Total Items: {stats['total']}

=== NEEDS ACTION ({len(needs_action_files)}) ===
"""

        if needs_action_files:
            for i, file in enumerate(needs_action_files, 1):
                summary += f"{i}. {file.stem}\n"
        else:
            summary += "No pending actions\n"

        summary += f"\n=== RECENTLY COMPLETED ({len(done_files)}) ===\n"

        if done_files:
            for i, file in enumerate(done_files, 1):
                summary += f"{i}. {file.stem}\n"
        else:
            summary += "No recent completions\n"

        summary += """
---
This is an automated summary from your AI Employee system.
Review your vault at: AI_Employee_Vault/Dashboard.md
"""

        return summary

    def send_summary(self, to_email):
        """Send vault summary email"""
        # Generate unique email ID based on current stats
        stats = self.vault.get_vault_stats()
        email_id = f"summary_{stats['total']}_{datetime.now().strftime('%Y%m%d')}"

        # Check for duplicates
        if self.tracker.is_duplicate(email_id):
            print(f"[SKIP] Duplicate email prevented: {email_id}")
            return False

        # Generate and send
        subject = f"AI Employee Summary - {stats['needs_action']} Actions Pending"
        body = self.generate_summary()

        if self.send_email(to_email, subject, body):
            self.tracker.mark_sent(email_id)
            return True

        return False

    def send_task_notification(self, to_email, task_title, task_content):
        """Send notification about specific task"""
        # Generate unique email ID
        email_id = f"task_{task_title}_{datetime.now().strftime('%Y%m%d%H%M')}"

        # Check for duplicates
        if self.tracker.is_duplicate(email_id):
            print(f"[SKIP] Duplicate email prevented: {email_id}")
            return False

        subject = f"AI Employee Alert: {task_title}"
        body = f"""New Task Requires Attention

Task: {task_title}

Details:
{task_content}

---
Generated: {datetime.now().strftime("%Y-%m-%d %H:%M")}
Check your vault for more details.
"""

        if self.send_email(to_email, subject, body):
            self.tracker.mark_sent(email_id)
            return True

        return False

    def monitor_and_notify(self, to_email, check_interval=300):
        """Monitor vault and send periodic summaries"""
        print("=" * 60)
        print("AI Employee - Gmail Notification Monitor")
        print("=" * 60)
        print(f"Monitoring vault activity...")
        print(f"Email notifications to: {to_email}")
        print(f"Check interval: {check_interval} seconds")
        print("Press Ctrl+C to stop\n")

        last_stats = None

        try:
            while True:
                current_stats = self.vault.get_vault_stats()

                # Check if stats changed
                if last_stats and current_stats != last_stats:
                    print(f"\n[CHANGE DETECTED] Vault activity changed")
                    print(f"  Needs Action: {last_stats['needs_action']} → {current_stats['needs_action']}")
                    print(f"  Done: {last_stats['done']} → {current_stats['done']}")

                    # Send summary if significant change
                    if current_stats['needs_action'] > last_stats['needs_action']:
                        print("[SENDING] New tasks detected, sending notification...")
                        self.send_summary(to_email)

                last_stats = current_stats
                time.sleep(check_interval)

        except KeyboardInterrupt:
            print("\n\n[SHUTDOWN] Stopping notification monitor...")
            print("[OK] Monitor stopped")


def main():
    """Main notification system"""
    import os

    # Load credentials from environment or .env file
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        print("[WARNING] python-dotenv not installed, using environment variables")

    gmail_user = os.getenv('GMAIL_USER')
    gmail_password = os.getenv('GMAIL_APP_PASSWORD')
    recipient = os.getenv('NOTIFICATION_EMAIL', gmail_user)

    if not gmail_user or not gmail_password:
        print("[ERROR] Gmail credentials not configured")
        print("\nPlease set environment variables:")
        print("  GMAIL_USER=your-email@gmail.com")
        print("  GMAIL_APP_PASSWORD=your-app-password")
        print("  NOTIFICATION_EMAIL=recipient@email.com (optional)")
        return

    notifier = GmailNotifier(gmail_user, gmail_password)

    print("=" * 60)
    print("AI Employee - Gmail Notification System")
    print("=" * 60)
    print("\nOptions:")
    print("1. Send vault summary now")
    print("2. Send test notification")
    print("3. Start monitoring (auto-send on changes)")
    print("4. View email history")
    print("0. Exit")

    choice = input("\nSelect option: ").strip()

    if choice == "1":
        print("\n[SENDING] Generating vault summary...")
        notifier.send_summary(recipient)

    elif choice == "2":
        print("\n[SENDING] Test notification...")
        notifier.send_task_notification(
            recipient,
            "Test Task",
            "This is a test notification from your AI Employee system."
        )

    elif choice == "3":
        interval = input("Check interval in seconds (default 300): ").strip()
        interval = int(interval) if interval else 300
        notifier.monitor_and_notify(recipient, interval)

    elif choice == "4":
        print("\n[EMAIL HISTORY]")
        print(json.dumps(notifier.tracker.sent_emails, indent=2))

    elif choice == "0":
        print("\nGoodbye!")

    else:
        print("Invalid option!")


if __name__ == "__main__":
    main()
