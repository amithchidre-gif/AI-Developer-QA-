# AI Project Controller Presets

This document describes the preset system for the AI Project Controller, which provides batteries-included project templates for common development scenarios.

## Overview

Presets are pre-configured project plans that include phases, tasks, and agent assignments. They use placeholders for customization and provide sensible defaults for rapid project setup.

## Available Presets

### 1. web-app

**Purpose:** Build a complete web application using modern frameworks like React, Next.js, or Vue.js.

**Phases:**
- **Setup:** Initialize project with chosen framework
- **Core Features:** Create pages, components, and main functionality
- **Testing:** Unit and integration tests
- **Polish:** Styling, optimization, and deployment preparation

**Default Agents:**
- Simple tasks: Copilot
- Complex tasks: Roo

**Required Inputs:**
- `project_name`: Name of the project
- `description`: Project description
- `framework`: Framework to use (react, nextjs, vue)
- `port`: Development server port

**Optional Inputs:**
- `repository`: Git repository URL
- `extension`: File extension for components (tsx, jsx, vue)

**Example Usage:**
```yaml
project_name: "MyWebApp"
description: "A modern web application"
framework: "nextjs"
port: 3000
```

### 2. api

**Purpose:** Build a REST API using frameworks like Express, FastAPI, or Django.

**Phases:**
- **Setup:** Initialize API project
- **Endpoints:** Create authentication and resource endpoints
- **Database:** Set up models and seed data
- **Testing:** Unit and integration tests

**Default Agents:**
- Simple tasks: Copilot
- Complex tasks: Roo

**Required Inputs:**
- `project_name`: Name of the project
- `description`: Project description
- `framework`: Framework to use (express, fastapi, django)
- `port`: API server port
- `database`: Database type (postgresql, mysql, sqlite)
- `db_port`: Database port

**Optional Inputs:**
- `repository`: Git repository URL

**Example Usage:**
```yaml
project_name: "MyAPI"
description: "REST API for user management"
framework: "fastapi"
port: 8000
database: "postgresql"
db_port: 5432
```

### 3. test-only

**Purpose:** Run comprehensive tests on an existing project without building new features.

**Phases:**
- **Testing:** Setup environment and run full test suite

**Default Agents:**
- All tasks: test_agent

**Required Inputs:**
- `project_name`: Name of the project
- `description`: Project description
- `test_framework`: Testing framework (jest, pytest, mocha)

**Optional Inputs:**
- `repository`: Git repository URL

**Example Usage:**
```yaml
project_name: "ExistingProject"
description: "Run tests on existing codebase"
test_framework: "jest"
```

### 4. regression

**Purpose:** Perform comprehensive regression testing on a completed project.

**Phases:**
- **Regression Testing:** Full test suite with cross-browser testing and detailed reporting

**Default Agents:**
- All tasks: test_agent

**Required Inputs:**
- `project_name`: Name of the project
- `description`: Project description
- `test_framework`: Testing framework

**Optional Inputs:**
- `repository`: Git repository URL

**Example Usage:**
```yaml
project_name: "CompletedProject"
description: "Regression testing"
test_framework: "jest"
```

## Creating Custom Presets

To create a custom preset:

1. Create a new YAML file in `controller/presets/`
2. Follow the structure of existing presets
3. Use `{{variable}}` placeholders for user inputs
4. Define phases with tasks and agent assignments
5. Include `default_agents`, `required_inputs`, and `optional_inputs`

## Using Presets in Code

```python
from controller.presets import PresetManager

pm = PresetManager()
presets = pm.list_presets()  # ['web-app', 'api', 'test-only', 'regression']

preset = pm.get_preset('web-app')
plan = pm.generate_plan('web-app', {
    'project_name': 'MyApp',
    'description': 'Web app',
    'framework': 'react',
    'port': 3000
})
```

## Extension Integration

The VS Code extension provides a UI for selecting and configuring presets. The `PresetManager` interface in `presets.ts` defines the contract for preset operations.