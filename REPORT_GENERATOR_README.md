# Test Report Generator

A comprehensive test report generation system that creates reports in multiple formats (JSON, HTML, Markdown) from test execution results.

## Features

### 📊 **Multiple Output Formats**
- **JSON**: Structured data for programmatic access and CI/CD integration
- **HTML**: Interactive web dashboard with visualizations and filtering
- **Markdown**: Concise summary for documentation and sharing

### 🎨 **HTML Report Features**
- Visual dashboard with pass/fail statistics
- Expandable test details with scenario breakdowns
- Embedded screenshots with modal viewer
- Video player for test recordings
- Timeline view showing test execution flow
- Real-time filtering by status (All/Passed/Failed/Skipped)
- Search functionality across test names
- Responsive design for mobile and desktop
- Modern UI with smooth animations

### 📈 **Comprehensive Data**
- Test execution timestamps and durations
- Pass/fail/skip counts and success rates
- Individual test results with error messages
- Scenario-level details and execution times
- Screenshot and video links
- Hierarchical test organization

## Usage

### Basic Usage

```python
from test_agent.reports import ReportGenerator

# Initialize generator
generator = ReportGenerator()

# Sample test results
test_results = [
    {
        "test_id": "test-1",
        "test_name": "Homepage Test",
        "status": "PASSED",
        "duration": 2.5,
        "scenarios": [
            {
                "scenario_id": "scenario_1",
                "scenario_name": "Navigate to homepage",
                "status": "PASSED",
                "duration": 1.2
            }
        ],
        "screenshots": ["screenshots/test-1-homepage.png"],
        "video": "videos/test-1-recording.mp4"
    }
]

# Generate reports
json_path = generator.generate_json_report(test_results, "reports/test-report.json")
html_path = generator.generate_html_report(test_results, "reports/test-report.html")
md_path = generator.generate_markdown_summary(test_results, "reports/test-report.md")
```

### Integration with Test Runner

```python
from test_agent.runner import TestRunner
from test_agent.reports import ReportGenerator

# Run tests
runner = TestRunner(config)
test_results = runner.run_test_definition(test_definition)

# Generate reports
generator = ReportGenerator()
generator.generate_html_report(test_results, "test-output/report.html")
```

## Report Formats

### JSON Format
```json
{
  "test_run_id": "run-1234567890",
  "timestamp": "2025-01-15T10:00:00Z",
  "summary": {
    "total_tests": 5,
    "passed": 4,
    "failed": 1,
    "skipped": 0,
    "duration": 45.2,
    "success_rate": 80.0
  },
  "tests": [
    {
      "id": "test-1",
      "name": "Homepage Test",
      "status": "PASSED",
      "duration": 2.5,
      "scenarios": [...],
      "screenshots": [...],
      "video": "..."
    }
  ]
}
```

### Markdown Format
```markdown
# Test Report Summary

**Test Run ID**: run-1234567890
**Generated**: 2025-01-15 10:00:00
**Status**: ✅ PASSED
**Duration**: 45.20s
**Tests**: 4 passed, 1 failed

## Summary
- **Total Tests**: 5
- **Passed**: 4
- **Failed**: 1
- **Success Rate**: 80.0%

## Test Results
### ✅ test-1: Homepage Test
- **Duration**: 2.50s
- **Status**: PASSED
- **Screenshots**: [homepage.png](screenshots/homepage.png)
```

## File Structure

```
test-agent/
├── reports.py                 # Main ReportGenerator class
├── templates/
│   └── report.html           # HTML template with full UI
└── test_report_generator.py  # Test/demo script
```

## Dependencies

- **Jinja2** (optional): For HTML template rendering. Falls back to simple string replacement if not available.

## HTML Template Customization

The HTML template is located in `test-agent/templates/report.html` and can be customized to:

- Change color schemes and styling
- Add additional visualizations
- Modify the layout and responsive behavior
- Include custom JavaScript functionality
- Add company branding

## CI/CD Integration

### JSON Reports
Perfect for CI/CD pipelines:
- Parse results programmatically
- Generate badges and status checks
- Store historical data
- Trigger notifications based on results

### HTML Reports
- Host as static websites
- Share via email or links
- Archive for historical reference
- Use as documentation

### Markdown Reports
- Include in pull request descriptions
- Generate release notes
- Documentation integration
- Chat/collaboration tools

## Example Output

Run the test script to see example reports:

```bash
python test_report_generator.py
```

This generates sample reports in `test-reports/` directory demonstrating all features.

## API Reference

### ReportGenerator

#### `__init__(templates_dir=None)`
Initialize the report generator.

**Parameters:**
- `templates_dir` (str, optional): Directory containing HTML templates

#### `generate_json_report(results, output_path)`
Generate JSON report.

**Parameters:**
- `results` (list): List of test result dictionaries
- `output_path` (str): Output file path

**Returns:** Path to generated report

#### `generate_html_report(results, output_path)`
Generate HTML report.

**Parameters:**
- `results` (list): List of test result dictionaries
- `output_path` (str): Output file path

**Returns:** Path to generated report

#### `generate_markdown_summary(results, output_path)`
Generate Markdown summary.

**Parameters:**
- `results` (list): List of test result dictionaries
- `output_path` (str): Output file path

**Returns:** Path to generated report

## Test Result Format

Test results should be dictionaries with the following structure:

```python
{
    "test_id": "unique-test-id",
    "test_name": "Human readable name",
    "status": "PASSED|FAILED|SKIPPED|ERROR",
    "duration": 2.5,  # seconds
    "error_message": "Optional error description",
    "scenarios": [
        {
            "scenario_id": "scenario_1",
            "scenario_name": "Scenario description",
            "status": "PASSED|FAILED",
            "duration": 1.2
        }
    ],
    "screenshots": ["path/to/screenshot1.png", "path/to/screenshot2.png"],
    "video": "path/to/recording.mp4",  # optional
    "timestamp": "ISO timestamp string"  # optional
}
```