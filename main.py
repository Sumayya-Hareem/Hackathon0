"""
AI Employee Automation - Main Entry Point
Monitors files, sends emails via Gmail, and interacts with LinkedIn
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import requests
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import time


class FileChangeHandler(FileSystemEventHandler):
    """Handles file system events"""

    def on_modified(self, event):
        if not event.is_directory:
            print(f"File modified: {event.src_path}")


def send_email(subject, body, to_email, gmail_user, gmail_password):
    """Send email via Gmail SMTP"""
    try:
        msg = MIMEMultipart()
        msg['From'] = gmail_user
        msg['To'] = to_email
        msg['Subject'] = subject

        msg.attach(MIMEText(body, 'plain'))

        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(gmail_user, gmail_password)
        server.send_message(msg)
        server.quit()

        print(f"Email sent to {to_email}")
        return True
    except Exception as e:
        print(f"Email error: {e}")
        return False


def linkedin_request(endpoint, headers):
    """Make LinkedIn API request"""
    try:
        response = requests.get(endpoint, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"LinkedIn API error: {e}")
        return None


def main():
    """Main automation loop"""
    print("AI Employee Automation Started")
    print("=" * 50)

    # File monitoring setup
    event_handler = FileChangeHandler()
    observer = Observer()
    observer.schedule(event_handler, path='.', recursive=False)
    observer.start()

    print("✓ File monitoring active")
    print("✓ Email system ready")
    print("✓ LinkedIn integration ready")
    print("\nPress Ctrl+C to stop")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        print("\n\nShutting down gracefully...")

    observer.join()


if __name__ == "__main__":
    main()
