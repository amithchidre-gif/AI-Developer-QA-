#!/usr/bin/env python3
"""
Simple test demo showing basic TestRunner usage.

This demonstrates the user's requested test structure and execution.
"""

import os
import sys
from pathlib import Path

# Add test_agent to path
current_dir = Path(__file__).parent
test_agent_path = current_dir / "test_agent"
if test_agent_path.exists():
    sys.path.insert(0, str(test_agent_path))

try:
    from playwright_config import get_playwright_config
    from runner import TestRunner
    from results import TestDefinition
except ImportError as e:
    print(f"Error importing test modules: {e}")
    sys.exit(1)


def main():
    print("Simple TestRunner Demo")
    print("=" * 30)

    # Load configuration
    config = get_playwright_config()
    print("✓ Configuration loaded")

    # Create simple test - based on user's code
    test_def = TestDefinition(
        test_id="test-1",
        test_name="Homepage test",
        description="Test homepage loading and basic functionality",
        scenarios=[
            {
                "scenario_id": "scenario_1",
                "scenario_name": "Homepage loads",
                "steps": [
                    {
                        "step_type": "navigate",
                        "description": "Navigate to homepage",
                        "parameters": {"url": "https://httpbin.org"}
                    },
                    {
                        "step_type": "assert_visible",
                        "description": "Check if page loaded",
                        "parameters": {"selector": "body"}
                    }
                ]
            },
            {
                "scenario_id": "scenario_2",
                "scenario_name": "Title is correct",
                "steps": [
                    {
                        "step_type": "wait",
                        "description": "Wait for page to settle",
                        "parameters": {"timeout": 1000}
                    }
                ]
            }
        ]
    )
    print("✓ Test definition created")

    # Run test
    runner = TestRunner(config)
    result = runner.run_test(test_def, "https://httpbin.org")
    print("✓ Test executed")

    # Verify result - matching user's assertions
    assert result.status in ["PASSED", "FAILED"], f"Unexpected status: {result.status}"
    assert len(result.scenarios) == 2, f"Expected 2 scenarios, got {len(result.scenarios)}"
    if result.screenshots:
        assert os.path.exists(result.screenshots[0]), f"Screenshot not found: {result.screenshots[0]}"
    print("✓ Result verification passed")

    # Display results
    print("\nTest Results:")
    print(f"  Status: {result.status}")
    print(f"  Scenarios: {len(result.scenarios)}")
    print(f"  Screenshots: {len(result.screenshots)}")
    print(f"  Duration: {result.duration:.2f}s")
    if result.screenshots:
        print(f"  Screenshot: {result.screenshots[0]}")

    print("\n✅ Simple test demo completed successfully!")


if __name__ == "__main__":
    main()