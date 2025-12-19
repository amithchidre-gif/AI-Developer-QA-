#!/usr/bin/env python3
"""
Demo script for the main ProjectController.

Shows how to initialize and run a complete project execution.
"""

import time
import argparse
import os
import sys
import json
from pathlib import Path

from controller.main import ProjectController

# Import test runner components
try:
    # Add test_agent to path (same as test_report_generator.py)
    current_dir = Path(__file__).parent
    test_agent_path = current_dir / "test_agent"
    sys.path.insert(0, str(test_agent_path))

    from reports import ReportGenerator
except ImportError as e:
    # Fallback if test_agent is not available
    print(f"Warning: Could not import test runner: {e}")
    ReportGenerator = None


def run_simple_test_demo():
    """Run a simple test demo with report generation."""
    if not ReportGenerator:
        print("Report generator not available, skipping test demo")
        return

    print("\n" + "=" * 50)
    print("Running Simple Test Demo with Report Generation")
    print("=" * 50)

    try:
        # Create mock test results as dictionaries (matching test_report_generator.py format)
        from datetime import datetime

        test_result_1 = {
            "test_id": "test-1",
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
                "screenshots/test-1-homepage.png",
                "screenshots/test-1-title.png"
            ],
            "video": "videos/test-1-recording.mp4",
            "timestamp": datetime.now().isoformat()
        }

        test_result_2 = {
            "test_id": "test-2",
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
                    "status": "FAILED",
                    "duration": 3.0,
                    "error_message": "Element 'login-button' not found"
                }
            ],
            "screenshots": [
                "screenshots/test-2-login-page.png",
                "screenshots/test-2-form-filled.png",
                "screenshots/test-2-error.png"
            ],
            "video": "videos/test-2-failure.mp4",
            "timestamp": datetime.now().isoformat()
        }

        print("✓ Created mock test results!")
        print(f"  Test 1 - Status: {test_result_1['status']}, Duration: {test_result_1['duration']:.2f}s")
        print(f"  Test 2 - Status: {test_result_2['status']}, Duration: {test_result_2['duration']:.2f}s")

        # Generate reports
        results = [test_result_1, test_result_2]
        generator = ReportGenerator()

        # Create output directory
        output_dir = Path("state/demo-reports")
        output_dir.mkdir(parents=True, exist_ok=True)

        json_path = generator.generate_json_report(results, str(output_dir / "test-report.json"))
        html_path = generator.generate_html_report(results, str(output_dir / "test-report.html"))
        md_path = generator.generate_markdown_summary(results, str(output_dir / "test-report.md"))

        # Verify files exist
        assert os.path.exists(json_path)
        assert os.path.exists(html_path)
        assert os.path.exists(md_path)

        # Verify JSON is valid
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        assert data["summary"]["total_tests"] == 2

        print("✓ Reports generated and verified successfully!")
        print(f"  JSON: {json_path}")
        print(f"  HTML: {html_path}")
        print(f"  Markdown: {md_path}")

    except Exception as e:
        print(f"✗ Test demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False

    return True


def main():
    parser = argparse.ArgumentParser(description="AI Project Controller Demo")
    parser.add_argument(
        "plan_path",
        nargs="?",
        help="Path to the project plan YAML file"
    )
    parser.add_argument(
        "--state-path",
        default="demo-state",
        help="Path to store execution state"
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level"
    )
    parser.add_argument(
        "--async-mode",
        action="store_true",
        help="Run execution asynchronously"
    )
    parser.add_argument(
        "--test-demo",
        action="store_true",
        help="Run the test demo instead of full project execution"
    )

    args = parser.parse_args()

    # Run test demo if requested
    if args.test_demo:
        return 0 if run_simple_test_demo() else 1

    if not args.plan_path:
        parser.error("plan_path is required when not using --test-demo")

    print("AI Project Controller Demo")
    print("=" * 50)

    # Create controller
    controller = ProjectController(
        plan_path=args.plan_path,
        state_path=args.state_path,
        log_level=args.log_level
    )

    try:
        # Initialize
        print("Initializing controller...")
        if not controller.initialize():
            print("ERROR: Initialization failed")
            return 1

        status = controller.get_status()
        print(f"OK: Initialized project: {status['project_name']}")
        print(f"Status: {status['status']}")
        print(f"Total tasks: {status['progress']['tasks_total']}")
        print(f"Total tests: {status['progress']['tests_total']}")

        if args.async_mode:
            # Start asynchronous execution
            print("Starting asynchronous execution...")
            if controller.start_execution():
                print("OK: Execution started in background")

                # Monitor progress
                while True:
                    status = controller.get_status()
                    progress = status['progress']

                    print(f"\rProgress: {progress['tasks_completed']}/{progress['tasks_total']} tasks, "
                          f"{progress['tests_passed']}/{progress['tests_total']} tests passed "
                          f"({progress['percentage']:.1f}%)", end="", flush=True)

                    if status['status'] in ['DONE', 'ERROR']:
                        print()  # New line
                        break

                    time.sleep(2)

                print(f"Final status: {status['status']}")

                if status['status'] == 'DONE':
                    print("Project completed successfully!")
                else:
                    print("Project execution failed")

            else:
                print("ERROR: Failed to start execution")

        else:
            # Execute synchronously
            print("Executing project synchronously...")
            if controller.execute_project():
                print("Project completed successfully!")
            else:
                print("Project execution failed")

    except KeyboardInterrupt:
        print("\nExecution interrupted by user")
        controller.stop_execution()

    except Exception as e:
        print(f"ERROR: {e}")
        controller.stop_execution()
        return 1

    finally:
        controller.stop_execution()

    return 0


if __name__ == "__main__":
    exit(main())