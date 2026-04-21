# Event-Based Output System Design

## 1. Event Types List

### Core Project Events
- `project_started` - Project execution begins
- `project_completed` - Project execution finishes successfully
- `project_failed` - Project execution fails

### Phase Events
- `phase_started` - Phase execution begins
- `phase_completed` - Phase execution finishes successfully
- `phase_failed` - Phase execution fails

### Task Events
- `task_started` - Individual task execution begins
- `task_completed` - Task execution finishes successfully
- `task_failed` - Task execution fails

### Test Events
- `test_started` - Test suite execution begins
- `test_completed` - Test suite execution finishes
- `test_failed` - Test suite execution fails
- `scenario_started` - Individual test scenario begins
- `scenario_completed` - Test scenario finishes successfully
- `scenario_failed` - Test scenario fails

### Logging Events
- `log` - General informational message
- `warning` - Warning message
- `error` - Error message

## 2. Required Fields Per Event

### Base Fields (All Events)
```json
{
  "event_type": "string",
  "timestamp": "ISO8601 string",
  "project_id": "string",
  "session_id": "string"
}
```

### Event-Specific Fields

#### Project Events
**project_started:**
- `project_name`: string
- `total_phases`: number
- `total_tasks`: number

**project_completed:**
- `duration`: number (seconds)
- `total_tasks_completed`: number

**project_failed:**
- `error_message`: string
- `failed_at_phase`: string (optional)

#### Phase Events
**phase_started:**
- `phase_id`: string
- `phase_name`: string
- `phase_index`: number
- `total_phases`: number

**phase_completed:**
- `phase_id`: string
- `duration`: number

**phase_failed:**
- `phase_id`: string
- `error_message`: string

#### Task Events
**task_started:**
- `phase_id`: string
- `task_id`: string
- `task_description`: string

**task_completed:**
- `phase_id`: string
- `task_id`: string
- `duration`: number

**task_failed:**
- `phase_id`: string
- `task_id`: string
- `error_message`: string
- `attempt`: number

#### Test Events
**test_started:**
- `test_suite_name`: string

**test_completed:**
- `test_suite_name`: string
- `passed`: number
- `failed`: number
- `duration`: number
- `report_path`: string (optional)

**test_failed:**
- `test_suite_name`: string
- `error_message`: string

**scenario_started:**
- `scenario_name`: string
- `scenario_description`: string

**scenario_completed:**
- `scenario_name`: string
- `passed`: boolean
- `duration`: number

**scenario_failed:**
- `scenario_name`: string
- `error_message`: string

#### Logging Events
**log:**
- `level`: "info" | "debug"
- `message`: string
- `component`: string (optional)

**warning:**
- `message`: string
- `component`: string (optional)

**error:**
- `message`: string
- `component`: string (optional)
- `stack_trace`: string (optional)

## 3. Example Event Stream

```json
{"event_type": "project_started", "timestamp": "2025-12-19T12:00:00.000Z", "project_id": "proj-123", "session_id": "session-456", "project_name": "my-web-app", "total_phases": 3, "total_tasks": 7}
{"event_type": "log", "timestamp": "2025-12-19T12:00:00.100Z", "project_id": "proj-123", "session_id": "session-456", "level": "info", "message": "Initializing project controller", "component": "controller"}
{"event_type": "phase_started", "timestamp": "2025-12-19T12:00:00.200Z", "project_id": "proj-123", "session_id": "session-456", "phase_id": "setup", "phase_name": "Project Setup", "phase_index": 1, "total_phases": 3}
{"event_type": "task_started", "timestamp": "2025-12-19T12:00:00.300Z", "project_id": "proj-123", "session_id": "session-456", "phase_id": "setup", "task_id": "init_project", "task_description": "Initialize Next.js project"}
{"event_type": "log", "timestamp": "2025-12-19T12:00:05.000Z", "project_id": "proj-123", "session_id": "session-456", "level": "info", "message": "Running: npx create-next-app@latest my-web-app", "component": "executor"}
{"event_type": "task_completed", "timestamp": "2025-12-19T12:00:45.000Z", "project_id": "proj-123", "session_id": "session-456", "phase_id": "setup", "task_id": "init_project", "duration": 45.0}
{"event_type": "phase_completed", "timestamp": "2025-12-19T12:00:45.100Z", "project_id": "proj-123", "session_id": "session-456", "phase_id": "setup", "duration": 44.9}
{"event_type": "phase_started", "timestamp": "2025-12-19T12:00:45.200Z", "project_id": "proj-123", "session_id": "session-456", "phase_id": "core_features", "phase_name": "Core Features", "phase_index": 2, "total_phases": 3}
{"event_type": "task_started", "timestamp": "2025-12-19T12:00:45.300Z", "project_id": "proj-123", "session_id": "session-456", "phase_id": "core_features", "task_id": "create_pages", "task_description": "Create main pages"}
{"event_type": "task_completed", "timestamp": "2025-12-19T12:02:15.000Z", "project_id": "proj-123", "session_id": "session-456", "phase_id": "core_features", "task_id": "create_pages", "duration": 89.7}
{"event_type": "phase_completed", "timestamp": "2025-12-19T12:02:15.100Z", "project_id": "proj-123", "session_id": "session-456", "phase_id": "core_features", "duration": 89.9}
{"event_type": "phase_started", "timestamp": "2025-12-19T12:02:15.200Z", "project_id": "proj-123", "session_id": "session-456", "phase_id": "testing", "phase_name": "Testing", "phase_index": 3, "total_phases": 3}
{"event_type": "test_started", "timestamp": "2025-12-19T12:02:15.300Z", "project_id": "proj-123", "session_id": "session-456", "test_suite_name": "integration_tests"}
{"event_type": "scenario_started", "timestamp": "2025-12-19T12:02:15.400Z", "project_id": "proj-123", "session_id": "session-456", "scenario_name": "homepage_loads", "scenario_description": "Verify homepage loads correctly"}
{"event_type": "log", "timestamp": "2025-12-19T12:02:16.000Z", "project_id": "proj-123", "session_id": "session-456", "level": "info", "message": "Navigating to http://localhost:3000", "component": "test_agent"}
{"event_type": "scenario_completed", "timestamp": "2025-12-19T12:02:18.000Z", "project_id": "proj-123", "session_id": "session-456", "scenario_name": "homepage_loads", "passed": true, "duration": 2.6}
{"event_type": "scenario_started", "timestamp": "2025-12-19T12:02:18.100Z", "project_id": "proj-123", "session_id": "session-456", "scenario_name": "navigation_works", "scenario_description": "Test navigation between pages"}
{"event_type": "warning", "timestamp": "2025-12-19T12:02:20.000Z", "project_id": "proj-123", "session_id": "session-456", "message": "Slow response time detected: 2.1s", "component": "test_agent"}
{"event_type": "scenario_completed", "timestamp": "2025-12-19T12:02:22.000Z", "project_id": "proj-123", "session_id": "session-456", "scenario_name": "navigation_works", "passed": true, "duration": 3.9}
{"event_type": "test_completed", "timestamp": "2025-12-19T12:02:22.100Z", "project_id": "proj-123", "session_id": "session-456", "test_suite_name": "integration_tests", "passed": 2, "failed": 0, "duration": 6.8, "report_path": "./test-reports/test-report.html"}
{"event_type": "phase_completed", "timestamp": "2025-12-19T12:02:22.200Z", "project_id": "proj-123", "session_id": "session-456", "phase_id": "testing", "duration": 7.0}
{"event_type": "project_completed", "timestamp": "2025-12-19T12:02:22.300Z", "project_id": "proj-123", "session_id": "session-456", "duration": 142.3, "total_tasks_completed": 7}
```

## 4. Python Dataclass Definitions

```python
from dataclasses import dataclass
from typing import Optional, Union
from datetime import datetime

@dataclass
class BaseEvent:
    """Base event with common fields."""
    event_type: str
    timestamp: str
    project_id: str
    session_id: str

# Project Events
@dataclass
class ProjectStartedEvent(BaseEvent):
    event_type: str = "project_started"
    project_name: str = ""
    total_phases: int = 0
    total_tasks: int = 0

@dataclass
class ProjectCompletedEvent(BaseEvent):
    event_type: str = "project_completed"
    duration: float = 0.0
    total_tasks_completed: int = 0

@dataclass
class ProjectFailedEvent(BaseEvent):
    event_type: str = "project_failed"
    error_message: str = ""
    failed_at_phase: Optional[str] = None

# Phase Events
@dataclass
class PhaseStartedEvent(BaseEvent):
    event_type: str = "phase_started"
    phase_id: str = ""
    phase_name: str = ""
    phase_index: int = 0
    total_phases: int = 0

@dataclass
class PhaseCompletedEvent(BaseEvent):
    event_type: str = "phase_completed"
    phase_id: str = ""
    duration: float = 0.0

@dataclass
class PhaseFailedEvent(BaseEvent):
    event_type: str = "phase_failed"
    phase_id: str = ""
    error_message: str = ""

# Task Events
@dataclass
class TaskStartedEvent(BaseEvent):
    event_type: str = "task_started"
    phase_id: str = ""
    task_id: str = ""
    task_description: str = ""

@dataclass
class TaskCompletedEvent(BaseEvent):
    event_type: str = "task_completed"
    phase_id: str = ""
    task_id: str = ""
    duration: float = 0.0

@dataclass
class TaskFailedEvent(BaseEvent):
    event_type: str = "task_failed"
    phase_id: str = ""
    task_id: str = ""
    error_message: str = ""
    attempt: int = 0

# Test Events
@dataclass
class TestStartedEvent(BaseEvent):
    event_type: str = "test_started"
    test_suite_name: str = ""

@dataclass
class TestCompletedEvent(BaseEvent):
    event_type: str = "test_completed"
    test_suite_name: str = ""
    passed: int = 0
    failed: int = 0
    duration: float = 0.0
    report_path: Optional[str] = None

@dataclass
class TestFailedEvent(BaseEvent):
    event_type: str = "test_failed"
    test_suite_name: str = ""
    error_message: str = ""

@dataclass
class ScenarioStartedEvent(BaseEvent):
    event_type: str = "scenario_started"
    scenario_name: str = ""
    scenario_description: str = ""

@dataclass
class ScenarioCompletedEvent(BaseEvent):
    event_type: str = "scenario_completed"
    scenario_name: str = ""
    passed: bool = False
    duration: float = 0.0

@dataclass
class ScenarioFailedEvent(BaseEvent):
    event_type: str = "scenario_failed"
    scenario_name: str = ""
    error_message: str = ""

# Logging Events
@dataclass
class LogEvent(BaseEvent):
    event_type: str = "log"
    level: str = ""
    message: str = ""
    component: Optional[str] = None

@dataclass
class WarningEvent(BaseEvent):
    event_type: str = "warning"
    message: str = ""
    component: Optional[str] = None

@dataclass
class ErrorEvent(BaseEvent):
    event_type: str = "error"
    message: str = ""
    component: Optional[str] = None
    stack_trace: Optional[str] = None

# Union type for all events
Event = Union[
    ProjectStartedEvent, ProjectCompletedEvent, ProjectFailedEvent,
    PhaseStartedEvent, PhaseCompletedEvent, PhaseFailedEvent,
    TaskStartedEvent, TaskCompletedEvent, TaskFailedEvent,
    TestStartedEvent, TestCompletedEvent, TestFailedEvent,
    ScenarioStartedEvent, ScenarioCompletedEvent, ScenarioFailedEvent,
    LogEvent, WarningEvent, ErrorEvent
]
```

## 5. TypeScript Interface Definitions

```typescript
// Base event interface
interface BaseEvent {
  event_type: string;
  timestamp: string;
  project_id: string;
  session_id: string;
}

// Project Events
interface ProjectStartedEvent extends BaseEvent {
  event_type: "project_started";
  project_name: string;
  total_phases: number;
  total_tasks: number;
}

interface ProjectCompletedEvent extends BaseEvent {
  event_type: "project_completed";
  duration: number;
  total_tasks_completed: number;
}

interface ProjectFailedEvent extends BaseEvent {
  event_type: "project_failed";
  error_message: string;
  failed_at_phase?: string;
}

// Phase Events
interface PhaseStartedEvent extends BaseEvent {
  event_type: "phase_started";
  phase_id: string;
  phase_name: string;
  phase_index: number;
  total_phases: number;
}

interface PhaseCompletedEvent extends BaseEvent {
  event_type: "phase_completed";
  phase_id: string;
  duration: number;
}

interface PhaseFailedEvent extends BaseEvent {
  event_type: "phase_failed";
  phase_id: string;
  error_message: string;
}

// Task Events
interface TaskStartedEvent extends BaseEvent {
  event_type: "task_started";
  phase_id: string;
  task_id: string;
  task_description: string;
}

interface TaskCompletedEvent extends BaseEvent {
  event_type: "task_completed";
  phase_id: string;
  task_id: string;
  duration: number;
}

interface TaskFailedEvent extends BaseEvent {
  event_type: "task_failed";
  phase_id: string;
  task_id: string;
  error_message: string;
  attempt: number;
}

// Test Events
interface TestStartedEvent extends BaseEvent {
  event_type: "test_started";
  test_suite_name: string;
}

interface TestCompletedEvent extends BaseEvent {
  event_type: "test_completed";
  test_suite_name: string;
  passed: number;
  failed: number;
  duration: number;
  report_path?: string;
}

interface TestFailedEvent extends BaseEvent {
  event_type: "test_failed";
  test_suite_name: string;
  error_message: string;
}

interface ScenarioStartedEvent extends BaseEvent {
  event_type: "scenario_started";
  scenario_name: string;
  scenario_description: string;
}

interface ScenarioCompletedEvent extends BaseEvent {
  event_type: "scenario_completed";
  scenario_name: string;
  passed: boolean;
  duration: number;
}

interface ScenarioFailedEvent extends BaseEvent {
  event_type: "scenario_failed";
  scenario_name: string;
  error_message: string;
}

// Logging Events
interface LogEvent extends BaseEvent {
  event_type: "log";
  level: "info" | "debug";
  message: string;
  component?: string;
}

interface WarningEvent extends BaseEvent {
  event_type: "warning";
  message: string;
  component?: string;
}

interface ErrorEvent extends BaseEvent {
  event_type: "error";
  message: string;
  component?: string;
  stack_trace?: string;
}

// Union type for all events
type ProjectEvent =
  | ProjectStartedEvent
  | ProjectCompletedEvent
  | ProjectFailedEvent
  | PhaseStartedEvent
  | PhaseCompletedEvent
  | PhaseFailedEvent
  | TaskStartedEvent
  | TaskCompletedEvent
  | TaskFailedEvent
  | TestStartedEvent
  | TestCompletedEvent
  | TestFailedEvent
  | ScenarioStartedEvent
  | ScenarioCompletedEvent
  | ScenarioFailedEvent
  | LogEvent
  | WarningEvent
  | ErrorEvent;

// Event handler type
type EventHandler<T extends ProjectEvent> = (event: T) => void;

// Event emitter interface
interface EventEmitter {
  on<T extends ProjectEvent>(eventType: T['event_type'], handler: EventHandler<T>): void;
  emit(event: ProjectEvent): void;
  off<T extends ProjectEvent>(eventType: T['event_type'], handler: EventHandler<T>): void;
}

// Example usage in VS Code extension
class VscodeEventHandler implements EventEmitter {
  private handlers: Map<string, EventHandler<any>[]> = new Map();

  on<T extends ProjectEvent>(eventType: T['event_type'], handler: EventHandler<T>): void {
    if (!this.handlers.has(eventType)) {
      this.handlers.set(eventType, []);
    }
    this.handlers.get(eventType)!.push(handler);
  }

  emit(event: ProjectEvent): void {
    const handlers = this.handlers.get(event.event_type);
    if (handlers) {
      handlers.forEach(handler => handler(event));
    }
  }

  off<T extends ProjectEvent>(eventType: T['event_type'], handler: EventHandler<T>): void {
    const handlers = this.handlers.get(eventType);
    if (handlers) {
      const index = handlers.indexOf(handler);
      if (index > -1) {
        handlers.splice(index, 1);
      }
    }
  }
}
```
```</content>
<parameter name="filePath">c:\Users\Amith Chidre\AI Developer & QA\ai-project-controller\event-schema-design.md