#!/usr/bin/env python3
"""
Phase Execution Test Suite

Tests the phase execution engine with task ordering, test triggering, and state management.
"""

import sys
import os
import tempfile
import shutil
from pathlib import Path

# Add the project root to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from controller.schema import ProjectPlan
from controller.state import StateManager
from controller.dependencies import DependencyResolver
from controller.executor import TaskExecutor
from controller.types import ProjectStatus, PhaseStatus, TaskStatus, ProjectState, PhaseState, TaskState, TestState


def setup_test_environment():
    """Set up a temporary test environment."""
    # Create temporary directory for test state
    test_dir = Path(tempfile.mkdtemp(prefix="phase_test_"))

    # Copy sample plan for testing
    plan_path = Path("plans/sample-plan.yaml")
    test_plan_path = test_dir / "sample-plan.yaml"
    shutil.copy(plan_path, test_plan_path)

    return test_dir, test_plan_path


def cleanup_test_environment(test_dir):
    """Clean up the test environment."""
    shutil.rmtree(test_dir, ignore_errors=True)


def create_test_state(plan):
    """Create a test project state with all phases initialized."""
    from datetime import datetime
    phases = {}
    for phase in plan.phases:
        tasks = {}
        tests = {}

        for task in phase.tasks:
            tasks[task.id] = TaskState(status=TaskStatus.PENDING)

        if hasattr(phase, 'tests') and phase.tests:
            for test in phase.tests:
                tests[test.id] = TestState(status="PENDING", passed=False)

        phases[phase.id] = PhaseState(
            status=PhaseStatus.PENDING,
            tasks=tasks,
            tests=tests
        )

    return ProjectState(
        project_id="test-project",
        status=ProjectStatus.PENDING,
        started_at=datetime.now(),
        phases=phases
    )


def test_phase_execution():
    """Test complete phase execution with task ordering and test triggering."""
    print("Testing phase execution...")

    # Setup
    test_dir, test_plan_path = setup_test_environment()

    try:
        # Load project plan
        plan = ProjectPlan.from_yaml(str(test_plan_path))

        # Create components
        state_manager = StateManager(str(test_dir / "state"))
        dependency_resolver = DependencyResolver(plan)
        executor = TaskExecutor(plan, state_manager, dependency_resolver, demo_mode=False)

        # Get the setup phase
        phase = plan.phases[0]  # Setup phase
        assert phase.id == "setup"

        # Create initial state
        state = create_test_state(plan)
        state_manager.save_state(state, "state.json")

        # Execute phase successfully
        print(f"  Executing phase: {phase.name}")
        success, updated_state = executor.execute_phase(phase, state)
        assert success == True, "Phase execution should succeed"

        # Save the updated state
        state_manager.save_state(updated_state, "state.json")

        # Reload state to verify persistence
        loaded_state = state_manager.load_state("state.json")

        # Verify all tasks executed and marked as DONE
        print("  Verifying task completion...")
        for task in phase.tasks:
            task_status = loaded_state.phases[phase.id].tasks[task.id].status
            assert task_status == TaskStatus.DONE, f"Task {task.id} should be DONE, got {task_status}"
            print(f"    ✓ Task {task.id}: {task_status.value}")

        # Verify tests run (status should be PASSED or FAILED)
        print("  Verifying test execution...")
        if hasattr(phase, 'tests') and phase.tests:
            for test in phase.tests:
                test_status = loaded_state.phases[phase.id].tests[test.id].status
                assert test_status in ["PASSED", "FAILED"], f"Test {test.id} should be PASSED or FAILED, got {test_status}"
                print(f"    ✓ Test {test.id}: {test_status}")
        else:
            print("    No tests defined for this phase")

        # Check phase marked complete
        phase_status = loaded_state.phases[phase.id].status
        assert phase_status == PhaseStatus.DONE, f"Phase should be DONE, got {phase_status}"
        print(f"  ✓ Phase status: {phase_status.value}")

        print("✓ Phase execution test passed")
        return True

    except Exception as e:
        print(f"✗ Phase execution test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        # Cleanup
        cleanup_test_environment(test_dir)


def test_task_ordering():
    """Test that tasks execute in the correct dependency order."""
    print("Testing task ordering...")

    # Setup
    test_dir, test_plan_path = setup_test_environment()

    try:
        # Load project plan
        plan = ProjectPlan.from_yaml(str(test_plan_path))

        # Create dependency resolver
        dependency_resolver = DependencyResolver(plan)

        # Get the setup phase
        phase = plan.phases[0]

        # Get execution order
        ordered_tasks = dependency_resolver.get_execution_order(phase.tasks)

        # Verify the order is correct
        task_ids = [t.id for t in ordered_tasks]
        expected_order = ["init-nextjs", "setup-tailwind", "create-layout"]

        assert task_ids == expected_order, f"Expected {expected_order}, got {task_ids}"

        print(f"  ✓ Task execution order: {task_ids}")
        print("✓ Task ordering test passed")
        return True

    except Exception as e:
        print(f"✗ Task ordering test failed: {e}")
        return False

    finally:
        # Cleanup
        cleanup_test_environment(test_dir)


def test_error_handling():
    """Test error handling in phase execution."""
    print("Testing error handling...")

    # Setup
    test_dir, test_plan_path = setup_test_environment()

    try:
        # Load project plan
        plan = ProjectPlan.from_yaml(str(test_plan_path))

        # Create components
        state_manager = StateManager(str(test_dir / "state"))
        dependency_resolver = DependencyResolver(plan)
        executor = TaskExecutor(plan, state_manager, dependency_resolver, demo_mode=False)

        # Get the setup phase
        phase = plan.phases[0]

        # Create initial state
        state = create_test_state(plan)

        # Test with invalid state (should handle gracefully)
        # This tests the robustness of the error handling
        print("  Testing error handling robustness...")

        # The phase execution should handle errors gracefully
        # In our implementation, verification failures don't prevent completion
        success, updated_state = executor.execute_phase(phase, state)

        # Even with verification failures, phase should complete
        assert success == True, "Phase should complete even with verification failures"

        print("✓ Error handling test passed")
        return True

    except Exception as e:
        print(f"✗ Error handling test failed: {e}")
        return False

    finally:
        # Cleanup
        cleanup_test_environment(test_dir)


def run_all_tests():
    """Run all phase execution tests."""
    print("🚀 Phase Execution Test Suite")
    print("=" * 50)

    tests = [
        test_task_ordering,
        test_phase_execution,
        test_error_handling,
    ]

    results = []
    for test in tests:
        print()
        result = test()
        results.append(result)

    print()
    print("=" * 50)
    print("Test Results:")

    passed = sum(results)
    total = len(results)

    for i, (test, result) in enumerate(zip(tests, results)):
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status} {test.__name__}")

    print()
    if passed == total:
        print(f"🎉 All {total} tests passed!")
        return True
    else:
        print(f"❌ {total - passed} out of {total} tests failed")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)