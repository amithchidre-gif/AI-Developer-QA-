# Architecture Guide

This guide provides a comprehensive overview of the AI Project Controller architecture, including system components, data flow, state management, and integration patterns.

## System Overview

AI Project Controller is a multi-agent orchestration system that manages software development projects through AI agents. The system coordinates multiple specialized agents to execute complex development tasks according to user-defined project plans.

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   User Input    │───▶│ Project Plan    │───▶│   AI Agents     │
│  (CLI/API)      │    │   (YAML)        │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ State Manager   │    │ Task Scheduler  │    │ Code Generator  │
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    Project Execution                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐          │
│  │   Phase 1   │─▶│   Phase 2   │─▶│   Phase 3   │          │
│  │             │  │             │  │             │          │
│  └─────────────┘  └─────────────┘  └─────────────┘          │
└─────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. Project Plan Parser

**Purpose**: Parses and validates YAML project plans.

**Key Features**:
- YAML schema validation
- Dependency resolution
- Configuration merging
- Error reporting

**Code Structure**:
```python
class ProjectPlanParser:
    def __init__(self, plan_file: str):
        self.plan_file = plan_file
        self.schema = self.load_schema()

    def parse(self) -> ProjectPlan:
        """Parse and validate project plan"""
        with open(self.plan_file) as f:
            data = yaml.safe_load(f)

        self.validate_schema(data)
        return self.build_plan(data)
```

### 2. State Manager

**Purpose**: Manages project execution state and persistence.

**Key Features**:
- State persistence (JSON/SQLite)
- Transaction support
- State recovery
- Real-time updates

**State Structure**:
```python
@dataclass
class ProjectState:
    project_id: str
    status: ProjectStatus
    current_phase: str
    completed_tasks: List[str]
    failed_tasks: List[str]
    metadata: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
```

### 3. Task Scheduler

**Purpose**: Coordinates task execution across multiple agents.

**Key Features**:
- Dependency management
- Parallel execution
- Resource allocation
- Failure handling

**Scheduling Algorithm**:
```python
class TaskScheduler:
    def schedule_tasks(self, phase: Phase) -> ExecutionPlan:
        """Create execution plan for phase tasks"""
        # Build dependency graph
        graph = self.build_dependency_graph(phase.tasks)

        # Identify parallelizable tasks
        parallel_groups = self.find_parallel_groups(graph)

        # Allocate agents
        agent_assignments = self.allocate_agents(parallel_groups)

        return ExecutionPlan(parallel_groups, agent_assignments)
```

### 4. Agent Manager

**Purpose**: Manages AI agent instances and communication.

**Key Features**:
- Agent lifecycle management
- Model selection
- Rate limiting
- Error recovery

**Agent Types**:
```python
class AgentManager:
    def __init__(self):
        self.agents = {
            'copilot': CopilotAgent(),
            'roo': RooAgent(),
            'manual': ManualAgent()
        }

    def execute_task(self, task: Task, agent_type: str) -> TaskResult:
        """Execute task using specified agent"""
        agent = self.get_agent(agent_type)
        return agent.execute(task)
```

## Data Flow Architecture

### Request Flow

```
1. User Input ──▶ CLI Parser ──▶ Plan Validator ──▶ State Manager
                    │                    │                    │
                    ▼                    ▼                    ▼
               Command Object ──▶ Validated Plan ──▶ Initial State

2. Execution ──▶ Task Scheduler ──▶ Agent Manager ──▶ Code Generation
                  │                    │                    │
                  ▼                    ▼                    ▼
             Execution Plan ──▶ Agent Assignment ──▶ Task Results

3. Monitoring ──▶ State Updates ──▶ Progress Reports ──▶ User Feedback
```

### State Transitions

```python
class ProjectLifecycle:
    CREATED = "created"
    INITIALIZING = "initializing"
    EXECUTING = "executing"
    TESTING = "testing"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"

    TRANSITIONS = {
        CREATED: [INITIALIZING],
        INITIALIZING: [EXECUTING, FAILED],
        EXECUTING: [TESTING, COMPLETED, FAILED, PAUSED],
        TESTING: [COMPLETED, FAILED, EXECUTING],
        PAUSED: [EXECUTING, FAILED],
    }
```

## Agent Architecture

### Agent Interface

All agents implement a common interface:

```python
class BaseAgent(ABC):
    @abstractmethod
    async def execute(self, task: Task) -> TaskResult:
        """Execute a task"""
        pass

    @abstractmethod
    def get_capabilities(self) -> List[str]:
        """Return agent capabilities"""
        pass

    @abstractmethod
    def estimate_complexity(self, task: Task) -> float:
        """Estimate task complexity (0-1)"""
        pass
```

### Copilot Agent

**Specialization**: General-purpose coding tasks

**Capabilities**:
- Code generation
- Code review
- Documentation
- Testing

**Implementation**:
```python
class CopilotAgent(BaseAgent):
    def __init__(self, model: str = "grok-fast"):
        self.client = OpenAIClient(model=model)
        self.context_window = 128000

    async def execute(self, task: Task) -> TaskResult:
        # Build context from task requirements
        context = self.build_context(task)

        # Generate code using AI
        response = await self.client.generate(context)

        # Validate and refine output
        validated_output = self.validate_output(response)

        return TaskResult(success=True, output=validated_output)
```

### Roo Agent

**Specialization**: Specialized development tasks

**Capabilities**:
- Framework-specific development
- Architecture design
- Performance optimization
- Security implementation

### Manual Agent

**Specialization**: Human-in-the-loop tasks

**Capabilities**:
- Complex decision making
- Creative tasks
- Quality assurance
- Final review

## State Management

### State Persistence

The system uses a hybrid persistence strategy:

```python
class StateManager:
    def __init__(self, storage_path: str):
        self.storage = SQLiteStorage(storage_path)
        self.cache = InMemoryCache()

    def save_state(self, state: ProjectState):
        """Save state with transaction support"""
        with self.storage.transaction():
            self.storage.save(state)
            self.cache.set(state.project_id, state)

    def get_state(self, project_id: str) -> ProjectState:
        """Get state with caching"""
        cached = self.cache.get(project_id)
        if cached:
            return cached

        return self.storage.load(project_id)
```

### State Synchronization

```python
class StateSynchronizer:
    def __init__(self, state_manager: StateManager):
        self.state_manager = state_manager
        self.lock = asyncio.Lock()

    async def update_state(self, project_id: str, updates: Dict):
        """Thread-safe state updates"""
        async with self.lock:
            current_state = self.state_manager.get_state(project_id)
            new_state = self.apply_updates(current_state, updates)
            self.state_manager.save_state(new_state)

            # Notify subscribers
            await self.notify_subscribers(project_id, new_state)
```

## Integration Patterns

### CLI Integration

```python
class CLIController:
    def __init__(self, project_controller: ProjectController):
        self.controller = project_controller

    def execute_command(self, args: List[str]):
        """Parse and execute CLI commands"""
        command = self.parse_command(args)

        if command.name == "start":
            return self.controller.start_project(command.plan_file)
        elif command.name == "status":
            return self.controller.get_status(command.project_id)
        elif command.name == "stop":
            return self.controller.stop_project(command.project_id)
```

### API Integration

```python
class APIController:
    def __init__(self, project_controller: ProjectController):
        self.controller = project_controller
        self.app = FastAPI()

    @app.post("/projects")
    async def create_project(self, plan: ProjectPlan):
        """Create new project via API"""
        project_id = await self.controller.create_project(plan)
        return {"project_id": project_id}

    @app.get("/projects/{project_id}/status")
    async def get_project_status(self, project_id: str):
        """Get project status"""
        status = await self.controller.get_status(project_id)
        return status.dict()
```

### Plugin System

```python
class PluginManager:
    def __init__(self):
        self.plugins = {}
        self.hooks = defaultdict(list)

    def register_plugin(self, plugin: BasePlugin):
        """Register a plugin"""
        self.plugins[plugin.name] = plugin

        # Register hooks
        for hook_name, handler in plugin.hooks.items():
            self.hooks[hook_name].append(handler)

    async def execute_hook(self, hook_name: str, *args, **kwargs):
        """Execute all handlers for a hook"""
        results = []
        for handler in self.hooks[hook_name]:
            result = await handler(*args, **kwargs)
            results.append(result)
        return results
```

## Error Handling and Recovery

### Error Classification

```python
class ErrorHandler:
    ERROR_TYPES = {
        "validation": ValidationError,
        "execution": ExecutionError,
        "agent": AgentError,
        "system": SystemError
    }

    def classify_error(self, error: Exception) -> str:
        """Classify error type"""
        for error_type, error_class in self.ERROR_TYPES.items():
            if isinstance(error, error_class):
                return error_type
        return "unknown"

    def handle_error(self, error: Exception, context: Dict) -> ErrorResponse:
        """Handle error with appropriate strategy"""
        error_type = self.classify_error(error)

        if error_type == "validation":
            return self.handle_validation_error(error, context)
        elif error_type == "execution":
            return self.handle_execution_error(error, context)
        elif error_type == "agent":
            return self.handle_agent_error(error, context)
        else:
            return self.handle_system_error(error, context)
```

### Recovery Strategies

```python
class RecoveryManager:
    def __init__(self, max_retries: int = 3):
        self.max_retries = max_retries

    async def execute_with_retry(self, operation, *args, **kwargs):
        """Execute operation with retry logic"""
        last_error = None

        for attempt in range(self.max_retries + 1):
            try:
                return await operation(*args, **kwargs)
            except Exception as e:
                last_error = e

                if attempt < self.max_retries:
                    delay = self.calculate_delay(attempt)
                    await asyncio.sleep(delay)
                    continue
                else:
                    raise last_error

    def calculate_delay(self, attempt: int) -> float:
        """Calculate exponential backoff delay"""
        return 2 ** attempt * 0.1  # 0.1, 0.2, 0.4, ...
```

## Performance Optimization

### Caching Strategy

```python
class CacheManager:
    def __init__(self):
        self.l1_cache = LRUCache(maxsize=1000)  # Fast, small
        self.l2_cache = RedisCache()             # Slower, larger

    async def get(self, key: str):
        """Multi-level cache lookup"""
        # Check L1 cache first
        value = self.l1_cache.get(key)
        if value is not None:
            return value

        # Check L2 cache
        value = await self.l2_cache.get(key)
        if value is not None:
            # Populate L1 cache
            self.l1_cache.set(key, value)
            return value

        return None

    async def set(self, key: str, value, ttl: int = 3600):
        """Multi-level cache set"""
        self.l1_cache.set(key, value)
        await self.l2_cache.set(key, value, ttl)
```

### Parallel Execution

```python
class ParallelExecutor:
    def __init__(self, max_workers: int = 4):
        self.executor = ThreadPoolExecutor(max_workers=max_workers)

    async def execute_parallel(self, tasks: List[Callable]) -> List[Any]:
        """Execute tasks in parallel"""
        loop = asyncio.get_event_loop()

        # Convert to futures
        futures = [
            loop.run_in_executor(self.executor, task)
            for task in tasks
        ]

        # Wait for all to complete
        results = await asyncio.gather(*futures, return_exceptions=True)

        return results
```

## Monitoring and Observability

### Metrics Collection

```python
class MetricsCollector:
    def __init__(self):
        self.metrics = defaultdict(list)

    def record_metric(self, name: str, value: float, tags: Dict = None):
        """Record a metric"""
        self.metrics[name].append({
            "value": value,
            "timestamp": time.time(),
            "tags": tags or {}
        })

    def get_metrics(self, name: str, time_range: tuple = None) -> List[Dict]:
        """Get metrics for time range"""
        metrics = self.metrics[name]

        if time_range:
            start, end = time_range
            metrics = [
                m for m in metrics
                if start <= m["timestamp"] <= end
            ]

        return metrics
```

### Logging Architecture

```python
class StructuredLogger:
    def __init__(self, log_level: str = "INFO"):
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(getattr(logging, log_level))

        # Add structured formatter
        formatter = StructuredFormatter()
        handler = logging.StreamHandler()
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)

    def log_task_start(self, task_id: str, agent: str):
        """Log task start event"""
        self.logger.info("Task started", extra={
            "event": "task_start",
            "task_id": task_id,
            "agent": agent,
            "timestamp": time.time()
        })

    def log_task_complete(self, task_id: str, duration: float, success: bool):
        """Log task completion"""
        self.logger.info("Task completed", extra={
            "event": "task_complete",
            "task_id": task_id,
            "duration": duration,
            "success": success
        })
```

## Security Considerations

### Input Validation

```python
class InputValidator:
    def validate_project_plan(self, plan: Dict) -> bool:
        """Validate project plan for security"""
        # Check for dangerous commands
        dangerous_patterns = [
            r"rm\s+-rf\s+/",
            r"sudo\s+.*",
            r"chmod\s+777",
        ]

        for pattern in dangerous_patterns:
            if re.search(pattern, str(plan)):
                raise SecurityError(f"Dangerous pattern detected: {pattern}")

        return True

    def sanitize_input(self, input_str: str) -> str:
        """Sanitize user input"""
        # Remove potentially dangerous characters
        sanitized = re.sub(r'[;&|`$]', '', input_str)
        return sanitized
```

### Access Control

```python
class AccessController:
    def __init__(self, permissions_file: str):
        self.permissions = self.load_permissions(permissions_file)

    def check_permission(self, user: str, action: str, resource: str) -> bool:
        """Check if user has permission for action"""
        user_permissions = self.permissions.get(user, [])

        for permission in user_permissions:
            if permission["action"] == action and permission["resource"] == resource:
                return True

        return False

    def audit_log(self, user: str, action: str, resource: str, success: bool):
        """Log access attempts"""
        self.logger.info(f"Access attempt: {user} {action} {resource} - {'SUCCESS' if success else 'FAILED'}")
```

## Scalability Considerations

### Horizontal Scaling

```python
class ClusterManager:
    def __init__(self, nodes: List[str]):
        self.nodes = nodes
        self.load_balancer = LoadBalancer(nodes)

    async def distribute_task(self, task: Task) -> str:
        """Distribute task to least loaded node"""
        node = await self.load_balancer.select_node()
        await self.send_task_to_node(task, node)
        return node

    async def handle_node_failure(self, failed_node: str):
        """Handle node failure and redistribute tasks"""
        # Get tasks from failed node
        tasks = await self.get_node_tasks(failed_node)

        # Redistribute to other nodes
        for task in tasks:
            await self.distribute_task(task)
```

### Resource Management

```python
class ResourceManager:
    def __init__(self, limits: Dict):
        self.limits = limits
        self.usage = defaultdict(int)

    def allocate_resource(self, resource_type: str, amount: int) -> bool:
        """Allocate resource if available"""
        current_usage = self.usage[resource_type]
        limit = self.limits.get(resource_type, float('inf'))

        if current_usage + amount <= limit:
            self.usage[resource_type] += amount
            return True

        return False

    def release_resource(self, resource_type: str, amount: int):
        """Release allocated resource"""
        self.usage[resource_type] = max(0, self.usage[resource_type] - amount)
```

---

**Want to extend the system?** Check the [API Reference](api-reference.md) for integration details, or see [Examples](examples.md) for custom implementations.