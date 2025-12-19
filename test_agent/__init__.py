"""
Test Agent Package

This package provides tools for automated testing using natural language scenarios.
"""

from .scenarios import ScenarioExecutor
from .selectors import smart_selector
from .actions import action_registry, Action
from .results import TestStatus, ScenarioResult, TestResult, TestDefinition
from .playwright_config import get_playwright_config
from .runner import TestRunner
from .reports import ReportGenerator
from .standalone import StandaloneTestAgent

__all__ = [
    'ScenarioExecutor',
    'smart_selector',
    'action_registry',
    'Action',
    'TestStatus',
    'ScenarioResult',
    'TestResult',
    'TestDefinition',
    'get_playwright_config',
    'TestRunner',
    'ReportGenerator',
    'StandaloneTestAgent'
]