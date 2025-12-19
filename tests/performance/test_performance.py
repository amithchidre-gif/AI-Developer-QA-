"""
Performance tests for the AI Project Controller system.

Tests performance characteristics of core components including state management,
dependency resolution, task execution, and overall system throughput.
"""

import time
import cProfile
import pstats
import io
from pathlib import Path
import pytest

from controller.state import StateManager
from controller.dependencies import DependencyResolver
from controller.executor import TaskExecutor
from controller.main import ProjectController


class PerformanceTestBase:
    """Base class for performance tests with timing utilities."""

    def time_operation(self, operation, *args, **kwargs) -> float:
        """Time an operation and return elapsed time in milliseconds."""
        start = time.perf_counter()
        result = operation(*args, **kwargs)
        end = time.perf_counter()
        return (end - start) * 1000  # Convert to milliseconds

    def assert_performance(self, elapsed_ms: float, max_ms: float, operation_name: str):
        """Assert that an operation meets performance requirements."""
        assert elapsed_ms < max_ms, (
            f"{operation_name} took {elapsed_ms:.2f}ms, "
            f"exceeding limit of {max_ms}ms"
        )


class TestStatePerformance(PerformanceTestBase):
    """Performance tests for state file operations."""

    def test_state_save_performance(self, sample_project_state, state_manager):
        """Test state save performance."""
        # Create initial state file so backup will be created
        state_manager.save_state(sample_project_state, "project.json")

        # Warm up (this should create a backup)
        state_manager.save_state(sample_project_state, "project.json")

        # Measure performance
        elapsed = self.time_operation(state_manager.save_state, sample_project_state, "project.json")
        self.assert_performance(elapsed, 100, "State save")

        # Verify state file exists
        state_file = state_manager.state_dir / "project.json"
        assert state_file.exists()

    def test_state_load_performance(self, sample_project_state, state_manager):
        """Test state load performance."""
        # Save state first
        state_manager.save_state(sample_project_state, "project.json")

        # Warm up
        state_manager.load_state("project.json")

        # Measure performance
        elapsed = self.time_operation(state_manager.load_state, "project.json")
        self.assert_performance(elapsed, 100, "State load")

        # Verify loaded state
        loaded_state = state_manager.load_state("project.json")
        assert loaded_state.project_id == sample_project_state.project_id


class TestDependencyResolutionPerformance(PerformanceTestBase):
    """Performance tests for dependency resolution."""

    def test_dependency_resolution_performance(self, dependency_resolver):
        """Test dependency resolution performance."""
        # Get tasks from first phase
        first_phase = dependency_resolver.project_plan.phases[0]
        tasks = first_phase.tasks

        # Warm up
        dependency_resolver.get_execution_order(tasks)

        # Measure performance
        elapsed = self.time_operation(dependency_resolver.get_execution_order, tasks)
        self.assert_performance(elapsed, 500, "Dependency resolution")

        # Verify correctness
        order = dependency_resolver.get_execution_order(tasks)
        assert len(order) > 0

    def test_task_dependency_validation_performance(self, dependency_resolver, sample_project_state):
        """Test task dependency validation performance."""
        # Get first task from first phase
        first_phase = dependency_resolver.project_plan.phases[0]
        first_task = first_phase.tasks[0]

        # Warm up
        dependency_resolver.can_execute_task(first_task, first_phase, sample_project_state)

        # Measure performance
        elapsed = self.time_operation(
            dependency_resolver.can_execute_task, first_task, first_phase, sample_project_state
        )
        self.assert_performance(elapsed, 10, "Task dependency validation")


class TestExecutionPerformance(PerformanceTestBase):
    """Performance tests for task execution and test running."""

    @pytest.mark.skip(reason="Requires mocking subprocess calls")
    def test_task_execution_throughput(self, task_executor, temp_dir):
        """Test task execution throughput with mocked external calls."""
        # This test requires complex mocking, skip for now
        pass

    @pytest.mark.skip(reason="Requires test execution setup")
    def test_test_execution_performance(self):
        """Test execution performance with test suites."""
        # This test requires actual test execution setup, skip for now
        pass

    def test_browser_reuse_optimization(self):
        """Test that browser reuse reduces setup time."""
        # Placeholder for future browser reuse implementation
        pass


class TestSystemProfiling(PerformanceTestBase):
    """System profiling tests to identify performance hotspots."""

    def test_profile_state_operations(self, sample_project_state, state_manager):
        """Profile state save/load operations to identify hotspots."""
        # Profile save operation
        profiler = cProfile.Profile()
        profiler.enable()
        state_manager.save_state(sample_project_state, "project.json")
        profiler.disable()

        # Get profiling stats
        stats = pstats.Stats(profiler)
        stats.sort_stats('cumulative')

        # Convert to string for analysis
        string_io = io.StringIO()
        # Use print_stats without stream parameter, then capture from stdout
        import sys
        from contextlib import redirect_stdout
        with redirect_stdout(string_io):
            stats.print_stats(10)
        profile_output = string_io.getvalue()

        # Basic assertions - should complete without errors
        assert len(profile_output) > 0
        assert "function calls" in profile_output

        print("State Save Profile (first 500 chars):")
        print(profile_output[:500])

    def test_profile_dependency_resolution(self, dependency_resolver):
        """Profile dependency resolution to identify bottlenecks."""
        first_phase = dependency_resolver.project_plan.phases[0]
        tasks = first_phase.tasks

        profiler = cProfile.Profile()
        profiler.enable()
        order = dependency_resolver.get_execution_order(tasks)
        profiler.disable()

        stats = pstats.Stats(profiler)
        stats.sort_stats('cumulative')

        string_io = io.StringIO()
        import sys
        from contextlib import redirect_stdout
        with redirect_stdout(string_io):
            stats.print_stats(10)
        profile_output = string_io.getvalue()

        assert len(order) > 0
        assert len(profile_output) > 0
        assert "function calls" in profile_output

        print("Dependency Resolution Profile (first 500 chars):")
        print(profile_output[:500])

    def test_memory_usage_during_operations(self, sample_project_state, state_manager):
        """Test memory usage during operations."""
        import psutil
        import os

        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB

        # Perform operations
        for i in range(5):
            state_manager.save_state(sample_project_state, "project.json")
            loaded = state_manager.load_state("project.json")

        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_delta = final_memory - initial_memory

        # Memory usage should not grow excessively
        assert memory_delta < 10, f"Memory usage increased by {memory_delta:.1f}MB, limit is 10MB"

        print(f"Memory usage: {initial_memory:.1f}MB -> {final_memory:.1f}MB (Δ{memory_delta:.1f}MB)")


class TestOptimizationOpportunities:
    """Tests for potential optimization implementations."""

    def test_cached_dependency_resolution(self, dependency_resolver):
        """Test caching of dependency resolution results."""
        first_phase = dependency_resolver.project_plan.phases[0]
        tasks = first_phase.tasks

        # First call - should compute
        start1 = time.perf_counter()
        order1 = dependency_resolver.get_execution_order(tasks)
        end1 = time.perf_counter()

        # Second call - could be cached (if implemented)
        start2 = time.perf_counter()
        order2 = dependency_resolver.get_execution_order(tasks)
        end2 = time.perf_counter()

        time1 = (end1 - start1) * 1000
        time2 = (end2 - start2) * 1000

        # Results should be identical
        assert order1 == order2

        # Second call should be faster (if caching implemented)
        # For now, just ensure both are reasonable
        assert time1 < 100
        assert time2 < 100

        print(f"Dependency resolution: {time1:.2f}ms -> {time2:.2f}ms")

    def test_batch_state_updates(self, sample_project_state, state_manager):
        """Test batching multiple state updates for efficiency."""
        # Measure individual updates
        individual_times = []
        for i in range(3):
            start = time.perf_counter()
            # Modify state slightly
            sample_project_state.phases[list(sample_project_state.phases.keys())[0]].status = (
                sample_project_state.phases[list(sample_project_state.phases.keys())[0]].status
            )
            state_manager.save_state(sample_project_state, "project.json")
            end = time.perf_counter()

            individual_times.append((end - start) * 1000)

        # Average time should be reasonable
        avg_individual = sum(individual_times) / len(individual_times)
        assert avg_individual < 50

        print(f"Average save time: {avg_individual:.2f}ms")