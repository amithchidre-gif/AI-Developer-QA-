#!/usr/bin/env python3
"""
Command-line interface for the Standalone Test Agent.

Provides CLI commands for testing URLs, files, and projects.
"""

import sys
import os
import argparse
import json
from pathlib import Path
from typing import List, Optional

try:
    # Try relative import first (for when run as package)
    from .standalone import StandaloneTestAgent
    from .reports import ReportGenerator
except ImportError:
    # Fall back to absolute import (for direct execution)
    from standalone import StandaloneTestAgent
    from reports import ReportGenerator


def create_parser() -> argparse.ArgumentParser:
    """Create the argument parser."""
    parser = argparse.ArgumentParser(
        description="Standalone Test Agent - Test completed projects independently",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Test a URL with inline scenarios
  python -m test-agent.standalone test-url \\
    --url http://localhost:3000 \\
    --scenario "Homepage loads" \\
    --scenario "Navigation works"

  # Test with scenario file
  python -m test-agent.standalone test-file \\
    --url http://localhost:3000 \\
    --scenarios tests/my-scenarios.yaml

  # Test project (auto-discover tests)
  python -m test-agent.standalone test-project \\
    --project-path ./my-app

  # Generate only JSON report
  python -m test-agent.standalone test-url \\
    --url http://localhost:3000 \\
    --scenario "Homepage loads" \\
    --output json

  # Quiet mode with all outputs
  python -m test-agent.standalone test-project \\
    --project-path ./my-app \\
    --output all \\
    --quiet
        """
    )

    # Global options
    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Set logging level"
    )

    parser.add_argument(
        "--output",
        choices=["json", "html", "markdown", "all"],
        default="all",
        help="Output format(s)"
    )

    parser.add_argument(
        "--output-dir",
        default="./test-reports",
        help="Output directory for reports"
    )

    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Minimal console output"
    )

    # Subcommands
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # test-url command
    url_parser = subparsers.add_parser(
        "test-url",
        help="Test a URL with inline scenarios"
    )
    url_parser.add_argument(
        "--url",
        required=True,
        help="URL to test"
    )
    url_parser.add_argument(
        "--scenario",
        action="append",
        dest="scenarios",
        help="Test scenario description (can be used multiple times)"
    )

    # test-file command
    file_parser = subparsers.add_parser(
        "test-file",
        help="Test using scenarios from a YAML file"
    )
    file_parser.add_argument(
        "--url",
        required=True,
        help="Base URL for tests"
    )
    file_parser.add_argument(
        "--scenarios",
        required=True,
        help="Path to YAML scenario file"
    )

    # test-project command
    project_parser = subparsers.add_parser(
        "test-project",
        help="Test a complete project (auto-discover tests)"
    )
    project_parser.add_argument(
        "--project-path",
        required=True,
        help="Path to project directory"
    )

    return parser


def generate_reports(
    report: 'reports.TestRunReport',
    output_dir: str,
    output_format: str,
    quiet: bool = False
) -> List[str]:
    """
    Generate reports in specified format(s).

    Returns:
        List of generated file paths
    """
    generator = ReportGenerator()
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    generated_files = []

    # Convert report to result dictionaries
    results = []
    for test in report.tests:
        # Convert ScenarioResult objects to dictionaries
        scenario_dicts = []
        for scenario in test.scenarios:
            if hasattr(scenario, '__dict__'):
                # It's a ScenarioResult object, convert to dict
                # Convert error_details if it's an ErrorDetails object
                error_details_dict = None
                if scenario.error_details and hasattr(scenario.error_details, '__dict__'):
                    error_details_dict = {
                        "error_type": scenario.error_details.error_type,
                        "error_message": scenario.error_details.error_message,
                        "stack_trace": scenario.error_details.stack_trace,
                        "selector": scenario.error_details.selector,
                        "url": scenario.error_details.url,
                        "screenshot_path": scenario.error_details.screenshot_path,
                        "timestamp": scenario.error_details.timestamp,
                        "additional_data": scenario.error_details.additional_data
                    }
                else:
                    error_details_dict = scenario.error_details

                scenario_dict = {
                    "scenario_id": scenario.scenario_id,
                    "scenario_name": scenario.scenario_name,
                    "status": scenario.status,
                    "duration": scenario.duration,
                    "steps_executed": scenario.steps_executed,
                    "steps_failed": scenario.steps_failed,
                    "error_message": scenario.error_message,
                    "error_details": error_details_dict,
                    "screenshots": scenario.screenshots,
                    "timestamp": scenario.timestamp
                }
            else:
                # Already a dict
                scenario_dict = scenario
            scenario_dicts.append(scenario_dict)

        result_dict = {
            "test_id": test.id,
            "test_name": test.name,
            "status": test.status,
            "duration": test.duration,
            "scenarios": scenario_dicts,
            "screenshots": test.screenshots,
            "video": test.video,
            "error_message": test.error_message,
            "timestamp": test.timestamp
        }
        results.append(result_dict)

    if output_format in ["json", "all"]:
        json_path = generator.generate_json_report(results, str(output_dir / "test-report.json"))
        generated_files.append(json_path)
        if not quiet:
            print(f"[OK] JSON report: {json_path}")

    if output_format in ["html", "all"]:
        html_path = generator.generate_html_report(results, str(output_dir / "test-report.html"))
        generated_files.append(html_path)
        if not quiet:
            print(f"[OK] HTML report: {html_path}")

    if output_format in ["markdown", "all"]:
        md_path = generator.generate_markdown_summary(results, str(output_dir / "test-report.md"))
        generated_files.append(md_path)
        if not quiet:
            print(f"[OK] Markdown report: {md_path}")

    return generated_files


def get_exit_code(report: 'reports.TestRunReport') -> int:
    """
    Determine exit code based on test results.

    Returns:
        0: All tests passed
        1: Some tests failed
        2: Error during execution
    """
    if report.summary.failed > 0:
        return 1
    elif report.summary.passed == report.summary.total_tests:
        return 0
    else:
        return 2


def print_summary(report: 'reports.TestRunReport', quiet: bool = False):
    """Print test execution summary."""
    if quiet:
        return

    print("\n" + "="*60)
    print("TEST EXECUTION SUMMARY")
    print("="*60)
    print(f"Test Run ID: {report.test_run_id}")
    print(f"Timestamp: {report.timestamp}")
    print(f"Total Tests: {report.summary.total_tests}")
    print(f"Passed: {report.summary.passed}")
    print(f"Failed: {report.summary.failed}")
    print(f"Skipped: {report.summary.skipped}")
    print(".1f")
    print(".2f")
    print("="*60)


def main():
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 2

    try:
        # Initialize test agent
        agent = StandaloneTestAgent(log_level=args.log_level)

        # Execute command
        if args.command == "test-url":
            if not args.scenarios:
                print("ERROR: At least one --scenario is required for test-url")
                return 2

            report = agent.test_url(args.url, args.scenarios)

        elif args.command == "test-file":
            if not os.path.exists(args.scenarios):
                print(f"ERROR: Scenario file not found: {args.scenarios}")
                return 2

            report = agent.test_from_file(args.scenarios, args.url)

        elif args.command == "test-project":
            if not os.path.exists(args.project_path):
                print(f"ERROR: Project path not found: {args.project_path}")
                return 2

            report = agent.test_project(args.project_path)

        else:
            print(f"ERROR: Unknown command: {args.command}")
            return 2

        # Generate reports
        generated_files = generate_reports(
            report, args.output_dir, args.output, args.quiet
        )

        # Print summary
        print_summary(report, args.quiet)

        # Return appropriate exit code
        return get_exit_code(report)

    except KeyboardInterrupt:
        print("\nExecution interrupted by user")
        return 2
    except Exception as e:
        print(f"ERROR: {e}")
        if args.log_level == "DEBUG":
            import traceback
            traceback.print_exc()
        return 2


if __name__ == "__main__":
    sys.exit(main())