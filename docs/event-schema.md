# Event Schema Documentation

## Overview

The AI Project Controller uses a structured event system to communicate project execution progress between the CLI tool and VS Code extension. Events are streamed in JSON Lines format (one JSON object per line) for real-time monitoring and visualization.

## Event Format

All events follow a flat JSON structure with common required fields and event-specific optional fields.

### Common Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `event_type` | string | Yes | Event type identifier (see Event Types below) |
| `timestamp` | string | Yes | ISO 8601 timestamp (e.g., "2024-01-15T10:30:00.123Z") |
| `project_id` | string | Yes | Unique project identifier |

### Event Types

The system supports 14 event types covering the complete project lifecycle:

#### Project Events
- `project_started` - Project execution begins
- `project_completed` - Project execution completes successfully
- `project_failed` - Project execution fails

#### Phase Events
- `phase_started` - Phase execution begins
- `phase_completed` - Phase execution completes successfully
- `phase_failed` - Phase execution fails

#### Task Events
- `task_started` - Task execution begins
- `task_completed` - Task execution completes successfully
- `task_failed` - Task execution fails
- `task_fixing` - Task is being automatically fixed

#### Test Events
- `test_started` - Test execution begins
- `test_completed` - Test execution completes
- `test_failed` - Test execution fails

#### Progress Events
- `progress_update` - Periodic progress update

## Event Specifications

### Project Events

#### `project_started`
```json
{
  "event_type": "project_started",
  "timestamp": "2024-01-15T10:30:00.123Z",
  "project_id": "proj-12345",
  "project_name": "User Authentication System",
  "total_phases": 3,
  "total_tasks": 12
}
```

#### `project_completed`
```json
{
  "event_type": "project_completed",
  "timestamp": "2024-01-15T10:45:30.456Z",
  "project_id": "proj-12345",
  "duration_seconds": 930.333,
  "final_status": "success"
}
```

#### `project_failed`
```json
{
  "event_type": "project_failed",
  "timestamp": "2024-01-15T10:42:15.789Z",
  "project_id": "proj-12345",
  "error_message": "Database connection failed",
  "failed_at_phase": "setup",
  "failed_at_task": "db-init"
}
```

### Phase Events

#### `phase_started`
```json
{
  "event_type": "phase_started",
  "timestamp": "2024-01-15T10:30:05.234Z",
  "project_id": "proj-12345",
  "phase_id": "phase-1",
  "phase_name": "Project Setup",
  "phase_index": 1,
  "total_phases": 3
}
```

#### `phase_completed`
```json
{
  "event_type": "phase_completed",
  "timestamp": "2024-01-15T10:32:45.678Z",
  "project_id": "proj-12345",
  "phase_id": "phase-1",
  "duration_seconds": 160.444
}
```

#### `phase_failed`
```json
{
  "event_type": "phase_failed",
  "timestamp": "2024-01-15T10:35:20.123Z",
  "project_id": "proj-12345",
  "phase_id": "phase-2",
  "error_message": "Dependency installation failed"
}
```

### Task Events

#### `task_started`
```json
{
  "event_type": "task_started",
  "timestamp": "2024-01-15T10:30:10.345Z",
  "project_id": "proj-12345",
  "task_id": "task-1",
  "task_name": "Initialize database schema",
  "phase_id": "phase-1",
  "assigned_agent": "database-agent",
  "complexity": "medium"
}
```

#### `task_completed`
```json
{
  "event_type": "task_completed",
  "timestamp": "2024-01-15T10:31:25.567Z",
  "project_id": "proj-12345",
  "task_id": "task-1",
  "duration_seconds": 75.222,
  "files_created": ["schema.sql", "migrations/001_initial.sql"]
}
```

#### `task_failed`
```json
{
  "event_type": "task_failed",
  "timestamp": "2024-01-15T10:33:40.890Z",
  "project_id": "proj-12345",
  "task_id": "task-3",
  "error_message": "Syntax error in generated code",
  "attempt_number": 1,
  "max_attempts": 3
}
```

#### `task_fixing`
```json
{
  "event_type": "task_fixing",
  "timestamp": "2024-01-15T10:33:45.123Z",
  "project_id": "proj-12345",
  "task_id": "task-3",
  "attempt_number": 2,
  "fix_strategy": "syntax_correction"
}
```

### Test Events

#### `test_started`
```json
{
  "event_type": "test_started",
  "timestamp": "2024-01-15T10:40:00.456Z",
  "project_id": "proj-12345",
  "test_id": "test-1",
  "test_name": "User authentication unit tests",
  "phase_id": "phase-3"
}
```

#### `test_completed`
```json
{
  "event_type": "test_completed",
  "timestamp": "2024-01-15T10:40:15.789Z",
  "project_id": "proj-12345",
  "test_id": "test-1",
  "passed": true,
  "duration_seconds": 15.333,
  "report_path": "reports/test-results.xml"
}
```

#### `test_failed`
```json
{
  "event_type": "test_failed",
  "timestamp": "2024-01-15T10:41:30.234Z",
  "project_id": "proj-12345",
  "test_id": "test-2",
  "error_message": "Assertion failed: expected 200, got 500"
}
```

### Progress Events

#### `progress_update`
```json
{
  "event_type": "progress_update",
  "timestamp": "2024-01-15T10:38:00.567Z",
  "project_id": "proj-12345",
  "current_phase": "Implementation",
  "current_task": "Implement user service",
  "tasks_completed": 8,
  "tasks_total": 12,
  "tests_passed": 5,
  "tests_failed": 1,
  "percent_complete": 66.7
}
```

## Usage Examples

### CLI Event Streaming

The CLI tool streams events to stdout in JSON Lines format:

```bash
ai-project-controller run my-project --stream-events
```

Example output:
```json
{"event_type":"project_started","timestamp":"2024-01-15T10:30:00.123Z","project_id":"proj-12345","project_name":"My Project","total_phases":3,"total_tasks":12}
{"event_type":"phase_started","timestamp":"2024-01-15T10:30:05.234Z","project_id":"proj-12345","phase_id":"phase-1","phase_name":"Setup","phase_index":1,"total_phases":3}
{"event_type":"task_started","timestamp":"2024-01-15T10:30:10.345Z","project_id":"proj-12345","task_id":"task-1","task_name":"Init repo","phase_id":"phase-1","assigned_agent":"git-agent","complexity":"simple"}
{"event_type":"task_completed","timestamp":"2024-01-15T10:30:25.456Z","project_id":"proj-12345","task_id":"task-1","duration_seconds":15.111,"files_created":[".gitignore","README.md"]}
{"event_type":"progress_update","timestamp":"2024-01-15T10:30:30.567Z","project_id":"proj-12345","current_phase":"Setup","current_task":"Configure environment","tasks_completed":1,"tasks_total":12,"tests_passed":0,"tests_failed":0,"percent_complete":8.3}
...
```

### VS Code Extension Integration

The VS Code extension can consume these events for real-time visualization:

```typescript
import { EventStreamProcessor, isTaskCompletedEvent } from './events';

const processor = new EventStreamProcessor();

// Register event handlers
processor.on(EventType.TASK_COMPLETED, (event) => {
  if (isTaskCompletedEvent(event)) {
    console.log(`Task ${event.task_id} completed in ${event.duration_seconds}s`);
    updateTaskStatus(event.task_id, 'completed');
  }
});

// Process incoming event stream
processor.processLine('{"event_type":"task_completed","timestamp":"2024-01-15T10:30:25.456Z","project_id":"proj-12345","task_id":"task-1","duration_seconds":15.111,"files_created":[".gitignore","README.md"]}');
```

### Python CLI Implementation

The Python CLI uses dataclasses for type-safe event creation:

```python
from controller.events import EventEmitter, TaskCompletedEvent

emitter = EventEmitter()

# Create and emit an event
event = TaskCompletedEvent(
    project_id="proj-12345",
    task_id="task-1",
    duration_seconds=15.111,
    files_created=[".gitignore", "README.md"]
)

emitter.emit(event)  # Outputs JSON line to stdout
```

## Schema Validation

### TypeScript Type Guards

The TypeScript interfaces include type guards for runtime type checking:

```typescript
import { isEvent, isTaskCompletedEvent, Event } from './events';

function processEvent(rawEvent: any): void {
  if (!isEvent(rawEvent)) {
    console.error('Invalid event received');
    return;
  }

  if (isTaskCompletedEvent(rawEvent)) {
    // TypeScript knows rawEvent is TaskCompletedEvent here
    console.log(`Task ${rawEvent.task_id} completed`);
  }
}
```

### Python Validation

Python dataclasses include validation in `__post_init__`:

```python
from controller.events import ProjectStartedEvent

try:
    event = ProjectStartedEvent(
        project_id="proj-12345",
        project_name="My Project",
        total_phases=3,
        total_tasks=12
    )
except ValueError as e:
    print(f"Invalid event: {e}")
```

## Extensibility

The event schema is designed to be extensible:

1. **Adding New Event Types**: Add new event types to the `EventType` enum and create corresponding interfaces/dataclasses
2. **Adding Fields**: Add new fields to existing events (optional fields are recommended)
3. **Versioning**: Include a `schema_version` field if breaking changes are needed

## Best Practices

### Event Emission
- Emit events immediately when state changes occur
- Use consistent timestamp format (ISO 8601)
- Include all relevant context in event fields
- Keep events lightweight (avoid large data payloads)

### Event Consumption
- Handle events asynchronously to avoid blocking
- Implement error handling for malformed events
- Use type guards for type-safe event processing
- Buffer events if real-time processing isn't required

### Performance Considerations
- JSON Lines format is efficient for streaming
- Events should be compact (avoid unnecessary fields)
- Consider event filtering for high-frequency updates
- Use progress_update events sparingly (every 5-10 seconds)

## Error Handling

### Invalid Events
- Malformed JSON lines should be logged and skipped
- Missing required fields should result in event rejection
- Invalid timestamps should be rejected during validation

### Stream Processing
- Handle connection interruptions gracefully
- Implement reconnection logic for persistent streams
- Provide fallback behavior when event stream is unavailable

## Testing

### Unit Tests
Test event creation and validation:

```python
def test_task_completed_event():
    event = TaskCompletedEvent(
        project_id="test-123",
        task_id="task-1",
        duration_seconds=10.5,
        files_created=["file1.txt"]
    )
    assert event.event_type == EventType.TASK_COMPLETED
    assert event.duration_seconds == 10.5
```

### Integration Tests
Test end-to-end event streaming:

```bash
# Test CLI event output
ai-project-controller run test-project --stream-events | head -5

# Test VS Code extension event parsing
# (extension-specific testing)
```

## Migration Guide

### From Previous Versions
- No breaking changes in v1.0
- All events maintain backward compatibility
- New optional fields can be safely ignored by consumers

### Future Versions
- Schema versioning will be introduced if breaking changes are needed
- Deprecation warnings will be added before removing fields
- Migration guides will be provided for major version changes