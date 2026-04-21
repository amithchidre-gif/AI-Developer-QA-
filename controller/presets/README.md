# AI Project Controller Preset System

## Overview

The Preset System provides pre-configured project templates for the AI Project Controller. Presets define complete project plans with variable substitution, allowing users to quickly start projects with proven configurations.

## Architecture

### Folder Structure

```
controller/presets/
├── api.yaml              # REST API preset
├── regression.yaml       # Regression testing preset
├── simple-test.yaml      # Simple test preset
├── test-only.yaml        # Test-only preset
└── web-app.yaml          # Web application preset
```

### Preset File Structure

Each preset is a YAML file with the following structure:

```yaml
# Display name shown in CLI
display_description: "Description for CLI listing"

# Project metadata (with variable substitution)
project:
  name: "{{project_name}}"
  version: "1.0.0"
  description: "{{description}}"
  repository: "{{repository|https://github.com/user/{{project_name}}}}"

# Environment configuration
environment:
  dev_server:
    command: "npm run dev"
    port: "{{port}}"
    ready_signal: "ready"
  build:
    command: "npm run build"
    required_for_test: true

# Project phases and tasks
phases:
  - id: "setup"
    name: "Project Setup"
    description: "Initialize project"
    depends_on: []
    completion_criteria: "all_tasks_done"
    tasks:
      - id: "init_project"
        name: "Initialize project"
        assigned_agent: "{{default_agents.simple}}"
        assigned_model: "grok-fast"
        acceptance_criteria: ["Project initialized"]
        files_to_create: ["package.json"]
        commands: ["npm init -y"]
    tests: []

# Agent assignments
default_agents:
  simple: "copilot"
  complex: "roo"

# Required user inputs
required_inputs:
  - "project_name"
  - "description"

# Optional user inputs
optional_inputs:
  - "repository"
  - "port"

# Project configuration
config:
  default_agent: "{{default_agents.simple}}"
  model_assignment:
    low: "grok-fast"
    medium: "grok-fast"
    high: "sonnet-4.5"
  retry:
    max_attempts: 3
    auto_fix_enabled: true
    auto_fix_types: ["syntax", "imports", "types"]
  testing:
    playwright_config:
      headless: true
      browser: "chromium"
      timeout: 30000
  notifications: {}

# Metadata
metadata:
  preset_version: "1.0"
  created_by: "AI Project Controller"
  schema_version: "1.0"
```

## Variable Resolution Strategy

### Variable Substitution Syntax

- `{{variable}}` - Simple variable replacement
- `{{variable|default}}` - Variable with default value
- `{{dict.key}}` - Nested dictionary access

### Resolution Order

1. **Defaults**: Preset-defined defaults (default_agents, config)
2. **User Variables**: Variables provided by user
3. **Fallback**: Unresolved variables remain as `{{variable}}`

### Multi-Pass Processing

The system processes strings multiple times to handle:
- Nested variable references in defaults
- Complex variable chains
- Recursive substitutions

### Example

```yaml
repository: "{{repository|https://github.com/user/{{project_name}}}}"
```

With `project_name = "my-app"`:
- First pass: `{{repository|https://github.com/user/{{project_name}}}}`
- Second pass: `https://github.com/user/my-app`

## Python API

### PresetManager Class

```python
from controller.presets import PresetManager

pm = PresetManager()  # Uses default presets directory

# List available presets
presets = pm.list_presets()
# Returns: ['api', 'regression', 'simple-test', 'test-only', 'web-app']

# Get preset metadata
preset = pm.get_preset('web-app')
# Returns: Dict with full preset definition

# Get required/optional inputs
required = pm.get_required_inputs('web-app')
optional = pm.get_optional_inputs('web-app')

# Generate project plan
variables = {
    'project_name': 'my-web-app',
    'description': 'A web application',
    'port': 3000
}
plan = pm.generate_plan('web-app', variables)
# Returns: ProjectPlan instance
```

### Methods

- `list_presets() -> List[str]`: Get all preset names
- `get_preset(name: str) -> Dict`: Get preset definition
- `get_required_inputs(name: str) -> List[str]`: Get required variables
- `get_optional_inputs(name: str) -> List[str]`: Get optional variables
- `generate_plan(name: str, variables: Dict) -> ProjectPlan`: Create plan with variables
- `validate_preset(name: str) -> bool`: Check preset validity

## CLI Integration

### List Presets

```bash
ai-project-controller list-presets
```

### Use Preset

```bash
# Interactive mode
ai-project-controller init-project --template web-app

# With variables
ai-project-controller init-project --template web-app --name "my-app" --port 3000
```

## Available Presets

### web-app
**Description**: Build a complete web application using modern frameworks like React, Next.js, or Vue.js

**Required Inputs**:
- project_name
- description

**Optional Inputs**:
- repository
- port
- framework
- extension

### api
**Description**: Build a REST API using frameworks like Express, FastAPI, or Django

**Required Inputs**:
- project_name
- description

**Optional Inputs**:
- repository
- port
- framework
- database
- db_port

### test-only
**Description**: Run comprehensive tests on an existing project

**Required Inputs**:
- project_name
- description

**Optional Inputs**:
- repository
- test_framework

### regression
**Description**: Perform comprehensive regression testing on a completed project

**Required Inputs**:
- project_name
- description

**Optional Inputs**:
- repository
- test_framework

### simple-test
**Description**: Run a simple test (example preset)

**Required Inputs**:
- project_name
- description

**Optional Inputs**:
- repository

## Creating New Presets

1. Create a new YAML file in `controller/presets/`
2. Follow the structure above
3. Include all required fields
4. Test with `PresetManager.validate_preset()`
5. Add to CLI help documentation

## Validation

Presets are validated for:
- Required fields presence
- Phase/task structure
- Agent assignments
- Variable references

Use `validate_preset()` to check preset validity before deployment.</content>
<parameter name="filePath">c:\Users\Amith Chidre\AI Developer & QA\ai-project-controller\controller\presets\README.md