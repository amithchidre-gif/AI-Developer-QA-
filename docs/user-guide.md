# AI Project Controller User Guide

## Table of Contents

1. [Introduction](#introduction)
2. [Quick Start](#quick-start)
3. [VS Code Extension](#vs-code-extension)
   - [Installation](#installation)
   - [Commands](#commands)
   - [Configuration](#configuration)
4. [Project Management](#project-management)
   - [Creating Projects](#creating-projects)
   - [Project Presets](#project-presets)
   - [Project Execution](#project-execution)
   - [Monitoring Progress](#monitoring-progress)
   - [Pausing and Resuming](#pausing-and-resuming)
5. [Testing Features](#testing-features)
   - [Standalone Test Agent](#standalone-test-agent)
   - [Test Scenarios](#test-scenarios)
   - [Report Generation](#report-generation)
6. [CLI Commands Reference](#cli-commands-reference)
   - [Global Options](#global-options)
   - [init-project](#init-project)
   - [start](#start)
   - [status](#status)
   - [resume](#resume)
   - [test-only](#test-only)
   - [validate](#validate)
   - [dashboard](#dashboard)
   - [list-presets](#list-presets)
7. [Configuration](#configuration)
   - [Environment Setup](#environment-setup)
   - [Project Configuration](#project-configuration)
   - [Agent Configuration](#agent-configuration)
8. [Advanced Features](#advanced-features)
   - [Error Recovery](#error-recovery)
   - [Dependency Management](#dependency-management)
   - [Custom Agents](#custom-agents)
   - [State Management](#state-management)
9. [Troubleshooting](#troubleshooting)
10. [Best Practices](#best-practices)

## Introduction

AI Project Controller is an intelligent orchestration system that coordinates multiple AI agents to execute complex software development projects. It provides comprehensive project management, automated testing, error recovery, and real-time monitoring capabilities.

### Key Features

- **🤖 Multi-Agent Coordination**: Orchestrate different AI agents (Copilot, Roo, etc.)
- **📋 Project Presets**: Ready-to-use templates for common project types
- **🧪 Automated Testing**: Built-in testing with Playwright integration
- **💻 VS Code Integration**: Seamless development experience with extension
- **📊 Real-Time Monitoring**: Live progress tracking and status updates
- **🔄 Error Recovery**: Automatic error detection and retry mechanisms
- **💾 State Persistence**: Resume projects after interruptions
- **🎯 Rich CLI**: Intuitive command-line interface with comprehensive help
- **⚡ Quick Start**: One-click project initialization with smart defaults

## Quick Start

### Prerequisites

- Python 3.8 or higher
- Git
- Node.js (for web development projects)
- Playwright (automatically installed)

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd ai-project-controller

# Install dependencies
pip install -e .

# Verify installation
python -m cli.main --version
```

### VS Code Extension (Recommended)

For the best experience, install the AI Project Controller VS Code extension:

1. Download `ai-project-controller-0.1.0.vsix` from the releases
2. In VS Code: `Extensions → Install from VSIX...`
3. Or via CLI: `code --install-extension ai-project-controller-0.1.0.vsix`

### Your First Project

#### Using VS Code Extension (Recommended)

1. **Quick Start**: Press `Ctrl+Shift+P`, type "AI Project Controller: Quick Start"
   - Automatically uses your workspace name as project name
   - Uses last selected preset or default (web-app)
   - Starts immediately with no prompts

2. **Interactive Start**: "AI Project Controller: Start"
   - Choose between existing plan files or presets
   - Guided selection with visual feedback

#### Using CLI

```bash
# List available presets
python -m cli.main list-presets

# Start with a preset
python -m cli.main start --preset web-app --project-name "my-app"

# Start with custom plan
python -m cli.main start --plan plans/my-project.yaml

# Monitor progress
python -m cli.main status --json

# View rich dashboard
python -m cli.main dashboard
```

## ⚠️ Important: VS Code Extension Usage

**This is a VS Code Extension - NOT a Chat Command!**

If you're using the VS Code extension:

1. **Open Command Palette**: Press `Ctrl+Shift+P` (Windows/Linux) or `Cmd+Shift+P` (Mac)
2. **Type**: "AI Project Controller"
3. **Select** the command you want from the dropdown

**❌ Don't try to use this in Copilot Chat** - the extension commands only work through the Command Palette!

**✅ Use the Command Palette** - that's where VS Code extensions are accessed.

The extension will show a welcome message on first use to guide you.

## VS Code Extension

The AI Project Controller VS Code extension provides seamless integration with your development workflow, offering intuitive UI and real-time progress tracking.

### Installation

1. Download the `.vsix` file from releases
2. In VS Code: `Extensions → Install from VSIX...`
3. Or: `code --install-extension ai-project-controller-0.1.0.vsix`

### Commands

| Command | Description | Keybinding |
|---------|-------------|------------|
| `AI Project Controller: Quick Start (Auto-Setup)` | Start project with auto-generated name and default preset | |
| `AI Project Controller: Start New Project (Interactive)` | Interactive project start (file or preset selection) | |
| `AI Project Controller: Initialize New Project` | Initialize new project structure | |
| `AI Project Controller: Run Test Suite` | Execute tests on completed project | |
| `AI Project Controller: Show Project Status` | Display current project status | |
| `AI Project Controller: Show Live Dashboard` | Open rich monitoring dashboard | |

### Configuration

Configure extension behavior in VS Code settings:

```json
{
  "aiProjectController.defaultPreset": "web-app",
  "aiProjectController.rememberChoice": true,
  "aiProjectController.autoGenerateName": true
}
```

### Features

- **🎯 Smart Defaults**: Remembers your last choices and preferences
- **📊 Real-Time Progress**: Live progress tracking with phase/task updates
- **🔔 Confidence Messages**: Professional notifications for important moments
- **📁 File Picker**: Easy selection of YAML project plans
- **🎨 Preset Gallery**: Visual selection of project templates
- **🔄 Auto-Retry**: Intelligent failure recovery with user feedback

### Usage Examples

#### Quick Start (Zero Configuration)
1. Open any folder in VS Code
2. `Ctrl+Shift+P` → "AI Project Controller: Quick Start"
3. Project starts immediately with smart defaults

#### Interactive Start
1. `Ctrl+Shift+P` → "AI Project Controller: Start"
2. Choose: "Use Existing Plan" or "Use Preset"
3. Follow guided prompts

#### Monitoring Progress
- View real-time updates in output channel
- Status bar shows current operation
- Progress notifications for long-running tasks
- Automatic reassurance messages for extended operations

## Project Management

### Creating Projects

#### Using Presets (Recommended)

The AI Project Controller includes several ready-to-use presets for common project types:

```bash
# List available presets
python -m cli.main list-presets

# Start project with preset
python -m cli.main start --preset web-app --project-name "my-app"
```

**Available Presets:**

| Preset | Description | Use Case |
|--------|-------------|----------|
| `web-app` | Complete web application with React/Next.js/Vue.js | Full-stack web development |
| `api` | REST API with Express/FastAPI/Django | Backend API services |
| `test-only` | Comprehensive testing suite | Testing existing applications |
| `regression` | Regression testing on existing projects | Quality assurance |
| `simple-test` | Basic test execution | Quick validation |

#### Using VS Code Extension

1. **Quick Start**: Automatic project creation with workspace name
2. **Interactive Start**: Choose between file-based plans or presets
3. **Visual Preset Selection**: Browse presets with descriptions and icons

#### Manual Project Creation

Create a `project-plan.yaml` file manually:

```yaml
project:
  name: "My Project"
  version: "1.0.0"
  description: "Project description"

environment:
  python_version: "3.11"
  node_version: "18"

phases:
  - id: "setup"
    name: "Project Setup"
    tasks:
      - id: "init-repo"
        name: "Initialize Git Repository"
        agent: "manual"
        command: "git init"

  - id: "development"
    name: "Development Phase"
    tasks:
      - id: "create-app"
        name: "Create Application"
        agent: "copilot"
        description: "Create a basic web application"
        dependencies: ["init-repo"]

config:
  max_retries: 3
  timeout: 300
```

### Project Plans

Project plans are YAML files that define:

#### Project Metadata
```yaml
project:
  name: "Project Name"
  version: "1.0.0"
  description: "Project description"
  repository: "https://github.com/user/repo"
  author: "Your Name"
```

#### Environment Configuration
```yaml
environment:
  python_version: "3.11"
  node_version: "18"
  os: "linux"  # linux, macos, windows
  dependencies:
    - "requests==2.31.0"
    - "fastapi==0.104.1"
```

#### Phase Definitions
```yaml
phases:
  - id: "setup"
    name: "Setup Phase"
    description: "Initialize project structure"
    tasks:
      - id: "task-1"
        name: "Task Name"
        agent: "copilot"  # copilot, roo, manual
        description: "Task description"
        command: "npm install"  # Optional shell command
        model: "gpt-4"  # Optional model specification
        complexity: "medium"  # simple, medium, complex
        dependencies: ["previous-task-id"]  # Task dependencies
        completion_criteria: "code_runs_without_errors"  # success criteria
```

#### Configuration Options
```yaml
config:
  max_retries: 3  # Maximum retry attempts for failed tasks
  timeout: 300  # Task timeout in seconds
  parallel_execution: true  # Allow parallel task execution
  state_backup_interval: 30  # State backup interval in seconds
```

### Project Execution

#### Starting a Project

```bash
# Start with default settings
python -m cli.main start -p plans/my-project.yaml

# Start with custom state directory
python -m cli.main start -p plans/my-project.yaml --state ./my-state

# Start in development mode (no actual execution)
python -m cli.main start -p plans/my-project.yaml --dev

# Start without development server
python -m cli.main start -p plans/my-project.yaml --no-dev
```

#### Execution Options

- `--state DIR`: Custom state directory (default: `.project-state`)
- `--dev`: Development mode - simulate execution without running commands
- `--no-dev`: Skip development server startup
- `--verbose/-v`: Enable verbose logging
- `--quiet/-q`: Minimal output

### Monitoring Progress

#### Status Command

```bash
# Show current project status
python -m cli.main status

# Show detailed status with all tasks
python -m cli.main status --detailed

# Monitor specific state directory
python -m cli.main status --state ./my-state
```

Status output includes:
- Project name and current phase
- Overall progress percentage
- Task completion status
- Current execution time
- Error counts

#### Dashboard Command

```bash
# Start rich dashboard
python -m cli.main dashboard

# Watch mode with auto-refresh
python -m cli.main dashboard --watch --interval 5

# Show detailed view
python -m cli.main dashboard --detailed
```

Dashboard features:
- Real-time progress bars
- Color-coded status indicators
- Task execution timeline
- Error and warning summaries
- Live updates (in watch mode)

### Pausing and Resuming

#### Manual Pause

Projects can be paused by interrupting the execution (Ctrl+C). The system automatically saves state.

#### Resume Execution

```bash
# Resume from saved state
python -m cli.main resume

# Resume specific project
python -m cli.main resume --state ./my-state

# Resume with different options
python -m cli.main resume --dev --verbose
```

Resume automatically detects the last execution point and continues from there.

## Testing Features

### Standalone Test Agent

The standalone test agent allows testing of completed projects independently.

#### Testing URLs

```bash
# Test a URL with inline scenarios
python -m test_agent test-url --url https://my-app.com \
  --scenario "Homepage loads" \
  --scenario "Navigation works" \
  --scenario "Forms submit correctly"

# Test with custom output format
python -m test_agent test-url --url https://my-app.com \
  --scenario "Basic functionality" \
  --output json

# Test with all output formats
python -m test_agent test-url --url https://my-app.com \
  --scenario "Smoke test" \
  --output all
```

#### Testing Local Projects

```bash
# Test project in current directory
python -m test_agent test-project --project-path ./my-app

# Test with custom scenarios file
python -m test_agent test-file --url http://localhost:3000 \
  --scenarios tests/my-scenarios.yaml
```

#### Test Agent Options

- `--url`: Target URL for testing
- `--scenario`: Inline test scenario (can be repeated)
- `--scenarios`: Path to YAML scenarios file
- `--project-path`: Path to project directory
- `--output`: Output format (json, html, markdown, all)
- `--output-dir`: Custom output directory
- `--log-level`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `--quiet`: Minimal console output

### Test Scenarios

Test scenarios can be defined inline or in YAML files.

#### Inline Scenarios

```bash
python -m test_agent test-url --url https://my-app.com \
  --scenario "Navigate to homepage and verify title" \
  --scenario "Click login button and check form appears" \
  --scenario "Submit form with valid data and verify success"
```

#### YAML Scenario Files

Create a `test-scenarios.yaml`:

```yaml
scenarios:
  - name: "Homepage Test"
    description: "Test basic homepage functionality"
    steps:
      - action: "navigate"
        url: "/"
      - action: "verify_title"
        expected: "My App"
      - action: "verify_element"
        selector: ".hero-section"
        visible: true

  - name: "User Registration"
    description: "Test user registration flow"
    steps:
      - action: "navigate"
        url: "/register"
      - action: "fill_form"
        selector: "#registration-form"
        data:
          username: "testuser"
          email: "test@example.com"
          password: "password123"
      - action: "click"
        selector: "button[type='submit']"
      - action: "verify_url"
        expected: "/dashboard"
```

#### Supported Actions

- `navigate`: Navigate to a URL
- `click`: Click an element
- `fill_form`: Fill form fields
- `verify_element`: Verify element presence/visibility
- `verify_text`: Verify text content
- `verify_title`: Verify page title
- `verify_url`: Verify current URL
- `wait`: Wait for element or time
- `screenshot`: Take screenshot

### Report Generation

Test execution generates comprehensive reports in multiple formats.

#### JSON Reports

```json
{
  "test_run_id": "run-1234567890",
  "timestamp": "2025-12-19T10:30:00Z",
  "url": "https://my-app.com",
  "scenarios": [
    {
      "name": "Homepage Test",
      "status": "PASSED",
      "duration": 2.34,
      "steps": [
        {
          "action": "navigate",
          "status": "PASSED",
          "duration": 1.2
        }
      ]
    }
  ],
  "summary": {
    "total": 1,
    "passed": 1,
    "failed": 0,
    "skipped": 0,
    "duration": 2.34
  }
}
```

#### HTML Reports

HTML reports include:
- Executive summary with pass/fail statistics
- Detailed scenario breakdowns
- Screenshots and error details
- Interactive timeline view
- Performance metrics

#### Markdown Reports

Clean text format suitable for documentation:

```markdown
# Test Report: My App Testing

**Test Run ID:** run-1234567890
**Timestamp:** 2025-12-19T10:30:00Z
**URL:** https://my-app.com

## Summary
- **Total Scenarios:** 3
- **Passed:** 2
- **Failed:** 1
- **Duration:** 5.67s

## Scenario Details

### ✅ Homepage Test (2.34s)
- Navigate to homepage: PASSED
- Verify title: PASSED

### ❌ Login Test (2.12s)
- Navigate to login: PASSED
- Fill credentials: PASSED
- Submit form: **FAILED** - Invalid credentials

### ✅ Dashboard Test (1.21s)
- Access dashboard: PASSED
- Verify content: PASSED
```

## CLI Commands Reference

### Global Options

All commands support these global options:

```bash
python -m cli.main [OPTIONS] COMMAND [ARGS]...

Global Options:
  -v, --verbose         Enable verbose logging
  -q, --quiet           Minimal output
  --log-file TEXT       Log to file
  -w, --workspace TEXT  Workspace directory (default: current directory)
  --json                Output in JSON format (for status, validate, test-only commands)
  --version             Show the version and exit
  --help                Show this message and exit
```

### list-presets

List all available project presets.

```bash
python -m cli.main list-presets [OPTIONS]
```

**Examples:**
```bash
# List all presets
python -m cli.main list-presets

# JSON output
python -m cli.main list-presets --json
```

### init-project

Initialize a new project plan.

```bash
python -m cli.main init-project [OPTIONS]

Options:
  --name TEXT           Project name
  --description TEXT    Project description
  --template TEXT       Template to use (deprecated - use presets instead)
  --output TEXT         Output file path
  --interactive         Interactive mode
  --help                Show help
```

**Examples:**
```bash
# Basic project creation
python -m cli.main init-project --name "My App" --description "Web application"

# Interactive mode
python -m cli.main init-project --interactive
```

### start

Start project execution with presets or custom plans.

```bash
python -m cli.main start [OPTIONS]

Options:
  -p, --plan TEXT       Path to project plan YAML file
  --preset TEXT         Use a built-in preset (web-app, api, test-only, regression)
  --project-name TEXT   Project name (required when using --preset)
  --description TEXT    Project description
  --port TEXT           Port for dev server (default: 3000)
  --state TEXT          State directory path (default: .project-state)
  --watch, -w           Watch mode - monitor progress
  --async-mode          Run in background (async)
  --no-demo             Run in real mode (disable demo simulation)
  --events              Stream JSON events to stdout
  --help                Show help
```

**Examples:**
```bash
# Start with preset
python -m cli.main start --preset web-app --project-name "my-app"

# Start with custom plan
python -m cli.main start --plan plans/my-project.yaml

# Start with custom options
python -m cli.main start --preset api --project-name "my-api" --port 8000

# Watch mode with events
python -m cli.main start --preset web-app --project-name "my-app" --watch --events
```
```

**Examples:**
```bash
# Start project execution
python -m cli.main start -p plans/my-project.yaml

# Development mode
python -m cli.main start -p plans/my-project.yaml --dev

# Custom state directory
python -m cli.main start -p plans/my-project.yaml --state ./custom-state
```

### status

Show current project status.

```bash
python -m cli.main status [OPTIONS]

Options:
  --state TEXT          State directory path
  --detailed            Show detailed task information
  --json                Output in JSON format
  --help                Show help
```

**Examples:**
```bash
# Basic status
python -m cli.main status

# Detailed status
python -m cli.main status --detailed

# JSON output
python -m cli.main status --json
```

### resume

Resume paused project execution.

```bash
python -m cli.main resume [OPTIONS]

Options:
  --state TEXT          State directory path
  --dev                 Development mode
  --verbose, -v         Verbose output
  --quiet, -q           Minimal output
  --help                Show help
```

**Examples:**
```bash
# Resume project
python -m cli.main resume

# Resume specific project
python -m cli.main resume --state ./my-project-state
```

### test-only

Run tests on a completed project.

```bash
python -m cli.main test-only [OPTIONS]

Options:
  -u, --url TEXT        URL to test
  -s, --scenarios TEXT  Path to test scenarios YAML file
  --output TEXT         Output format (json, html, markdown, all)
  --output-dir TEXT     Output directory
  --help                Show help
```

**Examples:**
```bash
# Test URL with scenarios file
python -m cli.main test-only -u http://localhost:3000 -s tests/scenarios.yaml

# Test with all output formats
python -m cli.main test-only -u https://my-app.com --output all
```

### validate

Validate project plan syntax and structure.

```bash
python -m cli.main validate [OPTIONS]

Options:
  -p, --plan TEXT       Path to project plan YAML file
  --strict              Strict validation mode
  --help                Show help
```

**Examples:**
```bash
# Validate project plan
python -m cli.main validate -p plans/my-project.yaml

# Strict validation
python -m cli.main validate -p plans/my-project.yaml --strict
```

### dashboard

Rich status dashboard for project monitoring.

```bash
python -m cli.main dashboard [OPTIONS]

Options:
  -s, --state TEXT      State directory path
  -w, --watch           Watch mode with auto-refresh
  -i, --interval INT    Refresh interval in seconds
  -d, --detailed        Show detailed view
  --help                Show help
```

**Examples:**
```bash
# Start dashboard
python -m cli.main dashboard

# Watch mode
python -m cli.main dashboard --watch --interval 10

# Detailed dashboard
python -m cli.main dashboard --detailed
```

## Configuration

### Environment Setup

#### Python Environment

```bash
# Create virtual environment
python -m venv .venv

# Activate environment
# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate

# Install dependencies
pip install -e .
```

#### Node.js Setup (for web projects)

```bash
# Install Node.js dependencies
npm install

# Start development server
npm run dev
```

### Project Configuration

#### Global Configuration

Create a `.aipc-config.yaml` in your home directory:

```yaml
default_state_dir: "~/.aipc-states"
default_output_dir: "~/aipc-reports"
log_level: "INFO"
max_concurrent_tasks: 3

agents:
  copilot:
    model: "gpt-4"
    temperature: 0.7
  roo:
    model: "claude-3"
    temperature: 0.5
```

#### Project-Specific Configuration

Override global settings in your project plan:

```yaml
config:
  max_retries: 5
  timeout: 600
  parallel_execution: false
  state_backup_interval: 60

agents:
  copilot:
    model: "gpt-4-turbo"
    temperature: 0.3
```

### Agent Configuration

#### Supported Agents

- **copilot**: GitHub Copilot integration
- **roo**: Roo Code assistant
- **manual**: Manual task execution

#### Agent-Specific Settings

```yaml
agents:
  copilot:
    model: "gpt-4"  # gpt-3.5-turbo, gpt-4, gpt-4-turbo
    temperature: 0.7  # 0.0 to 1.0
    max_tokens: 2048
    api_key: "your-api-key"  # Optional, uses environment variables

  roo:
    model: "claude-3-sonnet"  # claude-3-haiku, claude-3-sonnet
    temperature: 0.5
    max_tokens: 4096

  manual:
    timeout: 3600  # Manual task timeout
    instructions: "Follow the task description carefully"
```

## Advanced Features

### Error Recovery

#### Automatic Retry

The system automatically retries failed tasks based on configuration:

```yaml
config:
  max_retries: 3
  retry_delay: 5  # Delay between retries in seconds
  retry_backoff: 2.0  # Exponential backoff multiplier
```

#### Error Classification

Tasks can fail with different error types:
- `command_error`: Shell command failed
- `validation_error`: Output validation failed
- `timeout_error`: Task exceeded time limit
- `dependency_error`: Required dependencies not met

#### Manual Error Recovery

```bash
# Check error details
python -m cli.main status --detailed

# Fix the issue manually
# Then resume execution
python -m cli.main resume
```

### Dependency Management

#### Task Dependencies

Tasks can depend on other tasks within the same phase:

```yaml
phases:
  - id: "development"
    tasks:
      - id: "setup-deps"
        name: "Install Dependencies"
        agent: "manual"
        command: "npm install"

      - id: "build-app"
        name: "Build Application"
        agent: "copilot"
        dependencies: ["setup-deps"]  # Must complete before this task
        command: "npm run build"
```

#### Phase Dependencies

Phases execute sequentially by default. Use `depends_on` for custom ordering:

```yaml
phases:
  - id: "testing"
    name: "Testing Phase"
    depends_on: ["development"]  # Explicit dependency
    tasks: [...]
```

### Custom Agents

#### Creating Custom Agents

Create a custom agent by extending the base agent class:

```python
from controller.agents.base import BaseAgent

class CustomAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__(config)
        self.custom_setting = config.get('custom_setting', 'default')

    async def execute_task(self, task: Task) -> TaskResult:
        # Custom execution logic
        result = TaskResult(task_id=task.id, status=TaskStatus.DONE)
        # ... implementation ...
        return result
```

#### Registering Custom Agents

Add to your project configuration:

```yaml
agents:
  custom:
    class: "my_agents.CustomAgent"
    custom_setting: "value"
```

### State Management

#### State Structure

Project state is stored in JSON format:

```
.project-state/
├── project.json          # Project metadata
├── phases.json           # Phase execution state
├── tasks.json            # Task execution state
├── backup/               # Automatic backups
│   ├── project.json.1
│   ├── project.json.2
│   └── ...
└── logs/                 # Execution logs
    ├── execution.log
    └── errors.log
```

#### State Backup and Recovery

```yaml
config:
  state_backup_interval: 30  # Backup every 30 seconds
  max_backups: 10           # Keep 10 backup versions
  backup_on_error: true     # Backup on task failure
```

#### Manual State Operations

```bash
# View current state
python -m cli.main status --json > current-state.json

# Backup state manually
cp -r .project-state .project-state-backup

# Restore from backup
cp -r .project-state-backup .project-state
```

## Troubleshooting

### Common Issues

#### Project Won't Start

**Symptoms:**
- "Failed to parse project plan"
- "Invalid YAML syntax"

**Solutions:**
```bash
# Validate YAML syntax
python -c "import yaml; yaml.safe_load(open('plans/my-project.yaml'))"

# Use validate command
python -m cli.main validate -p plans/my-project.yaml

# Check for common YAML issues:
# - Incorrect indentation
# - Missing quotes around strings
# - Invalid characters
```

#### Tasks Failing

**Symptoms:**
- Tasks repeatedly failing
- "Command not found" errors

**Solutions:**
```bash
# Check task logs
python -m cli.main status --detailed

# Verify environment
which node  # Check if commands exist
npm --version

# Test commands manually
cd project-directory
npm install  # Test the failing command
```

#### State Corruption

**Symptoms:**
- "Invalid state file" errors
- Resume not working

**Solutions:**
```bash
# Check state file integrity
python -c "import json; json.load(open('.project-state/project.json'))"

# Restore from backup
cp .project-state/backup/project.json.1 .project-state/project.json

# Reset state (last resort)
rm -rf .project-state
python -m cli.main start -p plans/my-project.yaml  # Restart fresh
```

#### Test Failures

**Symptoms:**
- Tests not running
- Browser automation failing

**Solutions:**
```bash
# Install Playwright browsers
playwright install

# Check test scenarios syntax
python -c "import yaml; yaml.safe_load(open('tests/scenarios.yaml'))"

# Run tests manually
python -m test_agent test-url --url http://localhost:3000 --scenario "Basic test"
```

### Getting Help

#### Command Help

```bash
# General help
python -m cli.main --help

# Command-specific help
python -m cli.main start --help

# Test agent help
python -m test_agent --help
```

#### Logging and Debugging

```bash
# Enable verbose logging
python -m cli.main start -p plans/my-project.yaml --verbose

# Check logs
tail -f .project-state/logs/execution.log

# Debug test execution
python -m test_agent test-url --url http://localhost:3000 --log-level DEBUG
```

## Best Practices

### Project Planning

#### Start Small

Begin with simple projects to learn the system:

```yaml
project:
  name: "Simple Web App"
  version: "1.0.0"

phases:
  - id: "setup"
    tasks:
      - id: "init"
        name: "Initialize Project"
        agent: "manual"
        command: "npm init -y"

  - id: "develop"
    tasks:
      - id: "create-index"
        name: "Create Index Page"
        agent: "copilot"
        description: "Create a basic HTML page with Hello World"
```

#### Use Dependencies Wisely

```yaml
phases:
  - id: "development"
    tasks:
      - id: "install-deps"
        name: "Install Dependencies"
        agent: "manual"
        command: "npm install"

      - id: "setup-db"
        name: "Setup Database"
        agent: "manual"
        command: "createdb myapp"
        dependencies: ["install-deps"]

      - id: "create-models"
        name: "Create Data Models"
        agent: "copilot"
        dependencies: ["setup-db"]
```

### Testing Strategy

#### Comprehensive Test Coverage

```yaml
# test-scenarios.yaml
scenarios:
  - name: "Happy Path"
    description: "Test main user journey"
    steps:
      - action: "navigate"
        url: "/"
      - action: "click"
        selector: ".login-btn"
      - action: "fill_form"
        selector: "#login-form"
        data: {"username": "user", "password": "pass"}
      - action: "verify_url"
        expected: "/dashboard"

  - name: "Error Handling"
    description: "Test error scenarios"
    steps:
      - action: "navigate"
        url: "/login"
      - action: "fill_form"
        selector: "#login-form"
        data: {"username": "", "password": ""}
      - action: "click"
        selector: "button[type='submit']"
      - action: "verify_element"
        selector: ".error-message"
        visible: true
```

#### Regular Testing

```bash
# Add testing phase to your project
phases:
  - id: "testing"
    name: "Automated Testing"
    tasks:
      - id: "unit-tests"
        name: "Run Unit Tests"
        agent: "manual"
        command: "npm test"

      - id: "integration-tests"
        name: "Run Integration Tests"
        agent: "manual"
        command: "npm run test:integration"

      - id: "e2e-tests"
        name: "Run E2E Tests"
        agent: "manual"
        command: "python -m test_agent test-project --project-path ."
```

### Error Handling

#### Robust Task Definitions

```yaml
tasks:
  - id: "api-call"
    name: "Call External API"
    agent: "copilot"
    description: "Make API call with error handling"
    completion_criteria: "api_response_successful"
    max_retries: 3
    timeout: 30
```

#### Monitoring and Alerts

```bash
# Set up monitoring
python -m cli.main dashboard --watch --interval 30

# Check status regularly
python -m cli.main status --detailed

# Set up log monitoring
tail -f .project-state/logs/execution.log | grep ERROR
```

### Performance Optimization

#### Parallel Execution

```yaml
config:
  parallel_execution: true
  max_concurrent_tasks: 3

phases:
  - id: "build"
    name: "Build Phase"
    parallel: true  # Allow parallel task execution
    tasks:
      - id: "build-css"
        name: "Build CSS"
        agent: "manual"
        command: "npm run build:css"

      - id: "build-js"
        name: "Build JavaScript"
        agent: "manual"
        command: "npm run build:js"

      - id: "optimize-images"
        name: "Optimize Images"
        agent: "manual"
        command: "npm run optimize:images"
```

#### State Management

```yaml
config:
  state_backup_interval: 60  # Frequent backups
  max_backups: 20           # Keep more backups

# Use separate state directories for different environments
python -m cli.main start -p plans/project.yaml --state .project-state-dev
python -m cli.main start -p plans/project.yaml --state .project-state-prod
```

### Security Considerations

#### Input Validation

```yaml
# Validate all inputs
phases:
  - id: "security"
    tasks:
      - id: "security-scan"
        name: "Security Scan"
        agent: "manual"
        command: "npm audit && python -m bandit ."
```

#### Safe Command Execution

```yaml
# Avoid dangerous commands
tasks:
  - id: "safe-deploy"
    name: "Safe Deployment"
    agent: "manual"
    command: "rsync -av --exclude='.git' ./ remote-server:/app/"
    # Avoid: rm -rf /, curl | bash, etc.
```

---

This comprehensive user guide covers all features and functionality of the AI Project Controller. For additional help, use the `--help` option with any command or check the troubleshooting section.</content>
<parameter name="filePath">c:\Users\Amith Chidre\AI Developer & QA\ai-project-controller\docs\user-guide.md