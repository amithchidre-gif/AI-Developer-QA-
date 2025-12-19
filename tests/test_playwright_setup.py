#!/usr/bin/env python3
"""
Test Playwright setup and configuration.

Verifies that browsers are installed, configurations are valid, and required assets exist.
"""

import os
import sys
import subprocess
from pathlib import Path
import json
import yaml

def test_playwright_installation():
    """Test that Playwright is properly installed."""
    print("Testing Playwright installation...")

    try:
        import playwright
        print("OK: Playwright package imported successfully")

        # Test playwright command
        result = subprocess.run([sys.executable, "-m", "playwright", "--version"],
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(f"OK: Playwright CLI available: {result.stdout.strip()}")
        else:
            print(f"ERROR: Playwright CLI failed: {result.stderr}")
            return False

    except ImportError as e:
        print(f"ERROR: Playwright not installed: {e}")
        return False
    except Exception as e:
        print(f"ERROR: Playwright installation test failed: {e}")
        return False

    return True

def test_browser_installation():
    """Test that Playwright browsers are installed."""
    print("\nTesting browser installation...")

    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browsers = [
                ("Chromium", p.chromium),
                ("Firefox", p.firefox),
                ("WebKit", p.webkit)
            ]

            installed_browsers = []
            for name, browser_type in browsers:
                try:
                    # Try to launch browser (this will fail if not installed)
                    browser = browser_type.launch(headless=True)
                    browser.close()
                    installed_browsers.append(name)
                    print(f"OK: {name} browser installed and functional")
                except Exception as e:
                    print(f"ERROR: {name} browser not available: {str(e)[:100]}...")

            if len(installed_browsers) >= 2:  # At least 2 browsers should be available
                print(f"OK: Browser check passed: {len(installed_browsers)} browsers available")
                return True
            else:
                print(f"ERROR: Insufficient browsers: only {len(installed_browsers)} available")
                return False

    except Exception as e:
        print(f"ERROR: Browser installation test failed: {e}")
        return False

def test_playwright_config():
    """Test Playwright configuration files."""
    print("\nTesting Playwright configuration...")

    # Check for playwright.config.py or similar
    config_files = [
        "playwright.config.py",
        "playwright.config.ts",
        "playwright.config.js",
        ".playwrightrc"
    ]

    config_found = False
    for config_file in config_files:
        if Path(config_file).exists():
            print(f"OK: Found config file: {config_file}")
            config_found = True
            break

    if not config_found:
        print("INFO: No Playwright config file found (this is OK for basic usage)")

    # Test basic configuration
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            # Test default browser launch options
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                viewport={'width': 1280, 'height': 720},
                user_agent='TestAgent/1.0'
            )
            page = context.new_page()
            page.close()
            context.close()
            browser.close()

            print("OK: Basic browser configuration works")
            return True

    except Exception as e:
        print(f"ERROR: Browser configuration test failed: {e}")
        return False

def test_assets_and_dependencies():
    """Test that required assets and dependencies exist."""
    print("\nTesting assets and dependencies...")

    # Check for node_modules (if using npm/yarn setup)
    if Path("node_modules").exists():
        print("OK: Node.js dependencies found")
    else:
        print("INFO: No node_modules found (this is OK if using Python-only setup)")

    # Check for package.json
    if Path("package.json").exists():
        print("OK: package.json found")
        try:
            with open("package.json", "r") as f:
                package_data = json.load(f)
                if "playwright" in str(package_data):
                    print("OK: Playwright listed in package.json")
                else:
                    print("INFO: Playwright not explicitly listed in package.json")
        except Exception as e:
            print(f"WARN: Could not parse package.json: {e}")
    else:
        print("INFO: No package.json found")

    # Check for Python requirements
    requirements_files = ["requirements.txt", "pyproject.toml", "setup.py"]
    for req_file in requirements_files:
        if Path(req_file).exists():
            print(f"OK: Found requirements file: {req_file}")
            break
    else:
        print("INFO: No Python requirements file found")

    # Test basic Playwright functionality
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()

            # Test basic page operations
            page.goto("data:text/html,<html><body><h1>Test</h1></body></html>")
            title = page.title()
            h1_text = page.locator("h1").text_content()

            assert "Test" in h1_text, f"Expected 'Test' in h1, got: {h1_text}"

            page.close()
            browser.close()

            print("OK: Basic Playwright operations work")
            return True

    except Exception as e:
        print(f"ERROR: Asset/dependency test failed: {e}")
        return False

def test_test_agent_integration():
    """Test that the test agent can use Playwright."""
    print("\nTesting test agent Playwright integration...")

    try:
        # Try to import test agent components
        sys.path.insert(0, str(Path(__file__).parent.parent / "test_agent"))

        from runner import TestRunner
        from scenarios import ScenarioExecutor

        print("OK: Test agent components imported successfully")

        # Test basic runner initialization with default config
        default_config = {
            "browser": {"headless": True},
            "timeout": 30000,
            "video": {"enabled": False},
            "screenshot": {"enabled": False}
        }
        runner = TestRunner(default_config)
        print("OK: TestRunner initialized successfully")

        # Test scenario executor
        executor = ScenarioExecutor()
        print("OK: ScenarioExecutor initialized successfully")

        return True

    except Exception as e:
        print(f"ERROR: Test agent integration failed: {e}")
        return False

def main():
    """Run all Playwright setup tests."""
    print("=" * 60)
    print("PLAYWRIGHT SETUP TEST")
    print("=" * 60)

    tests = [
        ("Playwright Installation", test_playwright_installation),
        ("Browser Installation", test_browser_installation),
        ("Configuration", test_playwright_config),
        ("Assets & Dependencies", test_assets_and_dependencies),
        ("Test Agent Integration", test_test_agent_integration)
    ]

    results = []
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            result = test_func()
            results.append(result)
        except Exception as e:
            print(f"ERROR: Test {test_name} crashed: {e}")
            results.append(False)

    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)

    passed = sum(results)
    total = len(results)

    for i, (test_name, _) in enumerate(tests):
        status = "PASS" if results[i] else "FAIL"
        print(f"{status} {test_name}")

    print(f"\nOverall: {passed}/{total} tests passed")

    if passed == total:
        print("All Playwright setup tests PASSED!")
        return 0
    else:
        print("Some tests failed. Check output above for details.")
        return 1

if __name__ == "__main__":
    exit(main())