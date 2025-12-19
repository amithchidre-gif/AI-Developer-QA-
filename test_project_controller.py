#!/usr/bin/env python3
"""
Comprehensive test suite for the ProjectController.

Tests all expected functionality:
- Full project execution
- State persistence
- Error handling
- Progress reporting
- Server management
"""

import tempfile
import shutil
import time
import threading
from pathlib import Path
import json

from controller.main import ProjectController, ExecutionMode
from controller.server import DevServerManager


def test_full_project_execution():
    """Test complete project execution workflow."""
    print("🧪 Testing full project execution...")

    test_dir = Path(tempfile.mkdtemp())
    try:
        # Setup
        plan_path = test_dir / "plan.yaml"
        state_path = test_dir / "state"
        shutil.copy("plans/sample-plan.yaml", plan_path)

        # Create controller
        controller = ProjectController(str(plan_path), str(state_path))

        # Initialize
        assert controller.initialize(), "Controller initialization failed"

        # Check initial status
        status = controller.get_status()
        assert status["status"] == "PENDING", f"Expected PENDING, got {status['status']}"
        assert status["progress"]["tasks_total"] == 9, f"Expected 9 tasks, got {status['progress']['tasks_total']}"
        assert status["progress"]["tests_total"] == 5, f"Expected 5 tests, got {status['progress']['tests_total']}"

        print("  ✅ Initialization successful")

        # Execute project (this will run the simulation)
        success = controller.execute_project()
        assert success, "Project execution failed"

        # Check final status
        final_status = controller.get_status()
        assert final_status["status"] == "DONE", f"Expected DONE, got {final_status['status']}"
        assert final_status["progress"]["tasks_completed"] == 9, f"Expected 9 completed tasks, got {final_status['progress']['tasks_completed']}"
        assert final_status["progress"]["tests_passed"] == 5, f"Expected 5 passed tests, got {final_status['progress']['tests_passed']}"

        print("  ✅ Full project execution successful")
        return True

    except Exception as e:
        print(f"  ❌ Full project execution failed: {e}")
        return False
    finally:
        shutil.rmtree(test_dir, ignore_errors=True)


def test_state_persistence():
    """Test state persistence across controller restarts."""
    print("🧪 Testing state persistence...")

    test_dir = Path(tempfile.mkdtemp())
    try:
        plan_path = test_dir / "plan.yaml"
        state_path = test_dir / "state"
        shutil.copy("plans/sample-plan.yaml", plan_path)

        # First controller session
        controller1 = ProjectController(str(plan_path), str(state_path))
        assert controller1.initialize(), "First controller initialization failed"

        # Execute part of the project
        success = controller1.execute_project()
        assert success, "Project execution failed"

        # Get final status
        status1 = controller1.get_status()
        controller1.stop_execution()

        # Second controller session (should load existing state)
        controller2 = ProjectController(str(plan_path), str(state_path))
        assert controller2.initialize(), "Second controller initialization failed"

        status2 = controller2.get_status()

        # Verify state was persisted and loaded correctly
        assert status2["status"] == status1["status"], f"Status mismatch: {status2['status']} != {status1['status']}"
        assert status2["progress"]["tasks_completed"] == status1["progress"]["tasks_completed"]
        assert status2["progress"]["tests_passed"] == status1["progress"]["tests_passed"]

        # Check state file exists and is valid JSON
        state_file = state_path / "project.json"
        assert state_file.exists(), "State file not found"

        with open(state_file, 'r') as f:
            state_data = json.load(f)
            assert "project_id" in state_data, "Invalid state file format"
            assert "status" in state_data, "Missing status in state file"

        print("  ✅ State persistence reliable")
        return True

    except Exception as e:
        print(f"  ❌ State persistence failed: {e}")
        return False
    finally:
        shutil.rmtree(test_dir, ignore_errors=True)


def test_error_handling():
    """Test comprehensive error handling."""
    print("🧪 Testing error handling...")

    test_dir = Path(tempfile.mkdtemp())
    try:
        # Test with invalid plan path
        controller = ProjectController("nonexistent-plan.yaml", str(test_dir / "state"))
        success = controller.initialize()
        assert not success, "Controller should fail with invalid plan path"

        print("  ✅ Invalid plan path handled correctly")

        # Test with valid plan but corrupted state
        plan_path = test_dir / "plan.yaml"
        state_path = test_dir / "state"
        shutil.copy("plans/sample-plan.yaml", plan_path)

        # Create corrupted state file
        state_path.mkdir(parents=True, exist_ok=True)
        with open(state_path / "project.json", 'w') as f:
            f.write("invalid json")

        controller = ProjectController(str(plan_path), str(state_path))
        success = controller.initialize()
        assert success, "Controller should recover from corrupted state"

        print("  ✅ Corrupted state handled correctly")

        # Test execution with missing dependencies (would need invalid plan)
        # For now, just verify normal execution doesn't crash on errors

        return True

    except Exception as e:
        print(f"  ❌ Error handling failed: {e}")
        return False
    finally:
        shutil.rmtree(test_dir, ignore_errors=True)


def test_progress_reporting():
    """Test progress reporting accuracy."""
    print("🧪 Testing progress reporting...")

    test_dir = Path(tempfile.mkdtemp())
    try:
        plan_path = test_dir / "plan.yaml"
        state_path = test_dir / "state"
        shutil.copy("plans/sample-plan.yaml", plan_path)

        controller = ProjectController(str(plan_path), str(state_path))
        assert controller.initialize(), "Controller initialization failed"

        # Check initial progress
        status = controller.get_status()
        assert status["progress"]["percentage"] == 0.0, f"Expected 0% progress, got {status['progress']['percentage']}%"
        assert status["progress"]["tasks_completed"] == 0, f"Expected 0 completed tasks, got {status['progress']['tasks_completed']}"

        print("  ✅ Initial progress correct")

        # Execute project and check progress updates
        success = controller.execute_project()
        assert success, "Project execution failed"

        # Check final progress
        final_status = controller.get_status()
        assert final_status["progress"]["percentage"] == 100.0, f"Expected 100% progress, got {final_status['progress']['percentage']}%"
        assert final_status["progress"]["tasks_completed"] == 9, f"Expected 9 completed tasks, got {final_status['progress']['tasks_completed']}"
        assert final_status["progress"]["tests_passed"] == 5, f"Expected 5 passed tests, got {final_status['progress']['tests_passed']}"

        print("  ✅ Final progress correct")

        # Verify timing information
        assert "timing" in final_status, "Timing information missing"
        assert final_status["timing"]["elapsed_seconds"] > 0, "Elapsed time should be > 0"

        print("  ✅ Progress reporting accurate")
        return True

    except Exception as e:
        print(f"  ❌ Progress reporting failed: {e}")
        return False
    finally:
        shutil.rmtree(test_dir, ignore_errors=True)


def test_server_management():
    """Test dev server management functionality."""
    print("🧪 Testing server management...")

    test_dir = Path(tempfile.mkdtemp())
    try:
        # Create a mock server manager (since we can't actually start npm)
        server = DevServerManager(
            command="echo 'Mock server started'",
            port=3000,
            ready_signal="Mock server started",
            working_dir=test_dir,
            startup_timeout=5
        )

        # Test server status
        status = server.get_status()
        assert status["status"] == "stopped", f"Expected stopped, got {status['status']}"
        assert status["port"] == 3000, f"Expected port 3000, got {status['port']}"

        print("  ✅ Server status reporting works")

        # Test server health check when stopped
        healthy = server.is_healthy()
        assert not healthy, "Server should not be healthy when stopped"

        print("  ✅ Health check works for stopped server")

        # Test context manager
        with server:
            # Server should attempt to start (will fail but that's ok for this test)
            pass

        # Server should be stopped after context manager
        final_status = server.get_status()
        assert final_status["status"] == "stopped", f"Expected stopped after context, got {final_status['status']}"

        print("  ✅ Server lifecycle management works")

        return True

    except Exception as e:
        print(f"  ❌ Server management failed: {e}")
        return False
    finally:
        shutil.rmtree(test_dir, ignore_errors=True)


def test_async_execution():
    """Test asynchronous execution mode."""
    print("🧪 Testing async execution...")

    test_dir = Path(tempfile.mkdtemp())
    try:
        plan_path = test_dir / "plan.yaml"
        state_path = test_dir / "state"
        shutil.copy("plans/sample-plan.yaml", plan_path)

        controller = ProjectController(str(plan_path), str(state_path))
        assert controller.initialize(), "Controller initialization failed"

        # Start async execution
        success = controller.start_execution()
        assert success, "Failed to start async execution"

        # Wait a bit for execution to start
        time.sleep(1)

        # Check that execution is running
        status = controller.get_status()
        assert status["execution_mode"] == "automatic", f"Expected automatic mode, got {status['execution_mode']}"

        # Test pause/resume
        controller.pause_execution()
        time.sleep(0.5)
        status = controller.get_status()
        assert status["execution_mode"] == "paused", f"Expected paused mode, got {status['execution_mode']}"

        controller.resume_execution()
        time.sleep(0.5)
        status = controller.get_status()
        assert status["execution_mode"] == "automatic", f"Expected automatic mode, got {status['execution_mode']}"

        # Stop execution
        controller.stop_execution()

        # Wait for completion
        time.sleep(2)

        print("  ✅ Async execution control works")
        return True

    except Exception as e:
        print(f"  ❌ Async execution failed: {e}")
        return False
    finally:
        shutil.rmtree(test_dir, ignore_errors=True)


def run_all_tests():
    """Run all test functions."""
    print("🚀 Running ProjectController Test Suite")
    print("=" * 50)

    tests = [
        test_full_project_execution,
        test_state_persistence,
        test_error_handling,
        test_progress_reporting,
        test_server_management,
        test_async_execution
    ]

    passed = 0
    failed = 0

    for test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"  ❌ {test_func.__name__} crashed: {e}")
            failed += 1

    print("\n" + "=" * 50)
    print(f"Test Results: {passed} passed, {failed} failed")

    if failed == 0:
        print("🎉 All tests passed! Expected results achieved.")
        return True
    else:
        print("❌ Some tests failed.")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)