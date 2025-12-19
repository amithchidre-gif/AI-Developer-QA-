"use strict";
/**
 * Event schema for AI Project Controller VS Code Extension.
 *
 * This module defines TypeScript interfaces for parsing and handling
 * project execution events streamed from the CLI in JSON Lines format.
 */
Object.defineProperty(exports, "__esModule", { value: true });
exports.EventStreamProcessor = exports.EventParser = exports.isTestCompletedEvent = exports.isProgressUpdateEvent = exports.isTaskFailedEvent = exports.isTaskCompletedEvent = exports.isTaskStartedEvent = exports.isPhaseStartedEvent = exports.isProjectFailedEvent = exports.isProjectCompletedEvent = exports.isProjectStartedEvent = exports.isEvent = exports.EventType = void 0;
/**
 * Enumeration of all possible event types.
 */
var EventType;
(function (EventType) {
    EventType["PROJECT_STARTED"] = "project_started";
    EventType["PROJECT_COMPLETED"] = "project_completed";
    EventType["PROJECT_FAILED"] = "project_failed";
    EventType["PHASE_STARTED"] = "phase_started";
    EventType["PHASE_COMPLETED"] = "phase_completed";
    EventType["PHASE_FAILED"] = "phase_failed";
    EventType["TASK_STARTED"] = "task_started";
    EventType["TASK_COMPLETED"] = "task_completed";
    EventType["TASK_FAILED"] = "task_failed";
    EventType["TASK_FIXING"] = "task_fixing";
    EventType["TEST_STARTED"] = "test_started";
    EventType["TEST_COMPLETED"] = "test_completed";
    EventType["TEST_FAILED"] = "test_failed";
    EventType["PROGRESS_UPDATE"] = "progress_update";
})(EventType = exports.EventType || (exports.EventType = {}));
/**
 * Type guard to check if an object is a valid event.
 */
function isEvent(obj) {
    return obj &&
        typeof obj.event_type === 'string' &&
        typeof obj.timestamp === 'string' &&
        typeof obj.project_id === 'string' &&
        Object.values(EventType).includes(obj.event_type);
}
exports.isEvent = isEvent;
/**
 * Type guard for specific event types.
 */
function isProjectStartedEvent(event) {
    return event.event_type === EventType.PROJECT_STARTED;
}
exports.isProjectStartedEvent = isProjectStartedEvent;
function isProjectCompletedEvent(event) {
    return event.event_type === EventType.PROJECT_COMPLETED;
}
exports.isProjectCompletedEvent = isProjectCompletedEvent;
function isProjectFailedEvent(event) {
    return event.event_type === EventType.PROJECT_FAILED;
}
exports.isProjectFailedEvent = isProjectFailedEvent;
function isPhaseStartedEvent(event) {
    return event.event_type === EventType.PHASE_STARTED;
}
exports.isPhaseStartedEvent = isPhaseStartedEvent;
function isTaskStartedEvent(event) {
    return event.event_type === EventType.TASK_STARTED;
}
exports.isTaskStartedEvent = isTaskStartedEvent;
function isTaskCompletedEvent(event) {
    return event.event_type === EventType.TASK_COMPLETED;
}
exports.isTaskCompletedEvent = isTaskCompletedEvent;
function isTaskFailedEvent(event) {
    return event.event_type === EventType.TASK_FAILED;
}
exports.isTaskFailedEvent = isTaskFailedEvent;
function isProgressUpdateEvent(event) {
    return event.event_type === EventType.PROGRESS_UPDATE;
}
exports.isProgressUpdateEvent = isProgressUpdateEvent;
function isTestCompletedEvent(event) {
    return event.event_type === EventType.TEST_COMPLETED;
}
exports.isTestCompletedEvent = isTestCompletedEvent;
/**
 * Event parser for processing JSON Lines input.
 */
class EventParser {
    /**
     * Parse a single JSON line into an Event object.
     */
    static parseLine(line) {
        try {
            const obj = JSON.parse(line.trim());
            if (isEvent(obj)) {
                return obj;
            }
            console.warn('Invalid event structure:', obj);
            return null;
        }
        catch (error) {
            console.error('Failed to parse event line:', error, line);
            return null;
        }
    }
    /**
     * Parse multiple JSON lines into an array of Events.
     */
    static parseLines(text) {
        return text
            .split('\n')
            .filter(line => line.trim().length > 0)
            .map(line => this.parseLine(line))
            .filter((event) => event !== null);
    }
}
exports.EventParser = EventParser;
/**
 * Event stream processor for real-time event handling.
 */
class EventStreamProcessor {
    constructor() {
        this.eventHandlers = new Map();
    }
    /**
     * Register an event handler for a specific event type.
     */
    on(eventType, handler) {
        if (!this.eventHandlers.has(eventType)) {
            this.eventHandlers.set(eventType, []);
        }
        this.eventHandlers.get(eventType).push(handler);
    }
    /**
     * Process a single event by calling all registered handlers.
     */
    processEvent(event) {
        const handlers = this.eventHandlers.get(event.event_type);
        if (handlers) {
            handlers.forEach(handler => {
                try {
                    handler(event);
                }
                catch (error) {
                    console.error(`Error in event handler for ${event.event_type}:`, error);
                }
            });
        }
    }
    /**
     * Process a JSON line string.
     */
    processLine(line) {
        const event = EventParser.parseLine(line);
        if (event) {
            this.processEvent(event);
        }
    }
    /**
     * Process multiple JSON lines.
     */
    processLines(text) {
        const events = EventParser.parseLines(text);
        events.forEach(event => this.processEvent(event));
    }
}
exports.EventStreamProcessor = EventStreamProcessor;
//# sourceMappingURL=events.js.map