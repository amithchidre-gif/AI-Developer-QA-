# Demo Recorder

This script helps create terminal recordings and animated GIFs for AI Project Controller documentation demos.

## Quick Start

```bash
# Record all demos
python demo_recorder.py all

# Record specific demo
python demo_recorder.py init
```

## Requirements

- `asciinema` - Terminal recording tool
- `terminalizer` - GIF conversion tool
- AI Project Controller installed

## Installation

```bash
pip install asciinema
npm install -g terminalizer
```

## Available Demos

- `init` - Project initialization workflow
- `start` - Project execution and monitoring
- `status` - Status checking and dashboard
- `test` - Testing workflow demonstration
- `all` - Run all demos sequentially

## Output

Each demo generates:
- `{demo-name}.cast` - Asciinema recording file
- `{demo-name}.gif` - Animated GIF for documentation

## Usage in Documentation

Add the generated GIFs to markdown files:

```markdown
![Demo Description](demo-init-project.gif)
```

## Troubleshooting

- Ensure asciinema and terminalizer are in your PATH
- Check that AI Project Controller is properly installed
- Make sure you have write permissions in the current directory