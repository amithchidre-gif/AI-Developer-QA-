"""
Type definitions and enums for the project controller state management system.
"""

from enum import Enum
from typing import Dict, List, Optional, Any
from datetime import datetime
from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    """Status of a task execution."""
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"
    ERROR = "ERROR"
    FIXING = "FIXING"


class PhaseStatus(str, Enum):
    """Status of a phase execution."""
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    TESTING = "TESTING"
    DONE = "DONE"
    ERROR = "ERROR"


class ProjectStatus(str, Enum):
    """Status of the overall project execution."""
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"
    ERROR = "ERROR"


class ErrorRecord(BaseModel):
    """Record of an error that occurred during task execution."""
    timestamp: datetime
    error_message: str
    error_details: Optional[Dict[str, Any]] = None


class FixTask(BaseModel):
    """A task created to fix a failed test or error."""
    id: str
    name: str
    description: str
    phase_id: str
    test_id: str
    error_message: str
    assigned_agent: str  # Agent enum value
    assigned_model: str  # Model enum value
    status: TaskStatus = TaskStatus.PENDING
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    attempts: int = 0
    errors: List[ErrorRecord] = Field(default_factory=list)


class TaskState(BaseModel):
    """State information for a single task."""
    status: TaskStatus
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    attempts: int = 0
    errors: List[ErrorRecord] = Field(default_factory=list)


class TestState(BaseModel):
    """State information for a single test."""
    status: str  # Could be PENDING, RUNNING, PASSED, FAILED
    last_run: Optional[datetime] = None
    passed: bool = False
    report_path: Optional[str] = None


class PhaseState(BaseModel):
    """State information for a single phase."""
    status: PhaseStatus
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    tasks: Dict[str, TaskState] = Field(default_factory=dict)
    tests: Dict[str, TestState] = Field(default_factory=dict)


class ProjectState(BaseModel):
    """Complete state of a project execution."""
    project_id: str
    plan_path: Optional[str] = None  # Path to the project plan file
    current_phase: Optional[str] = None
    status: ProjectStatus
    started_at: datetime
    completed_at: Optional[datetime] = None
    phases: Dict[str, PhaseState] = Field(default_factory=dict)
    fix_tasks: Dict[str, FixTask] = Field(default_factory=dict)

    class Config:
        """Pydantic configuration."""
        use_enum_values = True