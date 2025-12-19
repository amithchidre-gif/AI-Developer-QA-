"""
Event-based output system for AI Project Controller CLI.

This module provides a minimal, extensible JSON event schema for streaming
real-time updates to stdout, supporting future UIs (VS Code, Web, CI).
"""

import json
import sys
import time
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class BaseEvent:
    """Base event with common fields."""
    event_type: str
    timestamp: str
    project_id: str
    session_id: str

    def to_json(self) -> str:
        """Convert event to JSON string."""
        return json.dumps(asdict(self), separators=(',', ':'))


class EventEmitter:
    """Handles streaming events to stdout."""

    def __init__(self, project_id: str, session_id: str):
        self.project_id = project_id
        self.session_id = session_id

    def emit(self, event_type: str, **kwargs) -> None:
        """Emit an event with the given type and additional fields."""
        event_data = {
            'event_type': event_type,
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'project_id': self.project_id,
            'session_id': self.session_id,
            **kwargs
        }

        # Stream to stdout as line-delimited JSON
        print(json.dumps(event_data, separators=(',', ':')), flush=True)

    # Project Events
    def project_started(self, project_name: str, total_phases: int, total_tasks: int):
        self.emit('project_started', project_name=project_name,
                 total_phases=total_phases, total_tasks=total_tasks)

    def project_completed(self, duration: float, total_tasks_completed: int):
        self.emit('project_completed', duration=duration,
                 total_tasks_completed=total_tasks_completed)

    def project_failed(self, error_message: str, failed_at_phase: Optional[str] = None):
        self.emit('project_failed', error_message=error_message,
                 failed_at_phase=failed_at_phase)

    # Phase Events
    def phase_started(self, phase_id: str, phase_name: str, phase_index: int, total_phases: int):
        self.emit('phase_started', phase_id=phase_id, phase_name=phase_name,
                 phase_index=phase_index, total_phases=total_phases)

    def phase_completed(self, phase_id: str, duration: float):
        self.emit('phase_completed', phase_id=phase_id, duration=duration)

    def phase_failed(self, phase_id: str, error_message: str):
        self.emit('phase_failed', phase_id=phase_id, error_message=error_message)

    # Task Events
    def task_started(self, phase_id: str, task_id: str, task_description: str):
        self.emit('task_started', phase_id=phase_id, task_id=task_id,
                 task_description=task_description)

    def task_completed(self, phase_id: str, task_id: str, duration: float):
        self.emit('task_completed', phase_id=phase_id, task_id=task_id, duration=duration)

    def task_failed(self, phase_id: str, task_id: str, error_message: str, attempt: int):
        self.emit('task_failed', phase_id=phase_id, task_id=task_id,
                 error_message=error_message, attempt=attempt)

    # Test Events
    def test_started(self, test_suite_name: str):
        self.emit('test_started', test_suite_name=test_suite_name)

    def test_completed(self, test_suite_name: str, passed: int, failed: int,
                      duration: float, report_path: Optional[str] = None):
        self.emit('test_completed', test_suite_name=test_suite_name, passed=passed,
                 failed=failed, duration=duration, report_path=report_path)

    def test_failed(self, test_suite_name: str, error_message: str):
        self.emit('test_failed', test_suite_name=test_suite_name, error_message=error_message)

    def scenario_started(self, scenario_name: str, scenario_description: str):
        self.emit('scenario_started', scenario_name=scenario_name,
                 scenario_description=scenario_description)

    def scenario_completed(self, scenario_name: str, passed: bool, duration: float):
        self.emit('scenario_completed', scenario_name=scenario_name,
                 passed=passed, duration=duration)

    def scenario_failed(self, scenario_name: str, error_message: str):
        self.emit('scenario_failed', scenario_name=scenario_name, error_message=error_message)

    # Logging Events
    def log(self, level: str, message: str, component: Optional[str] = None):
        self.emit('log', level=level, message=message, component=component)

    def warning(self, message: str, component: Optional[str] = None):
        self.emit('warning', message=message, component=component)

    def error(self, message: str, component: Optional[str] = None, stack_trace: Optional[str] = None):
        self.emit('error', message=message, component=component, stack_trace=stack_trace)


# Example usage
if __name__ == '__main__':
    # Create emitter for a project run
    emitter = EventEmitter(project_id='proj-123', session_id='session-456')

    # Simulate a project run
    emitter.project_started('my-web-app', 3, 7)
    emitter.log('info', 'Initializing project controller', 'controller')

    emitter.phase_started('setup', 'Project Setup', 1, 3)
    emitter.task_started('setup', 'init_project', 'Initialize Next.js project')
    time.sleep(0.1)  # Simulate work
    emitter.task_completed('setup', 'init_project', 45.0)
    emitter.phase_completed('setup', 44.9)

    emitter.phase_started('core_features', 'Core Features', 2, 3)
    emitter.task_started('core_features', 'create_pages', 'Create main pages')
    time.sleep(0.1)
    emitter.task_completed('core_features', 'create_pages', 89.7)
    emitter.phase_completed('core_features', 89.9)

    emitter.phase_started('testing', 'Testing', 3, 3)
    emitter.test_started('integration_tests')
    emitter.scenario_started('homepage_loads', 'Verify homepage loads correctly')
    emitter.scenario_completed('homepage_loads', True, 2.6)
    emitter.test_completed('integration_tests', 1, 0, 2.6, './test-reports/test-report.html')
    emitter.phase_completed('testing', 7.0)

    emitter.project_completed(142.3, 7)