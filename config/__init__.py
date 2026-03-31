"""
AI Employee - Config Package
Centralized configuration and logging
"""

from .settings import settings, Settings
from .logging_config import setup_logging, logger

__all__ = ["settings", "Settings", "setup_logging", "logger"]
