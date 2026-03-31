"""
AI Employee - Scheduled Watcher
Runs every 5 minutes to monitor vault and trigger actions
"""

import sys
from datetime import datetime
from pathlib import Path
from obsidian_automation import ObsidianVaultManager
from ai_employee_agent import InboxClassifier


class ScheduledWatcher:
    """Automated watcher that runs on schedule"""

    def __init__(self):
        self.vault = ObsidianVaultManager()
        self.classifier = InboxClassifier()
        self.log_file = Path("watcher_log.txt")

    def log(self, message):
        """Log message with timestamp"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"

        # Print to console
        print(log_entry.strip())

        # Append to log file
        with open(self.log_file, 'a') as f:
            f.write(log_entry)

    def check_inbox(self):
        """Check inbox for new files"""
        inbox_files = self.vault.list_notes(self.vault.inbox)

        if inbox_files:
            self.log(f"Found {len(inbox_files)} files in Inbox")

            # Process inbox
            results = self.classifier.process_inbox()

            for result in results:
                if result["status"] == "success":
                    self.log(f"Classified: {result['filename']} -> {result['classification']}")

            # Update dashboard
            self.vault.update_dashboard()
            self.log("Dashboard updated")

            return len(results)
        else:
            self.log("Inbox empty - no action needed")
            return 0

    def check_vault_stats(self):
        """Check and log vault statistics"""
        stats = self.vault.get_vault_stats()

        self.log(f"Vault Stats: Inbox={stats['inbox']}, Needs_Action={stats['needs_action']}, Done={stats['done']}")

        return stats

    def run(self):
        """Main watcher execution"""
        self.log("=" * 60)
        self.log("Scheduled Watcher - Starting")

        try:
            # Check inbox
            processed = self.check_inbox()

            # Check vault stats
            stats = self.check_vault_stats()

            # Summary
            self.log(f"Run complete: {processed} files processed")
            self.log("=" * 60)

            return 0  # Success

        except Exception as e:
            self.log(f"ERROR: {str(e)}")
            self.log("=" * 60)
            return 1  # Error


def main():
    """Entry point for scheduled execution"""
    watcher = ScheduledWatcher()
    exit_code = watcher.run()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
