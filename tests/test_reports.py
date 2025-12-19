"""
Unit tests for report generator system.
"""

import pytest
import json
from pathlib import Path
from datetime import datetime

# Add test_agent to path for imports
import sys
from pathlib import Path
current_dir = Path(__file__).parent.parent
test_agent_path = current_dir / "test_agent"
sys.path.insert(0, str(test_agent_path))

from reports import ReportGenerator, TestSummary, TestResult, TestRunReport


class TestReportGeneratorInitialization:
    """Test ReportGenerator initialization."""

    def test_initialization_default_templates(self):
        """Test initialization with default template directory."""
        generator = ReportGenerator()

        assert generator.templates_dir.name == "templates"
        assert generator.templates_dir.exists()

    def test_initialization_custom_templates(self, temp_dir):
        """Test initialization with custom template directory."""
        custom_templates = temp_dir / "custom_templates"
        custom_templates.mkdir()

        generator = ReportGenerator(str(custom_templates))

        assert generator.templates_dir == custom_templates


class TestJSONReportGeneration:
    """Test JSON report generation."""

    def test_generate_json_report_basic(self, temp_dir):
        """Test basic JSON report generation."""
        generator = ReportGenerator()

        results = [
            {
                "test_id": "test-1",
                "test_name": "Test 1",
                "status": "PASSED",
                "duration": 1.5,
                "scenarios": [{"scenario_id": "s1", "status": "PASSED"}],
                "screenshots": ["/path/to/screenshot1.png"],
                "video": "/path/to/video.webm",
                "error_message": None,
                "timestamp": "2024-01-01T12:00:00"
            },
            {
                "test_id": "test-2",
                "test_name": "Test 2",
                "status": "FAILED",
                "duration": 2.0,
                "scenarios": [{"scenario_id": "s2", "status": "FAILED"}],
                "screenshots": ["/path/to/screenshot2.png"],
                "video": None,
                "error_message": "Assertion failed",
                "timestamp": "2024-01-01T12:00:00"
            }
        ]

        output_path = generator.generate_json_report(results, str(temp_dir / "test-report.json"))

        assert Path(output_path).exists()

        # Verify JSON content
        with open(output_path, encoding='utf-8') as f:
            data = json.load(f)

        assert "test_run_id" in data
        assert "timestamp" in data
        assert "summary" in data
        assert "tests" in data

        assert data["summary"]["total_tests"] == 2
        assert data["summary"]["passed"] == 1
        assert data["summary"]["failed"] == 1
        assert data["summary"]["skipped"] == 0
        assert data["summary"]["success_rate"] == 50.0

        assert len(data["tests"]) == 2
        assert data["tests"][0]["id"] == "test-1"
        assert data["tests"][0]["status"] == "PASSED"
        assert data["tests"][1]["id"] == "test-2"
        assert data["tests"][1]["status"] == "FAILED"

    def test_generate_json_report_empty_results(self, temp_dir):
        """Test JSON report generation with empty results."""
        generator = ReportGenerator()

        results = []

        output_path = generator.generate_json_report(results, str(temp_dir / "empty-report.json"))

        assert Path(output_path).exists()

        with open(output_path, encoding='utf-8') as f:
            data = json.load(f)

        assert data["summary"]["total_tests"] == 0
        assert data["summary"]["passed"] == 0
        assert data["summary"]["success_rate"] == 0.0
        assert len(data["tests"]) == 0

    def test_generate_json_report_with_errors(self, temp_dir):
        """Test JSON report generation with error cases."""
        generator = ReportGenerator()

        results = [
            {
                "test_id": "error-test",
                "test_name": "Error Test",
                "status": "ERROR",
                "duration": 0.5,
                "scenarios": [],
                "screenshots": [],
                "video": None,
                "error_message": "Critical error occurred",
                "timestamp": "2024-01-01T12:00:00"
            }
        ]

        output_path = generator.generate_json_report(results, str(temp_dir / "error-report.json"))

        with open(output_path, encoding='utf-8') as f:
            data = json.load(f)

        # Check that the test with ERROR status is in the results
        assert len(data["tests"]) == 1
        assert data["tests"][0]["status"] == "ERROR"
        assert data["tests"][0]["error_message"] == "Critical error occurred"


class TestHTMLReportGeneration:
    """Test HTML report generation."""

    def test_generate_html_report_basic(self, temp_dir):
        """Test basic HTML report generation."""
        generator = ReportGenerator()

        results = [
            {
                "test_id": "test-1",
                "test_name": "Test 1",
                "status": "PASSED",
                "duration": 1.5,
                "scenarios": [{"scenario_id": "s1", "status": "PASSED"}],
                "screenshots": ["/path/to/screenshot1.png"],
                "video": "/path/to/video.webm",
                "error_message": None,
                "timestamp": "2024-01-01T12:00:00"
            }
        ]

        output_path = generator.generate_html_report(results, str(temp_dir / "test-report.html"))

        assert Path(output_path).exists()

        # Verify HTML content
        content = Path(output_path).read_text(encoding='utf-8')

        assert "<!DOCTYPE html>" in content
        assert "Test 1" in content
        assert "PASSED" in content
        assert "1.5" in content

    def test_generate_html_report_with_template(self, temp_dir):
        """Test HTML report generation with custom template."""
        templates_dir = temp_dir / "templates"
        templates_dir.mkdir()

        # Create custom template
        template_content = """
        <html>
        <head><title>Custom Report</title></head>
        <body>
            <h1>{{ test_run_id }}</h1>
            <p>Total: {{ summary.total_tests }}</p>
            <p>Passed: {{ summary.passed }}</p>
            {% for test in tests %}
            <div class="test">{{ test.test_name }}: {{ test.status }}</div>
            {% endfor %}
        </body>
        </html>
        """

        template_file = templates_dir / "report.html"
        template_file.write_text(template_content)

        generator = ReportGenerator(str(templates_dir))

        results = [
            {
                "test_id": "test-1",
                "test_name": "Custom Test",
                "status": "PASSED",
                "duration": 1.0,
                "scenarios": [],
                "screenshots": [],
                "video": None,
                "error_message": None,
                "timestamp": "2024-01-01T12:00:00"
            }
        ]

        output_path = generator.generate_html_report(results, str(temp_dir / "custom-report.html"))

        content = Path(output_path).read_text(encoding='utf-8')
        assert "Custom Report" in content
        assert "Custom Test" in content

    def test_generate_html_report_fallback_template(self, temp_dir):
        """Test HTML report generation with fallback template."""
        generator = ReportGenerator(str(temp_dir / "nonexistent_templates"))

        results = [
            {
                "test_id": "test-1",
                "test_name": "Test 1",
                "status": "PASSED",
                "duration": 1.0,
                "scenarios": [],
                "screenshots": [],
                "video": None,
                "error_message": None,
                "timestamp": "2024-01-01T12:00:00"
            }
        ]

        output_path = generator.generate_html_report(results, str(temp_dir / "fallback-report.html"))

        assert Path(output_path).exists()
        content = Path(output_path).read_text(encoding='utf-8')
        assert "<!DOCTYPE html>" in content


class TestMarkdownReportGeneration:
    """Test Markdown report generation."""

    def test_generate_markdown_summary_basic(self, temp_dir):
        """Test basic Markdown report generation."""
        generator = ReportGenerator()

        results = [
            {
                "test_id": "test-1",
                "test_name": "Test 1",
                "status": "PASSED",
                "duration": 1.5,
                "scenarios": [{"scenario_id": "s1", "status": "PASSED", "duration": 1.0}],
                "screenshots": ["/path/to/screenshot1.png"],
                "video": "/path/to/video.webm",
                "error_message": None,
                "timestamp": "2024-01-01T12:00:00"
            },
            {
                "test_id": "test-2",
                "test_name": "Test 2",
                "status": "FAILED",
                "duration": 2.0,
                "scenarios": [{"scenario_id": "s2", "status": "FAILED", "duration": 2.0}],
                "screenshots": ["/path/to/screenshot2.png"],
                "video": None,
                "error_message": "Test failed",
                "timestamp": "2024-01-01T12:00:00"
            }
        ]

        output_path = generator.generate_markdown_summary(results, str(temp_dir / "test-summary.md"))

        assert Path(output_path).exists()

        # Verify Markdown content
        content = Path(output_path).read_text(encoding='utf-8')

        assert "# Test Report Summary" in content
        assert "✅ test-1: Test 1" in content
        assert "❌ test-2: Test 2" in content
        assert "1.50s" in content  # Duration
        assert "Test failed" in content  # Error message

    def test_generate_markdown_summary_all_passed(self, temp_dir):
        """Test Markdown report with all tests passed."""
        generator = ReportGenerator()

        results = [
            {
                "test_id": "test-1",
                "test_name": "Test 1",
                "status": "PASSED",
                "duration": 1.0,
                "scenarios": [],
                "screenshots": [],
                "video": None,
                "error_message": None,
                "timestamp": "2024-01-01T12:00:00"
            }
        ]

        output_path = generator.generate_markdown_summary(results, str(temp_dir / "passed-summary.md"))

        content = Path(output_path).read_text(encoding='utf-8')
        assert "✅ PASSED" in content
        assert "100.0%" in content

    def test_generate_markdown_summary_all_failed(self, temp_dir):
        """Test Markdown report with all tests failed."""
        generator = ReportGenerator()

        results = [
            {
                "test_id": "test-1",
                "test_name": "Test 1",
                "status": "FAILED",
                "duration": 1.0,
                "scenarios": [],
                "screenshots": [],
                "video": None,
                "error_message": "Failed",
                "timestamp": "2024-01-01T12:00:00"
            }
        ]

        output_path = generator.generate_markdown_summary(results, str(temp_dir / "failed-summary.md"))

        content = Path(output_path).read_text(encoding='utf-8')
        assert "❌ FAILED" in content
        assert "0.0%" in content

    def test_generate_markdown_summary_with_screenshots(self, temp_dir):
        """Test Markdown report with screenshots."""
        generator = ReportGenerator()

        results = [
            {
                "test_id": "test-1",
                "test_name": "Screenshot Test",
                "status": "FAILED",
                "duration": 1.0,
                "scenarios": [],
                "screenshots": ["/path/to/screenshot1.png", "/path/to/screenshot2.png"],
                "video": "/path/to/video.webm",
                "error_message": None,
                "timestamp": "2024-01-01T12:00:00"
            }
        ]

        output_path = generator.generate_markdown_summary(results, str(temp_dir / "screenshot-summary.md"))

        content = Path(output_path).read_text(encoding='utf-8')
        assert "**Screenshots**:" in content
        assert "screenshot1.png" in content
        assert "**Video**:" in content
        assert "video.webm" in content


class TestDataClasses:
    """Test data classes used in reporting."""

    def test_test_summary_calculations(self):
        """Test TestSummary calculations."""
        summary = TestSummary(
            total_tests=10,
            passed=7,
            failed=2,
            skipped=1,
            duration=15.5
        )

        assert summary.success_rate == 70.0

    def test_test_summary_zero_tests(self):
        """Test TestSummary with zero tests."""
        summary = TestSummary(
            total_tests=0,
            passed=0,
            failed=0,
            skipped=0,
            duration=0.0
        )

        assert summary.success_rate == 0.0

    def test_test_result_creation(self):
        """Test TestResult creation."""
        result = TestResult(
            id="test-1",
            name="Test 1",
            status="PASSED",
            duration=1.5,
            scenarios=[],
            screenshots=[],
            video=None,
            error_message=None,
            timestamp="2024-01-01T12:00:00"
        )

        assert result.id == "test-1"
        assert result.status == "PASSED"
        assert result.duration == 1.5

    def test_test_run_report_creation(self):
        """Test TestRunReport creation."""
        summary = TestSummary(total_tests=1, passed=1, failed=0, skipped=0, duration=1.0)
        test_result = TestResult(
            id="test-1",
            name="Test 1",
            status="PASSED",
            duration=1.0,
            scenarios=[],
            screenshots=[],
            video=None,
            error_message=None,
            timestamp="2024-01-01T12:00:00"
        )

        report = TestRunReport(
            test_run_id="run-123",
            timestamp="2024-01-01T12:00:00",
            summary=summary,
            tests=[test_result]
        )

        assert report.test_run_id == "run-123"
        assert len(report.tests) == 1
        assert report.summary.total_tests == 1


class TestReportGenerationErrors:
    """Test error handling in report generation."""

    def test_generate_json_report_invalid_output_path(self, temp_dir):
        """Test JSON report generation with invalid output path."""
        generator = ReportGenerator()

        results = [{"test_id": "test-1", "test_name": "Test 1", "status": "PASSED", "duration": 1.0,
                   "scenarios": [], "screenshots": [], "video": None, "error_message": None,
                   "timestamp": "2024-01-01T12:00:00"}]

        # Try to write to a directory that doesn't exist and can't be created
        invalid_path = "/invalid/path/that/does/not/exist/report.json"

        with pytest.raises(OSError):
            generator.generate_json_report(results, invalid_path)

    def test_generate_html_report_template_error(self, temp_dir):
        """Test HTML report generation with template error."""
        templates_dir = temp_dir / "templates"
        templates_dir.mkdir()

        # Create invalid template
        template_file = templates_dir / "report.html"
        template_file.write_text("{{ invalid template syntax {{{")

        generator = ReportGenerator(str(templates_dir))

        results = [{"test_id": "test-1", "test_name": "Test 1", "status": "PASSED", "duration": 1.0,
                   "scenarios": [], "screenshots": [], "video": None, "error_message": None,
                   "timestamp": "2024-01-01T12:00:00"}]

        # Should fall back to default template
        output_path = generator.generate_html_report(results, str(temp_dir / "error-report.html"))
        assert Path(output_path).exists()


class TestReportContentValidation:
    """Test report content validation."""

    def test_json_report_structure(self, temp_dir):
        """Test JSON report has correct structure."""
        generator = ReportGenerator()

        results = [
            {
                "test_id": "test-1",
                "test_name": "Test 1",
                "status": "PASSED",
                "duration": 1.5,
                "scenarios": [{"scenario_id": "s1", "status": "PASSED"}],
                "screenshots": ["/path/screenshot.png"],
                "video": "/path/video.webm",
                "error_message": None,
                "timestamp": "2024-01-01T12:00:00"
            }
        ]

        output_path = generator.generate_json_report(results, str(temp_dir / "structure-test.json"))

        with open(output_path, encoding='utf-8') as f:
            data = json.load(f)

        # Validate required fields
        required_fields = ["test_run_id", "timestamp", "summary", "tests"]
        for field in required_fields:
            assert field in data

        # Validate summary structure
        summary = data["summary"]
        summary_fields = ["total_tests", "passed", "failed", "skipped", "duration", "success_rate"]
        for field in summary_fields:
            assert field in summary

        # Validate test structure
        test = data["tests"][0]
        test_fields = ["id", "name", "status", "duration", "scenarios", "screenshots", "video", "error_message", "timestamp"]
        for field in test_fields:
            assert field in test

    def test_html_report_content(self, temp_dir):
        """Test HTML report contains expected content."""
        generator = ReportGenerator()

        results = [
            {
                "test_id": "test-1",
                "test_name": "HTML Test",
                "status": "PASSED",
                "duration": 2.5,
                "scenarios": [],
                "screenshots": ["/path/screenshot.png"],
                "video": None,
                "error_message": None,
                "timestamp": "2024-01-01T12:00:00"
            }
        ]

        output_path = generator.generate_html_report(results, str(temp_dir / "content-test.html"))

        content = Path(output_path).read_text(encoding='utf-8')

        # Check for key content
        assert "HTML Test" in content
        assert "PASSED" in content
        assert "2.5" in content
        assert "screenshot.png" in content

    def test_markdown_report_formatting(self, temp_dir):
        """Test Markdown report formatting."""
        generator = ReportGenerator()

        results = [
            {
                "test_id": "test-1",
                "test_name": "Markdown Test",
                "status": "PASSED",
                "duration": 1.0,
                "scenarios": [{"scenario_id": "s1", "scenario_name": "Scenario 1", "status": "PASSED", "duration": 1.0}],
                "screenshots": [],
                "video": None,
                "error_message": None,
                "timestamp": "2024-01-01T12:00:00"
            }
        ]

        output_path = generator.generate_markdown_summary(results, str(temp_dir / "format-test.md"))

        content = Path(output_path).read_text(encoding='utf-8')

        # Check Markdown formatting
        assert "# Test Report Summary" in content
        assert "### ✅ test-1: Markdown Test" in content
        assert "**Duration**: 1.00s" in content
        assert "**Scenarios**:" in content
        assert "✅ Scenario 1" in content