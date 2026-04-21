"""
Playwright test runner for AI Project Controller.

This module provides the core TestRunner class that executes Playwright tests
with comprehensive error handling, screenshot/video capture, and reporting.
"""

import os
import json
import time
import logging
from pathlib import Path
from typing import List, Optional, Dict, Any, Union
from datetime import datetime
from contextlib import contextmanager

from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page, Playwright
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import Error as PlaywrightError

try:
    # Try relative import first (for when run as package)
    from .results import (
        TestResult, TestSuiteResult, ScenarioResult, TestDefinition,
        ExecutionContext, ErrorDetails, ReportConfig, TestStatus, ErrorType,
        create_error_details, calculate_duration, format_duration
    )
    from .scenarios import ScenarioExecutor
    from ..controller.logger import EventLogger
except ImportError:
    # Fall back to absolute import (for direct execution)
    from results import (
        TestResult, TestSuiteResult, ScenarioResult, TestDefinition,
        ExecutionContext, ErrorDetails, ReportConfig, TestStatus, ErrorType,
        create_error_details, calculate_duration, format_duration
    )
    from scenarios import ScenarioExecutor
    try:
        from controller.logger import EventLogger
    except ImportError:
        EventLogger = None  # Fallback if not available


class TestRunner:
    """
    Core test runner for executing Playwright tests.

    Handles browser management, test execution, error handling, and reporting.
    """

    def __init__(self, config: Dict[str, Any], event_logger=None, project_id: Optional[str] = None):
        """
        Initialize the test runner.

        Args:
            config: Configuration dictionary from playwright.config.py
            event_logger: Optional event logger for emitting JSON events
            project_id: Optional project ID for event correlation
        """
        self.config = config
        self.event_logger = event_logger
        self.project_id = project_id
        
        self.logger = logging.getLogger("test-runner")

        # Setup logging
        self._setup_logging()

        # Playwright instance
        self.playwright: Optional[Playwright] = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None

        # Output directories
        self.screenshots_dir = Path(config.get("screenshot", {}).get("dir", "./screenshots"))
        self.videos_dir = Path(config.get("video", {}).get("dir", "./videos"))
        self.results_dir = Path(config.get("output_dir", "./test-results"))

        # Create directories
        self.screenshots_dir.mkdir(parents=True, exist_ok=True)
        self.videos_dir.mkdir(parents=True, exist_ok=True)
        self.results_dir.mkdir(parents=True, exist_ok=True)

        # Initialize scenario executor
        self.scenario_executor = ScenarioExecutor(assets_dir=str(self.screenshots_dir.parent / "assets"), screenshots_dir=str(self.screenshots_dir))

        self.logger.info("TestRunner initialized")

    def _setup_logging(self):
        """Setup logging configuration."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

    @contextmanager
    def _browser_context(self, record_video: bool = False):
        """
        Context manager for browser setup and teardown.

        Args:
            record_video: Whether to record video for this test
        """
        try:
            # Start Playwright
            self.playwright = sync_playwright().start()

            # Launch browser
            browser_name = self.config.get("browser_name", "chromium")
            
            browser_launcher = getattr(self.playwright, browser_name)

            launch_options = {
                "headless": self.config.get("headless", True),
            }

            if record_video:
                launch_options["args"] = [
                    "--enable-video-recording",
                    f"--video-output-dir={self.videos_dir}"
                ]

            self.browser = browser_launcher.launch(**launch_options)

            # Create context
            context_options = {
                "viewport": self.config.get("viewport", {"width": 1280, "height": 720}),
            }

            if record_video:
                context_options["record_video_dir"] = str(self.videos_dir)
                context_options["record_video_size"] = self.config.get("video", {}).get("size", {"width": 1280, "height": 720})

            self.context = self.browser.new_context(**context_options)

            self.logger.info(f"Browser {browser_name} launched successfully")
            yield self.context

        except Exception as e:
            self.logger.error(f"Failed to setup browser context: {e}")
            raise
        finally:
            # Cleanup
            self._cleanup_browser()

    def _cleanup_browser(self):
        """Clean up browser resources."""
        try:
            if self.context:
                self.context.close()
                self.context = None
            if self.browser:
                self.browser.close()
                self.browser = None
            if self.playwright:
                self.playwright.stop()
                self.playwright = None
        except Exception as e:
            self.logger.warning(f"Error during browser cleanup: {e}")

    def run_test(self, test_definition: TestDefinition, base_url: str) -> TestResult:
        """
        Run a single test.

        Args:
            test_definition: Test definition to execute
            base_url: Base URL for the test

        Returns:
            TestResult: Test execution result
        """
        start_time = datetime.now()
        self.logger.info(f"Starting test: {test_definition.test_name}")

        result = TestResult(
            test_id=test_definition.test_id,
            test_name=test_definition.test_name,
            status=TestStatus.PENDING,
            duration=0.0,
            metadata={"base_url": base_url, **test_definition.metadata}
        )

        try:
            # Determine if we should record video (for failed tests or if enabled)
            record_video = self.config.get("video", {}).get("enabled", False)

            with self._browser_context(record_video=record_video) as context:
                # Execute scenarios
                for scenario_data in test_definition.scenarios:
                    scenario_result = self._run_scenario(
                        context, scenario_data, test_definition, base_url
                    )
                    result.scenarios.append(scenario_result)

                    # If scenario failed and video not enabled, start recording for remaining scenarios
                    if scenario_result.status == TestStatus.FAILED and not record_video:
                        record_video = True
                        # Note: In a real implementation, we'd restart context with video recording

                # Determine overall test status
                result.status = self._calculate_test_status(result.scenarios)

                # Collect screenshots and video
                result.screenshots = self._collect_screenshots(test_definition.test_id)
                result.video_path = self._find_video_file(test_definition.test_id)

        except Exception as e:
            self.logger.error(f"Unexpected error in test {test_definition.test_id}: {e}")
            result.status = TestStatus.ERROR
            result.error_message = str(e)
            result.error_details = create_error_details(
                ErrorType.UNEXPECTED,
                str(e),
                stack_trace=str(e.__class__.__name__)
            )

        finally:
            # Calculate duration
            end_time = datetime.now()
            result.duration = calculate_duration(start_time, end_time)
            result.timestamp = start_time.isoformat()

            self.logger.info(f"Test {test_definition.test_id} completed in {format_duration(result.duration)}")

        return result

    def run_test_suite(self, test_definitions: List[TestDefinition], base_url: str) -> List[TestResult]:
        """
        Run a suite of tests.

        Args:
            test_definitions: List of test definitions to execute
            base_url: Base URL for the tests

        Returns:
            List[TestResult]: List of test results
        """
        self.logger.info(f"Starting test suite with {len(test_definitions)} tests")

        results = []
        for test_def in test_definitions:
            try:
                result = self.run_test(test_def, base_url)
                results.append(result)
            except Exception as e:
                self.logger.error(f"Failed to run test {test_def.test_id}: {e}")
                # Create error result
                error_result = TestResult(
                    test_id=test_def.test_id,
                    test_name=test_def.test_name,
                    status=TestStatus.ERROR,
                    duration=0.0,
                    error_message=str(e),
                    error_details=create_error_details(ErrorType.UNEXPECTED, str(e))
                )
                results.append(error_result)

        self.logger.info(f"Test suite completed: {len(results)} results")
        return results

    def _run_scenario(
        self,
        context: BrowserContext,
        scenario_data: Dict[str, Any],
        test_definition: TestDefinition,
        base_url: str
    ) -> ScenarioResult:
        """
        Run a single test scenario using the ScenarioExecutor.

        Args:
            context: Browser context
            scenario_data: Scenario definition data
            test_definition: Parent test definition
            base_url: Base URL

        Returns:
            ScenarioResult: Scenario execution result
        """
        # Extract scenario info
        scenario_name = scenario_data.get("scenario_name", "Unnamed Scenario")
        scenario_description = scenario_data.get("description", scenario_name)
        
        # Emit scenario_started event
        if self.event_logger and self.project_id:
            self.event_logger.emit_event("scenario_started",
                project_id=self.project_id,
                scenario_name=scenario_name,
                scenario_description=scenario_description
            )
        
        scenario_start_time = time.time()
        page = None
        
        try:
            # Create new page for this scenario
            page = context.new_page()

            # Navigate to base URL first
            page.goto(base_url)
            self.logger.debug(f"Navigated to {base_url}")

            # Use ScenarioExecutor to run the scenario
            result = self.scenario_executor.execute_scenario(
                scenario_data, page, context, test_definition.test_id
            )
            
            scenario_duration = time.time() - scenario_start_time
            
            # Emit scenario completion event
            if self.event_logger and self.project_id:
                if result.status == TestStatus.PASSED:
                    self.event_logger.emit_event("scenario_completed",
                        project_id=self.project_id,
                        scenario_name=scenario_name,
                        passed=True,
                        duration=round(scenario_duration, 2)
                    )
                else:
                    self.event_logger.emit_event("scenario_failed",
                        project_id=self.project_id,
                        scenario_name=scenario_name,
                        error_message=result.error_message or "Scenario failed"
                    )

            return result

        except Exception as e:
            scenario_duration = time.time() - scenario_start_time
            
            # Emit scenario_failed event
            if self.event_logger and self.project_id:
                self.event_logger.emit_event("scenario_failed",
                    project_id=self.project_id,
                    scenario_name=scenario_name,
                    error_message=str(e)
                )
            
            # Fallback error handling
            if isinstance(scenario_data, dict):
                scenario_id = scenario_data.get("scenario_id", f"scenario_{int(time.time())}")
                scenario_name = scenario_data.get("scenario_name", "Unnamed Scenario")
            else:
                # Handle string scenarios
                scenario_id = f"scenario_{int(time.time())}"
                scenario_name = str(scenario_data)[:50] + "..." if len(str(scenario_data)) > 50 else str(scenario_data)

            return ScenarioResult(
                scenario_id=scenario_id,
                scenario_name=scenario_name,
                status=TestStatus.ERROR,
                duration=scenario_duration,
                steps_executed=0,
                steps_failed=1,
                error_message=str(e),
                error_details=create_error_details(ErrorType.UNEXPECTED, str(e))
            )

        finally:
            # Close page
            if page:
                try:
                    page.close()
                except Exception as e:
                    self.logger.warning(f"Error closing page: {e}")

    def _take_screenshot(self, page: Page, test_id: str, scenario_id: str, suffix: str) -> str:
        """
        Take a screenshot and return the file path.

        Args:
            page: Playwright page
            test_id: Test identifier
            scenario_id: Scenario identifier
            suffix: Suffix for the filename

        Returns:
            str: Path to the screenshot file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{test_id}_{scenario_id}_{suffix}_{timestamp}.png"
        filepath = self.screenshots_dir / filename

        try:
            page.screenshot(path=str(filepath), full_page=True)
            self.logger.debug(f"Screenshot saved: {filepath}")
            return str(filepath)
        except Exception as e:
            self.logger.warning(f"Failed to take screenshot: {e}")
            return ""

    def _collect_screenshots(self, test_id: str) -> List[str]:
        """
        Collect all screenshots for a test.

        Args:
            test_id: Test identifier

        Returns:
            List[str]: List of screenshot file paths
        """
        screenshots = []
        try:
            for file_path in self.screenshots_dir.glob(f"{test_id}_*.png"):
                screenshots.append(str(file_path))
        except Exception as e:
            self.logger.warning(f"Error collecting screenshots: {e}")

        return screenshots

    def _find_video_file(self, test_id: str) -> Optional[str]:
        """
        Find video file for a test.

        Args:
            test_id: Test identifier

        Returns:
            Optional[str]: Path to video file if found
        """
        try:
            # Look for video files (Playwright typically names them with webm extension)
            for file_path in self.videos_dir.glob("*.webm"):
                if test_id in file_path.name:
                    return str(file_path)
        except Exception as e:
            self.logger.warning(f"Error finding video file: {e}")

        return None

    def _calculate_test_status(self, scenario_results: List[ScenarioResult]) -> str:
        """
        Calculate overall test status from scenario results.

        Args:
            scenario_results: List of scenario results

        Returns:
            str: Overall test status
        """
        if not scenario_results:
            return TestStatus.SKIPPED

        # If any scenario failed or errored, the test fails
        for scenario in scenario_results:
            if scenario.status in [TestStatus.FAILED, TestStatus.ERROR]:
                return TestStatus.FAILED

        # All scenarios passed
        return TestStatus.PASSED

    def generate_report(self, results: List[TestResult], output_path: Optional[str] = None) -> str:
        """
        Generate test execution reports.

        Args:
            results: List of test results
            output_path: Output path for reports (optional)

        Returns:
            str: Path to generated report
        """
        if output_path:
            report_dir = Path(output_path)
        else:
            report_dir = self.results_dir

        report_dir.mkdir(parents=True, exist_ok=True)

        # Create suite result
        suite_result = TestSuiteResult(
            suite_name="Playwright Test Suite",
            total_tests=len(results),
            passed_tests=sum(1 for r in results if r.status == TestStatus.PASSED),
            failed_tests=sum(1 for r in results if r.status == TestStatus.FAILED),
            skipped_tests=sum(1 for r in results if r.status == TestStatus.SKIPPED),
            error_tests=sum(1 for r in results if r.status == TestStatus.ERROR),
            total_duration=sum(r.duration for r in results),
            results=results,
            timestamp=datetime.now().isoformat()
        )

        # Generate JSON report
        json_path = report_dir / "test-results.json"
        self._generate_json_report(suite_result, json_path)

        # Generate HTML report
        html_path = report_dir / "test-report.html"
        self._generate_html_report(suite_result, html_path)

        # Generate Markdown summary
        md_path = report_dir / "test-summary.md"
        self._generate_markdown_report(suite_result, md_path)

        self.logger.info(f"Reports generated in: {report_dir}")
        return str(report_dir)

    def _generate_json_report(self, suite_result: TestSuiteResult, output_path: Path):
        """Generate JSON report."""
        try:
            with open(output_path, 'w') as f:
                json.dump({
                    "suite": {
                        "name": suite_result.suite_name,
                        "timestamp": suite_result.timestamp,
                        "summary": {
                            "total_tests": suite_result.total_tests,
                            "passed": suite_result.passed_tests,
                            "failed": suite_result.failed_tests,
                            "skipped": suite_result.skipped_tests,
                            "errors": suite_result.error_tests,
                            "success_rate": suite_result.success_rate,
                            "total_duration": suite_result.total_duration
                        }
                    },
                    "tests": [
                        {
                            "id": result.test_id,
                            "name": result.test_name,
                            "status": result.status,
                            "duration": result.duration,
                            "scenarios": len(result.scenarios),
                            "screenshots": len(result.screenshots),
                            "video": result.video_path is not None,
                            "error": result.error_message,
                            "timestamp": result.timestamp
                        }
                        for result in suite_result.results
                    ]
                }, f, indent=2, default=str)

            self.logger.info(f"JSON report generated: {output_path}")

        except Exception as e:
            self.logger.error(f"Failed to generate JSON report: {e}")

    def _generate_html_report(self, suite_result: TestSuiteResult, output_path: Path):
        """Generate HTML report."""
        try:
            html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Playwright Test Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .summary {{ background: #f0f0f0; padding: 20px; border-radius: 5px; margin-bottom: 20px; }}
        .test {{ margin: 10px 0; padding: 10px; border: 1px solid #ddd; border-radius: 5px; }}
        .passed {{ background: #d4edda; border-color: #c3e6cb; }}
        .failed {{ background: #f8d7da; border-color: #f5c6cb; }}
        .error {{ background: #fff3cd; border-color: #ffeaa7; }}
        .skipped {{ background: #e2e3e5; border-color: #d6d8db; }}
        .duration {{ font-size: 0.9em; color: #666; }}
    </style>
</head>
<body>
    <h1>Playwright Test Report</h1>

    <div class="summary">
        <h2>Summary</h2>
        <p><strong>Total Tests:</strong> {suite_result.total_tests}</p>
        <p><strong>Passed:</strong> {suite_result.passed_tests}</p>
        <p><strong>Failed:</strong> {suite_result.failed_tests}</p>
        <p><strong>Errors:</strong> {suite_result.error_tests}</p>
        <p><strong>Skipped:</strong> {suite_result.skipped_tests}</p>
        <p><strong>Success Rate:</strong> {suite_result.success_rate:.1f}%</p>
        <p><strong>Total Duration:</strong> {format_duration(suite_result.total_duration)}</p>
        <p><strong>Generated:</strong> {suite_result.timestamp}</p>
    </div>

    <h2>Test Results</h2>
"""

            for result in suite_result.results:
                status_class = result.status.lower()
                html_content += f"""
    <div class="test {status_class}">
        <h3>{result.test_name} ({result.test_id})</h3>
        <p><strong>Status:</strong> {result.status}</p>
        <p class="duration"><strong>Duration:</strong> {format_duration(result.duration)}</p>
        <p><strong>Scenarios:</strong> {len(result.scenarios)}</p>
        <p><strong>Screenshots:</strong> {len(result.screenshots)}</p>
        {"<p><strong>Video:</strong> Available</p>" if result.video_path else ""}
        {f"<p><strong>Error:</strong> {result.error_message}</p>" if result.error_message else ""}
    </div>
"""

            html_content += """
</body>
</html>
"""

            with open(output_path, 'w') as f:
                f.write(html_content)

            self.logger.info(f"HTML report generated: {output_path}")

        except Exception as e:
            self.logger.error(f"Failed to generate HTML report: {e}")

    def _generate_markdown_report(self, suite_result: TestSuiteResult, output_path: Path):
        """Generate Markdown summary report."""
        try:
            md_content = f"""# Playwright Test Report

Generated: {suite_result.timestamp}

## Summary

- **Total Tests**: {suite_result.total_tests}
- **Passed**: {suite_result.passed_tests}
- **Failed**: {suite_result.failed_tests}
- **Errors**: {suite_result.error_tests}
- **Skipped**: {suite_result.skipped_tests}
- **Success Rate**: {suite_result.success_rate:.1f}%
- **Total Duration**: {format_duration(suite_result.total_duration)}

## Test Results

"""

            for result in suite_result.results:
                status_emoji = {
                    TestStatus.PASSED: "[PASS]",
                    TestStatus.FAILED: "[FAIL]",
                    TestStatus.ERROR: "[ERR]",
                    TestStatus.SKIPPED: "[SKIP]"
                }.get(result.status, "[UNK]")

                md_content += f"""### {status_emoji} {result.test_name}

- **ID**: {result.test_id}
- **Status**: {result.status}
- **Duration**: {format_duration(result.duration)}
- **Scenarios**: {len(result.scenarios)}
- **Screenshots**: {len(result.screenshots)}
{f"- **Video**: Available" if result.video_path else ""}
{f"- **Error**: {result.error_message}" if result.error_message else ""}

"""

            with open(output_path, 'w') as f:
                f.write(md_content)

            self.logger.info(f"Markdown report generated: {output_path}")

        except Exception as e:
            self.logger.error(f"Failed to generate Markdown report: {e}")