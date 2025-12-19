# Project Plans Guide

Project plans are YAML files that define how AI Project Controller executes your software development projects. This guide covers the complete specification for writing effective project plans.

## Plan Structure Overview

A project plan consists of several key sections:

```yaml
project:        # Project metadata
environment:    # Runtime environment configuration
phases:         # Execution phases (sequential/parallel)
config:         # System-wide settings
metadata:       # Plan metadata
```

## Project Section

Defines basic project information:

```yaml
project:
  name: "Todo List Application"
  version: "1.0.0"
  description: "A responsive todo app built with Next.js"
  repository: "https://github.com/my-org/todo-app"
```

**Fields:**
- `name`: Human-readable project name
- `version`: Semantic version string
- `description`: Detailed project description
- `repository`: Git repository URL (optional)

## Environment Section

Configures the development and testing environment:

```yaml
environment:
  dev_server:
    command: "npm run dev"
    port: 3000
    ready_signal: "Ready - http://localhost:3000"
  build:
    command: "npm run build"
    required_for_test: true
  test:
    command: "npm test"
    coverage_required: true
```

### Dev Server Configuration

```yaml
dev_server:
  command: "npm run dev"           # Command to start dev server
  port: 3000                       # Port number
  ready_signal: "Ready"           # Text to wait for in output
  timeout: 60                      # Startup timeout in seconds
  health_check: "/health"          # Health check endpoint
```

### Build Configuration

```yaml
build:
  command: "npm run build"         # Build command
  required_for_test: true          # Must build before testing
  timeout: 300                     # Build timeout in seconds
  artifacts: ["dist/", "build/"]   # Build output directories
```

### Test Configuration

```yaml
test:
  command: "npm test"              # Test command
  coverage_required: true          # Require coverage reports
  coverage_threshold: 80           # Minimum coverage percentage
  timeout: 180                     # Test timeout in seconds
```

## Phases Section

The core of your project plan - defines execution phases:

```yaml
phases:
  - id: "setup"
    name: "Project Setup"
    description: "Initialize project structure"
    depends_on: []
    completion_criteria: "all_tasks_done"
    tasks: [...]
    tests: [...]
```

### Phase Properties

```yaml
- id: "unique-phase-id"                    # Unique identifier
  name: "Human Readable Name"              # Display name
  description: "Detailed description"      # What this phase does
  depends_on: ["phase-a", "phase-b"]       # Prerequisites
  completion_criteria: "all_tasks_done"    # How to determine completion
  tasks: [...]                             # Tasks to execute
  tests: [...]                             # Tests to run
```

### Completion Criteria

- `"all_tasks_done"`: Phase completes when all tasks finish
- `"any_task_done"`: Phase completes when any task finishes
- `"manual_approval"`: Requires manual confirmation

## Tasks Section

Individual work units assigned to AI agents:

```yaml
tasks:
  - id: "create-component"
    name: "Create Todo Component"
    description: "Implement the main todo list component"
    assigned_agent: "copilot"
    assigned_model: "sonnet-4.5"
    depends_on: ["setup-dependencies"]
    acceptance_criteria:
      - "Component renders without errors"
      - "Basic CRUD operations work"
    files_to_create:
      - "components/TodoList.tsx"
      - "components/TodoItem.tsx"
    estimated_complexity: "medium"
    outputs:
      expected_files:
        - "components/TodoList.tsx"
        - "components/TodoItem.tsx"
```

### Task Properties

**Required:**
- `id`: Unique task identifier
- `name`: Human-readable name
- `description`: Detailed task description
- `assigned_agent`: Agent to execute task (`copilot`, `roo`, `manual`)
- `assigned_model`: AI model to use

**Optional:**
- `depends_on`: List of prerequisite task IDs
- `acceptance_criteria`: List of completion requirements
- `files_to_create`: Expected output files
- `estimated_complexity`: `low`, `medium`, `high`
- `outputs`: Additional output specifications
- `timeout`: Task timeout in seconds

### Agent Assignment

```yaml
# Copilot - General coding tasks
assigned_agent: "copilot"
assigned_model: "grok-fast"        # Fast, cost-effective

# Roo - Specialized tasks
assigned_agent: "roo"
assigned_model: "sonnet-4.5"       # Balanced performance

# Manual - Human intervention required
assigned_agent: "manual"
assigned_model: "opus-4.5"         # High-quality for complex tasks
```

## Tests Section

Validation criteria for each phase:

```yaml
tests:
  - id: "unit-tests"
    name: "Unit Test Suite"
    description: "Test individual components"
    type: "unit"
    test_file: "tests/unit.test.js"
    test_scenarios:
      - "Component renders correctly"
      - "User interactions work"
      - "Error states handled"
    critical: true
```

### Test Properties

- `id`: Unique test identifier
- `name`: Human-readable name
- `description`: Test purpose
- `type`: `unit`, `integration`, `e2e`, `smoke`
- `test_file`: Path to test file (optional)
- `test_scenarios`: List of test cases
- `critical`: Whether test failure blocks progress

## Config Section

System-wide configuration:

```yaml
config:
  default_agent: "copilot"
  model_assignment:
    low: "grok-fast"
    medium: "sonnet-4.5"
    high: "opus-4.5"
  retry:
    max_attempts: 3
    auto_fix_enabled: true
    auto_fix_types: ["lint", "import", "type", "build"]
  testing:
    playwright_config:
      headless: true
      browser: "chromium"
      viewport: {"width": 1280, "height": 720}
  notifications:
    slack_webhook: "https://hooks.slack.com/..."
    email_recipients: ["team@example.com"]
```

### Model Assignment

Assign AI models based on task complexity:

```yaml
model_assignment:
  low: "grok-fast"          # Simple tasks, documentation
  medium: "sonnet-4.5"      # Standard development tasks
  high: "opus-4.5"          # Complex architecture, critical code
```

### Retry Configuration

```yaml
retry:
  max_attempts: 3                    # Maximum retry attempts
  auto_fix_enabled: true             # Enable automatic error fixing
  auto_fix_types:                    # Error types to auto-fix
    - "lint"                         # Syntax/style errors
    - "import"                       # Import resolution
    - "type"                         # Type checking errors
    - "build"                        # Build/compilation errors
  backoff_multiplier: 1.5            # Exponential backoff
```

## Metadata Section

Plan metadata for tracking and compatibility:

```yaml
metadata:
  created_at: "2025-12-18T10:00:00Z"
  created_by: "developer@example.com"
  last_modified: "2025-12-18T15:30:00Z"
  schema_version: "1.0"
  tags: ["web-app", "react", "typescript"]
```

## Advanced Patterns

### Parallel Execution

```yaml
phases:
  - id: "parallel-setup"
    name: "Parallel Setup"
    tasks:
      - id: "setup-frontend"
        name: "Setup Frontend"
        depends_on: []
      - id: "setup-backend"
        name: "Setup Backend"
        depends_on: []  # No dependencies = parallel execution
```

### Conditional Logic

```yaml
phases:
  - id: "conditional-phase"
    name: "Conditional Phase"
    depends_on: ["setup"]
    # Only execute if setup phase succeeded
    condition: "phase.setup.status == 'DONE'"
```

### Environment-Specific Configuration

```yaml
# Use different configurations based on environment
environment:
  dev_server:
    command: "${DEV_SERVER_COMMAND:-npm run dev}"
    port: "${PORT:-3000}"

config:
  model_assignment:
    low: "${LOW_MODEL:-grok-fast}"
    medium: "${MEDIUM_MODEL:-sonnet-4.5}"
```

## Best Practices

### Project Structure

1. **Start Simple**: Begin with basic phases and add complexity
2. **Logical Grouping**: Group related tasks in the same phase
3. **Dependency Management**: Use depends_on to control execution order
4. **Test Early**: Include tests in every phase

### Task Design

1. **Clear Acceptance Criteria**: Define specific, measurable outcomes
2. **Appropriate Complexity**: Match task complexity to agent capabilities
3. **File Specifications**: Clearly define expected outputs
4. **Timeout Management**: Set reasonable timeouts for long-running tasks

### Error Handling

1. **Enable Auto-Fix**: Configure retry settings for common error types
2. **Critical Tests**: Mark essential validations as critical
3. **Fallback Plans**: Include manual tasks for complex scenarios

### Performance Optimization

1. **Parallel Execution**: Design phases to run tasks in parallel when possible
2. **Resource Management**: Consider agent availability and rate limits
3. **Incremental Testing**: Test frequently to catch issues early

## Common Patterns

### Web Application Template

```yaml
project:
  name: "Web Application"
  version: "1.0.0"

environment:
  dev_server:
    command: "npm run dev"
    port: 3000
    ready_signal: "Ready"
  build:
    command: "npm run build"
    required_for_test: true

phases:
  - id: "setup"
    name: "Project Setup"
    tasks:
      - id: "init-project"
        name: "Initialize Project"
        assigned_agent: "copilot"
        files_to_create: ["package.json", "README.md"]

  - id: "frontend"
    name: "Frontend Development"
    depends_on: ["setup"]
    tasks:
      - id: "create-components"
        name: "Create UI Components"
        assigned_agent: "copilot"
        files_to_create: ["src/components/"]
    tests:
      - id: "component-tests"
        name: "Component Tests"
        test_scenarios: ["Components render correctly"]

  - id: "backend"
    name: "Backend Development"
    depends_on: ["setup"]
    tasks:
      - id: "create-api"
        name: "Create API Endpoints"
        assigned_agent: "roo"
        files_to_create: ["api/"]
    tests:
      - id: "api-tests"
        name: "API Tests"
        test_scenarios: ["API endpoints work"]

  - id: "integration"
    name: "Integration Testing"
    depends_on: ["frontend", "backend"]
    tests:
      - id: "e2e-tests"
        name: "End-to-End Tests"
        test_scenarios: ["Full user workflows"]
```

### API Development Template

```yaml
project:
  name: "REST API"
  version: "1.0.0"

environment:
  dev_server:
    command: "uvicorn main:app --reload"
    port: 8000
    ready_signal: "Application startup complete"

phases:
  - id: "design"
    name: "API Design"
    tasks:
      - id: "create-models"
        name: "Create Data Models"
        assigned_agent: "copilot"
        files_to_create: ["models.py"]

  - id: "implementation"
    name: "API Implementation"
    depends_on: ["design"]
    tasks:
      - id: "create-endpoints"
        name: "Create API Endpoints"
        assigned_agent: "copilot"
        files_to_create: ["routes.py"]
    tests:
      - id: "endpoint-tests"
        name: "Endpoint Tests"
        test_scenarios: ["CRUD operations work"]

  - id: "documentation"
    name: "API Documentation"
    depends_on: ["implementation"]
    tasks:
      - id: "generate-docs"
        name: "Generate OpenAPI Docs"
        assigned_agent: "roo"
        files_to_create: ["docs/"]
```

## Validation and Debugging

### Validate Plans

```bash
# Check syntax and structure
python -m cli.main validate project-plan.yaml

# Get detailed validation report
python -m cli.main validate project-plan.yaml --verbose
```

### Debug Execution

```bash
# Enable verbose logging
python -m cli.main start -p project-plan.yaml --verbose

# View execution logs
tail -f .project-state/logs/project.log

# Check task status
python -m cli.main status --detailed
```

### Common Issues

**Circular Dependencies:**
```yaml
# ❌ Bad - circular dependency
phases:
  - id: "a"
    depends_on: ["b"]
  - id: "b"
    depends_on: ["a"]

# ✅ Good - linear dependency
phases:
  - id: "a"
  - id: "b"
    depends_on: ["a"]
```

**Missing Files:**
```yaml
# Ensure all referenced files exist
tasks:
  - id: "create-file"
    files_to_create: ["output.txt"]
    # Task must actually create this file
```

**Timeout Issues:**
```yaml
# Set appropriate timeouts
tasks:
  - id: "long-task"
    timeout: 600  # 10 minutes for complex tasks
```

---

**Ready to create your own project plan?** Check out the [Examples](examples.md) for complete working templates, or start with the [Getting Started Guide](getting-started.md).