# Getting Started

Welcome to AI Project Controller! This tutorial will guide you through creating and executing your first AI-orchestrated project. We'll build a simple todo application using Next.js and TypeScript.

## Prerequisites

Before starting, ensure you have:
- ✅ AI Project Controller installed ([Installation Guide](installation.md))
- ✅ Node.js 16+ and npm installed
- ✅ Basic familiarity with YAML and command line

## Visual Quick Start

Watch these terminal recordings to see the complete workflow in action:

### 🎬 Project Initialization
[![Project Initialization Demo](https://img.shields.io/badge/demo-project--init-blue)](demo-project-init.gif)

**What you'll see:**
- Creating a new project plan
- Configuring project metadata
- Setting up phases and tasks

```bash
# Terminal session recording
$ python -m cli.main init-project --name "Demo Todo App" --description "A demonstration todo application" --output demo-plan.yaml
2025-12-18 23:34:42,624 - cli - INFO - Initializing project: Demo Todo App
Project plan created: demo-plan.yaml
Project: Demo Todo App
Description: A demonstration todo application
Phases: 1
Tasks: 1
2025-12-18 23:34:42,631 - cli - INFO - Project plan created: demo-plan.yaml
```

### 🎬 Project Execution & Monitoring
[![Project Execution Demo](https://img.shields.io/badge/demo-project--execution-green)](demo-project-execution.gif)

**What you'll see:**
- Starting project execution
- Real-time progress monitoring
- Task completion and testing

```bash
# Start the project
$ python -m cli.main start -p demo-plan.yaml
2025-12-18 23:35:03,393 - cli - INFO - Starting project execution: demo-plan.yaml
2025-12-18 23:35:03 - project-controller - INFO - Loaded project plan: Demo Todo App
2025-12-18 23:35:03 - project-controller - INFO - Project controller initialized successfully
Project loaded: Demo Todo App
Tasks: 1
Tests: 1
Executing project synchronously...
2025-12-18 23:35:03 - TaskExecutor - INFO - Executing task init-structure in phase setup
2025-12-18 23:35:03 - TaskExecutor - INFO - [DEMO MODE] Simulating task execution for init-structure
2025-12-18 23:35:03 - TaskExecutor - INFO - ✓ Test setup-smoke-test passed
2025-12-18 23:35:03 - project-controller - INFO - Project execution completed successfully
Project completed successfully!
```

### 🎬 Status Monitoring
[![Status Monitoring Demo](https://img.shields.io/badge/demo-status--monitor-purple)](demo-status-monitor.gif)

**What you'll see:**
- Checking project status
- Viewing detailed dashboard
- Understanding completion metrics

```bash
# Check project status
$ python -m cli.main status
2025-12-18 23:35:15,177 - cli - INFO - Loading project status from: .project-state\project.json
Project: Demo Todo App
Status: DONE
Current Phase: setup
Started: 2025-12-18 23:35:03.403332
Tasks: 1/1 (100.0%)
Tests: 1/1 passed
Phases:
  setup: DONE (1/1 tasks)

# View detailed dashboard
$ python -m cli.main dashboard --detailed
2025-12-18 23:35:17,514 - cli - INFO - Starting dashboard for state: .project-state\project.json
╭────────────────────────────────────────────────── Project Status ───────────────────────────────────────────────────╮
│ Project: Demo Todo App                                                                                              │
│ Status: DONE                                                                                                        │
│ Duration: 14s                                                                                                       │
╰─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯

  Unknown Phase [✓] 100%
    ├─ unknown: Unknown Task [✓]
    └─ unknown: Unknown Test [✓]

╭────────────────────────────────────────────────────── Summary ──────────────────────────────────────────────────────╮
│ Tasks: 1/1 (100.0%)                                                                                                 │
│ Tests: 1/1 (100.0%)                                                                                                 │
╰─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
```

### 🎬 Test Execution
[![Test Execution Demo](https://img.shields.io/badge/demo-test--execution-orange)](demo-test-execution.gif)

**What you'll see:**
- Running automated tests
- Viewing test results
- Analyzing test reports

```bash
# Run tests against a running application
$ python -m cli.main test-only -u "http://localhost:3000" -s demo-scenarios.yaml
2025-12-18 23:35:42,438 - cli - INFO - Running tests on URL: http://localhost:3000
2025-12-18 23:35:42,440 - cli - INFO - Scenarios: demo-scenarios.yaml
2025-12-18 23:35:43,656 - test-runner - INFO - TestRunner initialized
# (Test execution would continue with actual scenarios)
```

## Creating Your Own Recordings

To create GIFs for your own workflows:

1. **Install recording tools:**
   ```bash
   pip install asciinema
   npm install -g terminalizer
   ```

2. **Use the demo recorder script:**
   ```bash
   # Record all demos
   python demo_recorder.py all

   # Or record specific workflows
   python demo_recorder.py init    # Project initialization
   python demo_recorder.py start   # Project execution
   python demo_recorder.py status  # Status monitoring
   python demo_recorder.py test    # Testing workflow
   ```

3. **Manual recording:**
   ```bash
   asciinema rec --overwrite my-demo.cast -c "python -m cli.main start -p my-plan.yaml"
   terminalizer render my-demo.cast --output my-demo.gif
   ```

## Step 1: Understanding the Workflow

AI Project Controller works by:
1. **Reading** a project plan (YAML file)
2. **Coordinating** AI agents to execute tasks
3. **Testing** each phase automatically
4. **Recovering** from errors with fix tasks
5. **Reporting** progress and results

## Step 2: Explore Sample Projects

Let's start by examining an existing project plan:

```bash
# Navigate to the project directory
cd ai-project-controller

# View the sample todo app plan
cat plans/sample-todo-app.yaml
```

The plan structure includes:
- **Project metadata**: Name, version, description
- **Environment**: Dev server, build, and test configurations
- **Phases**: Sequential execution stages
- **Tasks**: Individual work items assigned to AI agents
- **Tests**: Validation criteria for each phase

## Step 3: Create Your First Project

### Option A: Use a Template

```bash
# Create a new project directory
mkdir ~/my-first-project
cd ~/my-first-project

# Initialize with a template
python -m cli.main init-project --template todo-app

# This creates a basic project plan
ls -la
```

### Option B: Create from Scratch

Create a `project-plan.yaml` file:

```yaml
project:
  name: "My First AI Project"
  version: "1.0.0"
  description: "A simple demonstration project"
  repository: "https://github.com/my-org/my-project"

environment:
  dev_server:
    command: "echo 'Server started'"
    port: 3000
    ready_signal: "Server started"
  build:
    command: "echo 'Build complete'"
    required_for_test: false

phases:
  - id: "setup"
    name: "Project Setup"
    description: "Initialize project structure"
    depends_on: []
    completion_criteria: "all_tasks_done"
    tasks:
      - id: "create-readme"
        name: "Create README file"
        description: "Create a project README"
        assigned_agent: "copilot"
        assigned_model: "grok-fast"
        depends_on: []
        acceptance_criteria:
          - "README.md file exists"
          - "Contains project description"
        files_to_create:
          - "README.md"
        estimated_complexity: "low"
    tests:
      - id: "setup-test"
        name: "Setup Verification"
        description: "Verify project setup"
        test_scenarios:
          - "README file exists"
        critical: true

config:
  default_agent: "copilot"
  model_assignment:
    low: "grok-fast"
    medium: "sonnet-4.5"
    high: "opus-4.5"
  retry:
    max_attempts: 2
    auto_fix_enabled: true
    auto_fix_types: ["lint", "import", "type"]
  testing:
    playwright_config:
      headless: true
  notifications: {}

metadata:
  created_at: "2025-12-18T10:00:00Z"
  created_by: "tutorial-user"
  last_modified: "2025-12-18T10:00:00Z"
  schema_version: "1.0"
```

## Step 4: Validate Your Plan

Before execution, always validate your project plan:

```bash
# Validate the plan syntax and structure
python -m cli.main validate project-plan.yaml

# Expected output:
# ✅ Project plan validation passed
# 📊 Plan contains 1 phases, 1 tasks, 1 tests
```

## Step 5: Execute Your Project

### Start Execution

```bash
# Start the project (demo mode by default)
python -m cli.main start -p project-plan.yaml

# For real execution (requires AI agents)
python -m cli.main start -p project-plan.yaml --no-demo
```

### Monitor Progress

Open a new terminal and monitor the execution:

```bash
# Check current status
python -m cli.main status

# View detailed logs
tail -f .project-state/logs/project.log
```

### Expected Output

```
Initializing controller...
Project loaded: My First AI Project
Tasks: 1
Tests: 1
Executing project synchronously...

2025-12-18 10:00:00 - project-controller - INFO - Starting project execution...
2025-12-18 10:00:00 - project-controller - INFO - Executing phase: Project Setup
2025-12-18 10:00:00 - TaskExecutor - INFO - Executing task create-readme in phase setup
2025-12-18 10:00:00 - TaskExecutor - INFO - Task create-readme completed successfully
2025-12-18 10:00:00 - TaskExecutor - INFO - All tasks completed in phase setup, running tests...
2025-12-18 10:00:00 - TaskExecutor - INFO - Running test setup-test: Setup Verification
2025-12-18 10:00:00 - TaskExecutor - INFO - ✓ Test setup-test passed
2025-12-18 10:00:00 - TaskExecutor - INFO - Phase setup completed successfully
2025-12-18 10:00:00 - project-controller - INFO - Project execution completed successfully

Project completed successfully!
```

## Step 6: Examine Results

After execution, explore what was created:

```bash
# List generated files
ls -la

# View the created README
cat README.md

# Check project state
cat .project-state/project.json | jq .status

# View execution logs
ls .project-state/logs/
```

## Step 7: Understanding the Project State

The `.project-state/` directory contains:

```
.project-state/
├── project.json          # Current project status
├── state.json           # Detailed execution state
├── logs/                # Execution logs
│   └── project.log
└── phases/              # Phase-specific data
    └── setup/
        └── tasks/
```

## Step 8: Add More Complexity

Let's extend our project with additional phases:

```yaml
# Add to your project-plan.yaml
phases:
  - id: "setup"
    # ... existing setup phase ...

  - id: "development"
    name: "Core Development"
    description: "Implement main application features"
    depends_on: ["setup"]
    completion_criteria: "all_tasks_done"
    tasks:
      - id: "create-app"
        name: "Create Application Logic"
        description: "Implement the core application"
        assigned_agent: "copilot"
        assigned_model: "sonnet-4.5"
        depends_on: []
        acceptance_criteria:
          - "Application code created"
          - "Basic functionality implemented"
        files_to_create:
          - "app.py"
          - "utils.py"
        estimated_complexity: "medium"
    tests:
      - id: "unit-tests"
        name: "Unit Tests"
        description: "Test individual components"
        test_scenarios:
          - "All unit tests pass"
        critical: true
```

## Step 9: Handle Errors and Recovery

AI Project Controller automatically handles errors:

```bash
# Intentionally break a task to see error recovery
echo "# Broken code" > app.py

# Re-run the project
python -m cli.main start -p project-plan.yaml

# The system will:
# 1. Detect the error during testing
# 2. Create fix tasks
# 3. Attempt automatic recovery
# 4. Re-run tests after fixes
```

## Step 10: Advanced Features

### Background Execution

```bash
# Run in background for long-running projects
python -m cli.main start -p project-plan.yaml --async-mode

# Monitor progress
python -m cli.main status

# Stop execution
python -m cli.main stop
```

### Custom Configuration

```bash
# Use different AI models
export APC_COPILOT_MODEL=opus-4.5

# Enable verbose logging
python -m cli.main start -p project-plan.yaml --verbose

# Save logs to file
python -m cli.main start -p project-plan.yaml --log-file execution.log
```

## Common Issues & Solutions

### Project Won't Start
```bash
# Check plan syntax
python -m cli.main validate project-plan.yaml

# Verify file permissions
ls -la project-plan.yaml
```

### Tasks Fail
```bash
# Check agent availability
python -m cli.main status

# View detailed error logs
cat .project-state/logs/project.log | grep ERROR
```

### Tests Don't Run
```bash
# Ensure test environment is set up
python -c "import playwright; print('Playwright available')"

# Check test configuration
cat project-plan.yaml | grep -A 10 "testing:"
```

## Next Steps

Now that you've completed your first project:

1. **Explore [Project Plans](project-plans.md)** for advanced configuration
2. **Learn about [Testing](testing.md)** strategies
3. **Check out [Examples](examples.md)** for more complex projects
4. **Read the [CLI Reference](cli-reference.md)** for all commands

## Best Practices

- ✅ **Start Small**: Begin with simple projects and gradually add complexity
- ✅ **Validate Early**: Always validate plans before execution
- ✅ **Monitor Progress**: Use status commands to track execution
- ✅ **Version Control**: Keep project plans in git
- ✅ **Test Incrementally**: Add tests for each phase
- ✅ **Document Changes**: Update READMEs as projects evolve

---

**Congratulations!** 🎉 You've successfully executed your first AI-orchestrated project. Ready for more advanced features? Check out the [Project Plans Guide](project-plans.md).