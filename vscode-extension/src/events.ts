/**
 * Event schema for AI Project Controller VS Code Extension.
 *
 * This module defines TypeScript interfaces for parsing and handling
 * project execution events streamed from the CLI in JSON Lines format.
 */

/**
 * Enumeration of all possible event types.
 */
export enum EventType {
  PROJECT_STARTED = "project_started",
  PROJECT_COMPLETED = "project_completed",
  PROJECT_FAILED = "project_failed",
  PHASE_STARTED = "phase_started",
  PHASE_COMPLETED = "phase_completed",
  PHASE_FAILED = "phase_failed",
  TASK_STARTED = "task_started",
  TASK_COMPLETED = "task_completed",
  TASK_FAILED = "task_failed",
  TASK_FIXING = "task_fixing",
  TEST_STARTED = "test_started",
  TEST_COMPLETED = "test_completed",
  TEST_FAILED = "test_failed",
  PROGRESS_UPDATE = "progress_update"
}

/**
 * Base event interface with common fields required for all events.
 */
export interface BaseEvent {
  /** The type of event */
  event_type: string;
  /** ISO 8601 timestamp string */
  timestamp: string;
  /** Unique project identifier */
  project_id: string;
}

/**
 * Event emitted when a project execution begins.
 */
export interface ProjectStartedEvent extends BaseEvent {
  event_type: EventType.PROJECT_STARTED;
  /** Human-readable project name */
  project_name: string;
  /** Total number of phases in the project */
  total_phases: number;
  /** Total number of tasks across all phases */
  total_tasks: number;
}

/**
 * Event emitted when a project execution completes successfully.
 */
export interface ProjectCompletedEvent extends BaseEvent {
  event_type: EventType.PROJECT_COMPLETED;
  /** Total execution time in seconds */
  duration_seconds: number;
  /** Final status (usually "success") */
  final_status: string;
}

/**
 * Event emitted when a project execution fails.
 */
export interface ProjectFailedEvent extends BaseEvent {
  event_type: EventType.PROJECT_FAILED;
  /** Error message describing the failure */
  error_message: string;
  /** Phase where the failure occurred */
  failed_at_phase?: string;
  /** Task where the failure occurred */
  failed_at_task?: string;
}

/**
 * Event emitted when a phase execution begins.
 */
export interface PhaseStartedEvent extends BaseEvent {
  event_type: EventType.PHASE_STARTED;
  /** Unique phase identifier */
  phase_id: string;
  /** Human-readable phase name */
  phase_name: string;
  /** 1-based phase index */
  phase_index: number;
  /** Total number of phases in the project */
  total_phases: number;
}

/**
 * Event emitted when a phase execution completes successfully.
 */
export interface PhaseCompletedEvent extends BaseEvent {
  event_type: EventType.PHASE_COMPLETED;
  /** Unique phase identifier */
  phase_id: string;
  /** Phase execution time in seconds */
  duration_seconds: number;
}

/**
 * Event emitted when a phase execution fails.
 */
export interface PhaseFailedEvent extends BaseEvent {
  event_type: EventType.PHASE_FAILED;
  /** Unique phase identifier */
  phase_id: string;
  /** Error message describing the failure */
  error_message: string;
}

/**
 * Event emitted when a task execution begins.
 */
export interface TaskStartedEvent extends BaseEvent {
  event_type: EventType.TASK_STARTED;
  /** Unique task identifier */
  task_id: string;
  /** Human-readable task name */
  task_name: string;
  /** Phase this task belongs to */
  phase_id: string;
  /** Agent assigned to execute this task */
  assigned_agent: string;
  /** Task complexity level */
  complexity: "simple" | "medium" | "complex";
}

/**
 * Event emitted when a task execution completes successfully.
 */
export interface TaskCompletedEvent extends BaseEvent {
  event_type: EventType.TASK_COMPLETED;
  /** Unique task identifier */
  task_id: string;
  /** Task execution time in seconds */
  duration_seconds: number;
  /** List of files created by this task */
  files_created: string[];
}

/**
 * Event emitted when a task execution fails.
 */
export interface TaskFailedEvent extends BaseEvent {
  event_type: EventType.TASK_FAILED;
  /** Unique task identifier */
  task_id: string;
  /** Error message describing the failure */
  error_message: string;
  /** Current attempt number (1-based) */
  attempt_number: number;
  /** Maximum number of retry attempts */
  max_attempts: number;
}

/**
 * Event emitted when a task is being automatically fixed.
 */
export interface TaskFixingEvent extends BaseEvent {
  event_type: EventType.TASK_FIXING;
  /** Unique task identifier */
  task_id: string;
  /** Current attempt number (1-based) */
  attempt_number: number;
  /** Strategy being used for fixing */
  fix_strategy: string;
}

/**
 * Event emitted when a test execution begins.
 */
export interface TestStartedEvent extends BaseEvent {
  event_type: EventType.TEST_STARTED;
  /** Unique test identifier */
  test_id: string;
  /** Human-readable test name */
  test_name: string;
  /** Phase this test belongs to */
  phase_id: string;
}

/**
 * Event emitted when a test execution completes.
 */
export interface TestCompletedEvent extends BaseEvent {
  event_type: EventType.TEST_COMPLETED;
  /** Unique test identifier */
  test_id: string;
  /** Whether the test passed */
  passed: boolean;
  /** Test execution time in seconds */
  duration_seconds: number;
  /** Path to the generated test report */
  report_path?: string;
}

/**
 * Event emitted when a test execution fails.
 */
export interface TestFailedEvent extends BaseEvent {
  event_type: EventType.TEST_FAILED;
  /** Unique test identifier */
  test_id: string;
  /** Error message describing the failure */
  error_message: string;
}

/**
 * Event emitted periodically to show overall progress.
 */
export interface ProgressUpdateEvent extends BaseEvent {
  event_type: EventType.PROGRESS_UPDATE;
  /** Currently executing phase */
  current_phase?: string;
  /** Currently executing task */
  current_task?: string;
  /** Number of tasks completed */
  tasks_completed: number;
  /** Total number of tasks */
  tasks_total: number;
  /** Number of tests passed */
  tests_passed: number;
  /** Number of tests failed */
  tests_failed: number;
  /** Overall completion percentage (0.0 to 100.0) */
  percent_complete: number;
}

/**
 * Union type of all possible event types.
 */
export type Event =
  | ProjectStartedEvent
  | ProjectCompletedEvent
  | ProjectFailedEvent
  | PhaseStartedEvent
  | PhaseCompletedEvent
  | PhaseFailedEvent
  | TaskStartedEvent
  | TaskCompletedEvent
  | TaskFailedEvent
  | TaskFixingEvent
  | TestStartedEvent
  | TestCompletedEvent
  | TestFailedEvent
  | ProgressUpdateEvent;

/**
 * Type guard to check if an object is a valid event.
 */
export function isEvent(obj: any): obj is Event {
  return obj &&
         typeof obj.event_type === 'string' &&
         typeof obj.timestamp === 'string' &&
         typeof obj.project_id === 'string' &&
         Object.values(EventType).includes(obj.event_type as EventType);
}

/**
 * Type guard for specific event types.
 */
export function isProjectStartedEvent(event: Event): event is ProjectStartedEvent {
  return event.event_type === EventType.PROJECT_STARTED;
}

export function isProjectCompletedEvent(event: Event): event is ProjectCompletedEvent {
  return event.event_type === EventType.PROJECT_COMPLETED;
}

export function isProjectFailedEvent(event: Event): event is ProjectFailedEvent {
  return event.event_type === EventType.PROJECT_FAILED;
}

export function isPhaseStartedEvent(event: Event): event is PhaseStartedEvent {
  return event.event_type === EventType.PHASE_STARTED;
}

export function isTaskStartedEvent(event: Event): event is TaskStartedEvent {
  return event.event_type === EventType.TASK_STARTED;
}

export function isTaskCompletedEvent(event: Event): event is TaskCompletedEvent {
  return event.event_type === EventType.TASK_COMPLETED;
}

export function isTaskFailedEvent(event: Event): event is TaskFailedEvent {
  return event.event_type === EventType.TASK_FAILED;
}

export function isProgressUpdateEvent(event: Event): event is ProgressUpdateEvent {
  return event.event_type === EventType.PROGRESS_UPDATE;
}

export function isTestCompletedEvent(event: Event): event is TestCompletedEvent {
  return event.event_type === EventType.TEST_COMPLETED;
}

/**
 * Event parser for processing JSON Lines input.
 */
export class EventParser {
  /**
   * Parse a single JSON line into an Event object.
   */
  static parseLine(line: string): Event | null {
    try {
      const obj = JSON.parse(line.trim());
      if (isEvent(obj)) {
        return obj;
      }
      console.warn('Invalid event structure:', obj);
      return null;
    } catch (error) {
      console.error('Failed to parse event line:', error, line);
      return null;
    }
  }

  /**
   * Parse multiple JSON lines into an array of Events.
   */
  static parseLines(text: string): Event[] {
    return text
      .split('\n')
      .filter(line => line.trim().length > 0)
      .map(line => this.parseLine(line))
      .filter((event): event is Event => event !== null);
  }
}

/**
 * Event stream processor for real-time event handling.
 */
export class EventStreamProcessor {
  private eventHandlers: Map<EventType, ((event: Event) => void)[]> = new Map();

  /**
   * Register an event handler for a specific event type.
   */
  on(eventType: EventType, handler: (event: Event) => void): void {
    if (!this.eventHandlers.has(eventType)) {
      this.eventHandlers.set(eventType, []);
    }
    this.eventHandlers.get(eventType)!.push(handler);
  }

  /**
   * Process a single event by calling all registered handlers.
   */
  processEvent(event: Event): void {
    const handlers = this.eventHandlers.get(event.event_type as EventType);
    if (handlers) {
      handlers.forEach(handler => {
        try {
          handler(event);
        } catch (error) {
          console.error(`Error in event handler for ${event.event_type}:`, error);
        }
      });
    }
  }

  /**
   * Process a JSON line string.
   */
  processLine(line: string): void {
    const event = EventParser.parseLine(line);
    if (event) {
      this.processEvent(event);
    }
  }

  /**
   * Process multiple JSON lines.
   */
  processLines(text: string): void {
    const events = EventParser.parseLines(text);
    events.forEach(event => this.processEvent(event));
  }
}