#!/usr/bin/env python3
"""
Test script for the ReportGenerator functionality.

Demonstrates generating reports in JSON, HTML, and Markdown formats.
"""

import sys
import os
from pathlib import Path
from datetime import datetime

# Add test_agent to path
current_dir = Path(__file__).parent
test_agent_path = current_dir / "test_agent"
sys.path.insert(0, str(test_agent_path))

try:
    from reports import ReportGenerator
except ImportError as e:
    print(f"Import error: {e}")
    print("Make sure you're running this from the ai-project-controller directory")
    sys.exit(1)


def create_sample_test_results():
    """Create sample test results for demonstration."""
    return [
        {
            "test_id": "test-1-1",
            "test_name": "Homepage Navigation Test",
            "status": "PASSED",
            "duration": 2.5,
            "scenarios": [
                {
                    "scenario_id": "scenario_1",
                    "scenario_name": "Navigate to homepage",
                    "status": "PASSED",
                    "duration": 1.2
                },
                {
                    "scenario_id": "scenario_2",
                    "scenario_name": "Verify page title",
                    "status": "PASSED",
                    "duration": 1.3
                }
            ],
            "screenshots": [
                "screenshots/test-1-1-homepage.png",
                "screenshots/test-1-1-title.png"
            ],
            "video": "videos/test-1-1-recording.mp4",
            "timestamp": datetime.now().isoformat()
        },
        {
            "test_id": "test-1-2",
            "test_name": "Login Form Test",
            "status": "FAILED",
            "duration": 5.1,
            "error_message": "Element 'login-button' not found after 10 seconds",
            "scenarios": [
                {
                    "scenario_id": "scenario_1",
                    "scenario_name": "Navigate to login page",
                    "status": "PASSED",
                    "duration": 2.1
                },
                {
                    "scenario_id": "scenario_2",
                    "scenario_name": "Fill login form",
                    "status": "PASSED",
                    "duration": 1.8
                },
                {
                    "scenario_id": "scenario_3",
                    "scenario_name": "Click login button",
                    "status": "FAILED",
                    "duration": 10.2,
                    "error": "Element not found"
                }
            ],
            "screenshots": [
                "screenshots/test-1-2-login-page.png",
                "screenshots/test-1-2-form-filled.png",
                "screenshots/test-1-2-error.png"
            ],
            "video": "videos/test-1-2-failure.mp4",
            "timestamp": datetime.now().isoformat()
        },
        {
            "test_id": "test-1-3",
            "test_name": "User Profile Test",
            "status": "PASSED",
            "duration": 3.2,
            "scenarios": [
                {
                    "scenario_id": "scenario_1",
                    "scenario_name": "Access user profile",
                    "status": "PASSED",
                    "duration": 1.5
                },
                {
                    "scenario_id": "scenario_2",
                    "scenario_name": "Update profile information",
                    "status": "PASSED",
                    "duration": 1.7
                }
            ],
            "screenshots": [
                "screenshots/test-1-3-profile.png"
            ],
            "timestamp": datetime.now().isoformat()
        },
        {
            "test_id": "test-1-4",
            "test_name": "Search Functionality Test",
            "status": "SKIPPED",
            "duration": 0.0,
            "error_message": "Test skipped due to environment configuration",
            "scenarios": [],
            "screenshots": [],
            "timestamp": datetime.now().isoformat()
        }
    ]


def test_report_generation():
    """Test all report generation formats."""

    print("Testing Report Generation")
    print("=" * 50)

    # Create sample data
    test_results = create_sample_test_results()
    print(f"Created {len(test_results)} sample test results")

    # Initialize report generator
    generator = ReportGenerator()

    # Create output directory
    output_dir = Path("./test-reports")
    output_dir.mkdir(exist_ok=True)

    # Test JSON report
    print("\nGenerating JSON Report...")
    json_path = generator.generate_json_report(test_results, str(output_dir / "test-report.json"))
    print(f"JSON report saved to: {json_path}")

    # Test HTML report
    print("\nGenerating HTML Report...")
    html_path = generator.generate_html_report(test_results, str(output_dir / "test-report.html"))
    print(f"HTML report saved to: {html_path}")

    # Test Markdown report
    print("\nGenerating Markdown Report...")
    md_path = generator.generate_markdown_summary(test_results, str(output_dir / "test-report.md"))
    print(f"Markdown report saved to: {md_path}")

    # Verify files were created
    print("\nVerifying Generated Files...")
    files_created = 0
    for path in [json_path, html_path, md_path]:
        if os.path.exists(path):
            size = os.path.getsize(path)
            print(f"{Path(path).name}: {size} bytes")
            files_created += 1
        else:
            print(f"{Path(path).name}: File not found")

    print(f"\nReport Generation Summary")
    print("=" * 50)
    print(f"Files created: {files_created}/3")
    print(f"Output directory: {output_dir.absolute()}")

    if files_created == 3:
        print("All reports generated successfully!")
        print("\nReport Features:")
        print("  • JSON: Structured data with full test details")
        print("  • HTML: Interactive dashboard with visualizations")
        print("  • Markdown: Concise summary for documentation")
        return True
    else:
        print(f"{3 - files_created} reports failed to generate")
        return False


def display_sample_reports():
    """Display samples of each report format."""

    print("\n" + "=" * 50)
    print("Sample Report Content")
    print("=" * 50)

    # Sample JSON structure
    print("\nJSON Report Structure:")
    print("""
{
  "test_run_id": "run-1234567890",
  "timestamp": "2025-01-15T10:00:00Z",
  "summary": {
    "total_tests": 4,
    "passed": 2,
    "failed": 1,
    "skipped": 1,
    "duration": 10.8,
    "success_rate": 50.0
  },
  "tests": [
    {
      "id": "test-1-1",
      "name": "Homepage Navigation Test",
      "status": "PASSED",
      "duration": 2.5,
      "scenarios": [...],
      "screenshots": [...],
      "video": "..."
    }
  ]
}
""")

    # Sample Markdown structure
    print("Markdown Report Structure:")
    print("""
# Test Report Summary

**Test Run ID**: run-1234567890
**Generated**: 2025-01-15 10:00:00
**Status**: FAILED
**Duration**: 10.80s
**Tests**: 2 passed, 1 failed, 1 skipped

## Summary

- **Total Tests**: 4
- **Passed**: 2
- **Failed**: 1
- **Skipped**: 1
- **Success Rate**: 50.0%

## Test Results

### test-1-1: Homepage Navigation Test
- **Duration**: 2.50s
- **Status**: PASSED
- **Screenshots**:
  - [test-1-1-homepage.png](screenshots/test-1-1-homepage.png)
- **Video**: [test-1-1-recording.mp4](videos/test-1-1-recording.mp4)
""")


if __name__ == "__main__":
    success = test_report_generation()
    display_sample_reports()

    if success:
        print("\nReport Generator is ready for production use!")
        print("Use ReportGenerator class to create comprehensive test reports.")
    else:
        print("\nReport generation test failed")
        sys.exit(1)