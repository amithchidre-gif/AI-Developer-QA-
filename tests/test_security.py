"""
Security tests for AI Project Controller.

Tests security hardening measures including path validation, command injection prevention,
and input sanitization.
"""

import pytest
from pathlib import Path
from controller.state import StateManager
from controller.server import DevServerManager


class TestPathSecurity:
    """Test path traversal and validation security."""

    def test_path_validation_rejects_traversal(self, state_manager):
        """Test that path traversal attempts are rejected."""
        with pytest.raises(ValueError, match="Path traversal attempt detected"):
            state_manager._validate_path("../../../etc/passwd")

    def test_path_validation_rejects_outside_directory(self, state_manager, tmp_path):
        """Test that paths outside state_dir are rejected."""
        outside_path = str(tmp_path / "external.json")
        with pytest.raises(ValueError, match="Path outside allowed directory"):
            state_manager._validate_path(outside_path)

    def test_path_validation_allows_relative_paths(self, state_manager):
        """Test that safe relative paths are allowed."""
        validated = state_manager._validate_path("test.json")
        expected = (state_manager.state_dir / "test.json").resolve()
        assert validated == expected


class TestCommandSecurity:
    """Test command injection prevention."""

    def test_command_parsing_rejects_shell_metacharacters(self):
        """Test that dangerous shell metacharacters are rejected."""
        dm = DevServerManager("echo test", 8080, "ready", ".")

        dangerous_commands = [
            "echo hello; rm -rf /",
            "echo hello | cat",
            "echo hello && rm -rf /",
            "echo hello `rm -rf /`",
            "echo hello $(rm -rf /)",
            'echo hello > /dev/null',
            'echo hello < /etc/passwd',
            "echo 'hello world'",
            'echo "hello world"'
        ]

        for cmd in dangerous_commands:
            with pytest.raises(ValueError, match="Command contains dangerous characters"):
                dm._parse_command(cmd)

    def test_command_parsing_allows_safe_commands(self):
        """Test that safe commands are parsed correctly."""
        dm = DevServerManager("echo test", 8080, "ready", ".")

        safe_commands = [
            ("echo hello", ["echo", "hello"]),
            ("python -m http.server 8080", ["python", "-m", "http.server", "8080"]),
            ("npm start", ["npm", "start"]),
            ("node server.js --port 3000", ["node", "server.js", "--port", "3000"])
        ]

        for cmd, expected in safe_commands:
            result = dm._parse_command(cmd)
            assert result == expected


class TestInputValidation:
    """Test input validation and sanitization."""

    def test_state_path_validation(self, state_manager):
        """Test that state paths are properly validated."""
        # Valid paths should work
        valid_paths = ["test.json", "subdir/test.json", "deep/nested/file.json"]

        for path in valid_paths:
            # Should not raise an exception
            validated = state_manager._validate_path(path)
            assert isinstance(validated, Path)
            assert validated.is_absolute()

        # Invalid paths should be rejected
        invalid_paths = [
            "../../../etc/passwd",
            "..\\..\\..\\windows\\system32",
            "/absolute/path",
            "C:\\absolute\\path",
            "path/with/../traversal",
            "path\\with\\..\\traversal"
        ]

        for path in invalid_paths:
            with pytest.raises(ValueError):
                state_manager._validate_path(path)