from pydantic import BaseModel, Field, field_validator, model_validator, HttpUrl, ValidationError
from typing import List, Optional, Dict, Any, Union
from datetime import datetime
from enum import Enum
import yaml
import os


class Agent(str, Enum):
    copilot = "copilot"
    roo = "roo"
    manual = "manual"


class Model(str, Enum):
    grok_fast = "grok-fast"
    sonnet_45 = "sonnet-4.5"
    opus_45 = "opus-4.5"


class Complexity(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class CompletionCriteria(str, Enum):
    all_tasks_done = "all_tasks_done"
    tests_pass = "tests_pass"
    manual_approval = "manual_approval"


# Register custom YAML representers for Enum types to handle serialization
def represent_enum(dumper, data):
    """Custom YAML representer for Enum objects."""
    return dumper.represent_str(data.value)


# Register custom YAML representer for HttpUrl from Pydantic
def represent_http_url(dumper, data):
    """Custom YAML representer for Pydantic HttpUrl objects."""
    return dumper.represent_str(str(data))


yaml.add_representer(Agent, represent_enum, Dumper=yaml.SafeDumper)
yaml.add_representer(Model, represent_enum, Dumper=yaml.SafeDumper)
yaml.add_representer(Complexity, represent_enum, Dumper=yaml.SafeDumper)
yaml.add_representer(CompletionCriteria, represent_enum, Dumper=yaml.SafeDumper)
yaml.add_representer(HttpUrl, represent_http_url, Dumper=yaml.SafeDumper)


class Project(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    version: str
    description: str
    repository: HttpUrl

    @field_validator('version')
    @classmethod
    def validate_version(cls, v):
        """Validate version format (semantic versioning)."""
        import re
        if not re.match(r'^\d+\.\d+\.\d+$', v):
            raise ValueError('Version must be in semantic versioning format (e.g., 1.0.0)')
        return v


class DevServer(BaseModel):
    command: str = Field(min_length=1)
    port: int = Field(ge=1024, le=65535, description="Port must be between 1024 and 65535")
    ready_signal: str

    @field_validator('command')
    @classmethod
    def validate_command(cls, v):
        """Validate command is not empty or whitespace-only."""
        if not v.strip():
            raise ValueError('Command cannot be empty or whitespace-only')
        return v


class Build(BaseModel):
    command: str
    required_for_test: bool


class Environment(BaseModel):
    dev_server: DevServer
    build: Build


class Task(BaseModel):
    id: str
    name: str
    description: str
    assigned_agent: Agent
    assigned_model: Model
    depends_on: List[str] = Field(default_factory=list)
    acceptance_criteria: List[str]
    files_to_create: List[str]
    estimated_complexity: Complexity
    outputs: Optional[Dict[str, Any]] = None
    status: Optional[str] = None  # Runtime only


class Test(BaseModel):
    id: str
    name: str
    description: str
    test_scenarios: List[str]
    test_data: Optional[List[str]] = None
    critical: bool


class Phase(BaseModel):
    id: str
    name: str
    description: str
    depends_on: List[str] = Field(default_factory=list)
    completion_criteria: CompletionCriteria
    tasks: List[Task]
    tests: List[Test]


class ModelAssignment(BaseModel):
    low: str
    medium: str
    high: str


class Retry(BaseModel):
    max_attempts: int = Field(gt=0, description="Max attempts must be greater than 0")
    auto_fix_enabled: bool
    auto_fix_types: List[str]


class Testing(BaseModel):
    playwright_config: Dict[str, Any]


class Notifications(BaseModel):
    # Placeholder for notifications config; add fields as needed
    pass


class Config(BaseModel):
    default_agent: Agent
    model_assignment: ModelAssignment
    retry: Retry
    testing: Testing
    notifications: Notifications


class Metadata(BaseModel):
    created_at: datetime
    created_by: str
    last_modified: datetime
    schema_version: str


class ProjectPlan(BaseModel):
    project: Project
    environment: Environment
    phases: List[Phase]
    config: Config
    metadata: Metadata

    @model_validator(mode='after')
    def validate_unique_ids_and_dependencies(self) -> 'ProjectPlan':
        # Collect all phase IDs
        phase_ids = {phase.id for phase in self.phases}
        if len(phase_ids) != len(self.phases):
            raise ValueError("Phase IDs must be unique")

        # Check phase dependencies
        for phase in self.phases:
            for dep in phase.depends_on:
                if dep not in phase_ids:
                    raise ValueError(f"Phase '{phase.id}' depends on unknown phase '{dep}'")

        # Collect all task IDs per phase and globally for cross-phase deps if needed
        # Assuming depends_on are within the same phase for tasks
        for phase in self.phases:
            task_ids = {task.id for task in phase.tasks}
            if len(task_ids) != len(phase.tasks):
                raise ValueError(f"Task IDs in phase '{phase.id}' must be unique")

            for task in phase.tasks:
                for dep in task.depends_on:
                    if dep not in task_ids:
                        raise ValueError(f"Task '{task.id}' in phase '{phase.id}' depends on unknown task '{dep}'")

        return self

    @classmethod
    def from_yaml(cls, file_path: str) -> 'ProjectPlan':
        """Load and validate a ProjectPlan from a YAML file."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"YAML file not found: {file_path}")
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
            return cls.model_validate(data)
        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML format: {e}")
        except ValidationError:
            raise  # Re-raise ValidationError as is

    def validate_plan(self) -> bool:
        """Validate the entire project plan. Returns True if valid, raises exception otherwise."""
        # Since Pydantic validates on creation, this is redundant but can be used for re-validation
        try:
            self.model_validate(self.model_dump())
            return True
        except ValidationError as e:
            raise ValueError(f"Plan validation failed: {e}")

    def to_yaml(self, file_path: str) -> None:
        """Serialize the project plan to a YAML file."""
        data = self.model_dump()
        with open(file_path, 'w', encoding='utf-8') as f:
            yaml.safe_dump(data, f, default_flow_style=False, allow_unicode=True)