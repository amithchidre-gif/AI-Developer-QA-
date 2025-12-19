# Testing Guide

This guide covers the comprehensive testing framework for AI Project Controller, including writing tests, execution strategies, and best practices for ensuring project quality.

## Testing Overview

AI Project Controller supports multiple testing types:

- **Unit Tests**: Test individual components and functions
- **Integration Tests**: Test component interactions
- **End-to-End Tests**: Test complete user workflows
- **Smoke Tests**: Quick validation of critical functionality

## Test Structure

Tests are defined in your project plan and executed automatically during project phases:

```yaml
phases:
  - id: "development"
    name: "Development Phase"
    tasks: [...]
    tests:
      - id: "unit-tests"
        name: "Unit Test Suite"
        type: "unit"
        test_file: "tests/unit.test.js"
        test_scenarios:
          - "Component renders correctly"
          - "User interactions work"
        critical: true
```

## Writing Unit Tests

### JavaScript/TypeScript Example

```javascript
// tests/components/TodoList.test.js
import { render, screen, fireEvent } from '@testing-library/react';
import TodoList from '../components/TodoList';

describe('TodoList Component', () => {
  test('renders empty list initially', () => {
    render(<TodoList />);
    expect(screen.getByText('No todos yet')).toBeInTheDocument();
  });

  test('adds new todo item', () => {
    render(<TodoList />);
    const input = screen.getByPlaceholderText('Add a todo...');
    const button = screen.getByText('Add');

    fireEvent.change(input, { target: { value: 'Buy groceries' } });
    fireEvent.click(button);

    expect(screen.getByText('Buy groceries')).toBeInTheDocument();
  });

  test('toggles todo completion', () => {
    render(<TodoList />);
    // Add todo first
    const input = screen.getByPlaceholderText('Add a todo...');
    const addButton = screen.getByText('Add');

    fireEvent.change(input, { target: { value: 'Buy groceries' } });
    fireEvent.click(addButton);

    // Toggle completion
    const checkbox = screen.getByRole('checkbox');
    fireEvent.click(checkbox);

    expect(checkbox).toBeChecked();
  });
});
```

### Python Example

```python
# tests/test_todo_model.py
import pytest
from models.todo import Todo, TodoList

class TestTodo:
    def test_create_todo(self):
        todo = Todo(id=1, title="Buy groceries", completed=False)
        assert todo.title == "Buy groceries"
        assert not todo.completed

    def test_toggle_completion(self):
        todo = Todo(id=1, title="Buy groceries", completed=False)
        todo.toggle()
        assert todo.completed

    def test_string_representation(self):
        todo = Todo(id=1, title="Buy groceries", completed=False)
        assert str(todo) == "[ ] Buy groceries"

class TestTodoList:
    def test_add_todo(self):
        todo_list = TodoList()
        todo = Todo(id=1, title="Buy groceries")
        todo_list.add(todo)
        assert len(todo_list.todos) == 1

    def test_remove_completed(self):
        todo_list = TodoList()
        todo1 = Todo(id=1, title="Buy groceries", completed=True)
        todo2 = Todo(id=2, title="Walk dog", completed=False)
        todo_list.add(todo1)
        todo_list.add(todo2)

        todo_list.remove_completed()
        assert len(todo_list.todos) == 1
        assert todo_list.todos[0].title == "Walk dog"
```

## Integration Tests

Test how components work together:

```javascript
// tests/integration/TodoApp.integration.test.js
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import TodoApp from '../components/TodoApp';

describe('TodoApp Integration', () => {
  test('complete todo workflow', async () => {
    const user = userEvent.setup();
    render(<TodoApp />);

    // Add a todo
    const input = screen.getByPlaceholderText('Add a todo...');
    const addButton = screen.getByText('Add');

    await user.type(input, 'Buy groceries');
    await user.click(addButton);

    // Verify it appears
    expect(screen.getByText('Buy groceries')).toBeInTheDocument();

    // Mark as complete
    const checkbox = screen.getByRole('checkbox');
    await user.click(checkbox);

    // Verify it's marked complete
    expect(checkbox).toBeChecked();

    // Clear completed
    const clearButton = screen.getByText('Clear completed');
    await user.click(clearButton);

    // Verify it's gone
    expect(screen.queryByText('Buy groceries')).not.toBeInTheDocument();
  });
});
```

## End-to-End Tests

Test complete user workflows using Playwright:

```javascript
// tests/e2e/todo-app.spec.js
import { test, expect } from '@playwright/test';

test.describe('Todo App E2E', () => {
  test('should create and complete a todo', async ({ page }) => {
    await page.goto('http://localhost:3000');

    // Add a todo
    await page.fill('[data-testid="todo-input"]', 'Buy groceries');
    await page.click('[data-testid="add-todo"]');

    // Verify it appears
    await expect(page.locator('[data-testid="todo-item"]').filter({ hasText: 'Buy groceries' })).toBeVisible();

    // Mark as complete
    await page.click('[data-testid="todo-checkbox"]');

    // Verify it's checked
    await expect(page.locator('[data-testid="todo-checkbox"]').first()).toBeChecked();

    // Clear completed
    await page.click('[data-testid="clear-completed"]');

    // Verify it's gone
    await expect(page.locator('[data-testid="todo-item"]').filter({ hasText: 'Buy groceries' })).toBeHidden();
  });

  test('should persist todos across page reload', async ({ page }) => {
    await page.goto('http://localhost:3000');

    // Add a todo
    await page.fill('[data-testid="todo-input"]', 'Buy groceries');
    await page.click('[data-testid="add-todo"]');

    // Reload page
    await page.reload();

    // Verify todo persists
    await expect(page.locator('[data-testid="todo-item"]').filter({ hasText: 'Buy groceries' })).toBeVisible();
  });
});
```

## Test Configuration

Configure testing in your project plan:

```yaml
config:
  testing:
    playwright_config:
      headless: true
      browser: "chromium"
      viewport: {"width": 1280, "height": 720}
      screenshot: "only-on-failure"
    coverage:
      enabled: true
      threshold: 80
      exclude: ["**/node_modules/**", "**/*.test.*"]
    parallel: true
    max_workers: 4
```

### Coverage Configuration

```yaml
coverage:
  enabled: true                    # Enable coverage reporting
  threshold: 80                    # Minimum coverage percentage
  exclude:                         # Files to exclude from coverage
    - "**/node_modules/**"
    - "**/*.test.*"
    - "**/*.config.*"
  report_formats: ["html", "lcov"] # Coverage report formats
```

### Test Execution Options

```yaml
execution:
  parallel: true                   # Run tests in parallel
  max_workers: 4                   # Maximum parallel workers
  timeout: 300                     # Test timeout in seconds
  retries: 2                       # Retry failed tests
  bail: false                      # Stop on first failure
```

## Running Tests

### Manual Test Execution

```bash
# Run all tests
python -m cli.main test --plan project-plan.yaml

# Run specific test type
python -m cli.main test --type unit
python -m cli.main test --type integration
python -m cli.main test --type e2e

# Run specific test file
python -m cli.main test --file tests/components/TodoList.test.js

# Run with coverage
python -m cli.main test --coverage

# Run in watch mode
python -m cli.main test --watch
```

### Automated Test Execution

Tests run automatically during project execution:

```yaml
phases:
  - id: "test-phase"
    name: "Testing Phase"
    depends_on: ["development"]
    tests:
      - id: "unit-tests"
        type: "unit"
        critical: true
      - id: "integration-tests"
        type: "integration"
        critical: true
      - id: "e2e-tests"
        type: "e2e"
        critical: false  # Non-blocking
```

## Test Results and Reporting

### Viewing Test Results

```bash
# View test summary
python -m cli.main test-results --plan project-plan.yaml

# View detailed results
python -m cli.main test-results --detailed

# Export results
python -m cli.main test-results --export json > test-results.json
```

### Coverage Reports

```bash
# View coverage summary
python -m cli.main coverage --plan project-plan.yaml

# Open HTML coverage report
python -m cli.main coverage --open

# Export coverage data
python -m cli.main coverage --export lcov > coverage.lcov
```

## Best Practices

### Test Organization

1. **Descriptive Test Names**: Use clear, descriptive test names
2. **Arrange-Act-Assert**: Structure tests with clear sections
3. **One Concept Per Test**: Each test should verify one behavior
4. **Independent Tests**: Tests should not depend on each other

### Test Data Management

```javascript
// Use factories for test data
const createTodo = (overrides = {}) => ({
  id: 1,
  title: 'Test Todo',
  completed: false,
  ...overrides
});

test('marks todo as complete', () => {
  const todo = createTodo({ title: 'Buy groceries' });
  // Test logic...
});
```

### Mocking and Stubbing

```javascript
// Mock external dependencies
jest.mock('../api/todoApi');

import { createTodo, getTodos } from '../api/todoApi';

test('loads todos from API', async () => {
  const mockTodos = [createTodo({ title: 'Test Todo' })];
  getTodos.mockResolvedValue(mockTodos);

  render(<TodoApp />);
  await waitFor(() => {
    expect(screen.getByText('Test Todo')).toBeInTheDocument();
  });
});
```

### Async Testing

```javascript
test('handles async operations', async () => {
  // Use async/await for promises
  const result = await someAsyncOperation();
  expect(result).toBe('expected value');
});

test('handles user interactions', async () => {
  const user = userEvent.setup();

  // Wait for async operations
  await user.click(button);
  await waitFor(() => {
    expect(screen.getByText('Success')).toBeInTheDocument();
  });
});
```

## Debugging Tests

### Common Issues

**Flaky Tests:**
```javascript
// ❌ Flaky - depends on timing
test('shows loading state', () => {
  render(<AsyncComponent />);
  expect(screen.getByText('Loading...')).toBeInTheDocument();
});

// ✅ Stable - wait for state
test('shows loading state', async () => {
  render(<AsyncComponent />);
  await waitFor(() => {
    expect(screen.getByText('Loading...')).toBeInTheDocument();
  });
});
```

**Missing Test IDs:**
```javascript
// Add data-testid for reliable selection
<button data-testid="submit-button">Submit</button>

// Use in tests
const button = screen.getByTestId('submit-button');
```

**Race Conditions:**
```javascript
// Use act() for state updates
import { act } from '@testing-library/react';

test('updates state correctly', () => {
  const { result } = renderHook(() => useCounter());

  act(() => {
    result.current.increment();
  });

  expect(result.current.count).toBe(1);
});
```

### Debugging Tools

```bash
# Run tests with debugging
python -m cli.main test --debug --file tests/failing.test.js

# Enable verbose output
DEBUG=test python -m cli.main test --verbose

# Run single test with breakpoint
python -m cli.main test --file tests/TodoList.test.js --grep "adds new todo"
```

## Performance Testing

### Load Testing

```javascript
// tests/performance/load.test.js
import { check } from 'k6';
import http from 'k6/http';

export let options = {
  vus: 10,              // 10 virtual users
  duration: '30s',      // Test duration
};

export default function () {
  const response = http.get('http://localhost:3000/api/todos');
  check(response, {
    'status is 200': (r) => r.status === 200,
    'response time < 500ms': (r) => r.timings.duration < 500,
  });
}
```

### Component Performance

```javascript
// Measure render performance
import { Profiler } from 'react';

const onRender = (id, phase, actualDuration) => {
  console.log(`${id} took ${actualDuration}ms to render`);
};

test('component renders efficiently', () => {
  render(
    <Profiler id="TodoList" onRender={onRender}>
      <TodoList todos={largeTodoList} />
    </Profiler>
  );
  // Assert render time is acceptable
});
```

## Continuous Integration

### GitHub Actions Example

```yaml
# .github/workflows/test.yml
name: Tests
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '18'
      - run: npm ci
      - run: npm run test:unit
      - run: npm run test:integration
      - run: npm run test:e2e
      - run: npm run coverage
        env:
          CI: true
```

### Test Quality Gates

```yaml
config:
  quality_gates:
    coverage:
      minimum: 80
      branches: 75
    test_results:
      max_failures: 0
      flaky_threshold: 5  # Max flaky tests allowed
    performance:
      max_render_time: 100  # ms
      max_bundle_size: 500  # KB
```

## Test Maintenance

### Updating Tests

```bash
# Update test snapshots
npm run test -- --updateSnapshot

# Regenerate test data
python -m cli.main test --regenerate-fixtures
```

### Test Refactoring

```javascript
// Before: Duplicated setup
describe('TodoList', () => {
  let todos;
  beforeEach(() => {
    todos = [createTodo(), createTodo()];
  });

  test('renders todos', () => {
    render(<TodoList todos={todos} />);
    // ...
  });

  test('handles empty list', () => {
    render(<TodoList todos={[]} />);
    // ...
  });
});

// After: Shared setup
describe('TodoList', () => {
  const renderTodoList = (todos = []) => {
    return render(<TodoList todos={todos} />);
  };

  test('renders todos', () => {
    renderTodoList([createTodo(), createTodo()]);
    // ...
  });

  test('handles empty list', () => {
    renderTodoList();
    // ...
  });
});
```

---

**Need help with testing?** Check the [Troubleshooting Guide](troubleshooting.md) for common test issues, or see [Examples](examples.md) for complete test suites.