# Troubleshooting Guide

This guide helps you diagnose and resolve common issues with AI Project Controller. Follow the systematic approach to identify and fix problems.

## Quick Diagnosis

### System Health Check

Run the built-in diagnostics first:

```bash
# Check system health
python -m cli.main doctor

# Check with auto-fix attempts
python -m cli.main doctor --fix

# Verbose diagnostics
python -m cli.main doctor --verbose
```

### Common Symptoms and Solutions

#### Project Won't Start

**Symptoms:**
- "Failed to parse project plan"
- "Invalid YAML syntax"
- "Missing required fields"

**Solutions:**

1. **Validate project plan:**
```bash
python -m cli.main validate project-plan.yaml
```

2. **Check YAML syntax:**
```bash
python -c "import yaml; yaml.safe_load(open('project-plan.yaml'))"
```

3. **Verify required fields:**
```yaml
# Minimum required structure
project:
  name: "My Project"
  version: "1.0.0"

phases:
  - id: "phase-1"
    name: "First Phase"
    tasks:
      - id: "task-1"
        name: "First Task"
        assigned_agent: "copilot"
```

#### Agent Connection Issues

**Symptoms:**
- "Agent unavailable"
- "API key invalid"
- "Rate limit exceeded"

**Solutions:**

1. **Check agent status:**
```bash
python -m cli.main agents status
```

2. **Test agent connectivity:**
```bash
python -m cli.main agents test copilot
```

3. **Verify API keys:**
```bash
# Check environment variables
echo $OPENAI_API_KEY
echo $ANTHROPIC_API_KEY
```

4. **Check rate limits:**
```bash
# View recent API usage
python -m cli.main agents status --detailed
```

#### Task Execution Failures

**Symptoms:**
- Tasks fail repeatedly
- "Timeout exceeded"
- "Agent returned error"

**Solutions:**

1. **Check task logs:**
```bash
python -m cli.main logs <project-id> --grep "task-<id>"
```

2. **Retry failed tasks:**
```bash
python -m cli.main tasks retry <project-id> <task-id>
```

3. **Debug task execution:**
```bash
python -m cli.main debug <project-id> --task <task-id>
```

4. **Check task configuration:**
```yaml
# Ensure proper task structure
tasks:
  - id: "task-1"
    name: "My Task"
    assigned_agent: "copilot"
    assigned_model: "grok-fast"
    timeout: 300  # 5 minutes
    acceptance_criteria:
      - "Code compiles without errors"
      - "Tests pass"
```

## Detailed Troubleshooting

### 1. Installation Issues

#### Python Version Problems

**Error:** `Python 3.8+ required`

**Solution:**
```bash
# Check Python version
python --version

# Use specific Python version
python3.9 -m pip install ai-project-controller

# Or use conda
conda create -n apc python=3.9
conda activate apc
pip install ai-project-controller
```

#### Dependency Conflicts

**Error:** `ImportError: No module named 'xyz'`

**Solution:**
```bash
# Reinstall in clean environment
pip uninstall ai-project-controller
pip install --no-cache-dir ai-project-controller

# Or use virtual environment
python -m venv apc-env
source apc-env/bin/activate  # On Windows: apc-env\Scripts\activate
pip install ai-project-controller
```

#### Permission Issues

**Error:** `Permission denied`

**Solution:**
```bash
# Install without sudo (use virtualenv)
python -m venv ~/.apc
source ~/.apc/bin/activate
pip install ai-project-controller

# Or install for user only
pip install --user ai-project-controller
```

### 2. Configuration Issues

#### Invalid Configuration File

**Error:** `Configuration validation failed`

**Solution:**
```bash
# View current config
python -m cli.main config show

# Reset to defaults
python -m cli.main config reset

# Validate config file
python -c "import yaml; print('Valid YAML')" && yaml.safe_load(open('config.yaml'))
```

#### Environment Variables Not Set

**Error:** `API key not found`

**Solution:**
```bash
# Set environment variables
export OPENAI_API_KEY="your-key-here"
export ANTHROPIC_API_KEY="your-key-here"

# Or create .env file
echo "OPENAI_API_KEY=your-key-here" > .env
echo "ANTHROPIC_API_KEY=your-key-here" >> .env

# Load .env file
pip install python-dotenv
python -c "from dotenv import load_dotenv; load_dotenv()"
```

### 3. Project Plan Issues

#### YAML Syntax Errors

**Common Issues:**
- Incorrect indentation
- Missing quotes around strings
- Invalid boolean values

**Debug:**
```bash
# Use YAML validator
python -c "
import yaml
try:
    with open('project-plan.yaml') as f:
        data = yaml.safe_load(f)
    print('YAML is valid')
except yaml.YAMLError as e:
    print(f'YAML error: {e}')
"
```

**Fix Common Issues:**
```yaml
# ❌ Wrong
project:
name: "My Project"  # Missing indentation

# ✅ Correct
project:
  name: "My Project"

# ❌ Wrong
phases:
  - id: phase-1
    name: First Phase
    depends_on: []  # Should be quoted or use null

# ✅ Correct
phases:
  - id: "phase-1"
    name: "First Phase"
    depends_on: []
```

#### Schema Validation Errors

**Error:** `Field 'xyz' is required`

**Solution:**
```bash
# Get detailed validation errors
python -m cli.main validate project-plan.yaml --verbose

# Auto-fix if possible
python -m cli.main validate project-plan.yaml --fix
```

**Required Fields:**
```yaml
project:
  name: string          # Required
  version: string       # Required

phases:
  - id: string          # Required
    name: string        # Required
    tasks:              # Required
      - id: string      # Required
        name: string    # Required
        assigned_agent: string  # Required
```

### 4. Agent Issues

#### Model Not Available

**Error:** `Model 'xyz' not found`

**Solution:**
```bash
# List available models
python -m cli.main agents status --detailed

# Update model assignment
python -m cli.main config set model_assignment.medium sonnet-4.5
```

#### API Rate Limits

**Error:** `Rate limit exceeded`

**Solutions:**
```bash
# Check current usage
python -m cli.main agents status

# Implement backoff
python -m cli.main config set retry.max_attempts 5

# Use different model
python -m cli.main tasks retry <project-id> <task-id> --model grok-fast
```

#### Agent Timeout

**Error:** `Task timed out`

**Solutions:**
```bash
# Increase timeout
# In project plan:
tasks:
  - id: "complex-task"
    timeout: 600  # 10 minutes

# Or globally
python -m cli.main config set task_timeout 600
```

### 5. Execution Issues

#### Parallel Execution Problems

**Error:** `Resource contention`

**Solution:**
```bash
# Reduce parallel workers
python -m cli.main start project-plan.yaml --max-workers 2

# Disable parallel execution
python -m cli.main start project-plan.yaml --no-parallel
```

#### State Corruption

**Error:** `Invalid state file`

**Solution:**
```bash
# Backup current state
cp .project-state/state.json .project-state/state.json.backup

# Reset project state
python -m cli.main stop <project-id> --force
python -m cli.main start project-plan.yaml --resume
```

#### File System Issues

**Error:** `Permission denied` or `Disk full`

**Solution:**
```bash
# Check disk space
df -h

# Check permissions
ls -la

# Clean up temporary files
python -m cli.main clean --all
```

### 6. Testing Issues

#### Test Failures

**Common Issues:**
- Missing test dependencies
- Incorrect test setup
- Flaky tests

**Debug:**
```bash
# Run tests with verbose output
python -m cli.main test <project-id> --verbose

# Run specific test
python -m cli.main test <project-id> --file tests/specific.test.js

# Debug test environment
python -m cli.main test <project-id> --debug
```

#### Coverage Issues

**Error:** `Coverage below threshold`

**Solution:**
```bash
# Check coverage report
python -m cli.main coverage <project-id> --open

# Adjust threshold
python -m cli.main config set coverage.threshold 70

# Exclude files from coverage
# In project plan:
config:
  testing:
    coverage:
      exclude:
        - "**/*.config.*"
        - "**/generated/**"
```

### 7. Performance Issues

#### Slow Execution

**Symptoms:**
- Tasks take longer than expected
- High memory usage
- System becomes unresponsive

**Solutions:**
```bash
# Profile execution
python -m cli.main debug <project-id> --profile

# Optimize model selection
python -m cli.main config set model_assignment.low grok-fast

# Enable caching
python -m cli.main config set cache.enabled true

# Monitor resources
python -m cli.main status <project-id> --watch
```

#### Memory Issues

**Error:** `Out of memory`

**Solution:**
```bash
# Reduce batch size
python -m cli.main config set batch_size 5

# Enable garbage collection
python -m cli.main config set gc.enabled true

# Monitor memory usage
python -m cli.main status <project-id> --memory
```

### 8. Network Issues

#### Connection Problems

**Error:** `Connection timeout` or `DNS resolution failed`

**Solution:**
```bash
# Test network connectivity
curl -I https://api.openai.com

# Configure proxy
export HTTPS_PROXY="http://proxy.company.com:8080"

# Set timeout
python -m cli.main config set network.timeout 60
```

#### SSL Certificate Issues

**Error:** `SSL certificate verify failed`

**Solution:**
```bash
# Disable SSL verification (not recommended for production)
export REQUESTS_CA_BUNDLE=""

# Or add certificate
export REQUESTS_CA_BUNDLE="/path/to/ca-bundle.crt"
```

## Advanced Debugging

### Enable Debug Logging

```bash
# Set log level to DEBUG
python -m cli.main --log-level DEBUG start project-plan.yaml

# Or set globally
export APC_LOG_LEVEL=DEBUG
```

### Log Analysis

```bash
# Search for errors
python -m cli.main logs <project-id> --level ERROR

# Find patterns
python -m cli.main logs <project-id> --grep "timeout"

# Export logs for analysis
python -m cli.main logs <project-id> --export logs.json
```

### State Inspection

```bash
# Dump project state
python -c "
import json
with open('.project-state/state.json') as f:
    state = json.load(f)
    print(json.dumps(state, indent=2))
"
```

### Agent Debugging

```bash
# Test agent with simple prompt
python -c "
from cli.main import get_agent
agent = get_agent('copilot')
result = agent.execute({'prompt': 'Hello, world!'})
print(result)
"
```

## Recovery Procedures

### Emergency Stop

```bash
# Force stop all processes
pkill -f "python -m cli.main"

# Clean up state
rm -rf .project-state/
```

### State Recovery

```bash
# Backup corrupted state
mv .project-state .project-state.backup

# Start fresh
python -m cli.main start project-plan.yaml
```

### Rollback Changes

```bash
# Revert to previous version
git checkout HEAD~1

# Or manually revert files
git checkout -- file-to-revert.py
```

## Getting Help

### Community Support

1. **Check existing issues:**
   - Search GitHub issues
   - Check closed issues for solutions

2. **Create detailed bug report:**
   ```bash
   # Collect system information
   python -m cli.main doctor --verbose > system-info.txt

   # Include logs
   python -m cli.main logs <project-id> --export logs.txt

   # Include project plan (sanitize sensitive data)
   cp project-plan.yaml project-plan-sanitized.yaml
   ```

3. **Provide minimal reproduction case:**
   - Create minimal project plan that reproduces the issue
   - Include exact commands used
   - Specify environment details

### Professional Support

For enterprise support or custom implementations:

- Contact: support@ai-project-controller.com
- Enterprise SLA options available
- Custom training and consulting

## Prevention Best Practices

### Regular Maintenance

```bash
# Weekly system check
python -m cli.main doctor --fix

# Clean up old logs
python -m cli.main clean --logs

# Update dependencies
pip install --upgrade ai-project-controller
```

### Monitoring Setup

```bash
# Enable metrics collection
python -m cli.main config set metrics.enabled true

# Set up alerts
python -m cli.main config set notifications.slack_webhook "https://hooks.slack.com/..."

# Monitor disk usage
python -m cli.main config set monitoring.disk_threshold 90
```

### Backup Strategy

```bash
# Regular state backups
crontab -e
# Add: 0 * * * * cp -r .project-state .project-state.$(date +\%Y\%m\%d\%H\%M\%S)

# Backup configurations
cp config.yaml config.yaml.backup
```

---

**Still having issues?** Check the [Examples](examples.md) for working configurations, or visit our [GitHub repository](https://github.com/ai-project-controller/issues) to report bugs.