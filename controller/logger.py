"""
Logging configuration for the AI Project Controller.

Provides centralized logging setup with different levels and structured output.
"""

import json
import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime


class EventLogger:
    """
    Event logger for streaming JSON events to stdout.

    Emits structured JSON events for monitoring and integration with
    external tools like VS Code extensions.
    """

    def __init__(self, enabled: bool = False):
        """
        Initialize the event logger.

        Args:
            enabled: Whether to emit events to stdout
        """
        self.enabled = enabled

    def emit_event(self, event_type: str, **data):
        """
        Emit a JSON event to stdout.

        Args:
            event_type: The type of event
            **data: Event-specific data
        """
        if not self.enabled:
            return

        try:
            # Create event payload
            event = {
                "event_type": event_type,
                "timestamp": datetime.now().isoformat() + "Z",  # ISO 8601 format
                **data
            }

            # Serialize to compact JSON
            json_output = json.dumps(event, separators=(',', ':'))

            # Write to stdout and flush immediately
            print(json_output, flush=True)

        except Exception as e:
            # Log error to stderr to avoid corrupting event stream
            print(f"Error emitting event {event_type}: {e}", file=sys.stderr, flush=True)


class Logger:
    """
    Centralized logging configuration for the project controller.

    Provides structured logging with file and console output, log rotation,
    and configurable log levels.
    """

    def __init__(
        self,
        name: str = "ai-project-controller",
        log_level: str = "INFO",
        log_dir: Optional[Path] = None,
        max_bytes: int = 10 * 1024 * 1024,  # 10MB
        backup_count: int = 5
    ):
        """
        Initialize the logger.

        Args:
            name: Logger name
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            log_dir: Directory for log files (optional)
            max_bytes: Maximum log file size before rotation
            backup_count: Number of backup log files to keep
        """
        self.name = name
        self.log_level = getattr(logging, log_level.upper(), logging.INFO)
        self.log_dir = log_dir or Path("logs")
        self.max_bytes = max_bytes
        self.backup_count = backup_count

        # Create logger
        self.logger = logging.getLogger(name)
        self.logger.setLevel(self.log_level)

        # Remove any existing handlers
        self.logger.handlers.clear()

        # Add handlers
        self._add_console_handler()
        self._add_file_handler()

    def _add_console_handler(self):
        """Add console logging handler."""
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(self.log_level)

        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(formatter)

        self.logger.addHandler(console_handler)

    def _add_file_handler(self):
        """Add rotating file handler."""
        try:
            # Ensure log directory exists
            self.log_dir.mkdir(parents=True, exist_ok=True)

            # Create rotating file handler
            log_file = self.log_dir / f"{self.name}.log"
            file_handler = logging.handlers.RotatingFileHandler(
                log_file,
                maxBytes=self.max_bytes,
                backupCount=self.backup_count,
                encoding='utf-8'
            )
            file_handler.setLevel(self.log_level)

            # Create formatter with more detail for files
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler.setFormatter(formatter)

            self.logger.addHandler(file_handler)

        except Exception as e:
            # If file logging fails, just log to console
            self.logger.warning(f"Could not setup file logging: {e}")

    def get_logger(self) -> logging.Logger:
        """
        Get the configured logger instance.

        Returns:
            logging.Logger: Configured logger
        """
        return self.logger

    def set_level(self, level: str):
        """
        Change the logging level.

        Args:
            level: New logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        """
        self.log_level = getattr(logging, level.upper(), logging.INFO)
        self.logger.setLevel(self.log_level)

        # Update all handlers
        for handler in self.logger.handlers:
            handler.setLevel(self.log_level)

    def cleanup(self):
        """Close all handlers and cleanup resources."""
        for handler in self.logger.handlers[:]:
            try:
                handler.close()
                self.logger.removeHandler(handler)
            except Exception as e:
                print(f"Warning: Error closing handler: {e}")


# Global logger instance
_default_logger: Optional[Logger] = None


def get_logger(
    name: str = "ai-project-controller",
    log_level: str = "INFO",
    log_dir: Optional[Path] = None
) -> logging.Logger:
    """
    Get or create a logger instance.

    Args:
        name: Logger name
        log_level: Logging level
        log_dir: Log directory

    Returns:
        logging.Logger: Logger instance
    """
    global _default_logger

    if _default_logger is None or _default_logger.name != name:
        _default_logger = Logger(name, log_level, log_dir)

    return _default_logger.get_logger()


def setup_logging(
    log_level: str = "INFO",
    log_dir: Optional[Path] = None
) -> logging.Logger:
    """
    Setup logging for the application.

    Args:
        log_level: Logging level
        log_dir: Log directory

    Returns:
        logging.Logger: Main logger
    """
    return get_logger("ai-project-controller", log_level, log_dir)


def shutdown_all_loggers():
    """
    Shutdown all loggers and close their handlers.
    
    This should be called during cleanup to ensure all file handles are closed.
    """
    global _default_logger
    
    # Close default logger
    if _default_logger:
        _default_logger.cleanup()
        _default_logger = None
    
    # Close all logging handlers
    logging.shutdown()