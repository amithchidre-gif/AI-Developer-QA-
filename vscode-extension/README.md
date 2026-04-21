# AI Project Controller VS Code Extension

A comprehensive VS Code extension for orchestrating AI agent project execution with intuitive UI and real-time progress tracking.

## Features

- 🚀 **Quick Start**: Launch projects with preset templates
- 📁 **File-based Projects**: Load existing YAML project plans
- 📊 **Real-time Progress**: Live progress tracking with phase and task updates
- 🧪 **Test Integration**: Run and monitor comprehensive test suites
- 📈 **Status Dashboard**: Rich status monitoring and reporting
- ⚙️ **Configuration**: Customizable settings for user preferences

## ⚠️ Important: How to Use This Extension

**This is a VS Code Extension - NOT a Chat Command!**

To use this extension:

1. **Open Command Palette**: Press `Ctrl+Shift+P` (Windows/Linux) or `Cmd+Shift+P` (Mac)
2. **Type**: "AI Project Controller"
3. **Select** the command you want from the dropdown

**❌ Don't try to use this in Copilot Chat** - it won't work there!

**✅ Use the Command Palette** - that's where VS Code extensions live.

## Installation

### From Source

1. Clone the repository and navigate to the `vscode-extension` directory
2. Run `npm install` to install dependencies
3. Run `npm run compile` to build the extension
4. Press `F5` to launch the Extension Development Host
5. Test the extension in the new VS Code window

### Packaging for Distribution

1. Install the VS Code Extension Manager: `npm install -g vsce`
2. Package the extension: `vsce package`
3. Install the `.vsix` file in VS Code

## Commands

| Command | Description | Keybinding |
|---------|-------------|------------|
| `AI Project Controller: Initialize New Project` | Initialize a new AI project | |
| `AI Project Controller: Start New Project (Interactive)` | Start project execution with file or preset selection | |
| `AI Project Controller: Quick Start (Auto-Setup)` | Quick start with default preset | |
| `AI Project Controller: Run Test Suite` | Run tests on completed project | |
| `AI Project Controller: Show Project Status` | Display project status dashboard | |
| `AI Project Controller: Show Live Dashboard` | Open rich monitoring dashboard | |

## Configuration

Access settings via `File > Preferences > Settings > Extensions > AI Project Controller`:

- `aiProjectController.rememberChoice`: Remember last selection between file/preset mode
- `aiProjectController.defaultPreset`: Default preset for quick start
- `aiProjectController.autoGenerateName`: Auto-generate project names

## Usage

### Starting a Project

1. Open Command Palette (Ctrl+Shift+P)
2. Run "AI Project Controller: Start Project"
3. Choose between:
   - **Use Existing Plan**: Select a YAML project file
   - **Use Preset**: Choose from available templates

### Quick Start

For rapid project creation:
1. Run "AI Project Controller: Quick Start"
2. Project starts immediately with default settings

### Monitoring Progress

- View real-time progress in the output channel
- Status bar shows current operation
- Progress notifications for long-running tasks

## Available Presets

- **web-app**: Complete web application with React/Next.js/Vue.js
- **api**: REST API with Express/FastAPI/Django
- **test-only**: Comprehensive testing suite
- **regression**: Regression testing on existing projects
- **simple-test**: Basic test execution

## Event Streaming

The extension supports real-time event streaming from the CLI, providing:
- Phase progress updates
- Task completion notifications
- Test result summaries
- Error reporting and handling

## Requirements

- Visual Studio Code 1.74.0 or higher
- Python 3.8+ with AI Project Controller CLI installed
- Node.js 16+ (for development only)

## Development

### Project Structure

```
vscode-extension/
├── src/
│   └── extension.ts          # Main extension code with EventParser
├── out/                      # Compiled JavaScript (generated)
├── package.json              # Extension manifest with commands
├── tsconfig.json             # TypeScript configuration
├── .eslintrc.json            # ESLint configuration
└── .vscodeignore             # Packaging exclusions
```

### Building

```bash
npm install          # Install dependencies
npm run compile      # Compile TypeScript
npm run watch        # Watch mode compilation
npm run lint         # Run ESLint
npm run package      # Create .vsix package
```

### Key Components

- **EventParser Class**: Handles real-time JSON event streaming from CLI
- **QuickPick UI**: Intuitive preset and file selection interfaces
- **Progress Tracking**: VS Code progress API integration
- **State Management**: Workspace and global state persistence
- **Process Management**: child_process.spawn with proper cleanup

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes and test thoroughly
4. Submit a pull request

## License

MIT License - see LICENSE file for details
```

### Testing

```bash
npm run pretest      # Compile and lint before testing
npm test             # Run test suite
```

### Debugging

1. Open the extension project in VS Code
2. Press `F5` to launch Extension Development Host
3. Test commands in the new window
4. Check the Debug Console for extension logs

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

## License

This extension is part of the AI Project Controller project. See the main project license for details.

## Known Issues

- CLI integration is currently implemented as placeholders
- Dashboard is a static HTML placeholder
- Real-time metrics are not yet implemented

## Roadmap

- [ ] Integrate with actual AI Project Controller CLI commands
- [ ] Implement real-time dashboard with live metrics
- [ ] Add project file watchers for automatic status updates
- [ ] Support for multiple concurrent projects
- [ ] Customizable project templates