import * as vscode from 'vscode';
import { spawn, ChildProcess } from 'child_process';
import * as path from 'path';
import * as fs from 'fs';

let outputChannel: vscode.OutputChannel;
let statusBarItem: vscode.StatusBarItem;
let currentProcess: ChildProcess | null = null;
let extensionContext: vscode.ExtensionContext;

// Event types from CLI
interface BaseEvent {
    event_type: string;
    timestamp: string;
    project_id: string;
}

interface ProjectStartedEvent extends BaseEvent {
    event_type: 'project_started';
    project_name: string;
    total_phases: number;
    total_tasks: number;
}

interface PhaseStartedEvent extends BaseEvent {
    event_type: 'phase_started';
    phase_id: string;
    phase_name: string;
    phase_index: number;
    total_phases: number;
}

interface TaskStartedEvent extends BaseEvent {
    event_type: 'task_started';
    phase_id: string;
    task_id: string;
    task_description: string;
}

interface TaskCompletedEvent extends BaseEvent {
    event_type: 'task_completed';
    phase_id: string;
    task_id: string;
    duration: number;
}

interface TaskFailedEvent extends BaseEvent {
    event_type: 'task_failed';
    phase_id: string;
    task_id: string;
    error_message: string;
    attempt: number;
}

interface TestCompletedEvent extends BaseEvent {
    event_type: 'test_completed';
    phase_id: string;
    test_id: string;
    passed: boolean;
    report_path?: string;
}

interface ProgressUpdateEvent extends BaseEvent {
    event_type: 'progress_update';
    completed_tasks: number;
    total_tasks: number;
    current_phase: string;
    progress_percentage: number;
}

interface ProjectCompletedEvent extends BaseEvent {
    event_type: 'project_completed';
    duration: number;
    total_tasks_completed: number;
}

interface ProjectFailedEvent extends BaseEvent {
    event_type: 'project_failed';
    error_message: string;
    failed_at_phase: string;
}

type ProjectEvent = ProjectStartedEvent | PhaseStartedEvent | TaskStartedEvent | 
    TaskCompletedEvent | TaskFailedEvent | TestCompletedEvent | 
    ProgressUpdateEvent | ProjectCompletedEvent | ProjectFailedEvent;

// Event Parser Class
class EventParser {
    private progressReporter: vscode.Progress<{ message?: string; increment?: number }>;
    private currentPhase: string = '';
    private currentTask: string = '';
    private totalTasks: number = 0;
    private completedTasks: number = 0;
    private projectName: string = '';
    private lastProgressPercentage: number = 0;
    private config: vscode.WorkspaceConfiguration;

    constructor(progressReporter: vscode.Progress<{ message?: string; increment?: number }>) {
        this.progressReporter = progressReporter;
        this.config = vscode.workspace.getConfiguration('aiProjectController');
    }

    parseLine(line: string): void {
        const trimmedLine = line.trim();
        if (!trimmedLine) {
            return;
        }

        // Try to parse as JSON
        if (trimmedLine.startsWith('{')) {
            try {
                const event = JSON.parse(trimmedLine) as ProjectEvent;
                if (event.event_type) {
                    this.handleEvent(event);
                    return;
                }
            } catch (error) {
                // Not valid JSON or not an event, treat as regular log
            }
        }

        // Regular log line
        outputChannel.appendLine(trimmedLine);
    }

    private handleEvent(event: ProjectEvent): void {
        switch (event.event_type) {
            case 'project_started':
                this.handleProjectStarted(event as ProjectStartedEvent);
                break;
            case 'phase_started':
                this.handlePhaseStarted(event as PhaseStartedEvent);
                break;
            case 'task_started':
                this.handleTaskStarted(event as TaskStartedEvent);
                break;
            case 'task_completed':
                this.handleTaskCompleted(event as TaskCompletedEvent);
                break;
            case 'task_failed':
                this.handleTaskFailed(event as TaskFailedEvent);
                break;
            case 'test_completed':
                this.handleTestCompleted(event as TestCompletedEvent);
                break;
            case 'progress_update':
                this.handleProgressUpdate(event as ProgressUpdateEvent);
                break;
            case 'project_completed':
                this.handleProjectCompleted(event as ProjectCompletedEvent);
                break;
            case 'project_failed':
                this.handleProjectFailed(event as ProjectFailedEvent);
                break;
        }
    }

    private handleProjectStarted(event: ProjectStartedEvent): void {
        this.projectName = event.project_name;
        this.totalTasks = event.total_tasks;
        this.completedTasks = 0;

        outputChannel.appendLine(`🚀 Project started: ${event.project_name}`);
        outputChannel.appendLine(`   Total phases: ${event.total_phases}, Total tasks: ${event.total_tasks}`);

        if (this.config.get('showNotifications', true)) {
            vscode.window.showInformationMessage(
                `🚀 Starting project: ${event.project_name} (${event.total_tasks} tasks)`
            );
        }

        this.progressReporter.report({ 
            increment: 0, 
            message: `Starting ${event.project_name}...` 
        });
        
        this.updateStatusBar(`Starting ${event.project_name}...`);
    }

    private handlePhaseStarted(event: PhaseStartedEvent): void {
        this.currentPhase = event.phase_name;

        outputChannel.appendLine(`📋 Phase started: ${event.phase_name} (${event.phase_index}/${event.total_phases})`);

        this.progressReporter.report({ 
            message: `Phase: ${event.phase_name}` 
        });
        
        this.updateStatusBar(`Phase: ${event.phase_name}`);
    }

    private handleTaskStarted(event: TaskStartedEvent): void {
        this.currentTask = event.task_description;

        outputChannel.appendLine(`⚙️ Task started: ${event.task_description}`);

        this.progressReporter.report({ 
            message: `${this.currentPhase}: ${event.task_description}` 
        });
        
        this.updateStatusBar(`Running: ${event.task_description}`);
    }

    private handleTaskCompleted(event: TaskCompletedEvent): void {
        this.completedTasks++;
        
        const durationStr = event.duration ? ` (${event.duration.toFixed(2)}s)` : '';
        outputChannel.appendLine(`✅ Task completed: ${event.task_id}${durationStr}`);

        if (this.config.get('showNotifications', true)) {
            vscode.window.showInformationMessage(
                `✅ Task completed: ${event.task_id}`
            );
        }

        this.updateProgress();
    }

    private handleTaskFailed(event: TaskFailedEvent): void {
        outputChannel.appendLine(`❌ Task failed: ${event.task_id}`);
        outputChannel.appendLine(`   Error: ${event.error_message}`);
        outputChannel.appendLine(`   Attempt: ${event.attempt}`);

        if (this.config.get('showNotifications', true)) {
            vscode.window.showErrorMessage(
                `❌ Task failed: ${event.task_id} - ${event.error_message}`,
                'View Output',
                'Retry'
            ).then(selection => {
                if (selection === 'View Output') {
                    outputChannel.show();
                } else if (selection === 'Retry') {
                    vscode.commands.executeCommand('ai-project-controller.runProject');
                }
            });
        }
    }

    private handleTestCompleted(event: TestCompletedEvent): void {
        const status = event.passed ? '✅ PASSED' : '❌ FAILED';
        outputChannel.appendLine(`🧪 Test completed: ${event.test_id} - ${status}`);

        if (event.report_path) {
            outputChannel.appendLine(`   Report: ${event.report_path}`);
        }

        if (this.config.get('showNotifications', true)) {
            if (!event.passed) {
                const actions = ['View Output'];
                if (event.report_path && this.config.get('autoOpenReports', true)) {
                    actions.push('View Report');
                }

                vscode.window.showWarningMessage(
                    `⚠️ Test failed: ${event.test_id}`,
                    ...actions
                ).then(selection => {
                    if (selection === 'View Output') {
                        outputChannel.show();
                    } else if (selection === 'View Report' && event.report_path) {
                        this.openTestReport(event.report_path);
                    }
                });
            } else if (event.report_path && this.config.get('autoOpenReports', true)) {
                this.openTestReport(event.report_path);
            }
        }
    }

    private handleProgressUpdate(event: ProgressUpdateEvent): void {
        this.completedTasks = event.completed_tasks;
        this.totalTasks = event.total_tasks;
        this.currentPhase = event.current_phase;

        const percentage = Math.round(event.progress_percentage);
        outputChannel.appendLine(`📊 Progress: ${percentage}% (${event.completed_tasks}/${event.total_tasks} tasks)`);

        this.updateProgress();
    }

    private handleProjectCompleted(event: ProjectCompletedEvent): void {
        const durationStr = event.duration ? `${event.duration.toFixed(2)}s` : 'unknown';
        outputChannel.appendLine(`🎉 Project completed successfully!`);
        outputChannel.appendLine(`   Duration: ${durationStr}`);
        outputChannel.appendLine(`   Tasks completed: ${event.total_tasks_completed}`);

        this.progressReporter.report({ 
            increment: 100, 
            message: 'Completed!' 
        });

        if (this.config.get('showNotifications', true)) {
            vscode.window.showInformationMessage(
                `🎉 Project ${this.projectName} completed successfully! (${event.total_tasks_completed} tasks in ${durationStr})`
            );
        }

        this.updateStatusBar('✅ Completed');
        setTimeout(() => statusBarItem.hide(), 3000);
    }

    private handleProjectFailed(event: ProjectFailedEvent): void {
        outputChannel.appendLine(`❌ Project failed!`);
        outputChannel.appendLine(`   Error: ${event.error_message}`);
        outputChannel.appendLine(`   Failed at phase: ${event.failed_at_phase}`);

        this.progressReporter.report({ 
            increment: 100, 
            message: 'Failed' 
        });

        if (this.config.get('showNotifications', true)) {
            vscode.window.showErrorMessage(
                `❌ Project failed: ${event.error_message}`,
                'View Output',
                'Retry'
            ).then(selection => {
                if (selection === 'View Output') {
                    outputChannel.show();
                } else if (selection === 'Retry') {
                    vscode.commands.executeCommand('ai-project-controller.runProject');
                }
            });
        }

        this.updateStatusBar('❌ Failed');
        setTimeout(() => statusBarItem.hide(), 3000);
    }

    private updateProgress(): void {
        if (this.totalTasks > 0) {
            const progressPercentage = Math.round((this.completedTasks / this.totalTasks) * 100);
            const increment = progressPercentage - this.lastProgressPercentage;
            
            if (increment > 0) {
                this.progressReporter.report({ 
                    increment: increment,
                    message: `${this.currentPhase} (${this.completedTasks}/${this.totalTasks})` 
                });
                this.lastProgressPercentage = progressPercentage;
            }

            this.updateStatusBar(`${progressPercentage}% (${this.completedTasks}/${this.totalTasks})`);
        }
    }

    private updateStatusBar(text: string): void {
        if (statusBarItem) {
            statusBarItem.text = `$(sync~spin) ${text}`;
            statusBarItem.show();
        }
    }

    private openTestReport(reportPath: string): void {
        const workspaceFolder = vscode.workspace.workspaceFolders?.[0];
        if (!workspaceFolder) {
            return;
        }

        const fullPath = path.isAbsolute(reportPath) 
            ? reportPath 
            : path.join(workspaceFolder.uri.fsPath, reportPath);

        if (fs.existsSync(fullPath)) {
            if (fullPath.endsWith('.html')) {
                vscode.env.openExternal(vscode.Uri.file(fullPath));
            } else {
                vscode.workspace.openTextDocument(fullPath).then(doc => {
                    vscode.window.showTextDocument(doc);
                });
            }
        } else {
            vscode.window.showWarningMessage(`Report file not found: ${reportPath}`);
        }
    }
}

export function activate(context: vscode.ExtensionContext) {
    extensionContext = context;
    outputChannel = vscode.window.createOutputChannel('AI Project Controller');

    // Create status bar item
    statusBarItem = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Left, 100);
    statusBarItem.command = 'ai-project-controller.showOutput';
    context.subscriptions.push(statusBarItem);

    // Register commands
    const createProjectCmd = vscode.commands.registerCommand('ai-project-controller.createProject', createProject);
    const runProjectCmd = vscode.commands.registerCommand('ai-project-controller.runProject', runProject);
    const quickStartCmd = vscode.commands.registerCommand('ai-project-controller.quickStart', quickStart);
    const testProjectCmd = vscode.commands.registerCommand('ai-project-controller.testProject', testProject);
    const viewDashboardCmd = vscode.commands.registerCommand('ai-project-controller.viewDashboard', viewDashboard);
    const showStatusCmd = vscode.commands.registerCommand('ai-project-controller.showStatus', showStatus);
    const showOutputCmd = vscode.commands.registerCommand('ai-project-controller.showOutput', () => {
        outputChannel.show();
    });

    context.subscriptions.push(
        createProjectCmd, 
        runProjectCmd, 
        quickStartCmd,
        testProjectCmd, 
        viewDashboardCmd, 
        showStatusCmd,
        showOutputCmd
    );

    outputChannel.appendLine('AI Project Controller extension activated');
    outputChannel.appendLine('Ready to execute CLI commands...');
}

export function deactivate() {
    // Clean up resources
    if (currentProcess) {
        currentProcess.kill();
        currentProcess = null;
    }
    
    if (outputChannel) {
        outputChannel.dispose();
    }
    
    if (statusBarItem) {
        statusBarItem.dispose();
    }
}

async function checkPythonAvailable(): Promise<boolean> {
    return new Promise((resolve) => {
        const pythonProcess = spawn('python', ['--version'], { stdio: 'pipe' });
        pythonProcess.on('close', (code) => {
            resolve(code === 0);
        });
        pythonProcess.on('error', () => {
            resolve(false);
        });
    });
}

async function findProjectPlan(): Promise<string | undefined> {
    const workspaceFolder = vscode.workspace.workspaceFolders?.[0];
    if (!workspaceFolder) {
        return undefined;
    }

    const workspaceRoot = workspaceFolder.uri.fsPath;
    const plansDir = path.join(workspaceRoot, 'plans');

    // Check if plans directory exists
    if (fs.existsSync(plansDir)) {
        const files = fs.readdirSync(plansDir).filter(file => file.endsWith('.yaml') || file.endsWith('.yml'));
        if (files.length > 0 && files[0]) {
            return path.join(plansDir, files[0]);
        }
    }

    // Look for plan files in workspace root
    const rootFiles = fs.readdirSync(workspaceRoot).filter(file =>
        (file.endsWith('.yaml') || file.endsWith('.yml')) &&
        (file.includes('plan') || file.includes('project'))
    );
    if (rootFiles.length > 0 && rootFiles[0]) {
        return path.join(workspaceRoot, rootFiles[0]);
    }

    return undefined;
}

async function executeCommand(
    cliArgs: string[], 
    commandTitle: string, 
    showProgress: boolean = true,
    useEvents: boolean = true
): Promise<boolean> {
    const workspaceFolder = vscode.workspace.workspaceFolders?.[0];
    if (!workspaceFolder) {
        vscode.window.showErrorMessage('Please open a workspace first');
        return false;
    }

    const workspaceRoot = workspaceFolder.uri.fsPath;

    // Check if Python is available
    const pythonAvailable = await checkPythonAvailable();
    if (!pythonAvailable) {
        vscode.window.showErrorMessage('Python is not available. Please install Python and ensure it is in your PATH.');
        outputChannel.appendLine('❌ Python not found in PATH');
        return false;
    }

    // Add --events flag for supported commands if useEvents is true
    const finalArgs = [...cliArgs];
    const firstArg = cliArgs[0];
    if (useEvents && firstArg && shouldUseEvents(firstArg)) {
        finalArgs.push('--events');
    }

    outputChannel.clear();
    outputChannel.show();
    outputChannel.appendLine(`🚀 Executing: python -m cli.main ${finalArgs.join(' ')}`);
    outputChannel.appendLine(`📁 Working directory: ${workspaceRoot}`);
    outputChannel.appendLine('─'.repeat(50));

    if (!showProgress) {
        const child = spawn('python', ['-m', 'cli.main', ...finalArgs], { cwd: workspaceRoot });

        child.stdout.on('data', (data) => {
            outputChannel.append(data.toString());
        });

        child.stderr.on('data', (data) => {
            outputChannel.append(data.toString());
        });

        return new Promise<boolean>((resolve) => {
            child.on('close', (code) => {
                const success = code === 0;
                outputChannel.appendLine('─'.repeat(50));
                outputChannel.appendLine(success ? '✅ Command completed successfully' : `❌ Command failed with exit code ${code}`);
                resolve(success);
            });

            child.on('error', (error) => {
                outputChannel.appendLine(`❌ Failed to start command: ${error.message}`);
                resolve(false);
            });
        });
    }

    return vscode.window.withProgress({
        location: vscode.ProgressLocation.Notification,
        title: commandTitle,
        cancellable: true
    }, async (progress, token) => {
        const parser = useEvents ? new EventParser(progress) : null;
        
        progress.report({ increment: 0, message: 'Starting...' });

        const child = spawn('python', ['-m', 'cli.main', ...finalArgs], { cwd: workspaceRoot });
        currentProcess = child;

        // Handle cancellation
        token.onCancellationRequested(() => {
            if (currentProcess) {
                outputChannel.appendLine('⚠️ Cancelling operation...');
                currentProcess.kill('SIGTERM');
                
                // Force kill after 5 seconds if still running
                setTimeout(() => {
                    if (currentProcess) {
                        currentProcess.kill('SIGKILL');
                    }
                }, 5000);
                
                if (statusBarItem) {
                    statusBarItem.text = '⚠️ Cancelled';
                    statusBarItem.show();
                    setTimeout(() => statusBarItem.hide(), 3000);
                }
                
                vscode.window.showWarningMessage('Operation cancelled');
            }
        });

        // Parse stdout with event parser
        child.stdout.on('data', (data) => {
            const text = data.toString();
            
            if (parser && useEvents) {
                // Split by lines and parse each
                const lines = text.split('\n');
                for (const line of lines) {
                    parser.parseLine(line);
                }
            } else {
                outputChannel.append(text);
            }
        });

        // stderr always goes to output
        child.stderr.on('data', (data) => {
            outputChannel.append(data.toString());
        });

        return new Promise<boolean>((resolve) => {
            child.on('close', (code) => {
                currentProcess = null;
                
                const success = code === 0;
                outputChannel.appendLine('─'.repeat(50));

                if (success) {
                    outputChannel.appendLine('✅ Command completed successfully');
                    if (!useEvents || !parser) {
                        vscode.window.showInformationMessage(`${commandTitle} completed successfully`);
                    }
                } else if (code !== null) {
                    outputChannel.appendLine(`❌ Command failed with exit code ${code}`);
                    if (!useEvents || !parser) {
                        vscode.window.showErrorMessage(`${commandTitle} failed. Check output panel for details.`);
                    }
                } else {
                    // Process was killed (cancelled)
                    outputChannel.appendLine('⚠️ Command was cancelled');
                }

                resolve(success);
            });

            child.on('error', (error) => {
                currentProcess = null;
                progress.report({ increment: 100, message: 'Error' });
                outputChannel.appendLine(`❌ Failed to start command: ${error.message}`);
                
                vscode.window.showErrorMessage(
                    `Failed to start ${commandTitle}: ${error.message}`,
                    'View Output'
                ).then(selection => {
                    if (selection === 'View Output') {
                        outputChannel.show();
                    }
                });
                
                resolve(false);
            });
        });
    });
}

function shouldUseEvents(command: string): boolean {
    // Commands that support --events flag
    const eventCommands = ['start', 'resume'];
    return eventCommands.includes(command);
}

async function createProject(): Promise<void> {
    try {
        outputChannel.appendLine('📝 Creating new AI project...');

        const projectName = await vscode.window.showInputBox({
            prompt: 'Enter project name',
            placeHolder: 'my-ai-project',
            validateInput: (value) => {
                if (!value || value.trim().length === 0) {
                    return 'Project name cannot be empty';
                }
                if (value.includes(' ')) {
                    return 'Project name should not contain spaces';
                }
                return null;
            }
        });

        if (!projectName) {
            outputChannel.appendLine('❌ Project creation cancelled');
            return;
        }

        const description = await vscode.window.showInputBox({
            prompt: 'Enter project description (optional)',
            placeHolder: 'A brief description of the project'
        });

        const args = ['init-project', '--name', projectName];
        if (description) {
            args.push('--description', description);
        }

        const success = await executeCommand(args, `Creating project "${projectName}"`);
        if (success) {
            vscode.window.showInformationMessage(`Project "${projectName}" created successfully!`);
        }
    } catch (error) {
        const errorMessage = error instanceof Error ? error.message : 'Unknown error';
        outputChannel.appendLine(`❌ Error creating project: ${errorMessage}`);
        vscode.window.showErrorMessage(`Failed to create project: ${errorMessage}`);
    }
}

async function runProject(): Promise<void> {
    try {
        outputChannel.appendLine('▶️ Running AI project...');

        const workspaceFolder = vscode.workspace.workspaceFolders?.[0];
        if (!workspaceFolder) {
            vscode.window.showErrorMessage('No workspace folder open');
            return;
        }

        const workspaceRoot = workspaceFolder.uri.fsPath;
        const config = vscode.workspace.getConfiguration('aiProjectController');

        // Check if we should remember choice
        const rememberChoice = config.get('rememberChoice', true);
        let lastChoice = extensionContext.workspaceState.get('lastChoice') as string;

        // Show choice dialog if not remembering or no last choice
        let choice: { label: string; value: string } | undefined;
        if (!rememberChoice || !lastChoice) {
            choice = await vscode.window.showQuickPick([
                { label: '$(file) Use Existing Plan', description: 'Select a YAML project plan file', value: 'file' },
                { label: '$(rocket) Use Preset', description: 'Choose from predefined project templates', value: 'preset' }
            ], {
                placeHolder: 'How would you like to start your project?'
            });

            if (!choice) {
                outputChannel.appendLine('❌ Operation cancelled');
                return;
            }

            // Remember choice if enabled
            if (rememberChoice) {
                extensionContext.workspaceState.update('lastChoice', choice.value);
            }
        } else {
            choice = { label: '', value: lastChoice };
        }

        if (choice.value === 'file') {
            // File-based execution (existing behavior)
            await runProjectFromFile(workspaceRoot);
        } else {
            // Preset-based execution
            await runProjectFromPreset(workspaceRoot);
        }
    } catch (error) {
        const errorMessage = error instanceof Error ? error.message : 'Unknown error';
        outputChannel.appendLine(`❌ Error running project: ${errorMessage}`);
        vscode.window.showErrorMessage(`Failed to run project: ${errorMessage}`);
    }
}

async function runProjectFromFile(workspaceRoot: string): Promise<void> {
    // Try to find a project plan automatically
    let planPath = await findProjectPlan();

    if (!planPath) {
        // If no plan found, let user select one
        const plansDir = path.join(workspaceRoot, 'plans');
        const defaultUri = vscode.Uri.file(plansDir);

        const planFile = await vscode.window.showOpenDialog({
            canSelectFiles: true,
            canSelectFolders: false,
            canSelectMany: false,
            defaultUri: defaultUri,
            filters: {
                'YAML Files': ['yaml', 'yml'],
                'All Files': ['*']
            },
            openLabel: 'Select Project Plan'
        });

        if (!planFile || planFile.length === 0 || !planFile[0]) {
            outputChannel.appendLine('❌ No project plan selected');
            return;
        }

        planPath = planFile[0].fsPath;
    }

    outputChannel.appendLine(`📄 Using project plan: ${path.relative(workspaceRoot, planPath)}`);

    // Ask user for execution mode
    const executionMode = await vscode.window.showQuickPick(
        [
            { label: 'Normal Execution', description: 'Run with development server', detail: 'Starts dev server and runs project' },
            { label: 'Headless Mode', description: 'Run without development server', detail: 'Executes project without starting dev server' },
            { label: 'Development Mode', description: 'Simulation mode for testing', detail: 'Simulates execution without running commands' }
        ],
        {
            placeHolder: 'Select execution mode',
            matchOnDescription: true
        }
    );

    if (!executionMode) {
        outputChannel.appendLine('❌ Execution cancelled');
        return;
    }

    const args = ['start', '-p', planPath];

    switch (executionMode.label) {
        case 'Normal Execution': {
            // Default behavior - starts with dev server
            break;
        }
        case 'Headless Mode': {
            args.push('--no-dev');
            break;
        }
        case 'Development Mode': {
            args.push('--dev');
            break;
        }
    }

    const success = await executeCommand(args, 'Running AI Project');
    if (success) {
        const openDashboard = await vscode.window.showInformationMessage(
            'Project started successfully!',
            'View Dashboard',
            'OK'
        );

        if (openDashboard === 'View Dashboard') {
            await viewDashboard();
        }
    }
}

async function runProjectFromPreset(workspaceRoot: string): Promise<void> {
    const config = vscode.workspace.getConfiguration('aiProjectController');

    // Get last preset or show selection
    let preset = extensionContext.workspaceState.get('lastPreset') as string;
    if (!preset) {
        const presetChoice = await vscode.window.showQuickPick([
            { label: '$(globe) Web App', description: 'Build a web application', detail: 'React, Next.js, or Vue.js with modern tooling', value: 'web-app' },
            { label: '$(plug) API', description: 'Build a REST API', detail: 'Express, FastAPI, or Django with database integration', value: 'api' },
            { label: '$(beaker) Test Only', description: 'Run comprehensive tests', detail: 'Testing suite for existing projects', value: 'test-only' },
            { label: '$(sync) Regression', description: 'Full regression testing', detail: 'Complete regression test suite', value: 'regression' }
        ], {
            placeHolder: 'Choose a project preset'
        });

        if (!presetChoice) {
            outputChannel.appendLine('❌ Preset selection cancelled');
            return;
        }

        preset = presetChoice.value;
        extensionContext.workspaceState.update('lastPreset', preset);
    }

    // Get project name
    const defaultProjectName = path.basename(workspaceRoot);
    const projectName = await vscode.window.showInputBox({
        prompt: 'Project name',
        value: defaultProjectName,
        validateInput: (value) => {
            if (!value || value.trim().length === 0) {
                return 'Project name cannot be empty';
            }
            return null;
        }
    });

    if (!projectName) {
        outputChannel.appendLine('❌ Project name cancelled');
        return;
    }

    // Get description (optional)
    const lastDescription = extensionContext.workspaceState.get('lastDescription') as string;
    const description = await vscode.window.showInputBox({
        prompt: 'Project description (optional)',
        placeHolder: 'A brief description of your project',
        value: lastDescription || `A ${preset} project`
    });

    // Store description for next time
    if (description) {
        extensionContext.workspaceState.update('lastDescription', description);
    }

    outputChannel.appendLine(`🚀 Using preset: ${preset}`);
    outputChannel.appendLine(`📁 Project name: ${projectName}`);
    if (description) {
        outputChannel.appendLine(`📝 Description: ${description}`);
    }

    const args = [
        'start',
        '--preset', preset,
        '--project-name', projectName,
        '--events'
    ];
    if (description) {
        args.push('--description', description);
    }

    const success = await executeCommand(args, `Running ${preset} Project`);
    if (success) {
        const openDashboard = await vscode.window.showInformationMessage(
            'Project started successfully!',
            'View Dashboard',
            'OK'
        );

        if (openDashboard === 'View Dashboard') {
            await viewDashboard();
        }
    }
}

async function quickStart(): Promise<void> {
    try {
        outputChannel.appendLine('🚀 Quick starting AI project...');

        const workspaceFolder = vscode.workspace.workspaceFolders?.[0];
        if (!workspaceFolder) {
            vscode.window.showErrorMessage('No workspace folder open');
            return;
        }

        const workspaceRoot = workspaceFolder.uri.fsPath;
        const config = vscode.workspace.getConfiguration('aiProjectController');

        // Get last preset or use default
        let preset = extensionContext.workspaceState.get('lastPreset') as string;
        if (!preset) {
            preset = config.get('defaultPreset', 'web-app');
        }

        // Get project name from workspace
        const projectName = path.basename(workspaceRoot);

        // Get last description or use default
        let description = extensionContext.workspaceState.get('lastDescription') as string;
        if (!description) {
            description = `A ${preset} project`;
        }

        outputChannel.appendLine(`🚀 Using preset: ${preset}`);
        outputChannel.appendLine(`📁 Project name: ${projectName}`);
        outputChannel.appendLine(`📝 Description: ${description}`);

        const args = [
            'start',
            '--preset', preset,
            '--project-name', projectName,
            '--description', description,
            '--events'
        ];

        const success = await executeCommand(args, 'Quick Starting AI Project');
        if (success) {
            const openDashboard = await vscode.window.showInformationMessage(
                'Project started successfully!',
                'View Dashboard',
                'OK'
            );

            if (openDashboard === 'View Dashboard') {
                await viewDashboard();
            }
        }
    } catch (error) {
        const errorMessage = error instanceof Error ? error.message : 'Unknown error';
        outputChannel.appendLine(`❌ Error in quick start: ${errorMessage}`);
        vscode.window.showErrorMessage(`Failed to quick start project: ${errorMessage}`);
    }
}

async function testProject(): Promise<void> {
    try {
        outputChannel.appendLine('🧪 Testing AI project...');

        // Ask user what type of testing they want
        const testType = await vscode.window.showQuickPick(
            [
                { label: 'Test URL', description: 'Test a web application URL', detail: 'Run tests against a live URL' },
                { label: 'Test Local Project', description: 'Test project in current directory', detail: 'Test the project in workspace' },
                { label: 'Test with Scenarios File', description: 'Use custom test scenarios', detail: 'Load scenarios from YAML file' }
            ],
            {
                placeHolder: 'Select testing method',
                matchOnDescription: true
            }
        );

        if (!testType) {
            outputChannel.appendLine('❌ Testing cancelled');
            return;
        }

        let args: string[] = [];

        switch (testType.label) {
            case 'Test URL': {
                const url = await vscode.window.showInputBox({
                    prompt: 'Enter the URL to test',
                    placeHolder: 'http://localhost:3000',
                    value: 'http://localhost:3000',
                    validateInput: (value) => {
                        try {
                            new URL(value);
                            return null;
                        } catch {
                            return 'Please enter a valid URL';
                        }
                    }
                });

                if (!url) {
                    return;
                }

                const scenario = await vscode.window.showInputBox({
                    prompt: 'Enter test scenario (optional)',
                    placeHolder: 'Navigate to homepage and verify content'
                });

                args = ['test-only', '-u', url];
                if (scenario) {
                    args.push('--scenario', scenario);
                }
                args.push('--output', 'all');
                break;
            }

            case 'Test Local Project': {
                args = ['test-only', '--project-path', '.', '--output', 'all'];
                break;
            }

            case 'Test with Scenarios File': {
                const workspaceFolder = vscode.workspace.workspaceFolders?.[0];
                if (!workspaceFolder) {
                    vscode.window.showErrorMessage('No workspace folder open');
                    return;
                }

                const workspaceRoot = workspaceFolder.uri.fsPath;
                const testsDir = path.join(workspaceRoot, 'tests');
                const defaultUri = vscode.Uri.file(testsDir);

                const scenariosFile = await vscode.window.showOpenDialog({
                    canSelectFiles: true,
                    canSelectFolders: false,
                    canSelectMany: false,
                    defaultUri: defaultUri,
                    filters: {
                        'YAML Files': ['yaml', 'yml'],
                        'All Files': ['*']
                    },
                    openLabel: 'Select Test Scenarios File'
                });

                if (!scenariosFile || scenariosFile.length === 0 || !scenariosFile[0]) {
                    return;
                }

                const urlForScenarios = await vscode.window.showInputBox({
                    prompt: 'Enter the URL to test',
                    placeHolder: 'http://localhost:3000',
                    value: 'http://localhost:3000'
                });

                if (!urlForScenarios) {
                    return;
                }

                args = ['test-only', '-u', urlForScenarios, '-s', scenariosFile[0].fsPath, '--output', 'all'];
                break;
            }
        }

        const success = await executeCommand(args, 'Testing AI Project');
        if (success) {
            vscode.window.showInformationMessage('Testing completed successfully!');
        }
    } catch (error) {
        const errorMessage = error instanceof Error ? error.message : 'Unknown error';
        outputChannel.appendLine(`❌ Error testing project: ${errorMessage}`);
        vscode.window.showErrorMessage(`Failed to test project: ${errorMessage}`);
    }
}

async function viewDashboard(): Promise<void> {
    try {
        outputChannel.appendLine('📊 Opening AI Project Dashboard...');

        // Check if there's an active project state
        const workspaceFolder = vscode.workspace.workspaceFolders?.[0];
        if (!workspaceFolder) {
            vscode.window.showErrorMessage('No workspace folder open');
            return;
        }

        const workspaceRoot = workspaceFolder.uri.fsPath;
        const stateDir = path.join(workspaceRoot, '.project-state');

        if (!fs.existsSync(stateDir)) {
            const createProject = await vscode.window.showInformationMessage(
                'No active project found. Would you like to create a new project?',
                'Create Project',
                'Cancel'
            );

            if (createProject === 'Create Project') {
                vscode.commands.executeCommand('ai-project-controller.createProject');
            }
            return;
        }

        // Create webview panel for dashboard
        const panel = vscode.window.createWebviewPanel(
            'aiProjectDashboard',
            'AI Project Controller Dashboard',
            vscode.ViewColumn.One,
            {
                enableScripts: true,
                localResourceRoots: []
            }
        );

        // Get current status for dashboard
        await executeCommand(['status', '--json'], 'Getting project status', false);

        let dashboardHtml = `
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <title>AI Project Controller Dashboard</title>
                <style>
                    body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; padding: 20px; background: #f5f5f5; }
                    .header { background: linear-gradient(135deg, #007acc, #005a9e); color: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; }
                    .header h1 { margin: 0; font-size: 24px; }
                    .header p { margin: 5px 0 0 0; opacity: 0.9; }
                    .status-card { background: white; padding: 20px; border-radius: 8px; margin-bottom: 15px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
                    .status-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; }
                    .status-indicator { padding: 5px 12px; border-radius: 20px; font-size: 12px; font-weight: bold; }
                    .status-active { background: #28a745; color: white; }
                    .status-inactive { background: #6c757d; color: white; }
                    .metric-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; }
                    .metric { background: #f8f9fa; padding: 15px; border-radius: 6px; text-align: center; }
                    .metric-value { font-size: 28px; font-weight: bold; color: #007acc; margin-bottom: 5px; }
                    .metric-label { font-size: 14px; color: #666; text-transform: uppercase; letter-spacing: 0.5px; }
                    .actions { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
                    .action-btn { background: #007acc; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; margin: 5px; }
                    .action-btn:hover { background: #005a9e; }
                    .log-section { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-top: 20px; }
                    .log-content { background: #f8f9fa; padding: 15px; border-radius: 5px; font-family: 'Courier New', monospace; font-size: 12px; max-height: 200px; overflow-y: auto; }
                </style>
            </head>
            <body>
                <div class="header">
                    <h1>🚀 AI Project Controller Dashboard</h1>
                    <p>Real-time project monitoring and control</p>
                </div>

                <div class="status-card">
                    <div class="status-header">
                        <h3>Project Status</h3>
                        <span class="status-indicator status-active">ACTIVE</span>
                    </div>
                    <div class="metric-grid">
                        <div class="metric">
                            <div class="metric-value">--</div>
                            <div class="metric-label">Active Agents</div>
                        </div>
                        <div class="metric">
                            <div class="metric-value">--</div>
                            <div class="metric-label">Tasks Completed</div>
                        </div>
                        <div class="metric">
                            <div class="metric-value">--</div>
                            <div class="metric-label">Test Coverage</div>
                        </div>
                        <div class="metric">
                            <div class="metric-value">--</div>
                            <div class="metric-label">Execution Time</div>
                        </div>
                    </div>
                </div>

                <div class="actions">
                    <h3>Quick Actions</h3>
                    <button class="action-btn" onclick="runCommand('status')">🔄 Refresh Status</button>
                    <button class="action-btn" onclick="runCommand('resume')">▶️ Resume Project</button>
                    <button class="action-btn" onclick="runCommand('test')">🧪 Run Tests</button>
                    <button class="action-btn" onclick="runCommand('dashboard')">📊 View Full Dashboard</button>
                </div>

                <div class="log-section">
                    <h3>Recent Activity</h3>
                    <div class="log-content" id="logContent">
                        Loading logs...<br>
                        Check the AI Project Controller output panel in VS Code for detailed logs.
                    </div>
                </div>

                <script>
                    function runCommand(cmd) {
                        // This would integrate with VS Code commands
                        console.log('Running command:', cmd);
                    }

                    // Auto-refresh functionality could be added here
                    setInterval(() => {
                        // Refresh metrics periodically
                    }, 5000);
                </script>
            </body>
            </html>
        `;

        panel.webview.html = dashboardHtml;
        outputChannel.appendLine('✅ Dashboard opened successfully');

    } catch (error) {
        const errorMessage = error instanceof Error ? error.message : 'Unknown error';
        outputChannel.appendLine(`❌ Error opening dashboard: ${errorMessage}`);
        vscode.window.showErrorMessage(`Failed to open dashboard: ${errorMessage}`);
    }
}

async function showStatus(): Promise<void> {
    try {
        outputChannel.appendLine('📊 Getting AI project status...');

        const success = await executeCommand(['status'], 'Getting project status');

        if (success) {
            // Parse the status output and show a summary
            const workspaceFolder = vscode.workspace.workspaceFolders?.[0];
            if (workspaceFolder) {
                const stateDir = path.join(workspaceFolder.uri.fsPath, '.project-state');
                if (fs.existsSync(stateDir)) {
                    // Could parse state files here for richer status display
                    vscode.window.showInformationMessage('Project status retrieved successfully. Check output panel for details.');
                } else {
                    vscode.window.showWarningMessage('No active project state found. Create or run a project first.');
                }
            }
        }
    } catch (error) {
        const errorMessage = error instanceof Error ? error.message : 'Unknown error';
        outputChannel.appendLine(`❌ Error getting status: ${errorMessage}`);
        vscode.window.showErrorMessage(`Failed to get status: ${errorMessage}`);
    }
}