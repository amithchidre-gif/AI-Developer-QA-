"""
Data structures for Playwright test results.

This module defines the data structures used to represent test execution results,
scenarios, and reporting data.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime


@dataclass
class ScenarioResult:
    """Result of a single test scenario execution."""
    scenario_id: str
    scenario_name: str
    status: str  # PASSED, FAILED, SKIPPED, ERROR
    duration: float
    steps_executed: int
    steps_failed: int
    error_message: Optional[str] = None
    error_details: Optional[Dict[str, Any]] = None
    screenshots: List[str] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class TestResult:
    """Result of a complete test execution."""
    test_id: str
    test_name: str
    status: str  # PASSED, FAILED, SKIPPED, ERROR
    duration: float
    scenarios: List[ScenarioResult] = field(default_factory=list)
    screenshots: List[str] = field(default_factory=list)
    video_path: Optional[str] = None
    error_message: Optional[str] = None
    error_details: Optional[Dict[str, Any]] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TestSuiteResult:
    """Result of a test suite execution."""
    suite_name: str
    total_tests: int
    passed_tests: int
    failed_tests: int
    skipped_tests: int
    error_tests: int
    total_duration: float
    results: List[TestResult] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def success_rate(self) -> float:
        """Calculate success rate as percentage."""
        if self.total_tests == 0:
            return 0.0
        return (self.passed_tests / self.total_tests) * 100.0


@dataclass
class TestDefinition:
    """Definition of a test to be executed."""
    test_id: str
    test_name: str
    description: str
    scenarios: List[Dict[str, Any]]
    timeout: int = 30000  # milliseconds
    retries: int = 0
    critical: bool = False
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TestStep:
    """Definition of a single test step."""
    step_type: str  # navigate, click, type, assert, wait, etc.
    description: str
    parameters: Dict[str, Any]
    timeout: Optional[int] = None
    critical: bool = True
    screenshot_before: bool = False
    screenshot_after: bool = False


@dataclass
class TestScenario:
    """Definition of a test scenario."""
    scenario_id: str
    scenario_name: str
    description: str
    steps: List[TestStep]
    timeout: int = 30000  # milliseconds
    critical: bool = False
    tags: List[str] = field(default_factory=list)


@dataclass
class ExecutionContext:
    """Context information for test execution."""
    test_id: str
    scenario_id: Optional[str] = None
    browser_name: str = "chromium"
    base_url: str = "http://localhost:8000"
    viewport: Dict[str, int] = field(default_factory=lambda: {"width": 1280, "height": 720})
    user_agent: Optional[str] = None
    extra_http_headers: Dict[str, str] = field(default_factory=dict)
    cookies: List[Dict[str, Any]] = field(default_factory=list)
    storage_state: Optional[Dict[str, Any]] = None


@dataclass
class ErrorDetails:
    """Detailed error information."""
    error_type: str  # TIMEOUT, SELECTOR, NAVIGATION, ASSERTION, UNEXPECTED
    error_message: str
    stack_trace: Optional[str] = None
    selector: Optional[str] = None
    url: Optional[str] = None
    screenshot_path: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    additional_data: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ReportConfig:
    """Configuration for report generation."""
    output_format: str = "json"  # json, html, markdown, all
    output_path: str = "./test-results"
    include_screenshots: bool = True
    include_videos: bool = False
    include_logs: bool = True
    include_metadata: bool = True
    generate_summary: bool = True
    compress_assets: bool = False


# Status constants
class TestStatus:
    """Test execution status constants."""
    PENDING = "PENDING"
    PASSED = "PASSED"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"
    ERROR = "ERROR"
    TIMEOUT = "TIMEOUT"


class ErrorType:
    """Error type constants."""
    TIMEOUT = "TIMEOUT"
    SELECTOR = "SELECTOR"
    NAVIGATION = "NAVIGATION"
    ASSERTION = "ASSERTION"
    NETWORK = "NETWORK"
    JAVASCRIPT = "JAVASCRIPT"
    UNEXPECTED = "UNEXPECTED"


# Utility functions
def create_error_details(
    error_type: str,
    error_message: str,
    stack_trace: Optional[str] = None,
    **kwargs
) -> ErrorDetails:
    """Create an ErrorDetails instance with common parameters."""
    return ErrorDetails(
        error_type=error_type,
        error_message=error_message,
        stack_trace=stack_trace,
        **kwargs
    )


def calculate_duration(start_time: datetime, end_time: Optional[datetime] = None) -> float:
    """Calculate duration in seconds between two timestamps."""
    if end_time is None:
        end_time = datetime.now()
    return (end_time - start_time).total_seconds()


def format_duration(seconds: float) -> str:
    """Format duration in human-readable format."""
    if seconds < 1.0:
        return ".1f"
    elif seconds < 60.0:
        return ".1f"
    else:
        minutes = int(seconds // 60)
        remaining_seconds = seconds % 60
        return f"{minutes}m {remaining_seconds:.1f}s"