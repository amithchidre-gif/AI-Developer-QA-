# Contributing to AI Project Controller

Thank you for your interest in contributing to the AI Project Controller! This document provides guidelines and information for contributors.

## Development Setup

1. Follow the [Installation Guide](docs/installation.md) to set up your development environment
2. Clone the repository and install in development mode:
   ```bash
   git clone https://github.com/your-org/ai-project-controller.git
   cd ai-project-controller
   pip install -e .
   ```

## Development Workflow

1. **Create a feature branch** from `main`:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes** following the coding standards

3. **Run tests** to ensure everything works:
   ```bash
   python -m pytest tests/
   ```

4. **Update documentation** if needed

5. **Submit a pull request** with a clear description of your changes

## Coding Standards

- Follow PEP 8 style guidelines
- Use type hints for function parameters and return values
- Write comprehensive docstrings
- Add tests for new functionality
- Keep functions small and focused

## Testing

- Write unit tests for new features
- Ensure all existing tests pass
- Test both success and error scenarios
- Use descriptive test names

## Documentation

- Update relevant documentation for any new features
- Ensure code examples are correct and runnable
- Update API documentation for public interfaces

## Reporting Issues

- Use the [GitHub Issues](https://github.com/your-org/ai-project-controller/issues) page
- Provide clear reproduction steps
- Include relevant error messages and logs
- Specify your environment (OS, Python version, etc.)

## Questions

If you have questions about contributing, please start a [GitHub Discussion](https://github.com/your-org/ai-project-controller/discussions) or reach out to the maintainers.

Thank you for helping make AI Project Controller better! 🚀