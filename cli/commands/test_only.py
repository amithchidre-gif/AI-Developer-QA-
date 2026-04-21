"""
Test-only command for running tests on completed projects.
"""

import click
from pathlib import Path

from ..utils import (
    print_success, print_error, print_warning, print_info,
    handle_cli_error
)

# Expected YAML Schema for test-only scenarios:
#
# Format 1: Simple scenarios list
# scenarios:
#   - name: "Scenario description 1"
#   - name: "Scenario description 2"
#
# Format 2: Complex tests structure
# tests:
#   - id: test-1
#     name: Test Name
#     scenarios:
#       - scenario_name: "Scenario description 1"
#       - scenario_name: "Scenario description 2"


@click.command()
@click.option('--url', '-u', required=True, help='URL to test')
@click.option('--scenarios', '-s', required=True, help='Path to test scenarios YAML file or directory containing YAML files')
@click.option('--output', '-o', default='test-reports', help='Output directory for reports')
@click.option('--debug-yaml', is_flag=True, help='Print fully parsed YAML structure before scenario extraction')
@click.pass_context
@handle_cli_error
def test_only(ctx, url, scenarios, output, debug_yaml):
    """
    Run tests on completed project.

    Uses the standalone test agent to execute test scenarios against a running application.
    """
    logger = ctx.obj['logger']
    quiet = ctx.obj['quiet']
    workspace = ctx.obj['workspace']
    json_output = ctx.obj['json']

    # Resolve paths relative to workspace
    scenarios = str(workspace / scenarios)
    output = str(workspace / output)

    # Validate inputs
    scenarios_path = Path(scenarios)
    if not scenarios_path.exists():
        if json_output:
            import json
            click.echo(json.dumps({"error": f"Scenarios path not found: {scenarios}"}, indent=2))
            sys.exit(1)
        else:
            print_error(f"Scenarios path not found: {scenarios}")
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

        # Load scenarios from file or directory
        import yaml
        test_scenarios = []
        yaml_files = []

        if scenarios_path.is_dir():
            # Discover YAML files in directory
            yaml_files = list(scenarios_path.glob("**/*.yaml")) + list(scenarios_path.glob("**/*.yml"))
            if not yaml_files:
                error_msg = f"No YAML files found in directory: {scenarios}"
                if json_output:
                    import json
                    click.echo(json.dumps({"error": error_msg}, indent=2))
                    sys.exit(1)
                else:
                    print_error(error_msg)
                    return 1
        else:
            # Single file
            if not scenarios_path.suffix.lower() in ['.yaml', '.yml']:
                error_msg = f"Scenarios file must have .yaml or .yml extension: {scenarios}"
                if json_output:
                    import json
                    click.echo(json.dumps({"error": error_msg}, indent=2))
                    sys.exit(1)
                else:
                    print_error(error_msg)
                    return 1
            yaml_files = [scenarios_path]

        # Load and parse all YAML files
        for yaml_file in yaml_files:
            try:
                # Handle UTF-8 BOM and Windows encoding issues
                with open(yaml_file, 'r', encoding='utf-8-sig') as f:
                    raw_content = f.read()
                    logger.debug(f"Raw YAML content from {yaml_file}: {raw_content[:500]}...")
                    scenarios_data = yaml.safe_load(raw_content)
                
                logger.debug(f"Loaded YAML object from {yaml_file}: {scenarios_data}")
                logger.debug(f"Root level keys in YAML: {list(scenarios_data.keys()) if scenarios_data else 'None'}")
                
                # Print full YAML structure if debug-yaml flag is set
                if debug_yaml:
                    import json
                    print(f"\n=== FULL YAML STRUCTURE FOR {yaml_file} ===")
                    print(json.dumps(scenarios_data, indent=2, default=str))
                    print(f"=== END YAML STRUCTURE FOR {yaml_file} ===\n")
                
                if scenarios_data is None:
                    logger.warning(f"Empty or invalid YAML file: {yaml_file}")
                    continue

                # Extract test scenarios - support multiple formats
                file_scenarios = []
                
                # Format 1: Simple scenarios list
                if 'scenarios' in scenarios_data:
                    logger.debug(f"Detected 'scenarios' format in {yaml_file}")
                    for scenario in scenarios_data['scenarios']:
                        if isinstance(scenario, dict):
                            # Look for name, description, or scenario_name
                            scenario_text = scenario.get('name') or scenario.get('description') or scenario.get('scenario_name')
                            if scenario_text:
                                file_scenarios.append(scenario_text)
                                logger.debug(f"Extracted scenario: {scenario_text}")
                        elif isinstance(scenario, str):
                            file_scenarios.append(scenario)
                            logger.debug(f"Extracted string scenario: {scenario}")
                
                # Format 2: Complex tests structure
                elif 'tests' in scenarios_data:
                    logger.debug(f"Detected 'tests' format in {yaml_file}")
                    for test in scenarios_data['tests']:
                        if 'scenarios' in test:
                            for scenario in test['scenarios']:
                                # Look for scenario_name, name, or description
                                scenario_text = scenario.get('scenario_name') or scenario.get('name') or scenario.get('description')
                                if scenario_text:
                                    file_scenarios.append(scenario_text)
                                    logger.debug(f"Extracted scenario from test: {scenario_text}")
                
                logger.debug(f"Total scenarios extracted from {yaml_file}: {len(file_scenarios)}")
                
                if not file_scenarios:
                    # Provide detailed error message
                    root_keys = list(scenarios_data.keys()) if scenarios_data else []
                    error_msg = f"No scenarios found in file: {yaml_file}\n"
                    error_msg += f"Expected root keys: 'scenarios' or 'tests'\n"
                    error_msg += f"Found root keys: {root_keys}\n"
                    if 'scenarios' in scenarios_data:
                        error_msg += "Found 'scenarios' key but no valid scenario entries with 'name', 'description', or 'scenario_name'\n"
                    elif 'tests' in scenarios_data:
                        error_msg += "Found 'tests' key but no valid test entries with 'scenarios' containing scenario names\n"
                    else:
                        error_msg += "YAML must contain either 'scenarios' or 'tests' at the root level\n"
                    
                    if json_output:
                        import json
                        click.echo(json.dumps({"error": error_msg}, indent=2))
                        sys.exit(1)
                    else:
                        print_error(error_msg)
                        return 1
                else:
                    test_scenarios.extend(file_scenarios)
                    
            except yaml.YAMLError as e:
                error_msg = f"Invalid YAML in file {yaml_file}: {str(e)}"
                if json_output:
                    import json
                    click.echo(json.dumps({"error": error_msg}, indent=2))
                    sys.exit(1)
                else:
                    print_error(error_msg)
                    return 1
            except Exception as e:
                error_msg = f"Error reading file {yaml_file}: {str(e)}"
                if json_output:
                    import json
                    click.echo(json.dumps({"error": error_msg}, indent=2))
                    sys.exit(1)
                else:
                    print_error(error_msg)
                    return 1

        logger.info(f"Total scenarios loaded from {len(yaml_files)} file(s): {len(test_scenarios)}")
        logger.debug(f"Scenario list: {test_scenarios}")

        if not test_scenarios:
            error_parts = []
            if scenarios_path.is_dir():
                error_parts.append(f"directory '{scenarios}' contains no valid YAML files")
            else:
                if not yaml_files:
                    error_parts.append(f"file '{scenarios}' is not a valid YAML file")
                else:
                    error_parts.append(f"file '{scenarios}' contains no scenarios")
            error_msg = f"No test scenarios found in {' '.join(error_parts)}"
            if json_output:
                import json
                click.echo(json.dumps({"error": error_msg}, indent=2))
                sys.exit(1)
            else:
                print_error(error_msg)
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