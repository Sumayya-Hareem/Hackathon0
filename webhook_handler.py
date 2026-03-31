"""
AI Employee - Webhook Handler
Handles incoming webhooks and triggers appropriate actions
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Callable, Optional
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading

from config import settings, logger


class WebhookHandler(BaseHTTPRequestHandler):
    """HTTP request handler for webhooks"""

    # Class variable to store webhook callbacks
    callbacks: Dict[str, Callable] = {}

    def do_POST(self):
        """Handle POST requests"""
        try:
            # Get content length
            content_length = int(self.headers.get('Content-Length', 0))

            # Read request body
            body = self.rfile.read(content_length)
            data = json.loads(body.decode('utf-8'))

            # Get webhook path
            webhook_path = self.path

            logger.info(f"Webhook received: {webhook_path}")

            # Find and execute callback
            if webhook_path in self.callbacks:
                callback = self.callbacks[webhook_path]
                result = callback(data)

                # Send success response
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"status": "success", "result": result}).encode())

                logger.info(f"Webhook processed successfully: {webhook_path}")

            else:
                # No callback registered
                self.send_response(404)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": "Webhook not found"}).encode())

                logger.warning(f"No callback registered for webhook: {webhook_path}")

        except Exception as e:
            logger.error(f"Webhook processing error: {e}")

            # Send error response
            self.send_response(500)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "error", "message": str(e)}).encode())

    def log_message(self, format, *args):
        """Override to use our logger"""
        logger.debug(f"Webhook request: {format % args}")


class WebhookServer:
    """
    Webhook server for receiving incoming webhooks
    """

    def __init__(self, port: int = None):
        self.port = port or settings.WEBHOOK_PORT
        self.server = None
        self.server_thread = None
        self.is_running = False
        self.webhooks_log = settings.GOLD_INTEGRATIONS / "webhooks_log.json"
        logger.info(f"Webhook server initialized on port {self.port}")

    def register_webhook(self, path: str, callback: Callable[[Dict], Any]):
        """
        Register a webhook endpoint

        Args:
            path: Webhook path (e.g., "/notifications")
            callback: Function to call when webhook is received
        """
        WebhookHandler.callbacks[path] = callback
        logger.info(f"Webhook registered: {path}")

    def unregister_webhook(self, path: str):
        """
        Unregister a webhook endpoint

        Args:
            path: Webhook path to unregister
        """
        if path in WebhookHandler.callbacks:
            del WebhookHandler.callbacks[path]
            logger.info(f"Webhook unregistered: {path}")

    def start(self):
        """Start the webhook server"""
        if self.is_running:
            logger.warning("Webhook server already running")
            return

        try:
            self.server = HTTPServer(('0.0.0.0', self.port), WebhookHandler)
            self.is_running = True

            # Run server in background thread
            self.server_thread = threading.Thread(target=self.server.serve_forever, daemon=True)
            self.server_thread.start()

            logger.info(f"Webhook server started on port {self.port}")

        except Exception as e:
            logger.error(f"Failed to start webhook server: {e}")
            self.is_running = False

    def stop(self):
        """Stop the webhook server"""
        if not self.is_running:
            logger.warning("Webhook server not running")
            return

        try:
            if self.server:
                self.server.shutdown()
                self.server = None

            self.is_running = False
            logger.info("Webhook server stopped")

        except Exception as e:
            logger.error(f"Failed to stop webhook server: {e}")

    def log_webhook(self, path: str, data: Dict[str, Any], result: Any):
        """
        Log webhook activity

        Args:
            path: Webhook path
            data: Webhook data
            result: Processing result
        """
        try:
            # Load existing log
            if self.webhooks_log.exists():
                with open(self.webhooks_log, 'r') as f:
                    log_data = json.load(f)
            else:
                log_data = {"webhooks": []}

            # Add new entry
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "path": path,
                "data": data,
                "result": str(result)
            }

            log_data["webhooks"].append(log_entry)

            # Keep only last 100 entries
            log_data["webhooks"] = log_data["webhooks"][-100:]

            # Save log
            self.webhooks_log.parent.mkdir(parents=True, exist_ok=True)
            with open(self.webhooks_log, 'w') as f:
                json.dump(log_data, f, indent=2)

        except Exception as e:
            logger.error(f"Failed to log webhook: {e}")

    def get_webhook_stats(self) -> Dict[str, Any]:
        """
        Get webhook statistics

        Returns:
            Statistics dictionary
        """
        try:
            if not self.webhooks_log.exists():
                return {"total": 0, "by_path": {}}

            with open(self.webhooks_log, 'r') as f:
                log_data = json.load(f)

            webhooks = log_data.get("webhooks", [])

            # Count by path
            by_path = {}
            for webhook in webhooks:
                path = webhook.get("path", "unknown")
                by_path[path] = by_path.get(path, 0) + 1

            stats = {
                "total": len(webhooks),
                "by_path": by_path,
                "registered_endpoints": len(WebhookHandler.callbacks)
            }
            return stats

        except Exception as e:
            logger.error(f"Failed to get webhook stats: {e}")
            return {"total": 0, "by_path": {}, "error": str(e)}


# Example webhook callbacks
def handle_notification_webhook(data: Dict[str, Any]) -> str:
    """Example: Handle notification webhook"""
    logger.info(f"Notification received: {data.get('message', 'No message')}")
    return "Notification processed"


def handle_task_webhook(data: Dict[str, Any]) -> str:
    """Example: Handle task webhook"""
    task_title = data.get('title', 'Untitled')
    logger.info(f"Task received: {task_title}")
    # Could create a note in Inbox here
    return f"Task '{task_title}' added to inbox"


if __name__ == "__main__":
    # Test webhook server
    print("Testing Webhook Server...")
    print("=" * 60)

    # Create server
    server = WebhookServer(port=8080)

    # Register webhooks
    print("\n[1] Registering webhooks...")
    server.register_webhook("/notifications", handle_notification_webhook)
    server.register_webhook("/tasks", handle_task_webhook)
    print("  Registered: /notifications")
    print("  Registered: /tasks")

    # Get stats
    print("\n[2] Webhook statistics:")
    stats = server.get_webhook_stats()
    print(f"  Total webhooks received: {stats['total']}")
    print(f"  Registered endpoints: {stats['registered_endpoints']}")

    # Note: Server start/stop commented out for testing
    # Uncomment to actually run the server
    # print("\n[3] Starting server...")
    # server.start()
    # print(f"  Server running on port {server.port}")
    # print("  Send POST requests to test")
    # print("  Press Ctrl+C to stop")
    # try:
    #     while True:
    #         time.sleep(1)
    # except KeyboardInterrupt:
    #     server.stop()

    print("\n" + "=" * 60)
    print("[OK] Webhook Handler test complete")
    print(f"\nWebhook log: {server.webhooks_log}")
