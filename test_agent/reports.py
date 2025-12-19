"""
Test report generators for multiple output formats.

This module provides comprehensive report generation capabilities
for test results in JSON, HTML, and Markdown formats.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict

try:
    from jinja2 import Template
except ImportError:
    # Fallback if Jinja2 not available
    class Template:
        def __init__(self, template_str):
            self.template_str = template_str
        def render(self, **kwargs):
            # Simple string formatting fallback
            result = self.template_str
            for key, value in kwargs.items():
                result = result.replace(f"{{{{ {key} }}}}", str(value))
            return result


@dataclass
class TestSummary:
    """Summary statistics for a test run."""
    total_tests: int
    passed: int
    failed: int
    skipped: int
    duration: float

    @property
    def success_rate(self) -> float:
        """Calculate success rate as percentage."""
        return (self.passed / self.total_tests * 100) if self.total_tests > 0 else 0.0


@dataclass
class TestResult:
    """Individual test result data."""
    id: str
    name: str
    status: str
    duration: float
    scenarios: List[Dict[str, Any]]
    screenshots: List[str]
    video: Optional[str] = None
    error_message: Optional[str] = None
    timestamp: Optional[str] = None


@dataclass
class TestRunReport:
    """Complete test run report data."""
    test_run_id: str
    timestamp: str
    summary: TestSummary
    tests: List[TestResult]


class ReportGenerator:
    """
    Generates test reports in multiple formats.

    Supports JSON, HTML, and Markdown output formats with comprehensive
    test result visualization and analysis features.
    """

    def __init__(self, templates_dir: Optional[str] = None):
        """
        Initialize the report generator.

        Args:
            templates_dir: Directory containing HTML templates
        """
        if templates_dir:
            self.templates_dir = Path(templates_dir)
        else:
            self.templates_dir = Path(__file__).parent / "templates"

        self.templates_dir.mkdir(parents=True, exist_ok=True)

    def generate_json_report(self, results: List[Dict[str, Any]], output_path: str) -> str:
        """
        Generate a JSON report from test results.

        Args:
            results: List of test result dictionaries
            output_path: Path to save the JSON report

        Returns:
            Path to the generated report file
        """
        # Generate unique test run ID
        test_run_id = f"run-{int(datetime.now().timestamp())}"

        # Calculate summary statistics
        total_tests = len(results)
        passed = sum(1 for r in results if r.get("status") == "PASSED")
        failed = sum(1 for r in results if r.get("status") == "FAILED")
        skipped = sum(1 for r in results if r.get("status") == "SKIPPED")
        total_duration = sum(r.get("duration", 0) for r in results)

        summary = TestSummary(
            total_tests=total_tests,
            passed=passed,
            failed=failed,
            skipped=skipped,
            duration=total_duration
        )

        # Convert results to TestResult objects
        test_results = []
        for result in results:
            test_result = TestResult(
                id=result.get("test_id", "unknown"),
                name=result.get("test_name", "Unnamed Test"),
                status=result.get("status", "UNKNOWN"),
                duration=result.get("duration", 0.0),
                scenarios=result.get("scenarios", []),
                screenshots=result.get("screenshots", []),
                video=result.get("video"),
                error_message=result.get("error_message"),
                timestamp=result.get("timestamp")
            )
            test_results.append(test_result)

        # Create complete report
        report = TestRunReport(
            test_run_id=test_run_id,
            timestamp=datetime.now().isoformat(),
            summary=summary,
            tests=test_results
        )

        # Convert to JSON
        json_data = {
            "test_run_id": report.test_run_id,
            "timestamp": report.timestamp,
            "summary": {
                "total_tests": report.summary.total_tests,
                "passed": report.summary.passed,
                "failed": report.summary.failed,
                "skipped": report.summary.skipped,
                "duration": round(report.summary.duration, 2),
                "success_rate": round(report.summary.success_rate, 1)
            },
            "tests": [
                {
                    "id": test.id,
                    "name": test.name,
                    "status": test.status,
                    "duration": round(test.duration, 2),
                    "scenarios": test.scenarios,
                    "screenshots": test.screenshots,
                    "video": test.video,
                    "error_message": test.error_message,
                    "timestamp": test.timestamp
                }
                for test in report.tests
            ]
        }

        # Write to file
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, indent=2, ensure_ascii=False)

        return str(output_path)

    def generate_html_report(self, results: List[Dict[str, Any]], output_path: str) -> str:
        """
        Generate an HTML report from test results.

        Args:
            results: List of test result dictionaries
            output_path: Path to save the HTML report

        Returns:
            Path to the generated report file
        """
        # Calculate summary statistics
        total_tests = len(results)
        passed = sum(1 for r in results if r.get("status") == "PASSED")
        failed = sum(1 for r in results if r.get("status") == "FAILED")
        skipped = sum(1 for r in results if r.get("status") == "SKIPPED")
        total_duration = sum(r.get("duration", 0) for r in results)

        # Prepare template data
        template_data = {
            "test_run_id": f"run-{int(datetime.now().timestamp())}",
            "timestamp": datetime.now().isoformat(),
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "summary": {
                "total_tests": total_tests,
                "passed": passed,
                "failed": failed,
                "skipped": skipped,
                "duration": round(total_duration, 2),
                "success_rate": round((passed / total_tests * 100) if total_tests > 0 else 0, 1)
            },
            "tests": results,
            "status_colors": {
                "PASSED": "#28a745",
                "FAILED": "#dc3545",
                "SKIPPED": "#ffc107",
                "ERROR": "#6c757d"
            }
        }

        # Load HTML template
        template_path = self.templates_dir / "report.html"
        if template_path.exists():
            with open(template_path, 'r', encoding='utf-8') as f:
                template_content = f.read()
        else:
            template_content = self._get_default_html_template()

        # Render template
        template = Template(template_content)
        html_content = template.render(**template_data)

        # Write to file
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)

        return str(output_path)

    def generate_markdown_summary(self, results: List[Dict[str, Any]], output_path: str) -> str:
        """
        Generate a Markdown summary report from test results.

        Args:
            results: List of test result dictionaries
            output_path: Path to save the Markdown report

        Returns:
            Path to the generated report file
        """
        # Calculate summary statistics
        total_tests = len(results)
        passed = sum(1 for r in results if r.get("status") == "PASSED")
        failed = sum(1 for r in results if r.get("status") == "FAILED")
        skipped = sum(1 for r in results if r.get("status") == "SKIPPED")
        total_duration = sum(r.get("duration", 0) for r in results)

        # Determine overall status
        if failed > 0:
            overall_status = "❌ FAILED"
        elif passed == total_tests:
            overall_status = "✅ PASSED"
        else:
            overall_status = "⚠️ PARTIAL"

        # Generate markdown content
        lines = [
            "# Test Report Summary",
            "",
            f"**Test Run ID**: run-{int(datetime.now().timestamp())}",
            f"**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"**Status**: {overall_status}",
            f"**Duration**: {total_duration:.2f}s",
            f"**Tests**: {passed} passed, {failed} failed, {skipped} skipped",
            "",
            "## Summary",
            "",
            f"- **Total Tests**: {total_tests}",
            f"- **Passed**: {passed}",
            f"- **Failed**: {failed}",
            f"- **Skipped**: {skipped}",
            f"- **Success Rate**: {round((passed / total_tests * 100) if total_tests > 0 else 0, 1)}%",
            "",
            "## Test Results",
            ""
        ]

        # Add individual test results
        for result in results:
            test_id = result.get("test_id", "unknown")
            test_name = result.get("test_name", "Unnamed Test")
            status = result.get("status", "UNKNOWN")
            duration = result.get("duration", 0.0)
            error_message = result.get("error_message", "")
            screenshots = result.get("screenshots", [])
            video = result.get("video")

            # Status emoji
            if status == "PASSED":
                status_emoji = "✅"
            elif status == "FAILED":
                status_emoji = "❌"
            elif status == "SKIPPED":
                status_emoji = "⏭️"
            else:
                status_emoji = "❓"

            lines.extend([
                f"### {status_emoji} {test_id}: {test_name}",
                f"- **Duration**: {duration:.2f}s",
                f"- **Status**: {status}"
            ])

            if error_message:
                lines.append(f"- **Error**: {error_message}")

            if screenshots:
                lines.append("- **Screenshots**:")
                for screenshot in screenshots:
                    lines.append(f"  - [{Path(screenshot).name}]({screenshot})")

            if video:
                lines.append(f"- **Video**: [{Path(video).name}]({video})")

            # Add scenario details if available
            scenarios = result.get("scenarios", [])
            if scenarios:
                lines.append("- **Scenarios**:")
                for scenario in scenarios:
                    scenario_name = scenario.get("scenario_name", "Unnamed")
                    scenario_status = scenario.get("status", "UNKNOWN")
                    scenario_duration = scenario.get("duration", 0.0)

                    scenario_emoji = "✅" if scenario_status == "PASSED" else "❌"
                    lines.append(f"  - {scenario_emoji} {scenario_name} ({scenario_duration:.2f}s)")

            lines.append("")  # Empty line between tests

        # Write to file
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))

        return str(output_path)

    def _get_default_html_template(self) -> str:
        """Get default HTML template if file not found."""
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Test Report: {{ test_run_id }}</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; padding: 20px; }
        .header { background: white; padding: 30px; border-radius: 8px; margin-bottom: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .summary-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin: 30px 0; }
        .metric { background: white; padding: 20px; border-radius: 8px; text-align: center; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .metric h3 { font-size: 2em; margin-bottom: 5px; }
        .metric p { color: #666; }
        .tests { background: white; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .test-item { padding: 20px; border-bottom: 1px solid #eee; }
        .test-item:last-child { border-bottom: none; }
        .test-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
        .test-status { padding: 4px 8px; border-radius: 4px; color: white; font-weight: bold; }
        .test-details { color: #666; font-size: 0.9em; }
        .screenshots { margin-top: 10px; }
        .screenshot { display: inline-block; margin: 5px; }
        .screenshot img { max-width: 200px; max-height: 150px; border: 1px solid #ddd; border-radius: 4px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Test Report: {{ test_run_id }}</h1>
            <p>Generated: {{ generated_at }}</p>
        </div>

        <div class="summary-grid">
            <div class="metric">
                <h3>{{ summary.total_tests }}</h3>
                <p>Total Tests</p>
            </div>
            <div class="metric">
                <h3 style="color: #28a745;">{{ summary.passed }}</h3>
                <p>Passed</p>
            </div>
            <div class="metric">
                <h3 style="color: #dc3545;">{{ summary.failed }}</h3>
                <p>Failed</p>
            </div>
            <div class="metric">
                <h3>{{ summary.success_rate }}%</h3>
                <p>Success Rate</p>
            </div>
        </div>

        <div class="tests">
            {% for test in tests %}
            <div class="test-item">
                <div class="test-header">
                    <h3>{{ test.get('test_id', 'unknown') }}: {{ test.get('test_name', 'Unnamed Test') }}</h3>
                    <span class="test-status" style="background-color: {{ status_colors[test.get('status', 'UNKNOWN')] }};">
                        {{ test.get('status', 'UNKNOWN') }}
                    </span>
                </div>
                <div class="test-details">
                    <p>Duration: {{ "{:.2f}".format(test.get('duration', 0.0)) }}s</p>
                    {% if test.get('error_message') %}
                    <p>Error: {{ test.get('error_message') }}</p>
                    {% endif %}
                </div>
                {% if test.get('screenshots') %}
                <div class="screenshots">
                    {% for screenshot in test.get('screenshots', []) %}
                    <div class="screenshot">
                        <img src="{{ screenshot }}" alt="Screenshot" onclick="window.open(this.src)">
                    </div>
                    {% endfor %}
                </div>
                {% endif %}
            </div>
            {% endfor %}
        </div>
    </div>
</body>
</html>"""