# AI Project Controller

[![Python Version](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-passing-brightgreen.svg)](tests/)

**AI Project Controller** is an intelligent orchestration system that coordinates multiple AI agents to execute complex software development projects. It provides comprehensive project management, automated testing, error recovery, and real-time monitoring capabilities.

## ✨ Key Features

- **🤖 Multi-Agent Coordination**: Seamlessly orchestrate Copilot, Roo, and manual tasks
- **🔄 Error Recovery**: Automatic error detection, categorization, and fix task generation
- **📊 Real-Time Monitoring**: Live progress tracking with detailed logging and status updates
- **🧪 Comprehensive Testing**: Built-in test execution with coverage reporting
- **🎯 Declarative Planning**: YAML-based project plans for reproducible builds
- **🔧 Flexible Architecture**: Extensible agent system with custom model support
- **📱 Web Dashboard**: Visual project monitoring and control interface
- **⚡ Async Execution**: Background processing with pause/resume capabilities

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- Git
- Node.js (for web projects)

### Installation

```bash
# Clone the repository
git clone https://github.com/your-org/ai-project-controller.git
cd ai-project-controller

# Install dependencies
pip install -e .

# Verify installation
python -m cli.main --version
```

### Your First Project

```bash
# Create a new project plan
python -m cli.main init-project --template todo-app

# Start project execution
python -m cli.main start -p plans/my-project.yaml

# Monitor progress
python -m cli.main status
```

## 🎬 Visual Demos

See AI Project Controller in action with these terminal recordings:

| Demo | Description | Command |
|------|-------------|---------|
| 🎯 **[Project Init](demo-init-project.gif)** | Create new project plans | `init-project` |
| 🚀 **[Project Start](demo-start-project.gif)** | Execute project workflows | `start` |
| 📊 **[Status Monitor](demo-status-monitor.gif)** | Track progress & metrics | `status` / `dashboard` |
| 🧪 **[Testing Workflow](demo-testing-workflow.gif)** | Run automated tests | `test-only` |

**Create your own recordings:**
```bash
# Install recording tools
pip install asciinema
npm install -g terminalizer

# Use the demo recorder script
python demo_recorder.py all

# Or record individual demos
python demo_recorder.py init    # Project initialization
python demo_recorder.py start   # Project execution
python demo_recorder.py status  # Status monitoring
python demo_recorder.py test    # Testing workflow
```

## 📖 Documentation

- **[Installation Guide](docs/installation.md)** - Detailed setup instructions
- **[Getting Started](docs/getting-started.md)** - Step-by-step tutorial with visual demos
- **[Project Plans](docs/project-plans.md)** - Writing YAML project specifications
- **[Testing Guide](docs/testing.md)** - Testing strategies and best practices
- **[Architecture](docs/architecture.md)** - System design and components
- **[CLI Reference](docs/cli-reference.md)** - Complete command documentation with demos
- **[Troubleshooting](docs/troubleshooting.md)** - Common issues and solutions
- **[API Reference](docs/api-reference.md)** - Python API documentation
- **[Examples](docs/examples.md)** - Sample projects and use cases
- **[Demo Recorder](DEMO_RECORDER_README.md)** - Creating visual documentation demos

## 🏗️ Architecture Overview

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   CLI Layer     │    │  Controller      │    │   State Mgmt    │
│                 │    │                  │    │                 │
│ • Commands      │◄──►│ • Project Exec   │◄──►│ • Persistence   │
│ • Options       │    │ • Phase Mgmt     │    │ • Fix Tasks     │
│ • Validation    │    │ • Error Recovery │    │ • History       │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Task Agents   │    │   Test Runner    │    │   Dev Server    │
│                 │    │                  │    │                 │
│ • Copilot       │◄──►│ • Playwright     │◄──►│ • Auto-start    │
│ • Roo           │    │ • Coverage       │    │ • Health Check  │
│ • Manual        │    │ • Reporting      │    │ • Port Mgmt     │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## 🎯 Use Cases

- **Full-Stack Web Apps**: Complete Next.js, React, or Vue.js applications
- **API Development**: REST APIs with comprehensive testing
- **Data Science Projects**: ML pipelines with validation and deployment
- **DevOps Automation**: Infrastructure as code and CI/CD pipelines
- **Documentation**: Auto-generated docs with examples and tutorials

## 🔧 Configuration

### Project Plans

Define your projects using YAML:

```yaml
project:
  name: "My Awesome App"
  version: "1.0.0"

phases:
  - id: "setup"
    name: "Project Setup"
    tasks:
      - id: "init-project"
        name: "Initialize Project"
        assigned_agent: "copilot"
        acceptance_criteria:
          - "Project structure created"
        files_to_create:
          - "package.json"
          - "README.md"
```

### Environment Variables

```bash
# Logging
export APC_LOG_LEVEL=INFO
export APC_LOG_FILE=logs/project.log

# AI Models
export APC_DEFAULT_MODEL=sonnet-4.5
export APC_COPILOT_MODEL=grok-fast

# Testing
export APC_TEST_TIMEOUT=300
export APC_COVERAGE_THRESHOLD=80
```

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### Development Setup

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run linting
black . && isort . && mypy .
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with [Pydantic](https://pydantic-docs.helpmanual.io/) for data validation
- Powered by [Playwright](https://playwright.dev/) for testing
- Inspired by modern DevOps and AI-assisted development practices

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/your-org/ai-project-controller/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-org/ai-project-controller/discussions)
- **Documentation**: [Full Docs](docs/)

---

**Ready to build something amazing?** Check out our [Getting Started Guide](docs/getting-started.md) to begin your first AI-orchestrated project!