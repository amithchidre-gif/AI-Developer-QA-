# AI Project Controller VS Code Extension

A Visual Studio Code extension that provides seamless integration with the AI Project Controller CLI tool, allowing you to manage and orchestrate AI projects directly from within VS Code.

## Features

- **Create Projects**: Quickly create new AI projects with guided setup
- **Run Projects**: Execute AI projects with progress tracking
- **Test Projects**: Run comprehensive tests with detailed reporting
- **View Dashboard**: Access real-time project metrics and controls
- **Show Status**: Get instant project status updates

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

## Usage

### Command Palette

All commands are available through the VS Code Command Palette (`Ctrl+Shift+P` / `Cmd+Shift+P`):

- `AI Project Controller: Create New Project` - Create a new AI project
- `AI Project Controller: Run Project` - Execute the current project
- `AI Project Controller: Test Project` - Run tests for the current project
- `AI Project Controller: View Dashboard` - Open the project dashboard
- `AI Project Controller: Show Status` - Display current project status

### Output Channel

The extension provides detailed logging through the "AI Project Controller" output channel. Access it via:
- View → Output → Select "AI Project Controller" from dropdown

## Requirements

- Visual Studio Code 1.74.0 or higher
- AI Project Controller CLI tool installed and available in PATH

## Extension Settings

This extension currently does not add any VS Code settings. All configuration is handled through the AI Project Controller CLI tool.

## Development

### Project Structure

```
vscode-extension/
├── src/
│   └── extension.ts          # Main extension code
├── out/                      # Compiled JavaScript (generated)
├── package.json              # Extension manifest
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