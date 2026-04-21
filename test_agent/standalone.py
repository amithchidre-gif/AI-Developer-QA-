"""
Standalone Test Agent for independent project testing.

This module provides a standalone test agent that can test completed projects
independently without requiring the full AI Project Controller framework.
"""

import os
import sys
import json
import yaml
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional, Union
from datetime import datetime

try:
    # Try relative import first (for when run as package)
    from .playwright_config import get_playwright_config
    from .runner import TestRunner
    from .results import TestDefinition, TestResult, TestStatus
    from .reports import ReportGenerator, TestRunReport, TestSummary
    from .scenarios import ScenarioExecutor
except ImportError:
    # Fall back to absolute import (for direct execution)
    from playwright_config import get_playwright_config
    from runner import TestRunner
    from results import TestDefinition, TestResult, TestStatus
    from reports import ReportGenerator, TestRunReport, TestSummary
    from scenarios import ScenarioExecutor


class StandaloneTestAgent:
    """
    Standalone test agent for independent project testing.

    Provides methods to test URLs, files, and complete projects with
    comprehensive reporting capabilities.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None, log_level: str = "INFO", event_logger=None, project_id: Optional[str] = None):
        """
        Initialize the standalone test agent.

        Args:
            config: Custom configuration dictionary
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
            event_logger: Optional event logger for emitting JSON events
            project_id: Optional project ID for event correlation
        """
        self.config = config or get_playwright_config()
        
        self.logger = self._setup_logging(log_level)
        self.runner = TestRunner(self.config, event_logger=event_logger, project_id=project_id)
        self.report_generator = ReportGenerator()

    def _setup_logging(self, log_level: str) -> logging.Logger:
        """Set up logging configuration."""
        logger = logging.getLogger("StandaloneTestAgent")
        logger.setLevel(getattr(logging, log_level.upper()))

        # Remove existing handlers
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)

        # Add console handler
        handler = logging.StreamHandler()
        handler.setLevel(getattr(logging, log_level.upper()))
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

        return logger

    def test_url(self, url: str, test_scenarios: List[str]) -> TestRunReport:
        """
        Test a URL with inline test scenarios.

        Args:
            url: URL to test
            test_scenarios: List of scenario descriptions

        Returns:
            TestRunReport: Complete test report
        """
        self.logger.info(f"Testing URL: {url}")
        self.logger.info(f"Scenarios: {len(test_scenarios)}")

        # Create test definition from scenarios
        test_def = TestDefinition(
            test_id="url-test",
            test_name=f"URL Test: {url}",
            description=f"Testing URL {url} with {len(test_scenarios)} scenarios",
            scenarios=[
                {
                    "scenario_id": f"scenario_{i+1}",
                    "scenario_name": scenario,
                    "steps": [
                        {
                            "action": "navigate",
                            "description": f"Navigate to {url}",
                            "url": url
                        }
                    ] + self._parse_scenario_steps(scenario)
                }
                for i, scenario in enumerate(test_scenarios)
            ]
        )

        # Run the test
        result = self.runner.run_test(test_def, url)

        # Create report
        return self._create_report([result])

    def test_from_file(self, test_file_path: str, base_url: str) -> TestRunReport:
        """
        Test using scenarios from a YAML file.

        Args:
            test_file_path: Path to YAML test file
            base_url: Base URL for tests

        Returns:
            TestRunReport: Complete test report
        """
        self.logger.info(f"Testing from file: {test_file_path}")
        self.logger.info(f"Base URL: {base_url}")

        # Load test definitions from file
        test_definitions = self._load_test_definitions(test_file_path)

        # Run all tests
        results = []
        for test_def in test_definitions:
            result = self.runner.run_test(test_def, base_url)
            results.append(result)

        # Create report
        return self._create_report(results)

    def test_project(self, project_path: str) -> TestRunReport:
        """
        Test a complete project by auto-discovering test files.

        Args:
            project_path: Path to project directory

        Returns:
            TestRunReport: Complete test report
        """
        self.logger.info(f"Testing project: {project_path}")

        project_path = Path(project_path)
        if not project_path.exists():
            raise FileNotFoundError(f"Project path does not exist: {project_path}")

        # Auto-discover test files
        test_files = self._discover_test_files(project_path)
        self.logger.info(f"Found {len(test_files)} test files")

        # Load all test definitions
        all_test_definitions = []
        for test_file in test_files:
            try:
                test_definitions = self._load_test_definitions(str(test_file))
                all_test_definitions.extend(test_definitions)
            except Exception as e:
                try:
                    self.logger.warning(f"Failed to load test file {test_file}: {e}")
                except UnicodeEncodeError:
                    self.logger.warning(f"Failed to load test file {str(test_file).encode('ascii', 'ignore').decode('ascii')}: {str(e).encode('ascii', 'ignore').decode('ascii')}")

        if not all_test_definitions:
            raise ValueError(f"No valid test definitions found in project: {project_path}")

        # Determine base URL (look for config or use localhost)
        base_url = self._determine_base_url(project_path)

        # Run all tests
        results = []
        for test_def in all_test_definitions:
            result = self.runner.run_test(test_def, base_url)
            results.append(result)

        # Create report
        return self._create_report(results)

    def _parse_scenario_steps(self, scenario: str) -> List[Dict[str, Any]]:
        """
        Parse a natural language scenario into executable steps.

        This is a simplified parser - in a real implementation, this would
        use more sophisticated NLP to parse the scenario.
        """
        steps = []

        # Simple keyword-based parsing
        if "navigate" in scenario.lower():
            # Navigation step already added
            pass
        if "click" in scenario.lower():
            # Extract element to click
            steps.append({
                "action": "click",
                "description": f"Click element in scenario: {scenario}",
                "selector": self._extract_selector(scenario)
            })
        if "loads" in scenario.lower() or "load" in scenario.lower():
            # Handle loading scenarios
            steps.append({
                "action": "assert_exists",
                "description": f"Verify page loads: {scenario}",
                "selector": "body"
            })
        if "verify" in scenario.lower() or "check" in scenario.lower():
            if "title" in scenario.lower():
                steps.append({
                    "action": "assert_title",
                    "description": f"Verify title in scenario: {scenario}",
                    "title": self._extract_title(scenario)
                })
            else:
                steps.append({
                    "action": "assert_visible",
                    "description": f"Verify element visible: {scenario}",
                    "selector": self._extract_selector(scenario)
                })

        return steps

    def _extract_selector(self, scenario: str) -> str:
        """Extract CSS selector from scenario (simplified)."""
        # This is a very basic implementation
        # In a real system, this would use NLP or predefined mappings
        if "button" in scenario.lower():
            return "button"
        elif "link" in scenario.lower():
            return "a"
        elif "input" in scenario.lower():
            return "input"
        else:
            return "[data-testid]"  # Generic selector

    def _extract_title(self, scenario: str) -> str:
        """Extract expected title from scenario (simplified)."""
        # Look for quoted text
        import re
        match = re.search(r"'([^']*)'|\"([^\"]*)\"", scenario)
        if match:
            return match.group(1) or match.group(2)
        return "Expected Title"

    def _load_test_definitions(self, test_file_path: str) -> List[TestDefinition]:
        """Load test definitions from YAML file."""
        with open(test_file_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)

        test_definitions = []
        for test_data in data.get('tests', []):
            test_def = TestDefinition(
                test_id=test_data['id'],
                test_name=test_data['name'],
                description=test_data.get('description', ''),
                scenarios=test_data['scenarios'],
                timeout=test_data.get('timeout', 30000),
                critical=test_data.get('critical', False),
                tags=test_data.get('tags', []),
                metadata=test_data.get('metadata', {})
            )
            test_definitions.append(test_def)

        return test_definitions

    def _discover_test_files(self, project_path: Path) -> List[Path]:
        """Discover test files in project directory."""
        test_files = []

        # Common test file patterns
        patterns = [
            "**/tests/**/*.yaml",
            "**/tests/**/*.yml",
            "**/test/**/*.yaml",
            "**/test/**/*.yml",
            "**/*test*.yaml",
            "**/*test*.yml",
            "**/specs/**/*.yaml",
            "**/specs/**/*.yml"
        ]

        for pattern in patterns:
            test_files.extend(project_path.glob(pattern))

        # Remove duplicates
        return list(set(test_files))

    def _determine_base_url(self, project_path: Path) -> str:
        """Determine base URL for project testing."""
        # Look for common config files
        config_files = [
            "package.json",
            "config.json",
            ".env",
            "docker-compose.yml"
        ]

        for config_file in config_files:
            config_path = project_path / config_file
            if config_path.exists():
                try:
                    if config_file.endswith('.json'):
                        with open(config_path, 'r', encoding='utf-8') as f:
                            config = json.load(f)
                        if 'homepage' in config:
                            return config['homepage']
                        if 'url' in config:
                            return config['url']
                    elif config_file == '.env':
                        with open(config_path, 'r', encoding='utf-8') as f:
                            for line in f:
                                if line.startswith('URL=') or line.startswith('BASE_URL='):
                                    return line.split('=', 1)[1].strip()
                    elif config_file == 'docker-compose.yml':
                        with open(config_path, 'r', encoding='utf-8') as f:
                            compose_data = yaml.safe_load(f)
                        if 'services' in compose_data:
                            for service_name, service_config in compose_data['services'].items():
                                if 'ports' in service_config:
                                    return f"http://localhost:{service_config['ports'][0].split(':')[0]}"
                except Exception:
                    pass

        # Default to localhost
        return "http://localhost:3000"

    def _create_report(self, results: List[TestResult]) -> TestRunReport:
        """Create a test run report from results."""
        # Convert TestResult objects to dictionaries for ReportGenerator
        result_dicts = []
        for result in results:
            result_dict = {
                "test_id": result.test_id,
                "test_name": result.test_name,
                "status": result.status,
                "duration": result.duration,
                "scenarios": result.scenarios,
                "screenshots": result.screenshots,
                "video": result.video_path,
                "error_message": result.error_message,
                "timestamp": result.timestamp
            }
            result_dicts.append(result_dict)

        # Generate report using ReportGenerator
        test_run_id = f"run-{int(datetime.now().timestamp())}"
        
        # Count scenarios across all test results
        all_scenarios = []
        for result in results:
            all_scenarios.extend(result.scenarios)
        
        summary = TestSummary(
            total_tests=len(all_scenarios),
            passed=sum(1 for s in all_scenarios if s.status == TestStatus.PASSED),
            failed=sum(1 for s in all_scenarios if s.status == TestStatus.FAILED),
            skipped=sum(1 for s in all_scenarios if s.status == TestStatus.SKIPPED),
            duration=sum(r.duration for r in results)
        )

        return TestRunReport(
            test_run_id=test_run_id,
            timestamp=datetime.now().isoformat(),
            summary=summary,
            tests=[self._convert_to_report_result(r) for r in results]
        )

    def _convert_to_report_result(self, result: TestResult) -> 'reports.TestResult':
        """Convert TestResult to reports.TestResult."""
        try:
            from .reports import TestResult as ReportTestResult
        except ImportError:
            from reports import TestResult as ReportTestResult
        return ReportTestResult(
            id=result.test_id,
            name=result.test_name,
            status=result.status,
            duration=result.duration,
            scenarios=result.scenarios,
            screenshots=result.screenshots,
            video=result.video_path,
            error_message=result.error_message,
            timestamp=result.timestamp
        )