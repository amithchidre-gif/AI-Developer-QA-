# Testing User Guide

## Table of Contents

1. [Introduction](#introduction)
2. [Testing Overview](#testing-overview)
3. [VS Code Testing Integration](#vs-code-testing-integration)
4. [Standalone Test Agent](#standalone-test-agent)
   - [Installation & Setup](#installation--setup)
   - [Basic Usage](#basic-usage)
   - [Testing Modes](#testing-modes)
5. [Test Scenarios](#test-scenarios)
   - [Scenario Structure](#scenario-structure)
   - [Supported Actions](#supported-actions)
   - [Inline Scenarios](#inline-scenarios)
   - [YAML Scenario Files](#yaml-scenario-files)
6. [Report Generation](#report-generation)
   - [JSON Reports](#json-reports)
   - [HTML Reports](#html-reports)
   - [Markdown Reports](#markdown-reports)
   - [Custom Output Directories](#custom-output-directories)
7. [CLI Testing Commands](#cli-testing-commands)
   - [Testing with Presets](#testing-with-presets)
   - [test-only Command](#test-only-command)
   - [Integration with Project Execution](#integration-with-project-execution)
8. [Advanced Testing Features](#advanced-testing-features)
   - [Browser Configuration](#browser-configuration)
   - [Custom Test Runners](#custom-test-runners)
   - [Parallel Test Execution](#parallel-test-execution)
   - [Test Result Analysis](#test-result-analysis)
9. [Testing Best Practices](#testing-best-practices)
   - [Choosing the Right Testing Approach](#choosing-the-right-testing-approach)
   - [Writing Effective Scenarios](#writing-effective-scenarios)
   - [Test Organization](#test-organization)
   - [Performance Testing](#performance-testing)
   - [Cross-Browser Testing](#cross-browser-testing)
10. [Troubleshooting](#troubleshooting)
    - [Common Issues](#common-issues)
    - [Debugging Tests](#debugging-tests)
    - [Browser Issues](#browser-issues)
11. [Examples & Templates](#examples--templates)
   - [Testing with Presets](#testing-with-presets)
   - [Complete Test Suite Template](#complete-test-suite-template)

## Introduction

The AI Project Controller provides comprehensive testing capabilities through its Standalone Test Agent and VS Code integration. This powerful testing framework allows you to validate completed applications using natural language test scenarios, automated browser interactions, and detailed reporting.

### Key Testing Features

- **🧪 Standalone Test Agent**: Independent testing without full project orchestration
- **💻 VS Code Integration**: Seamless testing from your development environment
- **🌐 Browser Automation**: Playwright-powered cross-browser testing
- **📝 Natural Language Scenarios**: Write tests in plain English
- **📊 Multi-Format Reports**: JSON, HTML, and Markdown test reports
- **🔧 Flexible Execution**: URL testing, file-based scenarios, project testing
- **📈 Performance Metrics**: Detailed timing and performance analysis
- **🎯 Scenario Management**: Reusable test scenarios and templates
- **⚡ Quick Test Execution**: One-click testing with preset configurations

## Testing Overview

### Testing Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Test Agent    │───▶│  Scenario       │───▶│  Browser        │
│                 │    │  Executor       │    │  Automation     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Report        │    │   Results       │    │   Screenshots   │
│   Generation    │    │   Analysis      │    │   & Assets      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Testing Workflow

1. **Define Test Scenarios**: Write scenarios in natural language or YAML
2. **Execute Tests**: Run tests against URLs or completed projects
3. **Generate Reports**: Get detailed reports in multiple formats
4. **Analyze Results**: Review test outcomes and performance metrics

## VS Code Testing Integration

The AI Project Controller VS Code extension provides seamless testing integration with intuitive UI and real-time progress tracking.

### Testing Commands

| Command | Description | Use Case |
|---------|-------------|----------|
| `AI Project Controller: Run Tests` | Execute tests on completed project | Full project testing |
| `AI Project Controller: Quick Start` (with test preset) | Start regression or test-only projects | Dedicated testing projects |

### Testing Features

- **🎯 One-Click Testing**: Run comprehensive tests with single command
- **📊 Real-Time Results**: Live test progress and scenario updates
- **🔔 Smart Notifications**: Success/failure notifications with report access
- **📈 Performance Tracking**: Detailed timing and performance metrics
- **🔄 Auto-Retry Logic**: Intelligent failure recovery for flaky tests

### Testing Presets

Use these presets for comprehensive testing:

```bash
# Regression testing on existing projects
python -m cli.main start --preset regression --project-name "regression-test"

# Comprehensive testing suite
python -m cli.main start --preset test-only --project-name "full-test-suite"

# Basic validation tests
python -m cli.main start --preset simple-test --project-name "quick-validation"
```

### VS Code Testing Workflow

1. **Complete Your Project**: Finish development using any preset
2. **Run Tests**: Use "AI Project Controller: Run Tests" command
3. **Monitor Progress**: Watch real-time test execution in output channel
4. **View Reports**: Access detailed reports with performance metrics
5. **Analyze Results**: Review test outcomes and identify issues

### Test Result Notifications

The extension provides contextual notifications:

- **✅ Test Success**: "All X tests passed! View detailed report →"
- **❌ Test Failures**: "Tests completed: X passed, Y failed"
- **⏳ Long-Running Tests**: "Building test scenarios... this may take a few minutes"
- **🔄 Retry Logic**: "Test failed on attempt 1/2. Retrying automatically..."

## Standalone Test Agent

### Installation & Setup

#### Prerequisites

- Python 3.8 or higher
- Playwright browsers installed
- Target application running (for testing)

#### Browser Installation

```bash
# Install Playwright browsers (required for testing)
pip install playwright
playwright install

# Or install specific browsers
playwright install chromium firefox webkit
```

#### Verify Installation

```bash
# Check test agent availability
python -m test_agent --help

# Verify browser installation
python -c "import playwright; print('Playwright installed')"
```

### Basic Usage

#### Quick Start Testing

```bash
# Test a simple URL
python -m test_agent test-url --url https://httpbin.org/ --scenario "Navigate to homepage"

# Test with multiple scenarios
python -m test_agent test-url \
  --url https://my-app.com \
  --scenario "Homepage loads" \
  --scenario "Navigation works" \
  --scenario "Forms submit"

# Generate all report formats
python -m test_agent test-url \
  --url https://my-app.com \
  --scenario "Basic functionality test" \
  --output all
```

#### Command Structure

```bash
python -m test_agent [OPTIONS] COMMAND [ARGS]
```

**Global Options:**
- `--log-level {DEBUG,INFO,WARNING,ERROR}`: Set logging level
- `--output {json,html,markdown,all}`: Output format(s)
- `--output-dir DIR`: Custom output directory
- `--quiet`: Minimal console output

### Testing Modes

#### URL Testing (`test-url`)

Test any accessible URL with inline scenarios.

```bash
python -m test_agent test-url --url https://my-app.com \
  --scenario "Navigate to homepage and verify title" \
  --scenario "Click login button and check form appears" \
  --scenario "Submit form with valid data and verify success"
```

**Options:**
- `--url URL`: Target URL to test (required)
- `--scenario TEXT`: Test scenario (can be repeated)

#### File-Based Testing (`test-file`)

Test using scenarios defined in YAML files.

```bash
python -m test_agent test-file --url https://my-app.com \
  --scenarios tests/my-scenarios.yaml
```

**Options:**
- `--url URL`: Target URL to test (required)
- `--scenarios FILE`: Path to YAML scenarios file (required)

#### Project Testing (`test-project`)

Test a complete project by auto-discovering test scenarios.

```bash
python -m test_agent test-project --project-path ./my-web-app
```

**Options:**
- `--project-path DIR`: Path to project directory (required)

## Test Scenarios

### Scenario Structure

Test scenarios are natural language descriptions of user interactions and validations.

#### Basic Scenario Format

```
"Navigate to homepage and verify title"
"Click login button and check form appears"
"Fill form with data and submit successfully"
```

#### Advanced Scenario Format

```
"Navigate to /login page, fill username 'testuser' and password 'testpass', click submit, verify redirect to /dashboard"
```

### Supported Actions

The test agent automatically interprets natural language into browser actions:

#### Navigation Actions
- `navigate to [URL]`: Navigate to a specific URL
- `go to [page]`: Navigate to application pages
- `click [element]`: Click buttons, links, etc.
- `go back`: Navigate to previous page
- `refresh`: Reload current page

#### Form Actions
- `fill [field] with [value]`: Fill form inputs
- `select [option] from [dropdown]`: Select dropdown options
- `check [checkbox]`: Check/uncheck checkboxes
- `submit form`: Submit forms

#### Verification Actions
- `verify [element] exists`: Check element presence
- `verify [text] appears`: Check text content
- `verify title is [title]`: Check page title
- `verify URL is [url]`: Check current URL
- `verify [element] is visible`: Check element visibility

#### Interaction Actions
- `wait for [element]`: Wait for element to appear
- `hover over [element]`: Hover mouse over element
- `scroll to [element]`: Scroll to element
- `take screenshot`: Capture screenshot

### Inline Scenarios

#### Simple Scenarios

```bash
# Basic navigation test
python -m test_agent test-url --url https://my-app.com \
  --scenario "Navigate to homepage"

# Form interaction
python -m test_agent test-url --url https://my-app.com \
  --scenario "Fill username field with 'testuser'" \
  --scenario "Fill password field with 'testpass'" \
  --scenario "Click submit button"
```

#### Complex Scenarios

```bash
# Complete user journey
python -m test_agent test-url --url https://my-app.com \
  --scenario "Navigate to login page, fill username 'user@example.com' and password 'password123', click login button, verify dashboard loads"

# E-commerce flow
python -m test_agent test-url --url https://shop.example.com \
  --scenario "Navigate to products page, click first product, add to cart, go to cart, verify item appears, proceed to checkout"
```

### YAML Scenario Files

#### Basic YAML Structure

```yaml
scenarios:
  - name: "Homepage Test"
    description: "Test basic homepage functionality"
    steps:
      - action: "navigate"
        url: "/"
      - action: "verify_title"
        expected: "My App - Home"
      - action: "verify_element"
        selector: ".hero-section"
        visible: true

  - name: "User Login"
    description: "Test user authentication flow"
    steps:
      - action: "navigate"
        url: "/login"
      - action: "fill_form"
        selector: "#login-form"
        data:
          username: "testuser"
          password: "testpass"
      - action: "click"
        selector: "button[type='submit']"
      - action: "verify_url"
        expected: "/dashboard"
```

#### Advanced YAML Features

```yaml
scenarios:
  - name: "E-commerce Checkout"
    description: "Complete purchase flow"
    timeout: 60  # Scenario timeout in seconds
    steps:
      - action: "navigate"
        url: "/products"
      - action: "click"
        selector: ".product-card:first-child .add-to-cart"
      - action: "wait_for"
        selector: ".cart-count"
        timeout: 10
      - action: "click"
        selector: ".cart-icon"
      - action: "verify_element"
        selector: ".cart-item"
        visible: true
      - action: "click"
        selector: ".checkout-btn"
      - action: "fill_form"
        selector: "#checkout-form"
        data:
          name: "John Doe"
          email: "john@example.com"
          address: "123 Main St"
          city: "Anytown"
          zip: "12345"
      - action: "click"
        selector: "button[type='submit']"
      - action: "verify_text"
        text: "Order confirmed"
```

#### Scenario Organization

```yaml
# scenarios.yaml
version: "1.0"
metadata:
  author: "Test Team"
  created: "2025-12-19"
  description: "Comprehensive test suite"

global_settings:
  timeout: 30
  browser: "chromium"
  viewport: { width: 1280, height: 720 }

scenarios:
  # Smoke tests
  - name: "Smoke Test - Homepage"
    tags: ["smoke", "critical"]
    priority: "high"
    steps: [...]

  # Regression tests
  - name: "User Registration"
    tags: ["regression", "auth"]
    priority: "medium"
    steps: [...]

  # Performance tests
  - name: "Page Load Performance"
    tags: ["performance"]
    priority: "low"
    steps: [...]
```

## Report Generation

### JSON Reports

JSON reports provide structured, machine-readable test results.

```json
{
  "test_run_id": "run-1766104600",
  "timestamp": "2025-12-19T10:30:00Z",
  "url": "https://my-app.com",
  "duration": 15.67,
  "scenarios": [
    {
      "name": "Homepage Test",
      "description": "Test basic homepage functionality",
      "status": "PASSED",
      "duration": 2.34,
      "steps": [
        {
          "action": "navigate",
          "description": "Navigate to /",
          "status": "PASSED",
          "duration": 1.2,
          "timestamp": "2025-12-19T10:30:00Z"
        },
        {
          "action": "verify_title",
          "description": "Verify title is 'My App'",
          "status": "PASSED",
          "duration": 0.8,
          "expected": "My App",
          "actual": "My App"
        }
      ]
    }
  ],
  "summary": {
    "total_scenarios": 3,
    "passed_scenarios": 2,
    "failed_scenarios": 1,
    "skipped_scenarios": 0,
    "total_steps": 12,
    "passed_steps": 10,
    "failed_steps": 2,
    "duration": 15.67,
    "success_rate": 66.67
  },
  "environment": {
    "browser": "chromium",
    "viewport": { "width": 1280, "height": 720 },
    "user_agent": "Mozilla/5.0...",
    "test_agent_version": "1.0.0"
  }
}
```

### HTML Reports

HTML reports provide rich, interactive visualizations.

#### Features
- **Executive Summary**: Pass/fail statistics and key metrics
- **Scenario Details**: Expandable scenario breakdowns
- **Step-by-Step Results**: Detailed execution timeline
- **Screenshots**: Automatic screenshots on failures
- **Performance Charts**: Response time graphs
- **Interactive Timeline**: Clickable execution timeline

#### Sample HTML Structure

```html
<!DOCTYPE html>
<html>
<head>
    <title>Test Report - My App Testing</title>
    <style>
        .passed { color: green; }
        .failed { color: red; }
        .summary { background: #f0f0f0; padding: 20px; }
        .scenario { margin: 10px; border: 1px solid #ccc; }
        .step { margin-left: 20px; }
    </style>
</head>
<body>
    <div class="summary">
        <h1>Test Execution Report</h1>
        <p><strong>Test Run:</strong> run-1766104600</p>
        <p><strong>URL:</strong> https://my-app.com</p>
        <p><strong>Duration:</strong> 15.67s</p>
        <p><strong>Results:</strong> <span class="passed">2 passed</span>, <span class="failed">1 failed</span></p>
    </div>

    <div class="scenarios">
        <div class="scenario passed">
            <h3>✅ Homepage Test (2.34s)</h3>
            <div class="steps">
                <div class="step passed">✓ Navigate to homepage</div>
                <div class="step passed">✓ Verify title</div>
            </div>
        </div>

        <div class="scenario failed">
            <h3>❌ Login Test (8.12s)</h3>
            <div class="steps">
                <div class="step passed">✓ Navigate to login</div>
                <div class="step failed">✗ Fill credentials - Element not found: #username</div>
            </div>
            <img src="screenshots/login-failure.png" alt="Failure screenshot">
        </div>
    </div>
</body>
</html>
```

### Markdown Reports

Markdown reports provide clean, documentation-friendly output.

```markdown
# Test Report: My App Testing

**Test Run ID:** run-1766104600
**Timestamp:** 2025-12-19T10:30:00Z
**URL:** https://my-app.com
**Duration:** 15.67s

## Executive Summary

| Metric | Value |
|--------|-------|
| Total Scenarios | 3 |
| Passed | 2 |
| Failed | 1 |
| Success Rate | 66.7% |
| Total Duration | 15.67s |

## Scenario Results

### ✅ Homepage Test (2.34s)
**Status:** PASSED
**Description:** Test basic homepage functionality

**Steps:**
- ✅ Navigate to / (1.2s)
- ✅ Verify title is 'My App' (0.8s)
- ✅ Verify hero section visible (0.34s)

### ❌ Login Test (8.12s)
**Status:** FAILED
**Description:** Test user authentication flow

**Steps:**
- ✅ Navigate to /login (2.1s)
- ❌ Fill username field - Element not found: #username (6.0s)
- ⏭️ Submit form - Skipped due to previous failure

**Error Details:**
```
Element not found: #username
Timeout: 30s
Page URL: https://my-app.com/login
```

### ✅ Dashboard Test (5.21s)
**Status:** PASSED
**Description:** Test dashboard functionality

**Steps:**
- ✅ Navigate to /dashboard (1.8s)
- ✅ Verify user menu visible (0.9s)
- ✅ Verify data table loads (2.51s)

## Performance Metrics

| Scenario | Duration | Steps | Avg Step Time |
|----------|----------|-------|---------------|
| Homepage Test | 2.34s | 3 | 0.78s |
| Login Test | 8.12s | 2 | 4.06s |
| Dashboard Test | 5.21s | 3 | 1.74s |

## Environment

- **Browser:** Chromium
- **Viewport:** 1280x720
- **Test Agent Version:** 1.0.0
- **Timestamp:** 2025-12-19T10:30:00Z
```

### Custom Output Directories

#### Specifying Output Location

```bash
# Custom output directory
python -m test_agent test-url --url https://my-app.com \
  --scenario "Basic test" \
  --output-dir ./test-results

# Organize by date
python -m test_agent test-url --url https://my-app.com \
  --scenario "Daily smoke test" \
  --output-dir "./reports/$(date +%Y-%m-%d)"
```

#### Output Structure

```
test-reports/
├── test-report.json          # JSON results
├── test-report.html          # HTML report
├── test-report.md            # Markdown report
├── screenshots/              # Failure screenshots
│   ├── scenario-1-step-2.png
│   └── scenario-2-step-1.png
└── assets/                   # Report assets
    ├── styles.css
    └── scripts.js
```

## CLI Testing Commands

### Testing with Presets

The recommended way to run comprehensive tests is using the preset system:

```bash
# Comprehensive testing suite
python -m cli.main start --preset test-only --project-name "full-test-suite"

# Regression testing on existing projects
python -m cli.main start --preset regression --project-name "regression-test"

# Basic validation tests
python -m cli.main start --preset simple-test --project-name "quick-validation"
```

### test-only Command

Run standalone tests on completed projects or URLs.

```bash
python -m cli.main test-only [OPTIONS]
```

#### Basic Usage

```bash
# Test a URL with scenarios file
python -m cli.main test-only -u https://my-app.com -s tests/scenarios.yaml

# Test with all output formats
python -m cli.main test-only -u https://my-app.com --output all

# Custom output directory
python -m cli.main test-only -u https://my-app.com \
  -s tests/scenarios.yaml \
  --output-dir ./test-results

# JSON output for automation
python -m cli.main test-only -u https://my-app.com --json
```

#### Options

- `-u, --url URL`: URL to test
- `-s, --scenarios FILE`: Path to test scenarios YAML file
- `--output {json,html,markdown,all}`: Output format
- `--output-dir DIR`: Output directory for reports
- `--json`: Output results in JSON format

### Integration with Project Execution

#### Testing in Project Plans

Include testing phases in your project plans:

```yaml
phases:
  - id: "development"
    name: "Development Phase"
    tasks:
      - id: "build-app"
        name: "Build Application"
        agent: "copilot"
        command: "npm run build"

  - id: "testing"
    name: "Testing Phase"
    tasks:
      - id: "run-tests"
        name: "Run Automated Tests"
        agent: "manual"
        command: "python -m cli.main test-only -u http://localhost:3000 -s tests/scenarios.yaml"
```

#### Post-Execution Testing

```bash
# After project completion, run comprehensive tests
python -m cli.main start --preset test-only --project-name "post-completion-tests"

# Run regression tests on existing application
python -m cli.main start --preset regression --project-name "regression-$(date +%Y%m%d)"
python -m cli.main test-only -u https://deployed-app.com \
  -s tests/production-scenarios.yaml \
  --output all
```

## Advanced Testing Features

### Browser Configuration

#### Browser Selection

```bash
# Use different browsers
python -m test_agent test-url --url https://my-app.com \
  --scenario "Cross-browser test" \
  --browser firefox

# Test on multiple browsers
for browser in chromium firefox webkit; do
  python -m test_agent test-url --url https://my-app.com \
    --scenario "Browser compatibility test" \
    --browser $browser \
    --output-dir ./results/$browser
done
```

#### Viewport Configuration

```yaml
# In scenario file
global_settings:
  viewport:
    width: 1920
    height: 1080

scenarios:
  - name: "Desktop Test"
    viewport: { width: 1920, height: 1080 }
    steps: [...]

  - name: "Mobile Test"
    viewport: { width: 375, height: 667 }
    steps: [...]
```

### Custom Test Runners

#### Extending Test Functionality

Create custom test runners for specialized testing:

```python
from test_agent.core import TestRunner, ScenarioExecutor

class CustomTestRunner(TestRunner):
    def __init__(self, config):
        super().__init__(config)
        self.custom_checks = config.get('custom_checks', [])

    async def run_custom_checks(self, page):
        """Run custom validation checks"""
        for check in self.custom_checks:
            # Implement custom logic
            pass

class AccessibilityTestRunner(TestRunner):
    async def run_scenario(self, scenario):
        # Standard execution
        result = await super().run_scenario(scenario)

        # Add accessibility checks
        accessibility_score = await self.run_accessibility_check()
        result.metadata['accessibility_score'] = accessibility_score

        return result
```

### Parallel Test Execution

#### Running Tests in Parallel

```bash
# Run multiple test suites in parallel
parallel --no-notice ::: \
  "python -m test_agent test-url -u https://app1.com -s tests/smoke.yaml" \
  "python -m test_agent test-url -u https://app2.com -s tests/regression.yaml" \
  "python -m test_agent test-project --project-path ./app3"
```

#### Scenario-Level Parallelization

```yaml
# Parallel execution configuration
execution:
  parallel: true
  max_concurrent_scenarios: 3
  scenario_timeout: 60

scenarios:
  - name: "Test Suite A"
    parallel_group: "group1"
    steps: [...]

  - name: "Test Suite B"
    parallel_group: "group1"
    steps: [...]

  - name: "Test Suite C"
    parallel_group: "group2"
    steps: [...]
```

### Test Result Analysis

#### Analyzing Test Results

```python
import json
import pandas as pd
from pathlib import Path

def analyze_test_results(report_path):
    """Analyze test execution results"""

    # Load JSON report
    with open(report_path) as f:
        data = json.load(f)

    # Convert to DataFrame for analysis
    scenarios = []
    for scenario in data['scenarios']:
        scenarios.append({
            'name': scenario['name'],
            'status': scenario['status'],
            'duration': scenario['duration'],
            'steps': len(scenario['steps'])
        })

    df = pd.DataFrame(scenarios)

    # Generate analysis
    print(f"Total Scenarios: {len(df)}")
    print(f"Pass Rate: {len(df[df['status'] == 'PASSED']) / len(df) * 100:.1f}%")
    print(f"Average Duration: {df['duration'].mean():.2f}s")
    print(f"Slowest Scenario: {df.loc[df['duration'].idxmax(), 'name']}")

    return df
```

## Testing Best Practices

### Choosing the Right Testing Approach

#### Use Presets for Comprehensive Testing

```bash
# For new applications - use test-only preset
python -m cli.main start --preset test-only --project-name "my-app-tests"

# For existing applications - use regression preset
python -m cli.main start --preset regression --project-name "regression-$(date +%Y%m%d)"

# For quick validation - use simple-test preset
python -m cli.main start --preset simple-test --project-name "smoke-test"
```

#### VS Code Integration Benefits

- **One-Click Testing**: Use "AI Project Controller: Run Tests" for immediate testing
- **Real-Time Monitoring**: Watch test progress with live updates
- **Smart Notifications**: Get contextual feedback on test results
- **Report Integration**: Direct access to detailed test reports

#### When to Use Standalone Test Agent

Use `test-only` command for:
- Testing live applications or staging environments
- Custom test scenarios not covered by presets
- Integration with CI/CD pipelines
- JSON output for automated processing

### Writing Effective Scenarios

#### Clear and Concise

```yaml
# ✅ Good
- name: "User Registration"
  description: "Verify new user can register successfully"
  steps:
    - action: "navigate"
      url: "/register"
    - action: "fill_form"
      selector: "#registration-form"
      data:
        email: "user@example.com"
        password: "securepass123"
    - action: "click"
      selector: "button[type='submit']"
    - action: "verify_url"
      expected: "/dashboard"

# ❌ Avoid
- name: "Test registration"
  steps:
    - action: "go to register page and fill out the form with some data then submit"
```

#### Atomic Test Steps

```yaml
# ✅ Each step has one responsibility
steps:
  - action: "navigate"
    url: "/login"
  - action: "fill_form"
    selector: "#login-form"
    data: { "username": "test", "password": "pass" }
  - action: "click"
    selector: "button[type='submit']"
  - action: "verify_url"
    expected: "/dashboard"

# ❌ Multiple actions in one step
steps:
  - action: "login with test/pass and verify dashboard"
```

#### Meaningful Names and Descriptions

```yaml
scenarios:
  - name: "User Authentication - Valid Login"
    description: "Verify user can login with valid credentials"
    priority: "high"
    tags: ["authentication", "smoke"]

  - name: "User Authentication - Invalid Password"
    description: "Verify login fails with wrong password"
    priority: "medium"
    tags: ["authentication", "negative"]
```

### Test Organization

#### Directory Structure

```
tests/
├── scenarios/
│   ├── smoke-tests.yaml
│   ├── regression-tests.yaml
│   ├── authentication/
│   │   ├── login.yaml
│   │   └── registration.yaml
│   └── e-commerce/
│       ├── checkout.yaml
│       └── cart.yaml
├── fixtures/
│   ├── test-data.yaml
│   └── users.yaml
├── reports/
│   ├── latest/
│   └── archive/
└── scripts/
    ├── run-smoke-tests.sh
    └── generate-report.py
```

#### Test Categories

```yaml
# Smoke tests - critical functionality
smoke-tests.yaml:
  scenarios:
    - name: "App Loads"
      priority: "critical"
      tags: ["smoke"]

# Regression tests - prevent regressions
regression-tests.yaml:
  scenarios:
    - name: "User Registration Flow"
      priority: "high"
      tags: ["regression", "authentication"]

# Performance tests
performance-tests.yaml:
  scenarios:
    - name: "Page Load Times"
      priority: "medium"
      tags: ["performance"]
```

### Performance Testing

#### Measuring Response Times

```yaml
scenarios:
  - name: "Homepage Performance"
    description: "Measure homepage load performance"
    steps:
      - action: "navigate"
        url: "/"
        measure_performance: true
      - action: "wait_for"
        selector: ".content-loaded"
        timeout: 10
      - action: "assert_performance"
        metric: "load_time"
        max_value: 3000  # 3 seconds
```

#### Load Testing Scenarios

```yaml
scenarios:
  - name: "Concurrent User Load"
    description: "Test application under concurrent load"
    iterations: 10  # Run scenario 10 times
    parallel: true  # Run in parallel
    steps:
      - action: "navigate"
        url: "/api/heavy-operation"
      - action: "verify_response"
        status: 200
        max_time: 5000
```

### Cross-Browser Testing

#### Browser Compatibility Matrix

```yaml
# browsers.yaml
browsers:
  - name: "chromium"
    versions: ["latest"]
  - name: "firefox"
    versions: ["latest"]
  - name: "webkit"
    versions: ["latest"]

# Test script
#!/bin/bash
for browser in chromium firefox webkit; do
  echo "Testing on $browser..."
  python -m test_agent test-file \
    --url https://my-app.com \
    --scenarios tests/cross-browser.yaml \
    --browser $browser \
    --output-dir "reports/$browser"
done
```

#### Browser-Specific Scenarios

```yaml
scenarios:
  - name: "Chrome-Specific Features"
    browsers: ["chromium"]
    steps:
      - action: "test_chrome_feature"
        # Chrome-specific test

  - name: "Firefox-Specific Features"
    browsers: ["firefox"]
    steps:
      - action: "test_firefox_feature"
        # Firefox-specific test

  - name: "Universal Features"
    browsers: ["chromium", "firefox", "webkit"]
    steps:
      - action: "universal_test"
        # Works on all browsers
```

## Troubleshooting

### Common Issues

#### Browser Not Found

**Symptoms:**
```
BrowserError: Browser chromium not found
```

**Solutions:**
```bash
# Install browsers
playwright install

# Install specific browser
playwright install chromium

# Check installation
python -c "from playwright.sync_api import sync_playwright; p = sync_playwright().start(); p.chromium.launch(); print('OK')"
```

#### Element Not Found

**Symptoms:**
```
Action failed: Click element - Element not found: .login-btn
```

**Solutions:**
```yaml
# Check selector accuracy
steps:
  - action: "wait_for"
    selector: ".login-btn"
    timeout: 10
  - action: "click"
    selector: ".login-btn"

# Use more specific selectors
steps:
  - action: "click"
    selector: "button[data-testid='login-button']"

# Add debugging
steps:
  - action: "screenshot"
    name: "before-click"
  - action: "debug"
    message: "About to click login button"
  - action: "click"
    selector: ".login-btn"
```

#### Timeout Errors

**Symptoms:**
```
TimeoutError: Action timed out after 30 seconds
```

**Solutions:**
```yaml
# Increase timeouts
global_settings:
  timeout: 60

scenarios:
  - name: "Slow Loading Test"
    timeout: 120  # 2 minutes
    steps:
      - action: "navigate"
        url: "/slow-page"
      - action: "wait_for"
        selector: ".loaded-content"
        timeout: 60
```

#### Network Errors

**Symptoms:**
```
NetworkError: Failed to navigate to https://my-app.com
```

**Solutions:**
```bash
# Check URL accessibility
curl -I https://my-app.com

# Test with different browser
python -m test_agent test-url --url https://my-app.com \
  --scenario "Basic navigation" \
  --browser firefox

# Add retry logic
scenarios:
  - name: "Network Resilient Test"
    retry_count: 3
    retry_delay: 5
    steps: [...]
```

### Debugging Tests

#### Enable Debug Logging

```bash
# Maximum verbosity
python -m test_agent test-url --url https://my-app.com \
  --scenario "Debug test" \
  --log-level DEBUG

# Save logs to file
python -m test_agent test-url --url https://my-app.com \
  --scenario "Debug test" \
  --log-level DEBUG \
  2>&1 | tee debug.log
```

#### Interactive Debugging

```python
# debug_test.py
import asyncio
from test_agent.core import TestRunner

async def debug_test():
    runner = TestRunner({
        'browser': 'chromium',
        'headless': False,  # Show browser window
        'slow_mo': 1000     # Slow down actions by 1 second
    })

    # Manual step execution
    page = await runner.browser.new_page()
    await page.goto('https://my-app.com')

    # Interactive debugging
    await page.pause()  # Browser DevTools will open

asyncio.run(debug_test())
```

#### Screenshot on Failure

```yaml
scenarios:
  - name: "Debug Scenario"
    steps:
      - action: "navigate"
        url: "/problematic-page"
      - action: "screenshot"
        name: "before-failure"
      - action: "click"
        selector: ".might-fail"
        on_failure: "screenshot"
      - action: "screenshot"
        name: "after-action"
```

### Browser Issues

#### Browser Crashes

**Solutions:**
```bash
# Use stable browser version
python -m test_agent test-url --url https://my-app.com \
  --scenario "Stability test" \
  --browser chromium \
  --browser-args "--disable-web-security --disable-features=VizDisplayCompositor"

# Add error handling
scenarios:
  - name: "Crash-Resilient Test"
    error_handling: "continue"
    steps:
      - action: "navigate"
        url: "/unstable-page"
        ignore_errors: true
      - action: "verify_element"
        selector: ".fallback-content"
```

#### Inconsistent Results

**Solutions:**
```yaml
# Add stabilization waits
steps:
  - action: "navigate"
    url: "/dynamic-page"
  - action: "wait_for"
    selector: ".content-loaded"
    timeout: 10
  - action: "wait_for"
    condition: "document.readyState === 'complete'"
  - action: "sleep"
    duration: 2  # Additional stabilization

# Use more robust selectors
steps:
  - action: "click"
    selector: "[data-testid='submit-button']"
    # Instead of: .btn-primary
```

## Examples & Templates

### Testing with Presets

#### Web Application Testing Preset

```bash
# Create comprehensive tests for a web application
python -m cli.main start --preset test-only --project-name "web-app-tests"

# This creates a project that includes:
# - Functional testing scenarios
# - UI/UX validation tests
# - Performance benchmarks
# - Cross-browser compatibility checks
```

#### Regression Testing Preset

```bash
# Run regression tests on existing application
python -m cli.main start --preset regression --project-name "regression-20241219"

# Includes:
# - Existing functionality validation
# - Performance regression detection
# - UI consistency checks
# - Integration test scenarios
```

#### API Testing Preset

```bash
# Test REST API endpoints
python -m cli.main start --preset api --project-name "api-tests"

# Includes:
# - Endpoint availability tests
# - Request/response validation
# - Authentication testing
# - Error handling verification
```

#### VS Code Testing Workflow

```bash
# 1. Complete your development project
python -m cli.main start --preset web-app --project-name "my-app"

# 2. Run comprehensive tests via VS Code
# Use "AI Project Controller: Run Tests" command
# Or run preset-based testing:
python -m cli.main start --preset test-only --project-name "my-app-validation"
```

### Complete Test Suite Template

```yaml
# comprehensive-tests.yaml
version: "1.0"
metadata:
  name: "E-commerce Application Tests"
  author: "QA Team"
  description: "Complete test suite for e-commerce platform"

global_settings:
  timeout: 30
  browser: "chromium"
  viewport: { width: 1280, height: 720 }
  screenshot_on_failure: true

scenarios:
  # Smoke Tests
  - name: "Application Loads"
    priority: "critical"
    tags: ["smoke"]
    steps:
      - action: "navigate"
        url: "/"
      - action: "verify_title"
        expected: "My E-commerce Store"
      - action: "verify_element"
        selector: ".hero-banner"

  # Authentication Tests
  - name: "User Login - Valid Credentials"
    priority: "high"
    tags: ["authentication", "smoke"]
    steps:
      - action: "navigate"
        url: "/login"
      - action: "fill_form"
        selector: "#login-form"
        data:
          email: "user@example.com"
          password: "password123"
      - action: "click"
        selector: "button[type='submit']"
      - action: "verify_url"
        expected: "/account"

  - name: "User Login - Invalid Credentials"
    priority: "high"
    tags: ["authentication"]
    steps:
      - action: "navigate"
        url: "/login"
      - action: "fill_form"
        selector: "#login-form"
        data:
          email: "invalid@example.com"
          password: "wrongpassword"
      - action: "click"
        selector: "button[type='submit']"
      - action: "verify_element"
        selector: ".error-message"
        visible: true

  # Product Browsing
  - name: "Product Search and Display"
    priority: "high"
    tags: ["products", "search"]
    steps:
      - action: "navigate"
        url: "/products"
      - action: "fill_form"
        selector: "#search-form"
        data: { "query": "laptop" }
      - action: "click"
        selector: ".search-btn"
      - action: "wait_for"
        selector: ".product-results"
      - action: "verify_element"
        selector: ".product-card"
        count: ">0"

  # Shopping Cart
  - name: "Add to Cart Functionality"
    priority: "high"
    tags: ["cart", "e-commerce"]
    steps:
      - action: "navigate"
        url: "/products"
      - action: "click"
        selector: ".product-card:first-child .add-to-cart"
      - action: "wait_for"
        selector: ".cart-count"
        text: "1"
      - action: "click"
        selector: ".cart-icon"
      - action: "verify_element"
        selector: ".cart-item"

  # Checkout Process
  - name: "Complete Purchase Flow"
    priority: "critical"
    tags: ["checkout", "e-commerce", "smoke"]
    steps:
      - action: "navigate"
        url: "/cart"
      - action: "click"
        selector: ".checkout-btn"
      - action: "fill_form"
        selector: "#shipping-form"
        data:
          name: "John Doe"
          email: "john@example.com"
          address: "123 Main St"
          city: "Anytown"
          state: "CA"
          zip: "12345"
      - action: "fill_form"
        selector: "#payment-form"
        data:
          card_number: "4111111111111111"
          expiry: "12/25"
          cvv: "123"
      - action: "click"
        selector: ".place-order-btn"
      - action: "verify_url"
        expected: "/order-confirmation"
      - action: "verify_text"
        text: "Order placed successfully"

  # Performance Tests
  - name: "Page Load Performance"
    priority: "medium"
    tags: ["performance"]
    steps:
      - action: "navigate"
        url: "/"
        measure_performance: true
      - action: "assert_performance"
        metric: "dom_content_loaded"
        max_value: 2000
      - action: "assert_performance"
        metric: "load_complete"
        max_value: 3000

  # Error Handling
  - name: "404 Error Page"
    priority: "medium"
    tags: ["error-handling"]
    steps:
      - action: "navigate"
        url: "/nonexistent-page"
      - action: "verify_element"
        selector: ".error-404"
      - action: "verify_text"
        text: "Page not found"
```

### API Testing Template

```yaml
# api-tests.yaml
scenarios:
  - name: "REST API Health Check"
    steps:
      - action: "api_request"
        method: "GET"
        url: "https://api.example.com/health"
        expected_status: 200
      - action: "verify_json"
        path: "status"
        expected: "healthy"

  - name: "User API CRUD Operations"
    steps:
      # Create user
      - action: "api_request"
        method: "POST"
        url: "https://api.example.com/users"
        headers: { "Content-Type": "application/json" }
        body: { "name": "John Doe", "email": "john@example.com" }
        expected_status: 201
        save_response: "user_id"

      # Read user
      - action: "api_request"
        method: "GET"
        url: "https://api.example.com/users/{user_id}"
        expected_status: 200
      - action: "verify_json"
        path: "name"
        expected: "John Doe"

      # Update user
      - action: "api_request"
        method: "PUT"
        url: "https://api.example.com/users/{user_id}"
        headers: { "Content-Type": "application/json" }
        body: { "name": "Jane Doe" }
        expected_status: 200

      # Delete user
      - action: "api_request"
        method: "DELETE"
        url: "https://api.example.com/users/{user_id}"
        expected_status: 204
```

This comprehensive testing guide covers all aspects of the AI Project Controller's testing capabilities, from basic usage to advanced features and best practices.</content>
<parameter name="filePath">c:\Users\Amith Chidre\AI Developer & QA\ai-project-controller\docs\testing-user-guide.md