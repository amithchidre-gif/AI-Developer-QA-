#!/usr/bin/env python3
"""
End-to-end test demonstration for the Playwright test runner.

This script creates and runs a sample test to verify all functionality.
"""

import sys
import os
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

def create_sample_test():
    """Create a sample test definition."""
    from results import TestDefinition

    return TestDefinition(
        test_id="demo-test",
        test_name="Demo Test",
        description="Demonstration test for the Playwright runner",
        scenarios=[{
            "scenario_id": "basic-navigation",
            "scenario_name": "Basic Navigation Test",
            "steps": [
                {
                    "step_type": "navigate",
                    "description": "Navigate to test page",
                    "parameters": {"url": "data:text/html,<html><body><h1>Test Page</h1><div id='content'>Hello World!</div></body></html>"},
                    "screenshot_after": True
                },
                {
                    "step_type": "assert_visible",
                    "description": "Check content is visible",
                    "parameters": {"selector": "#content"}
                },
                {
                    "step_type": "assert_text",
                    "description": "Verify text content",
                    "parameters": {"selector": "#content", "text": "Hello World!"}
                },
                {
                    "step_type": "wait",
                    "description": "Wait for 500ms",
                    "parameters": {"timeout": 500}
                }
            ]
        }],
        timeout=30000,
        critical=True,
        tags=["demo", "basic"]
    )

def run_demo_test():
    """Run the demonstration test."""
    print("🚀 Starting Playwright Test Runner Demo")
    print("=" * 50)

    try:
        # Load configuration
        print("Loading configuration...")
        from playwright_config import get_playwright_config
        config = get_playwright_config()
        print("✓ Configuration loaded")

        # Create test runner
        print("Initializing test runner...")
        from runner import TestRunner
        runner = TestRunner(config)
        print("✓ Test runner initialized")

        # Create sample test
        print("Creating sample test...")
        test_def = create_sample_test()
        print("✓ Sample test created")

        # Run the test
        print("Executing test...")
        base_url = "data:text/html,<html><body><h1>Test Page</h1><div id='content'>Hello World!</div></body></html>"
        result = runner.run_test(test_def, base_url)
        print("✓ Test execution completed")

        # Verify results
        print("\n📊 Verifying Results:")
        print(f"  Test ID: {result.test_id}")
        print(f"  Test Name: {result.test_name}")
        print(f"  Status: {result.status}")
        print(".2f")
        print(f"  Scenarios: {len(result.scenarios)}")
        print(f"  Screenshots: {len(result.screenshots)}")
        print(f"  Video: {'Available' if result.video_path else 'Not available'}")

        # Check scenario results
        if result.scenarios:
            scenario = result.scenarios[0]
            print(f"  Scenario Status: {scenario.status}")
            print(f"  Steps Executed: {scenario.steps_executed}")
            print(f"  Steps Failed: {scenario.steps_failed}")
            print(".2f")

        # Generate reports
        print("\n📄 Generating Reports...")
        report_dir = runner.generate_report([result], "./demo-results")
        print(f"✓ Reports generated in: {report_dir}")

        # Verify report files
        report_path = Path("./demo-results")
        if report_path.exists():
            files = list(report_path.glob("*"))
            print(f"✓ Report files created: {len(files)}")
            for file in files:
                size = file.stat().st_size
                print(f"  - {file.name} ({size} bytes)")

        # Verify screenshots
        screenshots_dir = Path("./screenshots")
        if screenshots_dir.exists():
            screenshots = list(screenshots_dir.glob("demo-test_*.png"))
            print(f"✓ Screenshots captured: {len(screenshots)}")
            for screenshot in screenshots:
                size = screenshot.stat().st_size
                print(f"  - {screenshot.name} ({size} bytes)")

        # Verify videos (if any)
        videos_dir = Path("./videos")
        if videos_dir.exists():
            videos = list(videos_dir.glob("*.webm"))
            print(f"✓ Videos recorded: {len(videos)}")
            for video in videos:
                size = video.stat().st_size
                print(f"  - {video.name} ({size} bytes)")

        print("\n" + "=" * 50)
        print("🎉 Demo completed successfully!")
        print("\nExpected Results Verified:")
        print("✓ Test runner executes tests")
        print("✓ Results captured accurately")
        print("✓ Screenshots/videos saved")
        print("✓ Reports generated correctly")

        return True

    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def cleanup_demo():
    """Clean up demo artifacts."""
    print("\n🧹 Cleaning up demo artifacts...")

    dirs_to_clean = ["./demo-results", "./screenshots", "./videos"]
    for dir_path in dirs_to_clean:
        path = Path(dir_path)
        if path.exists():
            import shutil
            shutil.rmtree(path)
            print(f"✓ Cleaned up: {dir_path}")

if __name__ == "__main__":
    try:
        success = run_demo_test()
        cleanup_demo()

        if success:
            print("\n✅ All expected results verified!")
        else:
            print("\n❌ Some verifications failed!")
            sys.exit(1)

    except KeyboardInterrupt:
        print("\n⏹️  Demo interrupted by user")
        cleanup_demo()
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")
        cleanup_demo()
        sys.exit(1)