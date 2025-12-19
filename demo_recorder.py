#!/usr/bin/env python3
"""
Demo Recording Script for AI Project Controller

This script helps create terminal recordings and GIFs for documentation demos.
Run this script to generate demo recordings of key workflows.

Requirements:
- asciinema (pip install asciinema)
- terminalizer (npm install -g terminalizer)
- AI Project Controller installed

Usage:
    python demo_recorder.py [demo_name]

Available demos:
- init: Project initialization
- start: Project execution
- status: Status monitoring
- test: Testing workflow
- all: Run all demos
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def run_command(cmd, description=""):
    """Run a command and return success status."""
    print(f"\n{'='*50}")
    print(f"Running: {description}")
    print(f"Command: {cmd}")
    print('='*50)

    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print("✓ Success!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def create_demo_plan():
    """Create a demo project plan for recordings."""
    plan_content = """project:
  name: "Demo Todo App"
  version: "1.0.0"
  description: "A demonstration todo application"
  repository: "https://github.com/demo/todo-app"

environment:
  dev_server:
    command: "npm run dev"
    port: 3000
    ready_signal: "Ready"

phases:
  - id: "setup"
    name: "Project Setup"
    description: "Initialize project structure and dependencies"
    depends_on: []
    completion_criteria: "all_tasks_done"
    tasks:
      - id: "init-structure"
        name: "Initialize Project Structure"
        assigned_agent: "copilot"
        description: "Create basic project structure and files"
        files_to_create: ["package.json", "README.md"]
        acceptance_criteria:
          - "package.json exists with basic configuration"
          - "README.md exists with project description"

    tests:
      - id: "setup-smoke-test"
        name: "Setup Smoke Test"
        description: "Verify basic project setup"
        type: "smoke"
        scenarios:
          - "Verify package.json exists"
          - "Verify README.md exists"
"""

    with open("demo-plan.yaml", "w") as f:
        f.write(plan_content)
    print("✓ Created demo-plan.yaml")

def record_demo(name, command, description):
    """Record a demo using asciinema."""
    cast_file = f"demo-{name}.cast"
    gif_file = f"demo-{name}.gif"

    print(f"\n🎬 Recording {name} demo...")

    # Record with asciinema
    record_cmd = f'asciinema rec --overwrite {cast_file} -c "{command}"'
    if not run_command(record_cmd, f"Recording {description}"):
        return False

    # Convert to GIF with terminalizer
    render_cmd = f'terminalizer render {cast_file} --output {gif_file}'
    if not run_command(render_cmd, f"Converting {name} recording to GIF"):
        return False

    print(f"✓ Created {gif_file}")
    return True

def demo_init():
    """Record project initialization demo."""
    return record_demo(
        "init-project",
        'python -m cli.main init-project --name "Demo Todo App" --description "A demonstration todo application" --output demo-plan.yaml',
        "project initialization"
    )

def demo_start():
    """Record project execution demo."""
    # Clean up any existing state
    run_command('python -m cli.main start -p demo-plan.yaml --no-demo', "Starting project in real mode")

    # Wait a moment for completion
    time.sleep(2)

    return record_demo(
        "start-project",
        'python -m cli.main start -p demo-plan.yaml',
        "project execution"
    )

def demo_status():
    """Record status monitoring demo."""
    return record_demo(
        "status-monitor",
        'python -m cli.main status && python -m cli.main dashboard --detailed',
        "status monitoring"
    )

def demo_test():
    """Record testing workflow demo."""
    # Create test scenarios file
    scenarios_content = """scenarios:
  - name: "Basic Navigation Test"
    description: "Test basic navigation and page loading"
    steps:
      - action: "navigate"
        description: "Navigate to the application homepage"
        parameters:
          url: "http://localhost:3000"
      - action: "wait_for"
        description: "Wait for the page to load"
        parameters:
          selector: "body"
          timeout: 5000
"""
    with open("demo-scenarios.yaml", "w") as f:
        f.write(scenarios_content)

    return record_demo(
        "testing-workflow",
        'python -m cli.main test-only -u "http://localhost:3000" -s demo-scenarios.yaml',
        "testing workflow"
    )

def main():
    """Main demo recording function."""
    if len(sys.argv) < 2:
        print(__doc__)
        return

    demo_name = sys.argv[1]

    # Check if required tools are installed
    try:
        subprocess.run(['asciinema', '--version'], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ asciinema not found. Install with: pip install asciinema")
        return

    try:
        subprocess.run(['terminalizer', '--version'], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ terminalizer not found. Install with: npm install -g terminalizer")
        return

    # Create demo plan if it doesn't exist
    if not Path("demo-plan.yaml").exists():
        create_demo_plan()

    # Run requested demo
    if demo_name == "init":
        demo_init()
    elif demo_name == "start":
        demo_start()
    elif demo_name == "status":
        demo_status()
    elif demo_name == "test":
        demo_test()
    elif demo_name == "all":
        print("🎬 Recording all demos...")
        demo_init()
        demo_start()
        demo_status()
        demo_test()
        print("\n✅ All demos recorded!")
    else:
        print(f"Unknown demo: {demo_name}")
        print("Available: init, start, status, test, all")

if __name__ == "__main__":
    main()