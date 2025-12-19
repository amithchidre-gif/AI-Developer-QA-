"""
Unit tests for test runner system.
"""

import pytest
import json
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

# Add test_agent to path for imports
import sys
from pathlib import Path
current_dir = Path(__file__).parent.parent
test_agent_path = current_dir / "test_agent"
sys.path.insert(0, str(test_agent_path))

from runner import TestRunner
from results import TestResult, TestSuiteResult, ScenarioResult, TestDefinition, TestStatus


class TestTestRunnerInitialization:
    """Test TestRunner initialization."""

    def test_initialization(self, temp_dir):
        """Test creating a test runner."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "viewport": {"width": 1280, "height": 720},
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos")},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        assert runner.config == config
        assert runner.screenshots_dir == temp_dir / "screenshots"
        assert runner.videos_dir == temp_dir / "videos"
        assert runner.results_dir == temp_dir / "results"

        # Check directories are created
        assert runner.screenshots_dir.exists()
        assert runner.videos_dir.exists()
        assert runner.results_dir.exists()

    def test_logging_setup(self, temp_dir):
        """Test that logging is properly configured."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos")},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        # Should have a logger
        assert hasattr(runner, 'logger')
        assert runner.logger.name == "test-runner"


class TestBrowserContext:
    """Test browser context management."""

    @patch('test_agent.runner.sync_playwright')
    def test_browser_context_setup(self, mock_playwright, temp_dir):
        """Test browser context setup."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "viewport": {"width": 1280, "height": 720},
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos")},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        # Mock playwright
        mock_browser = Mock()
        mock_context = Mock()
        mock_playwright.return_value.start.return_value.chromium.launch.return_value = mock_browser
        mock_browser.new_context.return_value = mock_context

        with runner._browser_context() as context:
            assert context == mock_context

        # Verify cleanup
        mock_context.close.assert_called_once()
        mock_browser.close.assert_called_once()
        mock_playwright.return_value.stop.assert_called_once()

    @patch('test_agent.runner.sync_playwright')
    def test_browser_context_with_video(self, mock_playwright, temp_dir):
        """Test browser context setup with video recording."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "viewport": {"width": 1280, "height": 720},
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos"), "enabled": True},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        # Mock playwright
        mock_browser = Mock()
        mock_context = Mock()
        mock_playwright.return_value.start.return_value.chromium.launch.return_value = mock_browser
        mock_browser.new_context.return_value = mock_context

        with runner._browser_context(record_video=True) as context:
            assert context == mock_context

        # Check video options were passed
        mock_browser.new_context.assert_called_once()
        call_args = mock_browser.new_context.call_args
        assert "record_video_dir" in call_args[1]

    @patch('test_agent.runner.sync_playwright')
    def test_browser_context_error_handling(self, mock_playwright, temp_dir):
        """Test browser context error handling."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos")},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        # Mock playwright to raise exception
        mock_playwright.return_value.start.side_effect = Exception("Browser launch failed")

        with pytest.raises(Exception):
            with runner._browser_context():
                pass


class TestTestExecution:
    """Test test execution functionality."""

    @patch('test_agent.runner.TestRunner._browser_context')
    @patch('test_agent.runner.TestRunner._run_scenario')
    def test_run_test_success(self, mock_run_scenario, mock_context, temp_dir):
        """Test successful test execution."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos")},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        # Mock context manager
        mock_context.__enter__ = Mock(return_value=Mock())
        mock_context.__exit__ = Mock(return_value=None)

        # Mock scenario execution
        mock_scenario = Mock()
        mock_scenario.status = TestStatus.PASSED
        mock_run_scenario.return_value = mock_scenario

        test_def = TestDefinition(
            test_id="test-1",
            test_name="Test 1",
            description="Test 1 description",
            scenarios=[{"scenario_id": "scenario-1", "description": "Test scenario"}]
        )

        result = runner.run_test(test_def, "http://localhost:3000")

        assert result.test_id == "test-1"
        assert result.status == TestStatus.PASSED
        assert len(result.scenarios) == 1
        assert isinstance(result.duration, float)
        assert result.timestamp is not None

    @patch('test_agent.runner.TestRunner._browser_context')
    def test_run_test_with_exception(self, mock_context, temp_dir):
        """Test test execution with exception."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos")},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        # Mock context to raise exception
        mock_context.__enter__ = Mock(side_effect=Exception("Browser error"))
        mock_context.__exit__ = Mock(return_value=None)

        test_def = TestDefinition(
            test_id="test-1",
            test_name="Test 1",
            description="Test 1 description",
            scenarios=[{"scenario_id": "scenario-1", "description": "Test scenario"}]
        )

        result = runner.run_test(test_def, "http://localhost:3000")

        assert result.status == TestStatus.ERROR
        assert "Browser error" in result.error_message

    @patch('test_agent.runner.TestRunner.run_test')
    def test_run_test_suite(self, mock_run_test, temp_dir):
        """Test running a test suite."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos")},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        # Mock individual test results
        mock_result1 = Mock()
        mock_result1.status = TestStatus.PASSED
        mock_result2 = Mock()
        mock_result2.status = TestStatus.FAILED
        mock_run_test.side_effect = [mock_result1, mock_result2]

        test_defs = [
            TestDefinition(test_id="test-1", test_name="Test 1", description="Test 1 description", scenarios=[]),
            TestDefinition(test_id="test-2", test_name="Test 2", description="Test 2 description", scenarios=[])
        ]

        results = runner.run_test_suite(test_defs, "http://localhost:3000")

        assert len(results) == 2
        assert mock_run_test.call_count == 2

    @patch('test_agent.runner.TestRunner.run_test')
    def test_run_test_suite_with_exception(self, mock_run_test, temp_dir):
        """Test test suite execution with exception."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos")},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        # Mock test execution to raise exception
        mock_run_test.side_effect = Exception("Test execution failed")

        test_defs = [TestDefinition(test_id="test-1", test_name="Test 1", description="Test 1 description", scenarios=[])]

        results = runner.run_test_suite(test_defs, "http://localhost:3000")

        assert len(results) == 1
        assert results[0].status == TestStatus.ERROR


class TestScenarioExecution:
    """Test scenario execution within tests."""

    @patch('test_agent.runner.ScenarioExecutor')
    def test_run_scenario(self, mock_scenario_executor_class, temp_dir):
        """Test running a single scenario."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos")},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        # Mock scenario executor
        mock_executor = Mock()
        mock_scenario_result = Mock()
        mock_scenario_result.status = TestStatus.PASSED
        mock_executor.execute_scenario.return_value = mock_scenario_result
        mock_scenario_executor_class.return_value = mock_executor

        # Mock browser context
        mock_context = Mock()
        mock_page = Mock()
        mock_context.new_page.return_value = mock_page

        scenario_data = {"scenario_id": "test-scenario", "description": "Test scenario"}
        test_def = TestDefinition(test_id="test-1", test_name="Test 1", description="Test 1 description", scenarios=[])

        result = runner._run_scenario(mock_context, scenario_data, test_def, "http://localhost:3000")

        assert result == mock_scenario_result
        mock_executor.execute_scenario.assert_called_once()
        mock_page.close.assert_called_once()

    def test_run_scenario_fallback_error_handling(self, temp_dir):
        """Test scenario execution fallback error handling."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos")},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        # Mock context
        mock_context = Mock()
        mock_context.new_page.side_effect = Exception("Page creation failed")

        scenario_data = {"scenario_id": "test-scenario", "description": "Test scenario"}
        test_def = TestDefinition(test_id="test-1", test_name="Test 1", description="Test 1 description", scenarios=[])

        result = runner._run_scenario(mock_context, scenario_data, test_def, "http://localhost:3000")

        assert result.status == TestStatus.ERROR
        assert "Page creation failed" in result.error_message


class TestScreenshotAndVideo:
    """Test screenshot and video handling."""

    def test_take_screenshot(self, temp_dir):
        """Test taking a screenshot."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos")},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        mock_page = Mock()
        mock_page.screenshot.return_value = None

        screenshot_path = runner._take_screenshot(mock_page, "test-1", "scenario-1", "step")

        assert screenshot_path != ""
        assert Path(screenshot_path).exists()
        mock_page.screenshot.assert_called_once()

    def test_collect_screenshots(self, temp_dir):
        """Test collecting screenshots for a test."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos")},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        # Create some test screenshot files
        screenshot1 = runner.screenshots_dir / "test-1_scenario-1_step1.png"
        screenshot2 = runner.screenshots_dir / "test-1_scenario-2_step2.png"
        screenshot3 = runner.screenshots_dir / "test-2_scenario-1_step1.png"

        screenshot1.write_text("fake png")
        screenshot2.write_text("fake png")
        screenshot3.write_text("fake png")

        screenshots = runner._collect_screenshots("test-1")

        assert len(screenshots) == 2
        assert str(screenshot1) in screenshots
        assert str(screenshot2) in screenshots
        assert str(screenshot3) not in screenshots

    def test_find_video_file(self, temp_dir):
        """Test finding video file for a test."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos")},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        # Create a test video file
        video_file = runner.videos_dir / "test-1_video.webm"
        video_file.write_text("fake webm")

        video_path = runner._find_video_file("test-1")

        assert video_path == str(video_file)

    def test_find_video_file_not_found(self, temp_dir):
        """Test finding video file when none exists."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos")},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        video_path = runner._find_video_file("test-1")

        assert video_path is None


class TestStatusCalculation:
    """Test test status calculation."""

    def test_calculate_test_status_all_passed(self, temp_dir):
        """Test status calculation when all scenarios pass."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos")},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        scenarios = [
            Mock(status=TestStatus.PASSED),
            Mock(status=TestStatus.PASSED)
        ]

        status = runner._calculate_test_status(scenarios)
        assert status == TestStatus.PASSED

    def test_calculate_test_status_with_failure(self, temp_dir):
        """Test status calculation with failed scenarios."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos")},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        scenarios = [
            Mock(status=TestStatus.PASSED),
            Mock(status=TestStatus.FAILED)
        ]

        status = runner._calculate_test_status(scenarios)
        assert status == TestStatus.FAILED

    def test_calculate_test_status_no_scenarios(self, temp_dir):
        """Test status calculation with no scenarios."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos")},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        status = runner._calculate_test_status([])
        assert status == TestStatus.SKIPPED


class TestReportGeneration:
    """Test report generation functionality."""

    def test_generate_report_json(self, temp_dir):
        """Test JSON report generation."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos")},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        # Mock test results
        results = [
            {
                "test_id": "test-1",
                "test_name": "Test 1",
                "status": "PASSED",
                "duration": 1.5,
                "scenarios": [],
                "screenshots": [],
                "video": None,
                "error_message": None,
                "timestamp": "2024-01-01T12:00:00"
            }
        ]

        report_path = runner.generate_report(results, str(temp_dir / "custom_report"))

        json_file = Path(report_path) / "test-results.json"
        assert json_file.exists()

        # Verify JSON content
        with open(json_file) as f:
            data = json.load(f)

        assert "test_run_id" in data
        assert "summary" in data
        assert "tests" in data
        assert data["summary"]["total_tests"] == 1

    def test_generate_report_html(self, temp_dir):
        """Test HTML report generation."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos")},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        results = [
            {
                "test_id": "test-1",
                "test_name": "Test 1",
                "status": "PASSED",
                "duration": 1.5,
                "scenarios": [],
                "screenshots": [],
                "video": None,
                "error_message": None,
                "timestamp": "2024-01-01T12:00:00"
            }
        ]

        report_path = runner.generate_report(results)

        html_file = Path(report_path) / "test-report.html"
        assert html_file.exists()

        # Check HTML content
        content = html_file.read_text()
        assert "<!DOCTYPE html>" in content
        assert "Test 1" in content

    def test_generate_report_markdown(self, temp_dir):
        """Test Markdown report generation."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos")},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        results = [
            {
                "test_id": "test-1",
                "test_name": "Test 1",
                "status": "PASSED",
                "duration": 1.5,
                "scenarios": [],
                "screenshots": [],
                "video": None,
                "error_message": None,
                "timestamp": "2024-01-01T12:00:00"
            }
        ]

        report_path = runner.generate_report(results)

        md_file = Path(report_path) / "test-summary.md"
        assert md_file.exists()

        # Check Markdown content
        content = md_file.read_text()
        assert "# Test Report Summary" in content
        assert "Test 1" in content


class TestErrorHandling:
    """Test error handling in test runner."""

    def test_browser_cleanup_on_error(self, temp_dir):
        """Test that browser resources are cleaned up on error."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos")},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        with patch.object(runner, '_cleanup_browser') as mock_cleanup:
            with patch('test_agent.runner.sync_playwright') as mock_playwright:
                mock_playwright.return_value.start.side_effect = Exception("Setup failed")

                with pytest.raises(Exception):
                    with runner._browser_context():
                        pass

                mock_cleanup.assert_called_once()

    def test_screenshot_error_handling(self, temp_dir):
        """Test screenshot error handling."""
        config = {
            "browser_name": "chromium",
            "headless": True,
            "screenshot": {"dir": str(temp_dir / "screenshots")},
            "video": {"dir": str(temp_dir / "videos")},
            "output_dir": str(temp_dir / "results")
        }

        runner = TestRunner(config)

        mock_page = Mock()
        mock_page.screenshot.side_effect = Exception("Screenshot failed")

        screenshot_path = runner._take_screenshot(mock_page, "test-1", "scenario-1", "error")

        assert screenshot_path == ""  # Should return empty string on error


class TestConfiguration:
    """Test configuration handling."""

    def test_different_browser_configs(self, temp_dir):
        """Test different browser configurations."""
        configs = [
            {
                "browser_name": "chromium",
                "headless": True,
                "screenshot": {"dir": str(temp_dir / "screenshots")},
                "video": {"dir": str(temp_dir / "videos")},
                "output_dir": str(temp_dir / "results")
            },
            {
                "browser_name": "firefox",
                "headless": False,
                "screenshot": {"dir": str(temp_dir / "screenshots")},
                "video": {"dir": str(temp_dir / "videos")},
                "output_dir": str(temp_dir / "results")
            }
        ]

        for config in configs:
            runner = TestRunner(config)
            assert runner.config["browser_name"] == config["browser_name"]
            assert runner.config["headless"] == config["headless"]