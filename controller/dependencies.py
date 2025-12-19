"""
Dependency resolution system for project tasks and phases.

Provides validation, execution ordering, and dependency analysis for project plans.
"""

from typing import Dict, List, Set, Optional, Any, Tuple
from collections import defaultdict, deque
import itertools

from .schema import ProjectPlan, Phase, Task
from .types import ProjectState, TaskStatus, TaskState, PhaseState, PhaseStatus


class DependencyResolver:
    """
    Resolves and validates dependencies between tasks and phases.

    Provides methods to determine execution order, validate dependency graphs,
    and identify parallel execution opportunities.
    """

    def __init__(self, project_plan: ProjectPlan):
        """
        Initialize the dependency resolver.

        Args:
            project_plan: The project plan to analyze
        """
        self.project_plan = project_plan
        self._phase_order = {phase.id: i for i, phase in enumerate(project_plan.phases)}

    def can_execute_task(self, task: Task, phase: Phase, state: ProjectState) -> bool:
        """
        Check if a task can be executed based on its dependencies.

        Args:
            task: The task to check
            phase: The phase containing the task
            state: Current project state

        Returns:
            bool: True if the task can be executed
        """
        # Check if all dependencies are completed
        for dep_id in task.depends_on:
            # First check if dependency is in the same phase
            if dep_id in [t.id for t in phase.tasks]:
                dep_status = state.phases[phase.id].tasks.get(dep_id, TaskState(status=TaskStatus.PENDING)).status
                if dep_status != TaskStatus.DONE:
                    return False
            else:
                # Cross-phase dependency - check if the dependency phase is completed
                dep_phase_id = self._find_task_phase(dep_id)
                if dep_phase_id and dep_phase_id != phase.id:
                    dep_phase_status = state.phases.get(dep_phase_id, PhaseState(status=PhaseStatus.PENDING)).status
                    if dep_phase_status != PhaseStatus.DONE:
                        return False
                else:
                    # Dependency not found
                    return False

        return True

    def can_execute_phase(self, phase: Phase, state: ProjectState) -> bool:
        """
        Check if a phase can be executed based on its dependencies.

        Args:
            phase: The phase to check
            state: Current project state

        Returns:
            bool: True if the phase can be executed
        """
        # Check if all dependent phases are completed
        for dep_phase_id in phase.depends_on:
            dep_status = state.phases.get(dep_phase_id, PhaseState(status=PhaseStatus.PENDING)).status
            if dep_status != PhaseStatus.DONE:
                return False

        return True

    def get_executable_tasks(self, phase: Phase, state: ProjectState) -> List[Task]:
        """
        Get all tasks in a phase that can currently be executed.

        Args:
            phase: The phase to check
            state: Current project state

        Returns:
            List[Task]: Tasks that can be executed
        """
        executable = []
        for task in phase.tasks:
            if (state.phases[phase.id].tasks.get(task.id, TaskState(status=TaskStatus.PENDING)).status == TaskStatus.PENDING
                and self.can_execute_task(task, phase, state)):
                executable.append(task)
        return executable

    def get_blocked_tasks(self, phase: Phase, state: ProjectState) -> List[Task]:
        """
        Get all tasks in a phase that are blocked by dependencies.

        Args:
            phase: The phase to check
            state: Current project state

        Returns:
            List[Task]: Tasks that are blocked
        """
        blocked = []
        for task in phase.tasks:
            if (state.phases[phase.id].tasks.get(task.id, TaskState(status=TaskStatus.PENDING)).status == TaskStatus.PENDING
                and not self.can_execute_task(task, phase, state)):
                blocked.append(task)
        return blocked

    def validate_dependencies(self, project_plan: Optional[ProjectPlan] = None) -> List[str]:
        """
        Validate all dependencies in the project plan.

        Args:
            project_plan: Plan to validate (uses self.project_plan if None)

        Returns:
            List[str]: List of validation errors
        """
        if project_plan is None:
            project_plan = self.project_plan

        errors = []

        # Validate phase dependencies
        phase_errors = self._validate_phase_dependencies(project_plan)
        errors.extend(phase_errors)

        # Validate task dependencies within each phase
        for phase in project_plan.phases:
            task_errors = self._validate_task_dependencies(phase, project_plan)
            errors.extend(task_errors)

        # Check for circular dependencies
        circular_errors = self._detect_circular_dependencies(project_plan)
        errors.extend(circular_errors)

        return errors

    def build_execution_graph(self, project_plan: Optional[ProjectPlan] = None) -> Dict[str, Any]:
        """
        Build an execution graph with topological ordering and parallel opportunities.

        Args:
            project_plan: Plan to analyze (uses self.project_plan if None)

        Returns:
            Dict: Execution graph with topological order, levels, and critical path
        """
        if project_plan is None:
            project_plan = self.project_plan

        # Build task dependency graph
        graph = self._build_task_graph(project_plan)

        # Perform topological sort
        topo_order, levels = self._topological_sort(graph)

        # Calculate critical path
        critical_path = self._calculate_critical_path(graph, topo_order)

        return {
            'topological_order': topo_order,
            'execution_levels': levels,
            'parallel_groups': self._identify_parallel_groups(levels),
            'critical_path': critical_path,
            'graph': graph
        }

    def _validate_phase_dependencies(self, project_plan: ProjectPlan) -> List[str]:
        """Validate phase-level dependencies."""
        errors = []
        phase_ids = {p.id for p in project_plan.phases}

        for phase in project_plan.phases:
            for dep in phase.depends_on:
                if dep not in phase_ids:
                    errors.append(f"Phase '{phase.id}' depends on unknown phase '{dep}'")
                elif dep == phase.id:
                    errors.append(f"Phase '{phase.id}' cannot depend on itself")
                elif self._phase_order.get(dep, 0) >= self._phase_order.get(phase.id, 0):
                    errors.append(f"Phase '{phase.id}' depends on later phase '{dep}'")

        return errors

    def _validate_task_dependencies(self, phase: Phase, project_plan: ProjectPlan) -> List[str]:
        """Validate task dependencies within a phase."""
        errors = []
        task_ids = {t.id for t in phase.tasks}
        all_task_ids = {f"{p.id}.{t.id}" for p in project_plan.phases for t in p.tasks}

        for task in phase.tasks:
            for dep in task.depends_on:
                if dep == task.id:
                    errors.append(f"Task '{phase.id}.{task.id}' cannot depend on itself")
                    continue

                # Check if dependency is in same phase
                if dep in task_ids:
                    continue

                # Check if dependency is in a prior phase
                dep_phase_id = self._find_task_phase(dep)
                if dep_phase_id:
                    if dep_phase_id == phase.id:
                        continue  # Same phase, already checked
                    elif self._phase_order.get(dep_phase_id, 0) < self._phase_order.get(phase.id, 0):
                        continue  # Prior phase
                    else:
                        errors.append(f"Task '{phase.id}.{task.id}' depends on task '{dep}' from later phase '{dep_phase_id}'")
                else:
                    errors.append(f"Task '{phase.id}.{task.id}' depends on unknown task '{dep}'")

        return errors

    def _detect_circular_dependencies(self, project_plan: ProjectPlan) -> List[str]:
        """Detect circular dependencies in the project."""
        errors = []

        # Check phase-level circular dependencies
        phase_graph = {p.id: p.depends_on for p in project_plan.phases}
        phase_cycles = self._find_cycles(phase_graph)
        for cycle in phase_cycles:
            errors.append(f"Circular phase dependency detected: {' -> '.join(cycle)}")

        # Check task-level circular dependencies within each phase
        for phase in project_plan.phases:
            task_graph = {t.id: t.depends_on for t in phase.tasks}
            task_cycles = self._find_cycles(task_graph)
            for cycle in task_cycles:
                full_cycle = [f"{phase.id}.{t}" for t in cycle]
                errors.append(f"Circular task dependency detected: {' -> '.join(full_cycle)}")

        return errors

    def _find_task_phase(self, task_id: str) -> Optional[str]:
        """Find which phase a task belongs to."""
        for phase in self.project_plan.phases:
            if any(t.id == task_id for t in phase.tasks):
                return phase.id
        return None

    def _build_task_graph(self, project_plan: ProjectPlan) -> Dict[str, List[str]]:
        """Build a dependency graph of all tasks."""
        graph = defaultdict(list)

        for phase in project_plan.phases:
            for task in phase.tasks:
                task_key = f"{phase.id}.{task.id}"
                graph[task_key] = []

                for dep in task.depends_on:
                    if dep in [t.id for t in phase.tasks]:
                        # Same phase dependency
                        graph[task_key].append(f"{phase.id}.{dep}")
                    else:
                        # Cross-phase dependency
                        dep_phase = self._find_task_phase(dep)
                        if dep_phase:
                            graph[task_key].append(f"{dep_phase}.{dep}")

        return dict(graph)

    def _topological_sort(self, graph: Dict[str, List[str]]) -> Tuple[List[str], Dict[int, List[str]]]:
        """Perform topological sort and identify execution levels."""
        # Kahn's algorithm
        in_degree = {node: 0 for node in graph}
        for neighbors in graph.values():
            for neighbor in neighbors:
                if neighbor in in_degree:
                    in_degree[neighbor] += 1

        queue = deque([node for node in in_degree if in_degree[node] == 0])
        topo_order = []
        levels = defaultdict(list)
        current_level = 0

        while queue:
            level_size = len(queue)
            for _ in range(level_size):
                node = queue.popleft()
                topo_order.append(node)
                levels[current_level].append(node)

                for neighbor in graph.get(node, []):
                    if neighbor in in_degree:
                        in_degree[neighbor] -= 1
                        if in_degree[neighbor] == 0:
                            queue.append(neighbor)
            current_level += 1

        # Check for cycles
        if len(topo_order) != len(graph):
            raise ValueError("Circular dependency detected in task graph")

        return topo_order, dict(levels)

    def _calculate_critical_path(self, graph: Dict[str, List[str]], topo_order: List[str]) -> List[str]:
        """Calculate the critical path (longest path) in the dependency graph."""
        # For simplicity, return the topological order as critical path
        # A full implementation would calculate longest path
        return topo_order

    def _identify_parallel_groups(self, levels: Dict[int, List[str]]) -> List[List[str]]:
        """Identify groups of tasks that can be executed in parallel."""
        return list(levels.values())

    def _find_cycles(self, graph: Dict[str, List[str]]) -> List[List[str]]:
        """Find all cycles in a directed graph using DFS."""
        cycles = []
        visited = set()
        rec_stack = set()

        def dfs(node, path):
            visited.add(node)
            rec_stack.add(node)
            path.append(node)

            for neighbor in graph.get(node, []):
                if neighbor not in visited:
                    if dfs(neighbor, path):
                        return True
                elif neighbor in rec_stack:
                    # Cycle found
                    cycle_start = path.index(neighbor)
                    cycles.append(path[cycle_start:] + [neighbor])
                    return True

            path.pop()
            rec_stack.remove(node)
            return False

        for node in graph:
            if node not in visited:
                dfs(node, [])

        return cycles

    def get_execution_order(self, tasks: List[Task]) -> List[Task]:
        """
        Get tasks in execution order based on dependencies.

        Args:
            tasks: List of tasks to order

        Returns:
            List[Task]: Tasks in dependency order
        """
        # Build dependency graph: graph[A] = [B] means A depends on B, so B must come before A
        graph = {}
        reverse_graph = defaultdict(list)
        task_map = {task.id: task for task in tasks}

        for task in tasks:
            graph[task.id] = task.depends_on
            for dep in task.depends_on:
                reverse_graph[dep].append(task.id)

        # Use reverse graph for topological sort: graph[A] = [B] means A must come before B
        topo_graph = dict(reverse_graph)

        # Get topological order
        topo_order, _ = self._topological_sort(topo_graph)

        # Add any tasks not in the topo_order (tasks with no dependencies)
        all_task_ids = set(task.id for task in tasks)
        missing_tasks = all_task_ids - set(topo_order)
        topo_order.extend(missing_tasks)

        # Convert back to Task objects
        return [task_map[task_id] for task_id in topo_order]