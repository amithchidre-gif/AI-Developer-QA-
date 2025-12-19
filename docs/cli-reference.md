# CLI Reference

This reference covers all command-line interface commands for AI Project Controller, including options, arguments, and usage examples.

## Visual Command Demos

See these terminal recordings for live command demonstrations:

### 🎬 Project Initialization
```bash
python -m cli.main init-project --name "My Project" --description "Project description"
```
[![Init Project Demo](https://img.shields.io/badge/demo-init--project-blue)](demo-init-project.gif)

### 🎬 Project Execution
```bash
python -m cli.main start -p project-plan.yaml
```
[![Start Project Demo](https://img.shields.io/badge/demo-start--project-green)](demo-start-project.gif)

### 🎬 Status Monitoring
```bash
python -m cli.main status
python -m cli.main dashboard --detailed
```
[![Status Demo](https://img.shields.io/badge/demo-status--monitor-purple)](demo-status-monitor.gif)

### 🎬 Testing Commands
```bash
python -m cli.main test-only -u "http://localhost:3000" -s scenarios.yaml
```
[![Testing Demo](https://img.shields.io/badge/demo-testing--workflow-orange)](demo-testing-workflow.gif)

## Command Structure

```bash
python -m cli.main <command> [subcommand] [options] [arguments]
```

## Global Options

Options available for all commands:

```bash
-h, --help              Show help message and exit
-v, --verbose           Enable verbose output
--log-level LEVEL       Set logging level (DEBUG, INFO, WARNING, ERROR)
--config FILE           Path to configuration file
--dry-run               Show what would be done without executing
```

## Project Management Commands

### `start`

Start a new project execution.

```bash
python -m cli.main start <plan-file> [options]
```

**Arguments:**
- `plan-file`: Path to the project plan YAML file

**Options:**
- `--project-id ID`: Custom project ID (auto-generated if not provided)
- `--agent AGENT`: Override default agent assignment
- `--model MODEL`: Override default model assignment
- `--parallel`: Enable parallel task execution
- `--max-workers N`: Maximum number of parallel workers (default: 4)
- `--resume`: Resume from previous execution state

**Examples:**

```bash
# Start a new project
python -m cli.main start project-plan.yaml

# Start with custom project ID
python -m cli.main start project-plan.yaml --project-id my-project-001

# Resume interrupted project
python -m cli.main start project-plan.yaml --resume

# Start with parallel execution
python -m cli.main start project-plan.yaml --parallel --max-workers 8
```

### `stop`

Stop a running project.

```bash
python -m cli.main stop <project-id> [options]
```

**Arguments:**
- `project-id`: ID of the project to stop

**Options:**
- `--force`: Force stop (terminate running tasks)
- `--save-state`: Save current state before stopping

**Examples:**

```bash
# Graceful stop
python -m cli.main stop proj-12345

# Force stop
python -m cli.main stop proj-12345 --force
```

### `pause`

Pause a running project.

```bash
python -m cli.main pause <project-id>
```

**Arguments:**
- `project-id`: ID of the project to pause

**Examples:**

```bash
python -m cli.main pause proj-12345
```

### `resume`

Resume a paused project.

```bash
python -m cli.main resume <project-id>
```

**Arguments:**
- `project-id`: ID of the project to resume

**Examples:**

```bash
python -m cli.main resume proj-12345
```

### `status`

Show project status.

```bash
python -m cli.main status <project-id> [options]
```

**Arguments:**
- `project-id`: ID of the project to check

**Options:**
- `--detailed`: Show detailed status information
- `--json`: Output in JSON format
- `--watch`: Watch status continuously (press Ctrl+C to stop)

**Examples:**

```bash
# Basic status
python -m cli.main status proj-12345

# Detailed status
python -m cli.main status proj-12345 --detailed

# JSON output
python -m cli.main status proj-12345 --json

# Watch mode
python -m cli.main status proj-12345 --watch
```

### `list`

List all projects.

```bash
python -m cli.main list [options]
```

**Options:**
- `--status STATUS`: Filter by status (running, paused, completed, failed)
- `--limit N`: Limit number of results
- `--json`: Output in JSON format

**Examples:**

```bash
# List all projects
python -m cli.main list

# List running projects
python -m cli.main list --status running

# List with JSON output
python -m cli.main list --json
```

### `delete`

Delete a project and its state.

```bash
python -m cli.main delete <project-id> [options]
```

**Arguments:**
- `project-id`: ID of the project to delete

**Options:**
- `--force`: Skip confirmation prompt
- `--keep-files`: Keep generated files, only delete state

**Examples:**

```bash
# Delete with confirmation
python -m cli.main delete proj-12345

# Force delete
python -m cli.main delete proj-12345 --force
```

## Task Management Commands

### `tasks`

Manage project tasks.

```bash
python -m cli.main tasks <subcommand> [options]
```

**Subcommands:**
- `list`: List tasks for a project
- `retry`: Retry failed tasks
- `skip`: Skip a task
- `reset`: Reset task to pending state

#### `tasks list`

```bash
python -m cli.main tasks list <project-id> [options]
```

**Options:**
- `--phase PHASE`: Filter by phase
- `--status STATUS`: Filter by status (pending, running, completed, failed)
- `--agent AGENT`: Filter by assigned agent

**Examples:**

```bash
# List all tasks
python -m cli.main tasks list proj-12345

# List failed tasks
python -m cli.main tasks list proj-12345 --status failed
```

#### `tasks retry`

```bash
python -m cli.main tasks retry <project-id> <task-id> [options]
```

**Options:**
- `--agent AGENT`: Override agent assignment
- `--model MODEL`: Override model assignment

**Examples:**

```bash
python -m cli.main tasks retry proj-12345 task-001
```

#### `tasks skip`

```bash
python -m cli.main tasks skip <project-id> <task-id>
```

**Examples:**

```bash
python -m cli.main tasks skip proj-12345 task-001
```

#### `tasks reset`

```bash
python -m cli.main tasks reset <project-id> <task-id>
```

**Examples:**

```bash
python -m cli.main tasks reset proj-12345 task-001
```

## Testing Commands

### `test`

Run project tests.

```bash
python -m cli.main test <project-id> [options]
```

**Arguments:**
- `project-id`: ID of the project to test

**Options:**
- `--type TYPE`: Test type (unit, integration, e2e, all)
- `--file FILE`: Run specific test file
- `--coverage`: Generate coverage report
- `--watch`: Run tests in watch mode
- `--parallel`: Run tests in parallel

**Examples:**

```bash
# Run all tests
python -m cli.main test proj-12345

# Run unit tests only
python -m cli.main test proj-12345 --type unit

# Run with coverage
python -m cli.main test proj-12345 --coverage

# Run specific test file
python -m cli.main test proj-12345 --file tests/components/TodoList.test.js
```

### `test-results`

View test results.

```bash
python -m cli.main test-results <project-id> [options]
```

**Options:**
- `--detailed`: Show detailed results
- `--json`: Output in JSON format
- `--export FILE`: Export results to file

**Examples:**

```bash
# View test results
python -m cli.main test-results proj-12345

# Export to JSON
python -m cli.main test-results proj-12345 --export results.json
```

### `coverage`

View test coverage.

```bash
python -m cli.main coverage <project-id> [options]
```

**Options:**
- `--open`: Open HTML coverage report in browser
- `--export FORMAT`: Export coverage (html, lcov, json)
- `--threshold N`: Show files below coverage threshold

**Examples:**

```bash
# View coverage summary
python -m cli.main coverage proj-12345

# Open HTML report
python -m cli.main coverage proj-12345 --open

# Export LCOV format
python -m cli.main coverage proj-12345 --export lcov > coverage.lcov
```

## Validation Commands

### `validate`

Validate project plan.

```bash
python -m cli.main validate <plan-file> [options]
```

**Arguments:**
- `plan-file`: Path to the project plan YAML file

**Options:**
- `--strict`: Enable strict validation
- `--fix`: Attempt to auto-fix validation issues
- `--json`: Output validation results in JSON format

**Examples:**

```bash
# Basic validation
python -m cli.main validate project-plan.yaml

# Strict validation with auto-fix
python -m cli.main validate project-plan.yaml --strict --fix
```

### `lint`

Lint project files.

```bash
python -m cli.main lint <project-id> [options]
```

**Options:**
- `--fix`: Auto-fix linting issues
- `--format FORMAT`: Output format (default, json, checkstyle)
- `--rules RULE`: Specific linting rules to check

**Examples:**

```bash
# Lint project files
python -m cli.main lint proj-12345

# Auto-fix issues
python -m cli.main lint proj-12345 --fix
```

## Configuration Commands

### `config`

Manage configuration.

```bash
python -m cli.main config <subcommand> [options]
```

**Subcommands:**
- `show`: Show current configuration
- `set`: Set configuration value
- `get`: Get configuration value
- `reset`: Reset to default configuration

#### `config show`

```bash
python -m cli.main config show [options]
```

**Options:**
- `--json`: Output in JSON format

**Examples:**

```bash
python -m cli.main config show
```

#### `config set`

```bash
python -m cli.main config set <key> <value>
```

**Examples:**

```bash
python -m cli.main config set default_agent copilot
python -m cli.main config set max_workers 8
```

#### `config get`

```bash
python -m cli.main config get <key>
```

**Examples:**

```bash
python -m cli.main config get default_agent
```

#### `config reset`

```bash
python -m cli.main config reset [key]
```

**Examples:**

```bash
# Reset all config
python -m cli.main config reset

# Reset specific key
python -m cli.main config reset default_agent
```

## Agent Management Commands

### `agents`

Manage AI agents.

```bash
python -m cli.main agents <subcommand> [options]
```

**Subcommands:**
- `list`: List available agents
- `status`: Show agent status
- `test`: Test agent connectivity

#### `agents list`

```bash
python -m cli.main agents list
```

**Examples:**

```bash
python -m cli.main agents list
```

#### `agents status`

```bash
python -m cli.main agents status [agent-name]
```

**Examples:**

```bash
# Status of all agents
python -m cli.main agents status

# Status of specific agent
python -m cli.main agents status copilot
```

#### `agents test`

```bash
python -m cli.main agents test <agent-name> [options]
```

**Options:**
- `--model MODEL`: Test specific model

**Examples:**

```bash
python -m cli.main agents test copilot
python -m cli.main agents test copilot --model sonnet-4.5
```

## Logging and Debugging Commands

### `logs`

View project logs.

```bash
python -m cli.main logs <project-id> [options]
```

**Options:**
- `--follow`: Follow log output (like tail -f)
- `--level LEVEL`: Filter by log level
- `--since TIME`: Show logs since timestamp
- `--until TIME`: Show logs until timestamp
- `--grep PATTERN`: Filter logs by pattern

**Examples:**

```bash
# View recent logs
python -m cli.main logs proj-12345

# Follow logs
python -m cli.main logs proj-12345 --follow

# Filter by level
python -m cli.main logs proj-12345 --level ERROR

# Search for pattern
python -m cli.main logs proj-12345 --grep "task.*failed"
```

### `debug`

Debug project execution.

```bash
python -m cli.main debug <project-id> [options]
```

**Options:**
- `--task TASK`: Debug specific task
- `--step`: Step through execution
- `--breakpoints`: Set breakpoints

**Examples:**

```bash
# Debug project
python -m cli.main debug proj-12345

# Debug specific task
python -m cli.main debug proj-12345 --task task-001
```

## Utility Commands

### `version`

Show version information.

```bash
python -m cli.main version
```

**Examples:**

```bash
python -m cli.main version
```

### `doctor`

Run system diagnostics.

```bash
python -m cli.main doctor [options]
```

**Options:**
- `--fix`: Attempt to fix issues
- `--verbose`: Show detailed diagnostic information

**Examples:**

```bash
# Run diagnostics
python -m cli.main doctor

# Run with auto-fix
python -m cli.main doctor --fix
```

### `clean`

Clean up temporary files and cache.

```bash
python -m cli.main clean [options]
```

**Options:**
- `--cache`: Clean cache only
- `--logs`: Clean logs only
- `--all`: Clean everything

**Examples:**

```bash
# Clean all temporary files
python -m cli.main clean --all

# Clean cache only
python -m cli.main clean --cache
```

## Command Examples

### Complete Workflow

```bash
# 1. Validate project plan
python -m cli.main validate project-plan.yaml

# 2. Start project
python -m cli.main start project-plan.yaml

# 3. Monitor progress
python -m cli.main status proj-12345 --watch

# 4. Run tests
python -m cli.main test proj-12345

# 5. Check coverage
python -m cli.main coverage proj-12345 --open

# 6. View logs if needed
python -m cli.main logs proj-12345 --level ERROR
```

### Troubleshooting Workflow

```bash
# Check system health
python -m cli.main doctor

# List projects
python -m cli.main list

# Check project status
python -m cli.main status proj-12345 --detailed

# View recent logs
python -m cli.main logs proj-12345 --since "1 hour ago"

# Retry failed tasks
python -m cli.main tasks retry proj-12345 task-001

# Debug if needed
python -m cli.main debug proj-12345
```

### Configuration Management

```bash
# View current config
python -m cli.main config show

# Set default agent
python -m cli.main config set default_agent copilot

# Set model assignments
python -m cli.main config set model_assignment.low grok-fast
python -m cli.main config set model_assignment.medium sonnet-4.5
python -m cli.main config set model_assignment.high opus-4.5

# Enable auto-fix
python -m cli.main config set retry.auto_fix_enabled true
```

## Exit Codes

- `0`: Success
- `1`: General error
- `2`: Invalid arguments
- `3`: Project not found
- `4`: Validation error
- `5`: Agent error
- `6`: System error

## Environment Variables

```bash
# Configuration
APC_CONFIG_FILE=/path/to/config.yaml
APC_LOG_LEVEL=DEBUG

# Agent credentials
OPENAI_API_KEY=your-key-here
ANTHROPIC_API_KEY=your-key-here

# System settings
APC_MAX_WORKERS=8
APC_CACHE_DIR=/tmp/apc-cache
```

---

**Need help with a specific command?** Use `python -m cli.main <command> --help` for detailed help, or check the [Troubleshooting Guide](troubleshooting.md) for common issues.