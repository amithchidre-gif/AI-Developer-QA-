"""
Test-only command for running tests on completed projects.
"""

import click
from pathlib import Path

from ..utils import (
    print_success, print_error, print_warning, print_info,
    handle_cli_error
)


@click.command()
@click.option('--url', '-u', required=True, help='URL to test')
@click.option('--scenarios', '-s', required=True, help='Path to test scenarios YAML file')
@click.option('--output', '-o', default='test-reports', help='Output directory for reports')
@click.option('--json', 'json_output', is_flag=True, help='Output in JSON format')
@click.pass_context
@handle_cli_error
def test_only(ctx, url, scenarios, output, json_output):
    """
    Run tests on completed project.

    Uses the standalone test agent to execute test scenarios against a running application.
    """
    logger = ctx.obj['logger']
    quiet = ctx.obj['quiet']

    # Validate inputs
    if not Path(scenarios).exists():
        if json_output:
            import json
            click.echo(json.dumps({"error": f"Scenarios file not found: {scenarios}"}, indent=2))
            sys.exit(1)
        else:
            print_error(f"Scenarios file not found: {scenarios}")
            return 1

    if not json_output:
        logger.info(f"Running tests on URL: {url}")
        logger.info(f"Scenarios: {scenarios}")

    try:
        # Import and use standalone test agent
        import sys
        test_agent_path = Path(__file__).parent.parent.parent / "test_agent"
        sys.path.insert(0, str(test_agent_path))

        from standalone import StandaloneTestAgent

        # Suppress all logging when outputting JSON
        if json_output:
            import logging
            logging.getLogger().setLevel(logging.CRITICAL)

        # Initialize test agent
        agent = StandaloneTestAgent(log_level='ERROR' if json_output else 'INFO')

        # Load scenarios
        with open(scenarios, 'r', encoding='utf-8') as f:
            import yaml
            scenarios_data = yaml.safe_load(f)

        # Extract test scenarios
        test_scenarios = []
        if 'tests' in scenarios_data:
            for test in scenarios_data['tests']:
                if 'scenarios' in test:
                    for scenario in test['scenarios']:
                        if 'description' in scenario:
                            test_scenarios.append(scenario['description'])

        if not test_scenarios:
            if json_output:
                import json
                click.echo(json.dumps({"error": "No test scenarios found in file"}, indent=2))
                sys.exit(1)
            else:
                print_error("No test scenarios found in file")
                return 1

        if not quiet:
            print_info(f"Loaded {len(test_scenarios)} test scenarios")
            print_info(f"Testing URL: {url}")

        # Run tests
        report = agent.test_url(url, test_scenarios)

        # Display results
        if json_output:
            result = {
                "summary": {
                    "total_tests": report.summary.total_tests,
                    "passed": report.summary.passed,
                    "failed": report.summary.failed,
                    "skipped": report.summary.skipped,
                    "duration": report.summary.duration
                },
                "tests": report.tests,
                "screenshots": [],  # TODO: Add screenshots from report
                "videos": []  # TODO: Add videos from report
            }
            import json
            click.echo(json.dumps(result, indent=2, default=str))
            return 0 if report.summary.failed == 0 else 1

        if not quiet:
            print_success("Test execution completed")
            print_info(f"Tests: {report.summary.total_tests}")
            print_info(f"Passed: {report.summary.passed}")
            print_info(f"Failed: {report.summary.failed}")
            print_info(f"Skipped: {report.summary.skipped}")
            print_info(f"Duration: {report.summary.duration:.2f}s")

        # Check exit code
        if report.summary.failed > 0:
            print_error("Some tests failed")
            return 1
        else:
            print_success("All tests passed!")
            return 0

    except Exception as e:
        if json_output:
            import json
            click.echo(json.dumps({"error": f"Test execution failed: {str(e)}"}, indent=2))
            sys.exit(1)
        else:
            print_error(f"Test execution failed: {e}")
            logger.error(f"Test execution error: {e}")
            return 1