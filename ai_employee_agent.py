"""
AI Employee Agent - Inbox Monitor and Classifier
Monitors Inbox folder and automatically classifies files
"""

import json
import time
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from obsidian_automation import ObsidianVaultManager


class InboxClassifier:
    """Classifies inbox items based on content analysis"""

    def __init__(self):
        self.vault = ObsidianVaultManager()

    def classify_content(self, content):
        """
        Classify content as Needs_Action or Done

        Needs_Action indicators:
        - Questions, requests, tasks
        - Keywords: TODO, urgent, action, review, respond, follow-up
        - Incomplete information

        Done indicators:
        - Completed tasks, FYI items
        - Keywords: completed, done, FYI, archived, resolved
        - Informational only
        """
        content_lower = content.lower()

        # Strong action indicators
        action_keywords = [
            'todo', 'urgent', 'action required', 'please', 'need to',
            'respond', 'reply', 'follow up', 'review', 'approve',
            'pending', 'waiting', 'asap', 'deadline', 'due', 'task',
            'request', 'question', '?', 'help', 'issue', 'problem'
        ]

        # Done indicators
        done_keywords = [
            'completed', 'done', 'finished', 'resolved', 'closed',
            'fyi', 'for your information', 'archived', 'no action',
            'informational', 'note:', 'update:', 'announcement'
        ]

        # Count keyword matches
        action_score = sum(1 for keyword in action_keywords if keyword in content_lower)
        done_score = sum(1 for keyword in done_keywords if keyword in content_lower)

        # Classification logic
        if done_score > action_score:
            return "Done"
        elif action_score > 0:
            return "Needs_Action"
        else:
            # Default: if uncertain, send to Needs_Action for review
            return "Needs_Action"

    def process_file(self, filepath):
        """Process a single file and return classification"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            classification = self.classify_content(content)

            return {
                "filename": Path(filepath).name,
                "classification": classification,
                "status": "success"
            }

        except Exception as e:
            return {
                "filename": Path(filepath).name,
                "classification": None,
                "status": "error",
                "error": str(e)
            }

    def process_inbox(self):
        """Process all files in inbox and return classifications"""
        inbox_files = self.vault.list_notes(self.vault.inbox)
        results = []

        for file_path in inbox_files:
            result = self.process_file(file_path)
            results.append(result)

            # Move file based on classification
            if result["status"] == "success":
                if result["classification"] == "Needs_Action":
                    self.vault.move_note(file_path, self.vault.needs_action)
                elif result["classification"] == "Done":
                    self.vault.move_note(file_path, self.vault.done)

        return results


class InboxMonitor(FileSystemEventHandler):
    """Monitors Inbox folder for new files"""

    def __init__(self, classifier):
        self.classifier = classifier
        self.processed_files = set()

    def on_created(self, event):
        """Handle new file creation"""
        if event.is_directory:
            return

        filepath = event.src_path

        # Only process .md files, skip README
        if not filepath.endswith('.md') or 'README' in filepath:
            return

        # Avoid duplicate processing
        if filepath in self.processed_files:
            return

        # Small delay to ensure file is fully written
        time.sleep(0.5)

        print(f"\n[NEW FILE] {Path(filepath).name}")

        # Process and classify
        result = self.classifier.process_file(filepath)

        # Output JSON
        print(json.dumps({result["filename"]: result["classification"]}, indent=2))

        # Move file
        if result["status"] == "success":
            if result["classification"] == "Needs_Action":
                self.classifier.vault.move_note(filepath, self.classifier.vault.needs_action)
            elif result["classification"] == "Done":
                self.classifier.vault.move_note(filepath, self.classifier.vault.done)

        self.processed_files.add(filepath)

    def on_modified(self, event):
        """Handle file modifications"""
        # Treat modifications as new files if not already processed
        if not event.is_directory and event.src_path not in self.processed_files:
            self.on_created(event)


def main():
    """Main AI Employee agent loop"""
    print("=" * 60)
    print("AI Employee Agent - Inbox Monitor")
    print("=" * 60)

    classifier = InboxClassifier()

    # Process existing files first
    print("\n[STARTUP] Processing existing inbox files...")
    results = classifier.process_inbox()

    if results:
        print(f"\n[PROCESSED] {len(results)} files")
        for result in results:
            if result["status"] == "success":
                print(json.dumps({result["filename"]: result["classification"]}, indent=2))
    else:
        print("[INBOX] Empty")

    # Update dashboard
    classifier.vault.update_dashboard()

    # Start monitoring
    print("\n[MONITORING] Watching Inbox folder for new files...")
    print("Press Ctrl+C to stop\n")

    event_handler = InboxMonitor(classifier)
    observer = Observer()
    observer.schedule(
        event_handler,
        path=str(classifier.vault.inbox),
        recursive=False
    )
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        print("\n\n[SHUTDOWN] Stopping AI Employee agent...")
        classifier.vault.update_dashboard()
        print("[OK] Dashboard updated")

    observer.join()
    print("[GOODBYE] AI Employee agent stopped")


if __name__ == "__main__":
    main()
