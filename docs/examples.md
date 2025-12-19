# Examples

This guide provides complete, working examples of AI Project Controller usage, from simple projects to complex multi-phase applications.

## 🎬 Interactive Demos

Experience these workflows live with terminal recordings:

### 📋 Project Initialization Demo
[![Project Init Demo](https://img.shields.io/badge/demo-project--init-blue)](demo-project-init.gif)

**See how to:**
- Create new project plans from templates
- Configure project metadata and settings
- Set up phases, tasks, and dependencies

**Terminal Session:**
```bash
$ python -m cli.main init-project --name "Demo Todo App" --description "A demonstration todo application" --output demo-plan.yaml
2025-12-18 23:34:42,624 - cli - INFO - Initializing project: Demo Todo App
Project plan created: demo-plan.yaml
Project: Demo Todo App
Description: A demonstration todo application
Phases: 1
Tasks: 1
2025-12-18 23:34:42,631 - cli - INFO - Project plan created: demo-plan.yaml
```

### ⚡ Project Execution Demo
[![Project Execution Demo](https://img.shields.io/badge/demo-project--execution-green)](demo-project-execution.gif)

**See how to:**
- Start project execution with live monitoring
- Watch tasks complete in real-time
- View automated testing and validation

**Terminal Session:**
```bash
$ python -m cli.main start -p demo-plan.yaml
2025-12-18 23:35:03,393 - cli - INFO - Starting project execution: demo-plan.yaml
2025-12-18 23:35:03 - project-controller - INFO - Loaded project plan: Demo Todo App
2025-12-18 23:35:03 - project-controller - INFO - Project controller initialized successfully
Project loaded: Demo Todo App
Tasks: 1
Tests: 1
Executing project synchronously...
2025-12-18 23:35:03 - TaskExecutor - INFO - ✓ Test setup-smoke-test passed
2025-12-18 23:35:03 - project-controller - INFO - Project execution completed successfully
Project completed successfully!
```

### 📊 Monitoring & Status Demo
[![Status Monitoring Demo](https://img.shields.io/badge/demo-status--monitor-purple)](demo-status-monitor.gif)

**See how to:**
- Check project status and progress
- Use the interactive dashboard
- Monitor task completion and test results

**Terminal Session:**
```bash
$ python -m cli.main status
Project: Demo Todo App
Status: DONE
Current Phase: setup
Started: 2025-12-18 23:35:03.403332
Tasks: 1/1 (100.0%)
Tests: 1/1 passed
Phases:
  setup: DONE (1/1 tasks)

$ python -m cli.main dashboard --detailed
╭────────────────────────────────────────────────── Project Status ───────────────────────────────────────────────────╮
│ Project: Demo Todo App                                                                                              │
│ Status: DONE                                                                                                        │
│ Duration: 14s                                                                                                       │
╰─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
```

### 🧪 Testing Workflow Demo
[![Test Execution Demo](https://img.shields.io/badge/demo-test--execution-orange)](demo-test-execution.gif)

**See how to:**
- Run automated tests against applications
- Execute test scenarios with natural language
- View detailed test reports and results

**Terminal Session:**
```bash
$ python -m cli.main test-only -u "http://localhost:3000" -s demo-scenarios.yaml
2025-12-18 23:35:42,438 - cli - INFO - Running tests on URL: http://localhost:3000
2025-12-18 23:35:42,440 - cli - INFO - Scenarios: demo-scenarios.yaml
2025-12-18 23:35:43,656 - test-runner - INFO - TestRunner initialized
# (Test execution continues with scenario validation)
```

## Creating Your Own Demos

**Record terminal sessions:**
```bash
# Install tools
pip install asciinema
npm install -g terminalizer

# Record your workflow
asciinema rec my-demo.cast -c "python -m cli.main start -p my-project.yaml"

# Convert to animated GIF
terminalizer render my-demo.cast --output my-demo.gif
```

## Basic Examples

### Hello World Web App

A minimal web application with basic functionality.

**Project Plan:**
```yaml
project:
  name: "Hello World App"
  version: "1.0.0"
  description: "A simple web application"

environment:
  dev_server:
    command: "python -m http.server 8000"
    port: 8000
    ready_signal: "Serving HTTP"

phases:
  - id: "setup"
    name: "Project Setup"
    tasks:
      - id: "create-html"
        name: "Create HTML page"
        assigned_agent: "copilot"
        files_to_create: ["index.html"]
        acceptance_criteria:
          - "HTML file exists"
          - "Contains basic structure"

  - id: "styling"
    name: "Add Styling"
    depends_on: ["setup"]
    tasks:
      - id: "create-css"
        name: "Create CSS styles"
        assigned_agent: "copilot"
        files_to_create: ["styles.css"]
        acceptance_criteria:
          - "CSS file exists"
          - "Contains modern styling"

  - id: "functionality"
    name: "Add JavaScript"
    depends_on: ["styling"]
    tasks:
      - id: "create-js"
        name: "Create JavaScript functionality"
        assigned_agent: "copilot"
        files_to_create: ["app.js"]
        acceptance_criteria:
          - "JavaScript file exists"
          - "Contains interactive features"
```

**Generated Files:**

`index.html`:
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Hello World App</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <div class="container">
        <h1>Hello, World!</h1>
        <p>Welcome to your AI-generated web application.</p>
        <button id="greet-btn">Click me!</button>
        <div id="message"></div>
    </div>
    <script src="app.js"></script>
</body>
</html>
```

`styles.css`:
```css
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
}

.container {
    background: white;
    padding: 2rem;
    border-radius: 10px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
    text-align: center;
    max-width: 400px;
    width: 100%;
}

h1 {
    color: #333;
    margin-bottom: 1rem;
}

p {
    color: #666;
    margin-bottom: 1.5rem;
}

button {
    background: #667eea;
    color: white;
    border: none;
    padding: 12px 24px;
    border-radius: 5px;
    font-size: 16px;
    cursor: pointer;
    transition: background 0.3s ease;
}

button:hover {
    background: #5a6fd8;
}

#message {
    margin-top: 1rem;
    font-weight: bold;
    min-height: 24px;
}
```

`app.js`:
```javascript
document.addEventListener('DOMContentLoaded', function() {
    const greetBtn = document.getElementById('greet-btn');
    const messageDiv = document.getElementById('message');

    greetBtn.addEventListener('click', function() {
        const messages = [
            "Hello there! 👋",
            "Nice to meet you! 😊",
            "How's it going? 🤔",
            "Welcome aboard! 🚀",
            "Greetings, friend! 🌟"
        ];

        const randomMessage = messages[Math.floor(Math.random() * messages.length)];
        messageDiv.textContent = randomMessage;

        // Add animation
        messageDiv.style.animation = 'none';
        setTimeout(() => {
            messageDiv.style.animation = 'fadeIn 0.5s ease-in';
        }, 10);
    });
});

// Add CSS animation
const style = document.createElement('style');
style.textContent = `
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
`;
document.head.appendChild(style);
```

### Todo List Application

A complete todo application with CRUD operations.

**Project Plan:**
```yaml
project:
  name: "Todo List App"
  version: "1.0.0"
  description: "A modern todo list application"

environment:
  dev_server:
    command: "npm run dev"
    port: 3000
    ready_signal: "Local: http://localhost:3000"

phases:
  - id: "setup"
    name: "Project Setup"
    tasks:
      - id: "init-project"
        name: "Initialize React Project"
        assigned_agent: "copilot"
        files_to_create: ["package.json", "src/App.js", "public/index.html"]
        acceptance_criteria:
          - "React project initialized"
          - "Basic component structure created"

  - id: "components"
    name: "Create Components"
    depends_on: ["setup"]
    tasks:
      - id: "todo-component"
        name: "Create Todo Component"
        assigned_agent: "copilot"
        files_to_create: ["src/components/TodoItem.js", "src/components/TodoList.js"]
        acceptance_criteria:
          - "TodoItem component created"
          - "TodoList component created"
          - "Components are functional"

  - id: "state-management"
    name: "Add State Management"
    depends_on: ["components"]
    tasks:
      - id: "todo-context"
        name: "Create Todo Context"
        assigned_agent: "copilot"
        files_to_create: ["src/context/TodoContext.js"]
        acceptance_criteria:
          - "Context created"
          - "State management working"

  - id: "styling"
    name: "Add Styling"
    depends_on: ["state-management"]
    tasks:
      - id: "css-styling"
        name: "Create CSS Styling"
        assigned_agent: "copilot"
        files_to_create: ["src/App.css", "src/components/TodoItem.css"]
        acceptance_criteria:
          - "Modern styling applied"
          - "Responsive design"

  - id: "testing"
    name: "Add Tests"
    depends_on: ["styling"]
    tasks:
      - id: "unit-tests"
        name: "Create Unit Tests"
        assigned_agent: "copilot"
        files_to_create: ["src/components/TodoItem.test.js", "src/components/TodoList.test.js"]
        acceptance_criteria:
          - "Unit tests created"
          - "Tests pass"
    tests:
      - id: "component-tests"
        name: "Component Tests"
        type: "unit"
        test_scenarios:
          - "Components render correctly"
          - "User interactions work"
          - "State updates properly"
```

## Advanced Examples

### E-commerce Platform

A complete e-commerce solution with multiple services.

**Project Plan:**
```yaml
project:
  name: "E-commerce Platform"
  version: "1.0.0"
  description: "Full-stack e-commerce solution"

environment:
  dev_server:
    command: "docker-compose up"
    port: 3000
    ready_signal: "webpack compiled successfully"

config:
  testing:
    playwright_config:
      headless: false
      browser: "chromium"

phases:
  - id: "backend-api"
    name: "Backend API Development"
    tasks:
      - id: "api-setup"
        name: "Setup FastAPI Backend"
        assigned_agent: "roo"
        assigned_model: "sonnet-4.5"
        files_to_create: ["backend/main.py", "backend/models.py", "backend/database.py"]
        acceptance_criteria:
          - "FastAPI app created"
          - "Database models defined"
          - "Basic CRUD endpoints implemented"

  - id: "frontend-app"
    name: "Frontend Application"
    depends_on: ["backend-api"]
    tasks:
      - id: "react-setup"
        name: "Setup React Frontend"
        assigned_agent: "copilot"
        files_to_create: ["frontend/package.json", "frontend/src/App.js"]
      - id: "product-catalog"
        name: "Create Product Catalog"
        assigned_agent: "copilot"
        files_to_create: ["frontend/src/components/ProductList.js", "frontend/src/components/ProductCard.js"]
      - id: "shopping-cart"
        name: "Implement Shopping Cart"
        assigned_agent: "copilot"
        files_to_create: ["frontend/src/components/Cart.js", "frontend/src/context/CartContext.js"]

  - id: "payment-integration"
    name: "Payment Integration"
    depends_on: ["frontend-app"]
    tasks:
      - id: "stripe-integration"
        name: "Integrate Stripe Payments"
        assigned_agent: "roo"
        assigned_model: "opus-4.5"
        files_to_create: ["backend/payments.py", "frontend/src/components/PaymentForm.js"]
        acceptance_criteria:
          - "Stripe integration complete"
          - "Payment processing works"
          - "Security measures implemented"

  - id: "testing-phase"
    name: "Comprehensive Testing"
    depends_on: ["payment-integration"]
    tasks:
      - id: "api-tests"
        name: "API Integration Tests"
        assigned_agent: "copilot"
        files_to_create: ["backend/tests/test_api.py"]
    tests:
      - id: "unit-tests"
        name: "Unit Tests"
        type: "unit"
        critical: true
      - id: "integration-tests"
        name: "Integration Tests"
        type: "integration"
        critical: true
      - id: "e2e-tests"
        name: "End-to-End Tests"
        type: "e2e"
        critical: true
```

### Data Science Dashboard

A machine learning dashboard with data visualization.

**Project Plan:**
```yaml
project:
  name: "ML Dashboard"
  version: "1.0.0"
  description: "Machine learning model monitoring dashboard"

environment:
  dev_server:
    command: "streamlit run app.py"
    port: 8501
    ready_signal: "You can now view your Streamlit app"

phases:
  - id: "data-processing"
    name: "Data Processing Pipeline"
    tasks:
      - id: "data-loader"
        name: "Create Data Loader"
        assigned_agent: "copilot"
        assigned_model: "sonnet-4.5"
        files_to_create: ["src/data_loader.py", "src/preprocessing.py"]
        acceptance_criteria:
          - "Data loading works"
          - "Preprocessing pipeline complete"

  - id: "model-training"
    name: "Model Development"
    depends_on: ["data-processing"]
    tasks:
      - id: "ml-model"
        name: "Create ML Model"
        assigned_agent: "roo"
        assigned_model: "opus-4.5"
        files_to_create: ["src/model.py", "src/train.py"]
        acceptance_criteria:
          - "Model trains successfully"
          - "Performance metrics calculated"

  - id: "dashboard"
    name: "Dashboard Creation"
    depends_on: ["model-training"]
    tasks:
      - id: "streamlit-app"
        name: "Create Streamlit Dashboard"
        assigned_agent: "copilot"
        files_to_create: ["app.py", "src/visualization.py"]
        acceptance_criteria:
          - "Dashboard displays correctly"
          - "Interactive visualizations work"

  - id: "deployment"
    name: "Model Deployment"
    depends_on: ["dashboard"]
    tasks:
      - id: "docker-setup"
        name: "Create Docker Configuration"
        assigned_agent: "copilot"
        files_to_create: ["Dockerfile", "docker-compose.yml", "requirements.txt"]
```

## API Integration Examples

### REST API Client

```python
from ai_project_controller import ProjectController
import asyncio

async def create_api_client():
    """Create a REST API client project."""

    controller = ProjectController()

    plan = {
        "project": {
            "name": "API Client Library",
            "version": "1.0.0"
        },
        "environment": {
            "test": {
                "command": "pytest",
                "required_for_test": True
            }
        },
        "phases": [
            {
                "id": "core-client",
                "name": "Core API Client",
                "tasks": [
                    {
                        "id": "base-client",
                        "name": "Create Base HTTP Client",
                        "assigned_agent": "copilot",
                        "files_to_create": ["api_client/client.py"],
                        "acceptance_criteria": [
                            "HTTP client class created",
                            "Supports GET/POST/PUT/DELETE",
                            "Error handling implemented"
                        ]
                    }
                ]
            },
            {
                "id": "specific-api",
                "name": "Specific API Integration",
                "depends_on": ["core-client"],
                "tasks": [
                    {
                        "id": "github-api",
                        "name": "GitHub API Wrapper",
                        "assigned_agent": "copilot",
                        "files_to_create": ["api_client/github.py"],
                        "acceptance_criteria": [
                            "GitHub API methods implemented",
                            "Authentication support",
                            "Rate limiting handled"
                        ]
                    }
                ]
            }
        ]
    }

    project_id = await controller.create_project_async(plan)
    await controller.start_project_async(project_id)

    # Monitor progress
    while True:
        status = controller.get_status(project_id)
        print(f"Status: {status.state}")

        if status.state == "completed":
            break
        elif status.state == "failed":
            raise Exception("Project failed")

        await asyncio.sleep(2)

# Run the example
asyncio.run(create_api_client())
```

### Database Integration

```python
from ai_project_controller import ProjectController

def create_database_app():
    """Create a database-driven application."""

    plan = {
        "project": {
            "name": "Task Management System",
            "version": "1.0.0"
        },
        "environment": {
            "dev_server": {
                "command": "uvicorn main:app --reload",
                "port": 8000
            },
            "database": {
                "type": "postgresql",
                "connection_string": "postgresql://user:pass@localhost/taskdb"
            }
        },
        "phases": [
            {
                "id": "database-setup",
                "name": "Database Setup",
                "tasks": [
                    {
                        "id": "models",
                        "name": "Create Database Models",
                        "assigned_agent": "roo",
                        "files_to_create": ["models.py", "database.py"],
                        "acceptance_criteria": [
                            "SQLAlchemy models created",
                            "Database connection configured",
                            "Migrations setup"
                        ]
                    }
                ]
            },
            {
                "id": "api-endpoints",
                "name": "API Endpoints",
                "depends_on": ["database-setup"],
                "tasks": [
                    {
                        "id": "crud-api",
                        "name": "Create CRUD API",
                        "assigned_agent": "copilot",
                        "files_to_create": ["main.py", "routes/tasks.py"],
                        "acceptance_criteria": [
                            "FastAPI app created",
                            "CRUD endpoints implemented",
                            "Database integration working"
                        ]
                    }
                ]
            }
        ]
    }

    controller = ProjectController()
    project_id = controller.create_project(plan)
    controller.start_project(project_id)

    return project_id
```

## Testing Examples

### Comprehensive Test Suite

```yaml
project:
  name: "Test Suite Example"
  version: "1.0.0"

phases:
  - id: "unit-tests"
    name: "Unit Testing"
    tasks:
      - id: "create-tests"
        name: "Create Unit Tests"
        assigned_agent: "copilot"
        files_to_create: ["tests/test_calculator.py"]
    tests:
      - id: "unit-test-suite"
        name: "Unit Tests"
        type: "unit"
        test_scenarios:
          - "Addition works correctly"
          - "Subtraction works correctly"
          - "Multiplication works correctly"
          - "Division works correctly"
          - "Division by zero raises error"

  - id: "integration-tests"
    name: "Integration Testing"
    depends_on: ["unit-tests"]
    tests:
      - id: "api-integration"
        name: "API Integration Tests"
        type: "integration"
        test_scenarios:
          - "API endpoints respond correctly"
          - "Database operations work"
          - "Authentication flow works"

  - id: "e2e-tests"
    name: "End-to-End Testing"
    depends_on: ["integration-tests"]
    tests:
      - id: "user-workflow"
        name: "User Workflow Tests"
        type: "e2e"
        test_scenarios:
          - "User can register"
          - "User can login"
          - "User can create tasks"
          - "User can complete tasks"
```

### Performance Testing

```yaml
project:
  name: "Performance Test Suite"
  version: "1.0.0"

config:
  testing:
    k6_config:
      vus: 10
      duration: "30s"

phases:
  - id: "performance-tests"
    name: "Performance Testing"
    tasks:
      - id: "k6-script"
        name: "Create K6 Performance Script"
        assigned_agent: "copilot"
        files_to_create: ["performance-test.js"]
    tests:
      - id: "load-test"
        name: "Load Testing"
        type: "performance"
        test_scenarios:
          - "API handles 100 concurrent users"
          - "Response time under 500ms"
          - "No memory leaks detected"
```

## Deployment Examples

### Docker Deployment

```yaml
project:
  name: "Dockerized Web App"
  version: "1.0.0"

phases:
  - id: "containerization"
    name: "Containerization"
    tasks:
      - id: "dockerfile"
        name: "Create Dockerfile"
        assigned_agent: "copilot"
        files_to_create: ["Dockerfile", ".dockerignore"]
        acceptance_criteria:
          - "Dockerfile created"
          - "Multi-stage build configured"
          - "Security best practices followed"

  - id: "orchestration"
    name: "Container Orchestration"
    depends_on: ["containerization"]
    tasks:
      - id: "docker-compose"
        name: "Create Docker Compose"
        assigned_agent: "copilot"
        files_to_create: ["docker-compose.yml", "nginx.conf"]
        acceptance_criteria:
          - "Multi-service setup"
          - "Load balancer configured"
          - "Environment variables managed"

  - id: "ci-cd"
    name: "CI/CD Pipeline"
    depends_on: ["orchestration"]
    tasks:
      - id: "github-actions"
        name: "Create GitHub Actions"
        assigned_agent: "copilot"
        files_to_create: [".github/workflows/deploy.yml"]
        acceptance_criteria:
          - "Build pipeline created"
          - "Automated testing included"
          - "Deployment to staging/production"
```

### Cloud Deployment

```yaml
project:
  name: "Cloud-Native App"
  version: "1.0.0"

phases:
  - id: "infrastructure"
    name: "Infrastructure as Code"
    tasks:
      - id: "terraform"
        name: "Create Terraform Configuration"
        assigned_agent: "roo"
        assigned_model: "opus-4.5"
        files_to_create: ["infrastructure/main.tf", "infrastructure/variables.tf"]
        acceptance_criteria:
          - "AWS/GCP/Azure resources defined"
          - "Security groups configured"
          - "Load balancer setup"

  - id: "kubernetes"
    name: "Kubernetes Deployment"
    depends_on: ["infrastructure"]
    tasks:
      - id: "k8s-manifests"
        name: "Create K8s Manifests"
        assigned_agent: "roo"
        files_to_create: ["k8s/deployment.yaml", "k8s/service.yaml", "k8s/ingress.yaml"]
        acceptance_criteria:
          - "Deployment manifests created"
          - "Service discovery configured"
          - "Horizontal scaling enabled"

  - id: "monitoring"
    name: "Monitoring Setup"
    depends_on: ["kubernetes"]
    tasks:
      - id: "observability"
        name: "Setup Monitoring"
        assigned_agent: "copilot"
        files_to_create: ["monitoring/prometheus.yaml", "monitoring/grafana-dashboard.json"]
        acceptance_criteria:
          - "Metrics collection configured"
          - "Logging centralized"
          - "Alerting rules defined"
```

## Custom Agent Examples

### Specialized Code Review Agent

```python
from ai_project_controller.agents import BaseAgent
from ai_project_controller.core import Task, TaskResult

class CodeReviewAgent(BaseAgent):
    """Specialized agent for code review tasks."""

    def __init__(self, model: str = "sonnet-4.5"):
        self.model = model
        self.review_criteria = {
            "security": ["SQL injection", "XSS", "CSRF"],
            "performance": ["N+1 queries", "memory leaks", "inefficient algorithms"],
            "maintainability": ["code duplication", "complex functions", "poor naming"],
            "best_practices": ["error handling", "logging", "documentation"]
        }

    async def execute(self, task: Task) -> TaskResult:
        """Execute code review task."""
        # Analyze code for issues
        issues = await self.analyze_code(task.files_to_review)

        # Generate review report
        report = self.generate_report(issues)

        # Suggest improvements
        suggestions = await self.suggest_improvements(issues)

        return TaskResult(
            success=True,
            output={
                "issues": issues,
                "report": report,
                "suggestions": suggestions
            }
        )

    def get_capabilities(self) -> List[str]:
        return ["code_review", "security_analysis", "performance_analysis"]

    def estimate_complexity(self, task: Task) -> float:
        # Code review complexity based on file count and size
        file_count = len(task.files_to_review or [])
        return min(0.8, file_count * 0.1)
```

### Documentation Agent

```python
class DocumentationAgent(BaseAgent):
    """Agent specialized in creating documentation."""

    async def execute(self, task: Task) -> TaskResult:
        """Generate comprehensive documentation."""
        code_files = task.files_to_document
        docs = {}

        for file_path in code_files:
            # Analyze code structure
            structure = await self.analyze_code_structure(file_path)

            # Generate API documentation
            api_docs = self.generate_api_docs(structure)

            # Create usage examples
            examples = await self.generate_examples(structure)

            # Write README
            readme = self.generate_readme(structure, api_docs, examples)

            docs[file_path] = {
                "api_docs": api_docs,
                "examples": examples,
                "readme": readme
            }

        return TaskResult(success=True, output=docs)

    def get_capabilities(self) -> List[str]:
        return ["documentation", "api_docs", "examples", "readme_generation"]
```

## Workflow Examples

### Agile Development Workflow

```yaml
project:
  name: "Agile Development Example"
  version: "1.0.0"

phases:
  - id: "sprint-planning"
    name: "Sprint Planning"
    tasks:
      - id: "user-stories"
        name: "Create User Stories"
        assigned_agent: "manual"
        acceptance_criteria:
          - "User stories defined"
          - "Acceptance criteria specified"

  - id: "development"
    name: "Development Sprint"
    depends_on: ["sprint-planning"]
    tasks:
      - id: "feature-implementation"
        name: "Implement Features"
        assigned_agent: "copilot"
        acceptance_criteria:
          - "Features implemented"
          - "Unit tests written"

  - id: "testing"
    name: "Testing Phase"
    depends_on: ["development"]
    tests:
      - id: "acceptance-tests"
        name: "Acceptance Tests"
        type: "e2e"
        critical: true

  - id: "deployment"
    name: "Deployment"
    depends_on: ["testing"]
    tasks:
      - id: "release"
        name: "Create Release"
        assigned_agent: "manual"
        acceptance_criteria:
          - "Code deployed to production"
          - "Monitoring alerts configured"
```

### Microservices Architecture

```yaml
project:
  name: "Microservices Platform"
  version: "1.0.0"

phases:
  - id: "service-discovery"
    name: "Service Discovery Setup"
    tasks:
      - id: "consul-setup"
        name: "Setup Consul"
        assigned_agent: "roo"
        files_to_create: ["infrastructure/consul.hcl"]

  - id: "api-gateway"
    name: "API Gateway"
    depends_on: ["service-discovery"]
    tasks:
      - id: "kong-gateway"
        name: "Setup Kong Gateway"
        assigned_agent: "roo"
        files_to_create: ["api-gateway/docker-compose.yml"]

  - id: "user-service"
    name: "User Service"
    depends_on: ["api-gateway"]
    tasks:
      - id: "user-api"
        name: "Create User API"
        assigned_agent: "copilot"
        files_to_create: ["services/user-service/main.py"]

  - id: "product-service"
    name: "Product Service"
    depends_on: ["api-gateway"]
    tasks:
      - id: "product-api"
        name: "Create Product API"
        assigned_agent: "copilot"
        files_to_create: ["services/product-service/main.py"]

  - id: "integration-testing"
    name: "Integration Testing"
    depends_on: ["user-service", "product-service"]
    tests:
      - id: "service-integration"
        name: "Service Integration Tests"
        type: "integration"
        test_scenarios:
          - "Services communicate correctly"
          - "API gateway routes properly"
          - "Service discovery works"
```

---

**Need more examples?** Check our [GitHub repository](https://github.com/ai-project-controller/examples) for additional templates and real-world projects. For custom implementations, see the [API Reference](api-reference.md).