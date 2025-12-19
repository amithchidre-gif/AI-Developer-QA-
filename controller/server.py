"""
Dev server management for the AI Project Controller.

Handles starting, monitoring, and managing development servers during project execution.
"""

import time
import threading
import subprocess
import signal
import psutil
from pathlib import Path
from typing import Optional, Dict, Any, Callable, List
from enum import Enum

from .logger import get_logger


class ServerStatus(Enum):
    """Status of the development server."""
    STOPPED = "stopped"
    STARTING = "starting"
    RUNNING = "running"
    ERROR = "error"
    RESTARTING = "restarting"


class DevServerManager:
    """
    Manages development server lifecycle during project execution.

    Handles server startup, health monitoring, automatic restarts, and cleanup.
    """

    def __init__(
        self,
        command: str,
        port: int,
        ready_signal: str,
        working_dir: Path,
        health_check_interval: int = 30,
        max_restart_attempts: int = 3,
        startup_timeout: int = 60
    ):
        """
        Initialize the dev server manager.

        Args:
            command: Server startup command
            port: Server port
            ready_signal: Text to look for in output indicating server is ready
            working_dir: Working directory for the server
            health_check_interval: Seconds between health checks
            max_restart_attempts: Maximum restart attempts on failure
            startup_timeout: Timeout for server startup
        """
        self.command = command
        self.port = port
        self.ready_signal = ready_signal
        self.working_dir = working_dir
        self.health_check_interval = health_check_interval
        self.max_restart_attempts = max_restart_attempts
        self.startup_timeout = startup_timeout

        self.logger = get_logger("dev-server")
        self.process: Optional[subprocess.Popen] = None
        self.status = ServerStatus.STOPPED
        self.restart_count = 0
        self.monitor_thread: Optional[threading.Thread] = None
        self.stop_event = threading.Event()

        # Health check callback
        self.on_health_check: Optional[Callable[[bool], None]] = None

    def _parse_command(self, command: str) -> List[str]:
        """
        Safely parse command string into argument list.

        Args:
            command: Command string to parse

        Returns:
            List[str]: Parsed command arguments

        Raises:
            ValueError: If command contains dangerous characters
        """
        # Reject commands with shell metacharacters
        dangerous_chars = ['|', '&', ';', '`', '$', '(', ')', '<', '>', '"', "'"]
        if any(char in command for char in dangerous_chars):
            raise ValueError(f"Command contains dangerous characters: {command}")

        # Simple parsing - split on spaces (can be enhanced)
        return command.split()

    def start(self) -> bool:
        """
        Start the development server.

        Returns:
            bool: True if server started successfully
        """
        if self.status == ServerStatus.RUNNING:
            self.logger.info("Server is already running")
            return True

        self.logger.info(f"Starting dev server: {self.command}")
        self.status = ServerStatus.STARTING

        try:
            # Parse command safely to prevent injection
            cmd_args = self._parse_command(self.command)

            # Start the server process
            self.process = subprocess.Popen(
                cmd_args,
                cwd=self.working_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True
            )

            # Wait for server to be ready
            if self._wait_for_ready():
                self.status = ServerStatus.RUNNING
                self.restart_count = 0

                # Start monitoring thread
                self._start_monitoring()

                self.logger.info(f"Dev server started successfully on port {self.port}")
                return True
            else:
                self.logger.error("Server failed to start within timeout")
                self._cleanup_process()
                self.status = ServerStatus.ERROR
                return False

        except Exception as e:
            self.logger.error(f"Failed to start server: {e}")
            self.status = ServerStatus.ERROR
            return False

    def stop(self):
        """Stop the development server."""
        self.logger.info("Stopping dev server...")
        self.stop_event.set()

        if self.monitor_thread and self.monitor_thread.is_alive():
            self.monitor_thread.join(timeout=5)

        self._cleanup_process()
        self.status = ServerStatus.STOPPED
        self.logger.info("Dev server stopped")

    def restart(self) -> bool:
        """
        Restart the development server.

        Returns:
            bool: True if restart was successful
        """
        if self.restart_count >= self.max_restart_attempts:
            self.logger.error(f"Maximum restart attempts ({self.max_restart_attempts}) exceeded")
            return False

        self.logger.info(f"Restarting dev server (attempt {self.restart_count + 1}/{self.max_restart_attempts})")
        self.status = ServerStatus.RESTARTING
        self.restart_count += 1

        self._cleanup_process()
        time.sleep(2)  # Brief pause before restart

        return self.start()

    def get_status(self) -> Dict[str, Any]:
        """
        Get current server status.

        Returns:
            Dict: Status information
        """
        return {
            "status": self.status.value,
            "port": self.port,
            "command": self.command,
            "restart_count": self.restart_count,
            "process_id": self.process.pid if self.process else None,
            "working_dir": str(self.working_dir)
        }

    def is_healthy(self) -> bool:
        """
        Check if the server is healthy.

        Returns:
            bool: True if server is responding
        """
        if self.status != ServerStatus.RUNNING or not self.process:
            return False

        try:
            # Check if process is still running
            if self.process.poll() is not None:
                return False

            # Check if port is accessible (basic connectivity check)
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex(('localhost', self.port))
            sock.close()

            return result == 0

        except Exception as e:
            self.logger.warning(f"Health check failed: {e}")
            return False

    def _wait_for_ready(self) -> bool:
        """
        Wait for the server to signal it's ready.

        Returns:
            bool: True if server became ready
        """
        if not self.process or not self.process.stdout:
            return False

        start_time = time.time()

        while time.time() - start_time < self.startup_timeout:
            if self.process.poll() is not None:
                # Process exited
                self.logger.error("Server process exited during startup")
                return False

            # Check stdout for ready signal
            line = self.process.stdout.readline()
            if line:
                self.logger.debug(f"Server output: {line.strip()}")
                if self.ready_signal in line:
                    self.logger.info(f"Server ready signal detected: {self.ready_signal}")
                    return True

            time.sleep(0.1)

        return False

    def _start_monitoring(self):
        """Start the monitoring thread."""
        self.monitor_thread = threading.Thread(
            target=self._monitor_loop,
            daemon=True,
            name="server-monitor"
        )
        self.monitor_thread.start()

    def _monitor_loop(self):
        """Main monitoring loop."""
        while not self.stop_event.is_set() and self.status == ServerStatus.RUNNING:
            try:
                healthy = self.is_healthy()

                if self.on_health_check:
                    self.on_health_check(healthy)

                if not healthy:
                    self.logger.warning("Server health check failed, attempting restart")
                    if not self.restart():
                        self.logger.error("Failed to restart server")
                        break
                else:
                    self.restart_count = 0  # Reset restart count on successful health check

            except Exception as e:
                self.logger.error(f"Error in monitoring loop: {e}")

            # Wait for next health check
            self.stop_event.wait(self.health_check_interval)

    def _cleanup_process(self):
        """Clean up the server process."""
        if self.process:
            try:
                # Try graceful shutdown first
                if self.process.poll() is None:
                    self.process.terminate()
                    try:
                        self.process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        self.logger.warning("Server didn't terminate gracefully, forcing kill")
                        self.process.kill()
                        self.process.wait()

            except Exception as e:
                self.logger.error(f"Error cleaning up process: {e}")

            self.process = None

    def __enter__(self):
        """Context manager entry."""
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop()