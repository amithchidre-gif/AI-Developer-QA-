"""
Test scenario executor for natural language test scenarios.

This module provides the ScenarioExecutor class that can parse natural language
scenario descriptions and execute them using Playwright.
"""

import os
import time
import logging
from typing import List, Dict, Any, Optional, TYPE_CHECKING
from pathlib import Path
from datetime import datetime

if TYPE_CHECKING:
    from playwright.sync_api import Page, BrowserContext

# Import Playwright exceptions for runtime use
try:
    from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
    from playwright.sync_api import Error as PlaywrightError
except ImportError:
    # Handle case where playwright is not installed
    PlaywrightTimeoutError = Exception
    PlaywrightError = Exception

try:
    # Try relative import first (for when run as package)
    from .results import ScenarioResult, TestStatus, ErrorType, create_error_details
    from .selectors import smart_selector
    from .actions import action_registry, Action
except ImportError:
    # Fall back to absolute import (for direct execution)
    from results import ScenarioResult, TestStatus, ErrorType, create_error_details
    # Import selectors module by finding it in sys.path
    import sys
    import importlib.util
    selectors_path = None
    for path in sys.path:
        if path and 'test_agent' in path:
            potential_path = path + '/selectors.py'
            if importlib.util.find_spec('selectors', [path]):
                selectors_path = path
                break
    if selectors_path:
        spec = importlib.util.spec_from_file_location('local_selectors', selectors_path + '/selectors.py')
        selectors_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(selectors_module)
        smart_selector = selectors_module.smart_selector
    else:
        from selectors import smart_selector  # Fallback to whatever is available
    from actions import action_registry, Action


class ScenarioExecutor:
    """
    Executes test scenarios described in natural language.

    This class can parse scenario descriptions and execute them using Playwright,
    with intelligent element selection and comprehensive error handling.
    """

    def __init__(self, assets_dir: Optional[str] = None, screenshots_dir: Optional[str] = None):
        """
        Initialize the scenario executor.

        Args:
            assets_dir: Directory containing test assets (images, files, etc.)
            screenshots_dir: Directory for storing screenshots
        """
        self.assets_dir = Path(assets_dir) if assets_dir else Path(__file__).parent / "assets"
        self.screenshots_dir = Path(screenshots_dir) if screenshots_dir else Path("./screenshots")
        self.logger = logging.getLogger("scenario-executor")

        # Ensure directories exist
        self.assets_dir.mkdir(parents=True, exist_ok=True)
        self.screenshots_dir.mkdir(parents=True, exist_ok=True)

    def execute_scenario(
        self,
        scenario: str | Dict[str, Any],
        page: "Page",
        context: "BrowserContext",
        test_id: str = "unknown"
    ) -> ScenarioResult:
        """
        Execute a test scenario.

        Args:
            scenario: Scenario description string or scenario definition dict
            page: Playwright page object
            context: Browser context
            test_id: Test identifier for logging

        Returns:
            ScenarioResult with execution details
        """
        # Handle string scenario descriptions
        if isinstance(scenario, str):
            scenario_dict = {
                "scenario_id": f"scenario_{int(time.time())}",
                "scenario_name": scenario[:50] + "..." if len(scenario) > 50 else scenario,
                "description": scenario
            }
            return self._execute_scenario_dict(scenario_dict, page, context, test_id)

        # Handle dictionary scenarios
        return self._execute_scenario_dict(scenario, page, context, test_id)

    def _execute_scenario_dict(
        self,
        scenario: Dict[str, Any],
        page: "Page",
        context: "BrowserContext",
        test_id: str = "unknown"
    ) -> ScenarioResult:
        """
        Execute a test scenario.

        Args:
            scenario: Scenario definition with description and steps
            page: Playwright page object
            context: Browser context
            test_id: Test identifier for logging

        Returns:
            ScenarioResult with execution details
        """
        scenario_id = scenario.get("scenario_id", f"scenario_{int(time.time())}")
        scenario_name = scenario.get("scenario_name", "Unnamed Scenario")
        description = scenario.get("description", scenario_name)

        start_time = datetime.now()
        result = ScenarioResult(
            scenario_id=scenario_id,
            scenario_name=scenario_name,
            status=TestStatus.PENDING,
            duration=0.0,
            steps_executed=0,
            steps_failed=0
        )

        try:
            self.logger.info(f"Executing scenario: {scenario_name}")

            # For dict scenarios, extract steps directly
            if "steps" in scenario:
                actions = []
                for step_dict in scenario["steps"]:
                    action = Action(
                        action_type=step_dict.get("action", "unknown"),
                        description=step_dict.get("description", f"{step_dict.get('action', 'unknown')} action"),
                        parameters={
                            "selector": step_dict.get("selector", ""),
                            "value": step_dict.get("value", ""),
                            "url": step_dict.get("url", ""),
                            "wait_for": step_dict.get("wait_for", ""),
                            "timeout": step_dict.get("timeout", 10000),
                            "expected_result": step_dict.get("expected_result", ""),
                            "screenshot": step_dict.get("screenshot", False),
                            "text": step_dict.get("text", "")
                        }
                    )
                    actions.append(action)
            else:
                # Fallback to parsing description for string scenarios
                actions = self.parse_scenario_description(description)

            # Execute each action
            for action in actions:
                try:
                    success = self.execute_action(action, page)
                    if success:
                        result.steps_executed += 1
                        try:
                            self.logger.debug(f"OK Action completed: {action.description}")
                        except UnicodeEncodeError:
                            self.logger.debug(f"OK Action completed: {action.description.encode('ascii', 'ignore').decode('ascii')}")
                    else:
                        result.steps_failed += 1
                        try:
                            self.logger.warning(f"X Action failed: {action.description}")
                        except UnicodeEncodeError:
                            self.logger.warning(f"X Action failed: {action.description.encode('ascii', 'ignore').decode('ascii')}")
                        
                        # Take failure screenshot
                        try:
                            screenshot_path = self._take_screenshot(
                                page, test_id, scenario_id, "failure"
                            )
                            result.screenshots.append(screenshot_path)
                            try:
                                self.logger.debug(f"Screenshot taken on failure: {screenshot_path}")
                            except UnicodeEncodeError:
                                self.logger.debug(f"Screenshot taken on failure: {str(screenshot_path).encode('ascii', 'ignore').decode('ascii')}")
                        except Exception as screenshot_error:
                            try:
                                self.logger.warning(f"Failed to take failure screenshot: {screenshot_error}")
                            except UnicodeEncodeError:
                                self.logger.warning(f"Failed to take failure screenshot: {str(screenshot_error).encode('ascii', 'ignore').decode('ascii')}")
                        
                        # Continue with other actions for now

                except Exception as e:
                    result.steps_failed += 1
                    try:
                        self.logger.error(f"Action execution failed: {action.description} - {e}")
                    except UnicodeEncodeError:
                        self.logger.error(f"Action execution failed: {action.description.encode('ascii', 'ignore').decode('ascii')} - {str(e).encode('ascii', 'ignore').decode('ascii')}")

                    # Take failure screenshot
                    try:
                        screenshot_path = self._take_screenshot(
                            page, test_id, scenario_id, "failure"
                        )
                        result.screenshots.append(screenshot_path)
                        try:
                            self.logger.debug(f"Screenshot taken on exception: {screenshot_path}")
                        except UnicodeEncodeError:
                            self.logger.debug(f"Screenshot taken on exception: {str(screenshot_path).encode('ascii', 'ignore').decode('ascii')}")
                    except Exception as screenshot_error:
                        try:
                            self.logger.warning(f"Failed to take exception screenshot: {screenshot_error}")
                        except UnicodeEncodeError:
                            self.logger.warning(f"Failed to take exception screenshot: {str(screenshot_error).encode('ascii', 'ignore').decode('ascii')}")

            # Determine scenario status
            if result.steps_failed == 0 and result.steps_executed > 0:
                result.status = TestStatus.PASSED
            elif result.steps_failed > 0:
                result.status = TestStatus.FAILED
                result.error_message = f"{result.steps_failed} steps failed"
            else:
                result.status = TestStatus.SKIPPED
                result.error_message = "No actions executed"

        except PlaywrightTimeoutError as e:
            result.status = TestStatus.TIMEOUT
            result.error_message = f"Timeout: {str(e)}"
            result.error_details = create_error_details(ErrorType.TIMEOUT, str(e))

        except Exception as e:
            result.status = TestStatus.ERROR
            result.error_message = str(e)
            result.error_details = create_error_details(ErrorType.UNEXPECTED, str(e))

        finally:
            # Calculate duration
            end_time = datetime.now()
            result.duration = (end_time - start_time).total_seconds()
            result.timestamp = start_time.isoformat()

        self.logger.info(f"Scenario {scenario_id} completed: {result.status}")
        return result

    def parse_scenario_description(self, description: str) -> List[Action]:
        """
        Parse a natural language scenario description into executable actions.

        Args:
            description: Natural language description of the scenario

        Returns:
            List of Action objects
        """
        # Split description into sentences/actions
        sentences = [s.strip() for s in description.split('.') if s.strip()]

        actions = []
        for sentence in sentences:
            try:
                action = action_registry.parse_description(sentence)
                actions.append(action)
            except ValueError as e:
                try:
                    self.logger.warning(f"Could not parse action: {sentence} - {e}")
                except UnicodeEncodeError:
                    self.logger.warning(f"Could not parse action: {sentence.encode('ascii', 'ignore').decode('ascii')} - {str(e).encode('ascii', 'ignore').decode('ascii')}")
                # Create a generic action for unparseable descriptions
                actions.append(Action(
                    action_type="unknown",
                    description=sentence,
                    parameters={"raw_description": sentence}
                ))

        return actions

    def execute_action(self, action: Action, page: "Page") -> bool:
        """
        Execute a single action on the page.

        Args:
            action: Action to execute
            page: Playwright page object

        Returns:
            True if action succeeded, False otherwise
        """
        action_type = action.action_type
        params = action.parameters

        try:
            if action_type == "navigate":
                return self._execute_navigate(action, page)

            elif action_type == "click":
                return self._execute_click(action, page)

            elif action_type == "type":
                return self._execute_type(action, page)

            elif action_type == "upload":
                return self._execute_upload(action, page)

            elif action_type == "assert_exists":
                return self._execute_assert_exists(action, page)

            elif action_type == "assert_text":
                return self._execute_assert_text(action, page)

            elif action_type == "assert_visible":
                return self._execute_assert_visible(action, page)

            elif action_type == "wait_for":
                return self._execute_wait_for(action, page)

            elif action_type == "wait_seconds":
                return self._execute_wait_seconds(action, page)

            elif action_type == "screenshot":
                return self._execute_screenshot(action, page)

            else:
                try:
                    self.logger.warning(f"Unknown action type: {action_type}")
                except UnicodeEncodeError:
                    self.logger.warning(f"Unknown action type: {str(action_type).encode('ascii', 'ignore').decode('ascii')}")
                return False

        except Exception as e:
            try:
                self.logger.error(f"Action execution failed: {action.description} - {e}")
            except UnicodeEncodeError:
                self.logger.error(f"Action execution failed: {action.description.encode('ascii', 'ignore').decode('ascii')} - {str(e).encode('ascii', 'ignore').decode('ascii')}")
            return False

    def _execute_navigate(self, action: Action, page: "Page") -> bool:
        """Execute navigation action."""
        url = action.parameters.get("url", "")
        self.logger.debug(f"Navigate action: url='{url}', parameters={action.parameters}")
        if not url:
            self.logger.warning("Navigate action failed: no URL provided")
            return False

        try:
            page.goto(url, timeout=action.timeout)
            self.logger.debug(f"Successfully navigated to {url}")
            return True
        except Exception as e:
            self.logger.error(f"Navigation failed: {e}")
            return False

    def _execute_click(self, action: Action, page: "Page") -> bool:
        """Execute click action."""
        selector = action.parameters.get("selector", "")
        if not selector:
            return False

        element = smart_selector.find_element(page, selector, timeout=action.timeout)
        if element:
            element.click(timeout=action.timeout)
            return True
        return False

    def _execute_type(self, action: Action, page: "Page") -> bool:
        """Execute type/fill action."""
        selector = action.parameters.get("selector", "")
        text = action.parameters.get("text", "")

        if not selector:
            return False

        element = smart_selector.find_element(page, selector, timeout=action.timeout)
        if element:
            element.fill(text, timeout=action.timeout)
            return True
        return False

    def _execute_upload(self, action: Action, page: "Page") -> bool:
        """Execute file upload action."""
        selector = action.parameters.get("selector", "")
        file_path = action.parameters.get("file", "")

        if not selector or not file_path:
            return False

        # Resolve file path
        full_path = self.assets_dir / file_path
        if not full_path.exists():
            self.logger.error(f"Upload file not found: {full_path}")
            return False

        element = smart_selector.find_element(page, selector, timeout=action.timeout)
        if element:
            element.set_input_files(str(full_path), timeout=action.timeout)
            return True
        return False

    def _execute_assert_exists(self, action: Action, page: "Page") -> bool:
        """Execute element existence assertion."""
        selector = action.parameters.get("selector", "")
        if not selector:
            return False

        element = smart_selector.find_element(page, selector, timeout=action.timeout)
        return element is not None

    def _execute_assert_text(self, action: Action, page: "Page") -> bool:
        """Execute text content assertion."""
        text = action.parameters.get("text", "")
        if not text:
            return False

        # Look for text anywhere on the page
        locator = page.locator(f"text={text}")
        return locator.count() > 0

    def _execute_assert_visible(self, action: Action, page: "Page") -> bool:
        """Execute element visibility assertion."""
        selector = action.parameters.get("selector", "")
        if not selector:
            return False

        element = smart_selector.find_element(page, selector, timeout=action.timeout)
        if element:
            return element.is_visible()
        return False

    def _execute_wait_for(self, action: Action, page: "Page") -> bool:
        """Execute wait for element action."""
        selector = action.parameters.get("selector", "")
        if not selector:
            return False

        element = smart_selector.wait_for_element(page, selector, timeout=action.timeout)
        return element is not None

    def _execute_wait_seconds(self, action: Action, page: "Page") -> bool:
        """Execute wait for seconds action."""
        seconds = action.parameters.get("seconds", 1)
        page.wait_for_timeout(seconds * 1000)
        return True

    def _execute_screenshot(self, action: Action, page: "Page") -> bool:
        """Execute screenshot action."""
        name = action.parameters.get("name", "screenshot")
        try:
            # This would need to be implemented with proper screenshot handling
            # For now, just return True
            return True
        except Exception:
            return False

    def _take_screenshot(self, page: "Page", test_id: str, scenario_id: str, suffix: str) -> str:
        """
        Take a screenshot and return the path.

        Args:
            page: Playwright page
            test_id: Test identifier
            scenario_id: Scenario identifier
            suffix: Screenshot suffix

        Returns:
            Path to the screenshot file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{test_id}_{scenario_id}_{suffix}_{timestamp}.png"
        screenshot_path = self.screenshots_dir / filename

        page.screenshot(path=str(screenshot_path))
        return str(screenshot_path)