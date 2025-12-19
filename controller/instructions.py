"""
Instruction template generator for task execution.

Creates detailed markdown instructions for AI agents to execute tasks.
"""

import os
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime

from .schema import Task, ProjectPlan, Phase
from .state import StateManager
from .types import ProjectState


class InstructionGenerator:
    """
    Generates detailed markdown instructions for AI agents to execute tasks.

    Includes task context, acceptance criteria, file requirements, and project structure.
    """

    def __init__(self, project_plan: ProjectPlan):
        """
        Initialize the instruction generator.

        Args:
            project_plan: The project plan for context
        """
        self.project_plan = project_plan

    def create_task_instruction(
        self,
        task: Task,
        phase: Phase,
        state: ProjectState,
        state_manager: StateManager
    ) -> str:
        """
        Create a comprehensive markdown instruction for a task.

        Args:
            task: The task to create instructions for
            phase: The phase containing the task
            state: Current project state
            state_manager: State manager for context

        Returns:
            str: Markdown formatted instruction
        """
        # Build the instruction components
        header = self._create_header(task, phase)
        context = self._create_context(task, phase, state)
        requirements = self._create_requirements(task)
        acceptance = self._create_acceptance_criteria(task)
        files_section = self._create_files_section(task)
        project_info = self._create_project_info()
        completion = self._create_completion_instructions(task)

        # Combine all sections
        instruction = f"""# {header}

## Task Overview
{task.description}

## Context
{context}

## Requirements
{requirements}

## Acceptance Criteria
{acceptance}

## Files to Create/Modify
{files_section}

## Project Information
{project_info}

## Completion Instructions
{completion}
"""

        return instruction.strip()

    def _create_header(self, task: Task, phase: Phase) -> str:
        """Create the instruction header."""
        return f"Execute Task: {phase.name} - {task.name}"

    def _create_context(self, task: Task, phase: Phase, state: ProjectState) -> str:
        """Create context information for the task."""
        context_parts = []

        # Phase context
        context_parts.append(f"**Phase**: {phase.name}")
        context_parts.append(f"**Phase Description**: {phase.description}")

        # Dependencies
        if task.depends_on:
            dep_names = []
            for dep_id in task.depends_on:
                # Try to find the dependency name
                dep_name = self._find_task_name(dep_id, phase)
                if dep_name:
                    dep_names.append(f"{dep_name} ({dep_id})")
                else:
                    dep_names.append(dep_id)
            context_parts.append(f"**Dependencies**: {', '.join(dep_names)}")

        # Current project status
        context_parts.append(f"**Project Status**: {state.status}")
        if state.current_phase:
            context_parts.append(f"**Current Phase**: {state.current_phase}")

        # Task metadata
        context_parts.append(f"**Complexity**: {getattr(task.estimated_complexity, 'value', task.estimated_complexity)}")
        context_parts.append(f"**Assigned Agent**: {getattr(task.assigned_agent, 'value', task.assigned_agent)}")
        context_parts.append(f"**Assigned Model**: {getattr(task.assigned_model, 'value', task.assigned_model)}")

        return "\n".join(f"- {part}" for part in context_parts)

    def _create_requirements(self, task: Task) -> str:
        """Create requirements section."""
        requirements = [
            "Follow the acceptance criteria exactly",
            "Create all specified files",
            "Ensure code quality and best practices",
            f"Use {task.assigned_model.value} model capabilities appropriately",
            "Include necessary imports and dependencies",
            "Add comments for complex logic",
            "Test the implementation manually if possible"
        ]

        if task.outputs and 'expected_files' in task.outputs:
            requirements.append("Verify all expected output files are created")

        return "\n".join(f"- {req}" for req in requirements)

    def _create_acceptance_criteria(self, task: Task) -> str:
        """Create acceptance criteria section."""
        if not task.acceptance_criteria:
            return "No specific acceptance criteria defined. Use best judgment for quality implementation."

        criteria_list = []
        for i, criterion in enumerate(task.acceptance_criteria, 1):
            criteria_list.append(f"{i}. {criterion}")

        return "\n".join(criteria_list)

    def _create_files_section(self, task: Task) -> str:
        """Create files section."""
        if not task.files_to_create:
            return "No specific files to create. Determine appropriate file structure based on task requirements."

        files_list = []
        for file_path in task.files_to_create:
            files_list.append(f"- `{file_path}` - Create this file")

        # Add expected outputs if available
        if task.outputs:
            if 'expected_files' in task.outputs:
                files_list.append("\n**Expected Output Files:**")
                for output_file in task.outputs['expected_files']:
                    files_list.append(f"- `{output_file}` - Should be created by this task")

            if 'expected_routes' in task.outputs:
                files_list.append("\n**Expected Routes/APIs:**")
                for route in task.outputs['expected_routes']:
                    files_list.append(f"- `{route}` - Should be implemented")

        return "\n".join(files_list)

    def _create_project_info(self) -> str:
        """Create project information section."""
        info_parts = []

        # Project details
        info_parts.append(f"**Project Name**: {self.project_plan.project.name}")
        info_parts.append(f"**Project Description**: {self.project_plan.project.description}")
        info_parts.append(f"**Repository**: {self.project_plan.project.repository}")

        # Environment info
        env = self.project_plan.environment
        info_parts.append(f"**Dev Server**: {env.dev_server.command} (port {env.dev_server.port})")
        info_parts.append(f"**Build Command**: {env.build.command}")

        # Phase count
        info_parts.append(f"**Total Phases**: {len(self.project_plan.phases)}")

        # Technology stack (infer from tasks)
        tech_stack = self._infer_technology_stack()
        if tech_stack:
            info_parts.append(f"**Technology Stack**: {', '.join(tech_stack)}")

        return "\n".join(f"- {info}" for info in info_parts)

    def _create_completion_instructions(self, task: Task) -> str:
        """Create completion instructions."""
        instructions = [
            "Create/modify all required files",
            "Ensure all acceptance criteria are met",
            "Test the implementation if possible",
            "Verify file paths and naming conventions",
            "Check for any syntax or logical errors"
        ]

        # Agent-specific instructions
        if task.assigned_agent.value == "manual":
            instructions.append("**Manual Task**: Complete the work manually and mark as done")
        else:
            instructions.append("**AI Agent Task**: Implement the solution using the specified model")

        return "\n".join(f"- {inst}" for inst in instructions)

    def _find_task_name(self, task_id: str, current_phase: Phase) -> Optional[str]:
        """Find the name of a task by ID."""
        # Check current phase first
        for task in current_phase.tasks:
            if task.id == task_id:
                return task.name

        # Check other phases
        for phase in self.project_plan.phases:
            for task in phase.tasks:
                if task.id == task_id:
                    return f"{phase.name}: {task.name}"

        return None

    def _infer_technology_stack(self) -> List[str]:
        """Infer technology stack from project structure and tasks."""
        tech_indicators = set()

        # Check repository URL
        repo = str(self.project_plan.project.repository)
        if 'github.com' in repo:
            tech_indicators.add('Git')

        # Check build commands
        build_cmd = self.project_plan.environment.build.command.lower()
        if 'npm' in build_cmd or 'yarn' in build_cmd:
            tech_indicators.add('Node.js')
        if 'python' in build_cmd:
            tech_indicators.add('Python')

        # Check dev server
        dev_cmd = self.project_plan.environment.dev_server.command.lower()
        if 'next' in dev_cmd:
            tech_indicators.add('Next.js')
        if 'react' in dev_cmd:
            tech_indicators.add('React')

        # Check task files for technologies
        for phase in self.project_plan.phases:
            for task in phase.tasks:
                for file_path in task.files_to_create:
                    if file_path.endswith('.tsx') or file_path.endswith('.jsx'):
                        tech_indicators.add('React')
                        tech_indicators.add('TypeScript')
                    elif file_path.endswith('.ts'):
                        tech_indicators.add('TypeScript')
                    elif file_path.endswith('.py'):
                        tech_indicators.add('Python')
                    elif 'tailwind' in file_path.lower():
                        tech_indicators.add('Tailwind CSS')

        return sorted(list(tech_indicators))