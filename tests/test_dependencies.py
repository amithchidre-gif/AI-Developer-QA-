"""
Unit tests for dependency resolution system.
"""

import pytest
from controller.dependencies import DependencyResolver
from controller.types import TaskStatus, PhaseStatus, TaskState, PhaseState
from controller.schema import Task, Phase, Agent, Model, Complexity, CompletionCriteria


class TestDependencyResolverInitialization:
    """Test DependencyResolver initialization."""

    def test_initialization(self, sample_project_plan):
        """Test creating a dependency resolver."""
        resolver = DependencyResolver(sample_project_plan)

        assert resolver.project_plan == sample_project_plan
        assert resolver._phase_order == {"setup": 0, "development": 1, "testing": 2}


class TestTaskExecutionChecks:
    """Test task execution eligibility checks."""

    def test_can_execute_task_no_dependencies(self, dependency_resolver, sample_project_state):
        """Test task with no dependencies can execute."""
        phase = next(p for p in dependency_resolver.project_plan.phases if p.id == "setup")
        task = next(t for t in phase.tasks if t.id == "setup-project")

        can_execute = dependency_resolver.can_execute_task(task, phase, sample_project_state)
        assert can_execute is True

    def test_can_execute_task_with_satisfied_dependencies(self, dependency_resolver, sample_project_state, state_manager):
        """Test task with satisfied dependencies can execute."""
        phase = next(p for p in dependency_resolver.project_plan.phases if p.id == "development")
        task = next(t for t in phase.tasks if t.id == "implement-api")

        # Mark dependency as completed
        sample_project_state = state_manager.update_task_status(
            "setup", "setup-project", TaskStatus.DONE, sample_project_state
        )

        can_execute = dependency_resolver.can_execute_task(task, phase, sample_project_state)
        assert can_execute is True

    def test_can_execute_task_with_unsatisfied_dependencies(self, dependency_resolver, sample_project_state):
        """Test task with unsatisfied dependencies cannot execute."""
        phase = next(p for p in dependency_resolver.project_plan.phases if p.id == "development")
        task = next(t for t in phase.tasks if t.id == "implement-api")

        # Dependency is still pending
        can_execute = dependency_resolver.can_execute_task(task, phase, sample_project_state)
        assert can_execute is False

    def test_can_execute_task_cross_phase_dependency(self, dependency_resolver, sample_project_state, state_manager):
        """Test task with cross-phase dependency."""
        # Create a task that depends on a task from another phase
        dev_phase = next(p for p in dependency_resolver.project_plan.phases if p.id == "development")
        test_phase = next(p for p in dependency_resolver.project_plan.phases if p.id == "testing")

        # Add a cross-phase dependency to an existing task
        test_task = test_phase.tasks[0]
        original_deps = test_task.depends_on.copy()
        test_task.depends_on = ["implement-api"]  # Depends on task from development phase

        try:
            # Development phase not completed
            can_execute = dependency_resolver.can_execute_task(test_task, test_phase, sample_project_state)
            assert can_execute is False

            # Mark development phase as completed
            sample_project_state = state_manager.update_phase_status(
                "development", PhaseStatus.DONE, sample_project_state
            )

            can_execute = dependency_resolver.can_execute_task(test_task, test_phase, sample_project_state)
            assert can_execute is True

        finally:
            # Restore original dependencies
            test_task.depends_on = original_deps


class TestPhaseExecutionChecks:
    """Test phase execution eligibility checks."""

    def test_can_execute_phase_no_dependencies(self, dependency_resolver, sample_project_state):
        """Test phase with no dependencies can execute."""
        phase = next(p for p in dependency_resolver.project_plan.phases if p.id == "setup")

        can_execute = dependency_resolver.can_execute_phase(phase, sample_project_state)
        assert can_execute is True

    def test_can_execute_phase_with_satisfied_dependencies(self, dependency_resolver, sample_project_state, state_manager):
        """Test phase with satisfied dependencies can execute."""
        phase = next(p for p in dependency_resolver.project_plan.phases if p.id == "development")

        # Mark dependency phase as completed
        sample_project_state = state_manager.update_phase_status(
            "setup", PhaseStatus.DONE, sample_project_state
        )

        can_execute = dependency_resolver.can_execute_phase(phase, sample_project_state)
        assert can_execute is True

    def test_can_execute_phase_with_unsatisfied_dependencies(self, dependency_resolver, sample_project_state):
        """Test phase with unsatisfied dependencies cannot execute."""
        phase = next(p for p in dependency_resolver.project_plan.phases if p.id == "development")

        can_execute = dependency_resolver.can_execute_phase(phase, sample_project_state)
        assert can_execute is False


class TestExecutableTasks:
    """Test getting lists of executable tasks."""

    def test_get_executable_tasks_none_pending(self, dependency_resolver, sample_project_state, state_manager):
        """Test getting executable tasks when none are pending."""
        phase = next(p for p in dependency_resolver.project_plan.phases if p.id == "setup")

        # Mark all tasks as completed
        for task in phase.tasks:
            sample_project_state = state_manager.update_task_status(
                phase.id, task.id, TaskStatus.DONE, sample_project_state
            )

        executable = dependency_resolver.get_executable_tasks(phase, sample_project_state)
        assert executable == []

    def test_get_executable_tasks_with_blocked_tasks(self, dependency_resolver, sample_project_state):
        """Test getting executable tasks when some are blocked."""
        phase = next(p for p in dependency_resolver.project_plan.phases if p.id == "development")

        executable = dependency_resolver.get_executable_tasks(phase, sample_project_state)
        assert len(executable) == 0  # All blocked due to phase dependencies

    def test_get_executable_tasks_mixed_state(self, dependency_resolver, sample_project_state, state_manager):
        """Test getting executable tasks in mixed state."""
        phase = next(p for p in dependency_resolver.project_plan.phases if p.id == "setup")

        # Mark setup phase as in progress and one task as done
        sample_project_state = state_manager.update_phase_status(
            "setup", PhaseStatus.IN_PROGRESS, sample_project_state
        )
        sample_project_state = state_manager.update_task_status(
            "setup", "setup-project", TaskStatus.DONE, sample_project_state
        )

        executable = dependency_resolver.get_executable_tasks(phase, sample_project_state)
        assert len(executable) == 0  # No more tasks to execute in this phase

    def test_get_blocked_tasks(self, dependency_resolver, sample_project_state):
        """Test getting blocked tasks."""
        phase = next(p for p in dependency_resolver.project_plan.phases if p.id == "development")

        blocked = dependency_resolver.get_blocked_tasks(phase, sample_project_state)
        assert len(blocked) == len(phase.tasks)  # All tasks blocked

        # Mark dependency satisfied
        sample_project_state.phases["setup"].status = PhaseStatus.DONE

        blocked = dependency_resolver.get_blocked_tasks(phase, sample_project_state)
        assert len(blocked) == 0  # No longer blocked


class TestDependencyValidation:
    """Test dependency validation functionality."""

    def test_validate_dependencies_valid_plan(self, dependency_resolver):
        """Test validating a valid project plan."""
        errors = dependency_resolver.validate_dependencies()
        assert errors == []

    def test_validate_dependencies_invalid_phase_deps(self, dependency_resolver):
        """Test validating plan with invalid phase dependencies."""
        # Temporarily modify a phase to have invalid dependency
        phase = dependency_resolver.project_plan.phases[1]  # development phase
        original_deps = phase.depends_on.copy()
        phase.depends_on = ["nonexistent-phase"]

        try:
            errors = dependency_resolver.validate_dependencies()
            assert len(errors) > 0
            assert any("unknown phase" in error.lower() for error in errors)
        finally:
            phase.depends_on = original_deps

    def test_validate_dependencies_circular_phase_deps(self, dependency_resolver):
        """Test detecting circular phase dependencies."""
        # Create circular dependency: setup -> development -> setup
        dev_phase = next(p for p in dependency_resolver.project_plan.phases if p.id == "development")
        original_deps = dev_phase.depends_on.copy()
        dev_phase.depends_on = ["setup", "testing"]  # testing depends on development

        test_phase = next(p for p in dependency_resolver.project_plan.phases if p.id == "testing")
        test_original_deps = test_phase.depends_on.copy()
        test_phase.depends_on = ["development"]

        setup_phase = next(p for p in dependency_resolver.project_plan.phases if p.id == "setup")
        setup_original_deps = setup_phase.depends_on.copy()
        setup_phase.depends_on = ["testing"]  # Creates cycle

        try:
            errors = dependency_resolver.validate_dependencies()
            assert len(errors) > 0
            assert any("circular" in error.lower() for error in errors)
        finally:
            dev_phase.depends_on = original_deps
            test_phase.depends_on = test_original_deps
            setup_phase.depends_on = setup_original_deps

    def test_validate_dependencies_invalid_task_deps(self, dependency_resolver):
        """Test validating plan with invalid task dependencies."""
        phase = dependency_resolver.project_plan.phases[0]
        task = phase.tasks[0]
        original_deps = task.depends_on.copy()
        task.depends_on = ["nonexistent-task"]

        try:
            errors = dependency_resolver.validate_dependencies()
            assert len(errors) > 0
            assert any("unknown task" in error.lower() for error in errors)
        finally:
            task.depends_on = original_deps

    def test_validate_dependencies_cross_phase_task_deps(self, dependency_resolver):
        """Test validating cross-phase task dependencies."""
        # Add a task in testing phase that depends on a task from setup phase
        test_phase = next(p for p in dependency_resolver.project_plan.phases if p.id == "testing")
        task = test_phase.tasks[0]
        original_deps = task.depends_on.copy()
        task.depends_on = ["setup-project"]  # From setup phase

        try:
            errors = dependency_resolver.validate_dependencies()
            # This should be valid since setup comes before testing
            assert len(errors) == 0
        finally:
            task.depends_on = original_deps

    def test_validate_dependencies_reverse_cross_phase_task_deps(self, dependency_resolver):
        """Test validating invalid cross-phase task dependencies (reverse order)."""
        # Add a task in setup phase that depends on a task from testing phase
        setup_phase = next(p for p in dependency_resolver.project_plan.phases if p.id == "setup")
        task = setup_phase.tasks[0]
        original_deps = task.depends_on.copy()
        task.depends_on = ["integration-tests"]  # From testing phase

        try:
            errors = dependency_resolver.validate_dependencies()
            assert len(errors) > 0
            assert any("later phase" in error.lower() for error in errors)
        finally:
            task.depends_on = original_deps


class TestExecutionGraph:
    """Test execution graph building and analysis."""

    def test_build_execution_graph(self, dependency_resolver):
        """Test building execution graph."""
        graph = dependency_resolver.build_execution_graph()

        assert "topological_order" in graph
        assert "execution_levels" in graph
        assert "parallel_groups" in graph
        assert "critical_path" in graph
        assert "graph" in graph

        # Check that all tasks are in the topological order
        topo_order = graph["topological_order"]
        assert len(topo_order) > 0

        # Check execution levels
        levels = graph["execution_levels"]
        assert isinstance(levels, dict)

    def test_topological_sort(self, dependency_resolver):
        """Test topological sorting of tasks."""
        graph = dependency_resolver._build_task_graph(dependency_resolver.project_plan)
        topo_order, levels = dependency_resolver._topological_sort(graph)

        assert len(topo_order) == len(graph)
        assert isinstance(levels, dict)

        # Verify no cycles (would raise ValueError if cycles exist)
        # and that dependencies are respected

    def test_identify_parallel_groups(self, dependency_resolver):
        """Test identifying parallel execution groups."""
        levels = {0: ["task1", "task2"], 1: ["task3"], 2: ["task4", "task5"]}
        parallel_groups = dependency_resolver._identify_parallel_groups(levels)

        assert len(parallel_groups) == 3
        assert parallel_groups[0] == ["task1", "task2"]
        assert parallel_groups[1] == ["task3"]
        assert parallel_groups[2] == ["task4", "task5"]

    def test_critical_path_calculation(self, dependency_resolver):
        """Test critical path calculation."""
        graph = dependency_resolver._build_task_graph(dependency_resolver.project_plan)
        topo_order, _ = dependency_resolver._topological_sort(graph)
        critical_path = dependency_resolver._calculate_critical_path(graph, topo_order)

        assert isinstance(critical_path, list)
        assert len(critical_path) > 0


class TestTaskOrdering:
    """Test task execution ordering."""

    def test_get_execution_order_simple(self, dependency_resolver):
        """Test getting execution order for simple task list."""
        tasks = [
            Task(id="task1", name="Task 1", description="First task",
                 assigned_agent=Agent.copilot, assigned_model=Model.grok_fast,
                 depends_on=[], acceptance_criteria=[], files_to_create=[],
                 estimated_complexity=Complexity.low),
            Task(id="task2", name="Task 2", description="Second task",
                 assigned_agent=Agent.copilot, assigned_model=Model.grok_fast,
                 depends_on=["task1"], acceptance_criteria=[], files_to_create=[],
                 estimated_complexity=Complexity.low),
            Task(id="task3", name="Task 3", description="Third task",
                 assigned_agent=Agent.copilot, assigned_model=Model.grok_fast,
                 depends_on=["task2"], acceptance_criteria=[], files_to_create=[],
                 estimated_complexity=Complexity.low)
        ]

        ordered = dependency_resolver.get_execution_order(tasks)
        task_ids = [t.id for t in ordered]

        assert task_ids == ["task1", "task2", "task3"]

    def test_get_execution_order_complex(self, dependency_resolver):
        """Test getting execution order for complex dependencies."""
        tasks = [
            Task(id="task1", name="Task 1", description="First task",
                 assigned_agent=Agent.copilot, assigned_model=Model.grok_fast,
                 depends_on=[], acceptance_criteria=[], files_to_create=[],
                 estimated_complexity=Complexity.low),
            Task(id="task2", name="Task 2", description="Second task",
                 assigned_agent=Agent.copilot, assigned_model=Model.grok_fast,
                 depends_on=["task1"], acceptance_criteria=[], files_to_create=[],
                 estimated_complexity=Complexity.low),
            Task(id="task3", name="Task 3", description="Third task",
                 assigned_agent=Agent.copilot, assigned_model=Model.grok_fast,
                 depends_on=["task1"], acceptance_criteria=[], files_to_create=[],
                 estimated_complexity=Complexity.low),
            Task(id="task4", name="Task 4", description="Fourth task",
                 assigned_agent=Agent.copilot, assigned_model=Model.grok_fast,
                 depends_on=["task2", "task3"], acceptance_criteria=[], files_to_create=[],
                 estimated_complexity=Complexity.low)
        ]

        ordered = dependency_resolver.get_execution_order(tasks)
        task_ids = [t.id for t in ordered]

        # task1 should be first
        assert task_ids[0] == "task1"
        # task4 should be last
        assert task_ids[-1] == "task4"
        # task2 and task3 should come before task4
        task2_idx = task_ids.index("task2")
        task3_idx = task_ids.index("task3")
        task4_idx = task_ids.index("task4")
        assert task2_idx < task4_idx
        assert task3_idx < task4_idx

    def test_get_execution_order_with_cycles(self, dependency_resolver):
        """Test execution order with circular dependencies."""
        tasks = [
            Task(id="task1", name="Task 1", description="First task",
                 assigned_agent=Agent.copilot, assigned_model=Model.grok_fast,
                 depends_on=["task3"], acceptance_criteria=[], files_to_create=[],
                 estimated_complexity=Complexity.low),
            Task(id="task2", name="Task 2", description="Second task",
                 assigned_agent=Agent.copilot, assigned_model=Model.grok_fast,
                 depends_on=["task1"], acceptance_criteria=[], files_to_create=[],
                 estimated_complexity=Complexity.low),
            Task(id="task3", name="Task 3", description="Third task",
                 assigned_agent=Agent.copilot, assigned_model=Model.grok_fast,
                 depends_on=["task2"], acceptance_criteria=[], files_to_create=[],
                 estimated_complexity=Complexity.low)
        ]

        # Should handle cycles gracefully (though this would be detected in validation)
        ordered = dependency_resolver.get_execution_order(tasks)
        assert len(ordered) == 3
        # All tasks should be included
        task_ids = [t.id for t in ordered]
        assert set(task_ids) == {"task1", "task2", "task3"}


class TestCycleDetection:
    """Test circular dependency detection."""

    def test_detect_cycles_no_cycles(self, dependency_resolver):
        """Test cycle detection with no cycles."""
        graph = {"A": ["B"], "B": ["C"], "C": []}
        cycles = dependency_resolver._find_cycles(graph)
        assert cycles == []

    def test_detect_cycles_simple_cycle(self, dependency_resolver):
        """Test cycle detection with simple cycle."""
        graph = {"A": ["B"], "B": ["C"], "C": ["A"]}
        cycles = dependency_resolver._find_cycles(graph)
        assert len(cycles) > 0
        # Should find the cycle A -> B -> C -> A
        assert any("A" in cycle and "B" in cycle and "C" in cycle for cycle in cycles)

    def test_detect_cycles_multiple_cycles(self, dependency_resolver):
        """Test cycle detection with multiple cycles."""
        graph = {
            "A": ["B"], "B": ["A"],  # Cycle 1: A -> B -> A
            "C": ["D"], "D": ["C"]   # Cycle 2: C -> D -> C
        }
        cycles = dependency_resolver._find_cycles(graph)
        assert len(cycles) >= 2


class TestTaskPhaseMapping:
    """Test task to phase mapping."""

    def test_find_task_phase_existing_task(self, dependency_resolver):
        """Test finding phase for existing task."""
        phase_id = dependency_resolver._find_task_phase("setup-project")
        assert phase_id == "setup"

    def test_find_task_phase_nonexistent_task(self, dependency_resolver):
        """Test finding phase for non-existent task."""
        phase_id = dependency_resolver._find_task_phase("nonexistent-task")
        assert phase_id is None


class TestLargeProjectHandling:
    """Test handling of large projects."""

    def test_large_project_dependencies(self, large_project_plan):
        """Test dependency resolution with large project."""
        resolver = DependencyResolver(large_project_plan)

        # Should handle large number of tasks without issues
        graph = resolver.build_execution_graph()
        assert len(graph["topological_order"]) > 0

        # Validate dependencies
        errors = resolver.validate_dependencies()
        assert isinstance(errors, list)  # Should not crash


class TestEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_empty_task_list_execution_order(self, dependency_resolver):
        """Test execution order with empty task list."""
        ordered = dependency_resolver.get_execution_order([])
        assert ordered == []

    def test_single_task_execution_order(self, dependency_resolver):
        """Test execution order with single task."""
        task = Task(id="single", name="Single Task", description="Only task",
                   assigned_agent=Agent.copilot, assigned_model=Model.grok_fast,
                   depends_on=[], acceptance_criteria=[], files_to_create=[],
                   estimated_complexity=Complexity.low)

        ordered = dependency_resolver.get_execution_order([task])
        assert len(ordered) == 1
        assert ordered[0].id == "single"

    def test_task_with_self_dependency(self, dependency_resolver):
        """Test task that depends on itself."""
        task = Task(id="self", name="Self Task", description="Self-referencing",
                   assigned_agent=Agent.copilot, assigned_model=Model.grok_fast,
                   depends_on=["self"], acceptance_criteria=[], files_to_create=[],
                   estimated_complexity=Complexity.low)

        # This would be caught in validation, but test the execution order logic
        ordered = dependency_resolver.get_execution_order([task])
        assert len(ordered) == 1

    def test_cross_phase_dependency_validation(self, dependency_resolver):
        """Test complex cross-phase dependency scenarios."""
        # Create a more complex scenario with cross-phase dependencies
        plan = dependency_resolver.project_plan

        # Add cross-phase dependency
        test_phase = next(p for p in plan.phases if p.id == "testing")
        test_task = test_phase.tasks[0]
        test_task.depends_on = ["implement-api"]  # Depends on dev phase task

        try:
            errors = dependency_resolver.validate_dependencies()
            # Should be valid since development comes before testing
            phase_errors = [e for e in errors if "later phase" in e]
            assert len(phase_errors) == 0
        finally:
            test_task.depends_on = []  # Reset
