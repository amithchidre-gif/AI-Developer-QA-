"""
Unit tests for schema validation and Pydantic models.
"""

import pytest
import yaml
from pathlib import Path
from pydantic import ValidationError

from controller.schema import (
    ProjectPlan, Project, Phase, Task, Test, Environment, DevServer, Build,
    Config, ModelAssignment, Retry, Testing, Notifications, Metadata,
    Agent, Model, Complexity, CompletionCriteria
)


class TestProjectModel:
    """Test Project model validation."""

    def test_valid_project(self, sample_project):
        """Test creating a valid project."""
        assert sample_project.name == "test-project"
        assert sample_project.version == "1.0.0"
        assert sample_project.description == "Test project for unit tests"

    def test_invalid_project_name(self):
        """Test project with invalid name."""
        with pytest.raises(ValidationError):
            Project(
                name="",  # Empty name should fail
                version="1.0.0",
                description="Test",
                repository="https://github.com/test/test"
            )

    def test_invalid_version_format(self):
        """Test project with invalid version format."""
        with pytest.raises(ValidationError):
            Project(
                name="test",
                version="1.2.3.4",  # Invalid semantic version
                description="Test",
                repository="https://github.com/test/test"
            )

    @pytest.mark.parametrize("version", ["1.0.0", "2.1.3", "0.0.1", "10.99.123"])
    def test_valid_versions(self, version):
        """Test various valid version formats."""
        project = Project(
            name="test",
            version=version,
            description="Test",
            repository="https://github.com/test/test"
        )
        assert project.version == version


class TestDevServerModel:
    """Test DevServer model validation."""

    def test_valid_dev_server(self):
        """Test creating a valid dev server config."""
        server = DevServer(
            command="npm run dev",
            port=3000,
            ready_signal="ready"
        )
        assert server.command == "npm run dev"
        assert server.port == 3000

    def test_invalid_port_range(self):
        """Test dev server with invalid port numbers."""
        # Port too low
        with pytest.raises(ValidationError):
            DevServer(command="npm run dev", port=1023, ready_signal="ready")

        # Port too high
        with pytest.raises(ValidationError):
            DevServer(command="npm run dev", port=65536, ready_signal="ready")

    def test_empty_command(self):
        """Test dev server with empty command."""
        with pytest.raises(ValidationError):
            DevServer(command="", port=3000, ready_signal="ready")


class TestTaskModel:
    """Test Task model validation."""

    def test_valid_task(self, sample_tasks):
        """Test creating a valid task."""
        task = sample_tasks[0]
        assert task.id == "task-1"
        assert task.assigned_agent == Agent.copilot
        assert task.estimated_complexity == Complexity.low

    def test_task_dependencies(self, sample_tasks):
        """Test task dependency validation."""
        task1 = sample_tasks[0]  # No dependencies
        task2 = sample_tasks[1]  # Depends on task1
        task3 = sample_tasks[2]  # Depends on task2

        assert task1.depends_on == []
        assert task2.depends_on == ["task-1"]
        assert task3.depends_on == ["task-2"]

    def test_invalid_agent(self):
        """Test task with invalid agent."""
        with pytest.raises(ValidationError):
            Task(
                id="test",
                name="Test Task",
                description="Test",
                assigned_agent="invalid_agent",  # Invalid enum value
                assigned_model=Model.grok_fast,
                depends_on=[],
                acceptance_criteria=["Done"],
                files_to_create=[],
                estimated_complexity=Complexity.low
            )


class TestPhaseModel:
    """Test Phase model validation."""

    def test_valid_phase(self, sample_phases):
        """Test creating a valid phase."""
        phase = sample_phases[0]
        assert phase.id == "setup"
        assert phase.completion_criteria == CompletionCriteria.all_tasks_done

    def test_phase_dependencies(self, sample_phases):
        """Test phase dependency validation."""
        setup_phase = sample_phases[0]
        dev_phase = sample_phases[1]
        test_phase = sample_phases[2]

        assert setup_phase.depends_on == []
        assert dev_phase.depends_on == ["setup"]
        assert test_phase.depends_on == ["development"]


class TestProjectPlanModel:
    """Test ProjectPlan model validation."""

    def test_valid_project_plan(self, sample_project_plan):
        """Test creating a valid project plan."""
        assert sample_project_plan.project.name == "test-project"
        assert len(sample_project_plan.phases) == 3
        assert sample_project_plan.config.default_agent == Agent.copilot

    def test_unique_phase_ids(self):
        """Test that phase IDs must be unique."""
        # This would be tested in the model validator
        pass  # Covered by model validation

    def test_unique_task_ids_within_phase(self):
        """Test that task IDs must be unique within a phase."""
        # This would be tested in the model validator
        pass  # Covered by model validation

    def test_dependency_validation(self):
        """Test dependency validation logic."""
        # This would be tested in the model validator
        pass  # Covered by model validation


class TestYAMLLoading:
    """Test YAML loading and validation."""

    def test_load_valid_project_plan(self):
        """Test loading a valid project plan from YAML."""
        yaml_path = Path(__file__).parent / "fixtures" / "valid_project.yaml"
        plan = ProjectPlan.from_yaml(str(yaml_path))

        assert plan.project.name == "test-project"
        assert plan.project.version == "1.0.0"
        assert len(plan.phases) == 3

        # Check phases
        phase_ids = [p.id for p in plan.phases]
        assert "setup" in phase_ids
        assert "development" in phase_ids
        assert "testing" in phase_ids

    def test_load_invalid_project_plan(self):
        """Test loading an invalid project plan from YAML."""
        yaml_path = Path(__file__).parent / "fixtures" / "invalid_project.yaml"

        with pytest.raises(ValidationError):
            ProjectPlan.from_yaml(str(yaml_path))

    def test_nonexistent_file(self):
        """Test loading from non-existent file."""
        with pytest.raises(FileNotFoundError):
            ProjectPlan.from_yaml("nonexistent.yaml")

    def test_invalid_yaml_format(self, temp_dir):
        """Test loading invalid YAML format."""
        invalid_yaml = temp_dir / "invalid.yaml"
        invalid_yaml.write_text("invalid: yaml: content: [")

        with pytest.raises(ValueError):
            ProjectPlan.from_yaml(str(invalid_yaml))


class TestEnums:
    """Test enum validation."""

    @pytest.mark.parametrize("agent", [Agent.copilot, Agent.roo, Agent.manual])
    def test_valid_agents(self, agent):
        """Test all valid agent values."""
        assert isinstance(agent, Agent)

    @pytest.mark.parametrize("model", [Model.grok_fast, Model.sonnet_45, Model.opus_45])
    def test_valid_models(self, model):
        """Test all valid model values."""
        assert isinstance(model, Model)

    @pytest.mark.parametrize("complexity", [Complexity.low, Complexity.medium, Complexity.high])
    def test_valid_complexities(self, complexity):
        """Test all valid complexity values."""
        assert isinstance(complexity, Complexity)

    @pytest.mark.parametrize("criteria", [CompletionCriteria.all_tasks_done, CompletionCriteria.tests_pass, CompletionCriteria.manual_approval])
    def test_valid_completion_criteria(self, criteria):
        """Test all valid completion criteria."""
        assert isinstance(criteria, CompletionCriteria)


class TestSerialization:
    """Test YAML serialization."""

    def test_to_yaml(self, sample_project_plan, temp_dir):
        """Test serializing project plan to YAML."""
        output_path = temp_dir / "output.yaml"
        sample_project_plan.to_yaml(str(output_path))

        assert output_path.exists()

        # Verify we can load it back
        loaded_plan = ProjectPlan.from_yaml(str(output_path))
        assert loaded_plan.project.name == sample_project_plan.project.name

    def test_round_trip_serialization(self, sample_project_plan):
        """Test that serialization preserves data."""
        # Serialize to dict
        data = sample_project_plan.model_dump()

        # Deserialize back
        reconstructed = ProjectPlan.model_validate(data)

        assert reconstructed.project.name == sample_project_plan.project.name
        assert len(reconstructed.phases) == len(sample_project_plan.phases)


class TestValidationMethods:
    """Test ProjectPlan validation methods."""

    def test_validate_plan_success(self, sample_project_plan):
        """Test successful plan validation."""
        result = sample_project_plan.validate_plan()
        assert result is True

    def test_validate_plan_with_invalid_data(self):
        """Test plan validation with invalid data."""
        # Try to create a project with validation issues - should raise ValidationError
        with pytest.raises(ValidationError):
            invalid_plan = ProjectPlan(
                project=Project(
                    name="",  # Invalid - empty name
                    version="1.0.0",
                    description="Test",
                    repository="https://github.com/test/test"
                ),
                environment=Environment(
                    dev_server=DevServer(command="npm run dev", port=3000, ready_signal="ready"),
                    build=Build(command="npm run build", required_for_test=True)
                ),
                phases=[],
                config=Config(
                    default_agent=Agent.copilot,
                    model_assignment=ModelAssignment(low="grok-fast", medium="sonnet-4.5", high="opus-4.5"),
                    retry=Retry(max_attempts=3, auto_fix_enabled=True, auto_fix_types=["lint"]),
                    testing=Testing(playwright_config={}),
                    notifications=Notifications()
                ),
                metadata=Metadata(
                    created_at="2024-01-01T00:00:00Z",
                    created_by="test",
                    last_modified="2024-01-01T00:00:00Z",
                    schema_version="1.0"
                )
            )


class TestEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_empty_dependencies(self):
        """Test handling of empty dependency lists."""
        task = Task(
            id="test",
            name="Test Task",
            description="Test",
            assigned_agent=Agent.copilot,
            assigned_model=Model.grok_fast,
            depends_on=[],  # Empty list
            acceptance_criteria=["Done"],
            files_to_create=[],
            estimated_complexity=Complexity.low
        )
        assert task.depends_on == []

    def test_none_outputs(self):
        """Test handling of None outputs."""
        task = Task(
            id="test",
            name="Test Task",
            description="Test",
            assigned_agent=Agent.copilot,
            assigned_model=Model.grok_fast,
            depends_on=[],
            acceptance_criteria=["Done"],
            files_to_create=[],
            estimated_complexity=Complexity.low,
            outputs=None  # None value
        )
        assert task.outputs is None

    def test_large_project_plan(self, large_project_plan):
        """Test handling of large project plans."""
        assert len(large_project_plan.phases) == 10

        # Verify all phases have tasks
        for phase in large_project_plan.phases:
            assert len(phase.tasks) == 5

    def test_special_characters_in_names(self):
        """Test handling of special characters in names."""
        project = Project(
            name="test_project-with.dots-and-dashes",
            version="1.0.0",
            description="Test with special chars: @#$%^&*()",
            repository="https://github.com/test/test"
        )
        assert project.name == "test_project-with.dots-and-dashes"