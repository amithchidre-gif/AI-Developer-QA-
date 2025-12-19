"""
Playwright configuration for AI Project Controller test agent.

This configuration sets up Playwright for automated testing of web interfaces
and browser-based functionality.
"""

import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent

# Playwright configuration
def get_playwright_config():
    """Get Playwright configuration dictionary."""

    return {
        # Browser settings
        "browser_name": "chromium",  # Default browser
        "headless": True,  # Run in headless mode
        "slow_mo": 0,  # Slow down operations by ms

        # Viewport settings
        "viewport": {
            "width": 1280,
            "height": 720
        },

        # Timeout settings (in milliseconds)
        "timeouts": {
            "navigation": 30000,  # Page navigation timeout
            "action": 10000,      # Action timeout (click, type, etc.)
            "expect": 5000,       # Expect timeout
        },

        # Screenshot settings
        "screenshot": {
            "enabled": True,
            "mode": "only-on-failure",  # "always", "only-on-failure", "never"
            "full_page": True,
            "dir": str(BASE_DIR / "screenshots"),
        },

        # Video recording settings
        "video": {
            "enabled": False,  # Enable for debugging
            "mode": "retain-on-failure",  # "always", "retain-on-failure", "never"
            "dir": str(BASE_DIR / "videos"),
            "size": {
                "width": 1280,
                "height": 720
            }
        },

        # Test settings
        "test": {
            "workers": 1,  # Number of parallel workers
            "retries": 2,  # Number of retries on failure
            "timeout": 60000,  # Test timeout in ms
            "expect_timeout": 5000,  # Expect timeout in ms
        },

        # Base URL for tests
        "base_url": "http://localhost:8000",  # Default dev server URL

        # Test directories
        "test_dir": str(BASE_DIR / "tests"),
        "output_dir": str(BASE_DIR / "test-results"),

        # Asset directories
        "assets": {
            "images": str(BASE_DIR / "assets" / "images"),
            "videos": str(BASE_DIR / "assets" / "videos"),
            "documents": str(BASE_DIR / "assets" / "documents"),
            "invalid": str(BASE_DIR / "assets" / "invalid"),
        },

        # Report settings
        "reporter": [
            ["html", {"outputFolder": str(BASE_DIR / "playwright-report")}],
            ["json", {"outputFile": str(BASE_DIR / "test-results.json")}],
        ],

        # Global setup/teardown
        "global_setup": None,
        "global_teardown": None,

        # Project-specific settings
        "projects": [
            {
                "name": "chromium",
                "use": {
                    "browser_name": "chromium",
                    "headless": True,
                    "viewport": {"width": 1280, "height": 720},
                    "base_url": "http://localhost:8000",
                },
            },
            {
                "name": "firefox",
                "use": {
                    "browser_name": "firefox",
                    "headless": True,
                    "viewport": {"width": 1280, "height": 720},
                    "base_url": "http://localhost:8000",
                },
            },
            {
                "name": "webkit",
                "use": {
                    "browser_name": "webkit",
                    "headless": True,
                    "viewport": {"width": 1280, "height": 720},
                    "base_url": "http://localhost:8000",
                },
            },
        ],
    }


# Export configuration
playwright_config = get_playwright_config()

# For direct import
__all__ = ["playwright_config", "get_playwright_config"]
