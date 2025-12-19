# Installation Guide

This guide will walk you through installing and setting up the AI Project Controller on your system.

## Prerequisites

Before installing AI Project Controller, ensure your system meets these requirements:

### System Requirements

- **Operating System**: Windows 10+, macOS 10.15+, or Linux (Ubuntu 18.04+)
- **Python**: Version 3.9 or higher
- **Memory**: At least 4GB RAM (8GB recommended)
- **Disk Space**: 2GB free space for installation and projects

### Required Software

- **Git**: For cloning repositories and version control
- **Node.js**: Version 16+ (required for web development projects)
- **npm/yarn**: Package managers for JavaScript projects

#### Installing Prerequisites

**Windows:**
```powershell
# Install Python (if not already installed)
winget install Python.Python.3.11

# Install Node.js
winget install OpenJS.NodeJS

# Install Git
winget install Git.Git
```

**macOS:**
```bash
# Install Homebrew (if not already installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python, Node.js, and Git
brew install python@3.11 node git
```

**Ubuntu/Debian:**
```bash
# Update package list
sudo apt update

# Install Python 3.11, Node.js, and Git
sudo apt install python3.11 python3.11-venv nodejs npm git

# Install pip
curl -sS https://bootstrap.pypa.io/get-pip.py | python3.11
```

## Installation Methods

### Method 1: pip Install (Recommended)

The easiest way to install AI Project Controller is via pip:

```bash
# Install from PyPI (when available)
pip install ai-project-controller

# Or install from source
git clone https://github.com/your-org/ai-project-controller.git
cd ai-project-controller
pip install -e .
```

### Method 2: Docker Installation

For isolated environments or CI/CD pipelines:

```bash
# Build Docker image
docker build -t ai-project-controller .

# Run container
docker run -it --rm ai-project-controller --help
```

### Method 3: Development Installation

For contributors or advanced users:

```bash
# Clone repository
git clone https://github.com/your-org/ai-project-controller.git
cd ai-project-controller

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e ".[dev]"

# Verify installation
python -m cli.main --version
```

## Post-Installation Setup

### 1. Verify Installation

```bash
# Check version
python -m cli.main --version

# View help
python -m cli.main --help

# Test basic functionality
python -m cli.main validate plans/sample-plan.yaml
```

### 2. Configure Environment (Optional)

Create a `.env` file in your project directory:

```bash
# AI Project Controller Configuration
APC_LOG_LEVEL=INFO
APC_LOG_FILE=logs/project.log
APC_DEFAULT_MODEL=sonnet-4.5
APC_COPILOT_MODEL=grok-fast
APC_TEST_TIMEOUT=300
APC_COVERAGE_THRESHOLD=80

# AI Provider API Keys (if using external AI services)
OPENAI_API_KEY=your_openai_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here
```

### 3. Initialize Project Directory

```bash
# Create a projects directory
mkdir ~/ai-projects
cd ~/ai-projects

# Initialize a sample project
python -m cli.main init-project --template basic
```

## Testing Installation

### Run Built-in Tests

```bash
# Run all tests
python -m pytest

# Run specific test categories
python -m pytest tests/test_error_handling.py -v
python -m pytest tests/test_executor.py -v
```

### Test with Sample Project

```bash
# Use the sample todo app
cd ai-project-controller
python -m cli.main start -p plans/sample-todo-app.yaml --no-demo

# Monitor progress
python -m cli.main status
```

## Troubleshooting Installation

### Common Issues

#### Python Version Issues

**Problem:** `python` command points to Python 2.x

**Solution:**
```bash
# Use python3 explicitly
python3 -m cli.main --version

# Or update PATH to prioritize Python 3
export PATH="/usr/local/bin/python3:$PATH"
```

#### Permission Errors

**Problem:** Permission denied when installing packages

**Solution:**
```bash
# Use user installation
pip install --user ai-project-controller

# Or use virtual environment
python -m venv apc_env
source apc_env/bin/activate
pip install ai-project-controller
```

#### Node.js Not Found

**Problem:** Web projects fail with "node command not found"

**Solution:**
```bash
# Check Node.js installation
node --version
npm --version

# Install if missing (Ubuntu/Debian)
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs
```

#### Import Errors

**Problem:** `ModuleNotFoundError` when running commands

**Solution:**
```bash
# Ensure you're in the correct directory
cd ai-project-controller

# Or reinstall package
pip uninstall ai-project-controller
pip install -e .
```

### Getting Help

If you encounter issues not covered here:

1. Check the [Troubleshooting Guide](troubleshooting.md)
2. Search existing [GitHub Issues](https://github.com/your-org/ai-project-controller/issues)
3. Create a new issue with:
   - Your OS and Python version
   - Full error message and traceback
   - Steps to reproduce the issue

## Next Steps

Now that you have AI Project Controller installed:

1. **Read the [Getting Started Guide](getting-started.md)** for your first project
2. **Explore [Example Projects](examples.md)** to understand capabilities
3. **Learn about [Project Plans](project-plans.md)** to customize your workflows

## Advanced Configuration

### Custom Python Installation

If you need a specific Python version:

```bash
# Using pyenv (recommended)
pyenv install 3.11.5
pyenv global 3.11.5

# Reinstall AI Project Controller
pip install -e .
```

### IDE Integration

**VS Code:**
- Install Python extension
- Configure interpreter to use virtual environment
- Add to PATH for terminal commands

**PyCharm:**
- Create new project with existing virtual environment
- Configure run configurations for CLI commands

### CI/CD Integration

For automated environments:

```yaml
# .github/workflows/test.yml
name: Test AI Project Controller
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          pip install -e ".[dev]"
      - name: Run tests
        run: pytest
```

---

**Installation complete!** 🎉 Ready to orchestrate your first AI project? Head to the [Getting Started Guide](getting-started.md).