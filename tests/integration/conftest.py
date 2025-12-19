"""
Integration test configuration and fixtures.
"""

import pytest
import tempfile
import subprocess
import time
import threading
import shutil
from pathlib import Path
from typing import Generator, Optional

from controller.main import ProjectController


@pytest.fixture(scope="session")
def integration_test_dir() -> Generator[Path, None, None]:
    """Create a session-wide temporary directory for integration tests."""
    with tempfile.TemporaryDirectory(prefix="ai_project_integration_") as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def project_workspace(integration_test_dir: Path) -> Generator[Path, None, None]:
    """Create a temporary workspace for each test."""
    workspace = integration_test_dir / f"workspace_{id(threading.current_thread())}"
    workspace.mkdir(exist_ok=True)

    # Copy test fixtures to workspace
    fixtures_dir = Path(__file__).parent / "fixtures"
    if fixtures_dir.exists():
        for fixture_file in fixtures_dir.glob("*.yaml"):
            shutil.copy2(fixture_file, workspace / fixture_file.name)

    yield workspace

    # Cleanup
    if workspace.exists():
        shutil.rmtree(workspace, ignore_errors=True)


@pytest.fixture
def simple_project_plan(project_workspace: Path) -> Path:
    """Get path to simple project plan."""
    plan_path = project_workspace / "simple_project.yaml"
    if not plan_path.exists():
        pytest.skip("Simple project fixture not found")
    return plan_path


@pytest.fixture
def multi_phase_project_plan(project_workspace: Path) -> Path:
    """Get path to multi-phase project plan."""
    plan_path = project_workspace / "multi_phase_project.yaml"
    if not plan_path.exists():
        pytest.skip("Multi-phase project fixture not found")
    return plan_path


@pytest.fixture
def controller_with_simple_project(simple_project_plan: Path, project_workspace: Path) -> Generator[ProjectController, None, None]:
    """Create a project controller with simple project initialized."""
    state_dir = project_workspace / "state"
    state_dir.mkdir(exist_ok=True)

    controller = ProjectController(
        plan_path=str(simple_project_plan),
        state_path=str(state_dir),
        demo_mode=True
    )

    # Initialize the controller
    success = controller.initialize()
    if not success:
        pytest.skip("Failed to initialize controller with simple project")

    yield controller

    # Cleanup
    try:
        controller.cleanup()
    except Exception:
        pass
    
    # Ensure all logging handlers are closed
    import logging
    logging.shutdown()


@pytest.fixture
def controller_with_multi_phase_project(multi_phase_project_plan: Path, project_workspace: Path) -> Generator[ProjectController, None, None]:
    """Create a project controller with multi-phase project initialized."""
    state_dir = project_workspace / "state"
    state_dir.mkdir(exist_ok=True)

    controller = ProjectController(
        plan_path=str(multi_phase_project_plan),
        state_path=str(state_dir),
        demo_mode=True
    )

    # Initialize the controller
    success = controller.initialize()
    if not success:
        pytest.skip("Failed to initialize controller with multi-phase project")

    yield controller

    # Cleanup
    try:
        controller.cleanup()
    except Exception:
        pass
    
    # Ensure all logging handlers are closed
    import logging
    logging.shutdown()


class TestServer:
    """Simple test server for integration tests."""

    def __init__(self, port: int = 8888, docroot: Optional[Path] = None):
        self.port = port
        self.docroot = docroot or Path.cwd()
        self.process: Optional[subprocess.Popen] = None
        self.url = f"http://localhost:{port}"

    def start(self) -> bool:
        """Start the test server."""
        try:
            self.process = subprocess.Popen(
                ["python", "-m", "http.server", str(self.port)],
                cwd=str(self.docroot),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            # Wait for server to start
            time.sleep(2)

            # Check if process is still running
            if self.process.poll() is None:
                return True
            else:
                return False

        except Exception:
            return False

    def stop(self):
        """Stop the test server."""
        if self.process:
            try:
                self.process.terminate()
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
            except Exception:
                pass
            finally:
                self.process = None

    def is_running(self) -> bool:
        """Check if server is running."""
        return self.process is not None and self.process.poll() is None


@pytest.fixture
def test_server(project_workspace: Path) -> Generator[TestServer, None, None]:
    """Create and manage a test HTTP server."""
    server = TestServer(port=8888, docroot=project_workspace)

    if server.start():
        yield server
    else:
        pytest.skip("Could not start test server")

    server.stop()


@pytest.fixture
def test_html_content():
    """Simple HTML content for testing."""
    return """
<!DOCTYPE html>
<html>
<head>
    <title>Test Page</title>
</head>
<body>
    <h1>Test Application</h1>
    <div id="content">Welcome to the test application</div>
    <button id="test-button">Click me</button>
    <input id="test-input" type="text" placeholder="Enter text">
    <div id="result"></div>
</body>
</html>
    """.strip()


@pytest.fixture
def setup_test_files(project_workspace: Path, test_html_content: str):
    """Set up test files in the workspace."""
    # Create index.html
    index_html = project_workspace / "index.html"
    index_html.write_text(test_html_content)

    # Create a simple app.js
    app_js = project_workspace / "app.js"
    app_js.write_text("""
document.getElementById('test-button').addEventListener('click', function() {
    document.getElementById('result').textContent = 'Button clicked!';
});

document.getElementById('test-input').addEventListener('input', function(e) {
    document.getElementById('result').textContent = 'Input: ' + e.target.value;
});
    """)

    # Create src directory structure
    src_dir = project_workspace / "src"
    src_dir.mkdir(exist_ok=True)

    (src_dir / "index.html").write_text(test_html_content)
    (src_dir / "app.js").write_text("console.log('App loaded');")
    (src_dir / "styles.css").write_text("body { font-family: Arial; }")
    (src_dir / "features.js").write_text("console.log('Features loaded');")
    (src_dir / "api.js").write_text("console.log('API loaded');")

    # Create tests directory
    tests_dir = project_workspace / "tests"
    tests_dir.mkdir(exist_ok=True)

    (tests_dir / "integration.test.js").write_text("console.log('Integration tests');")


@pytest.fixture
def mock_test_scenario():
    """Mock test scenario for test agent testing."""
    return {
        "scenario_id": "integration-test",
        "scenario_name": "Integration Test Scenario",
        "description": "Test basic page interactions",
        "steps": [
            {
                "action": "navigate",
                "description": "Navigate to test page",
                "parameters": {"url": "http://localhost:8888"}
            },
            {
                "action": "assert_exists",
                "description": "Verify page loaded",
                "parameters": {"selector": "h1"}
            },
            {
                "action": "assert_text",
                "description": "Check page title",
                "parameters": {"text": "Test Application"}
            },
            {
                "action": "click",
                "description": "Click test button",
                "parameters": {"selector": "#test-button"}
            },
            {
                "action": "assert_text",
                "description": "Verify button click result",
                "parameters": {"text": "Button clicked!"}
            }
        ]
    }


@pytest.fixture
def mock_test_definition(mock_test_scenario):
    """Mock test definition for test agent."""
    return {
        "test_id": "integration-test",
        "test_name": "Integration Test",
        "scenarios": [mock_test_scenario]
    }