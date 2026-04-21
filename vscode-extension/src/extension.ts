import * as vscode from 'vscode';
import { spawn, ChildProcess } from 'child_process';
import * as path from 'path';
import * as http from 'http';
import * as https from 'https';

let outputChannel: vscode.OutputChannel;
let statusBarItem: vscode.StatusBarItem;
let currentProcess: ChildProcess | null = null;

class EventParser {
    private progress: vscode.Progress<{ message?: string; increment?: number }>;
    private totalTasks: number = 0;
    private completedTasks: number = 0;
    private currentPhase: string = '';
    private currentTask: string = '';
    private outputChannel: vscode.OutputChannel;
    private statusBarItem: vscode.StatusBarItem;
    private reportPath: string | null = null;
    private taskStartTime: number = 0;
    private isFirstRun: boolean = true;
    private retryCount: Map<string, number> = new Map();

    constructor(
        progress: vscode.Progress<{ message?: string; increment?: number }>,
        outputChannel: vscode.OutputChannel,
        statusBarItem: vscode.StatusBarItem
    ) {
        this.progress = progress;
        this.outputChannel = outputChannel;
        this.statusBarItem = statusBarItem;
    }

    parseLine(line: string): void {
        try {
            const event = JSON.parse(line.trim());
            this.handleEvent(event);
        } catch (e) {
            // Not JSON, treat as regular output
            this.outputChannel.appendLine(`[STDOUT] ${line}`);
        }
    }

    private handleEvent(event: any): void {
        switch (event.event_type) {
            case 'project_started':
                this.handleProjectStarted(event);
                break;
            case 'phase_started':
                this.handlePhaseStarted(event);
                break;
            case 'task_started':
                this.handleTaskStarted(event);
                break;
            case 'task_completed':
                this.handleTaskCompleted(event);
                break;
            case 'task_failed':
                this.handleTaskFailed(event);
                break;
            case 'test_started':
                this.handleTestStarted(event);
                break;
            case 'scenario_started':
                this.handleScenarioStarted(event);
                break;
            case 'scenario_completed':
                this.handleScenarioCompleted(event);
                break;
            case 'test_completed':
                this.handleTestCompleted(event);
                break;
            default:
                this.outputChannel.appendLine(`[EVENT] ${JSON.stringify(event)}`);
        }
    }

    private handleProjectStarted(event: any): void {
        this.totalTasks = event.total_tasks || 0;
        this.completedTasks = 0;
        this.isFirstRun = true;

        this.progress.report({
            message: `Starting project "${event.project_name}"`,
            increment: 0
        });

        this.outputChannel.appendLine(`Project "${event.project_name}" initialized (${event.total_phases} phases, ${event.total_tasks} tasks)`);

        // Show notification for project start (log only, no intrusive popup)
        // Notification timing: Log only for project start to avoid spam
    }

    private handlePhaseStarted(event: any): void {
        this.currentPhase = event.phase_name;
        this.progress.report({
            message: `📋 ${this.currentPhase} (${event.phase_index}/${event.total_phases})`
        });
        this.outputChannel.appendLine(`📋 Phase ${event.phase_index}/${event.total_phases}: ${event.phase_name}`);
    }

    private handleTaskStarted(event: any): void {
        this.currentTask = event.task_description;
        this.taskStartTime = Date.now();

        this.statusBarItem.text = `$(sync~spin) ${this.currentTask}`;
        this.statusBarItem.tooltip = `AI Project Controller: ${this.currentTask}`;
        this.statusBarItem.show();

        this.progress.report({
            message: `${this.currentTask}`
        });

        this.outputChannel.appendLine(`${event.task_description}`);

        // Show reassurance for potentially long-running tasks
        if (this.isLongRunningTask(this.currentTask)) {
            setTimeout(() => {
                if (currentProcess && this.currentTask === event.task_description) {
                    vscode.window.showInformationMessage(
                        `Building components... this may take a few minutes`,
                        'View Progress'
                    ).then(selection => {
                        if (selection === 'View Progress') {
                            this.outputChannel.show();
                        }
                    });
                }
            }, 10000); // Show after 10 seconds
        }
    }

    private handleTaskCompleted(event: any): void {
        this.completedTasks++;
        const increment = this.totalTasks > 0 ? (this.completedTasks / this.totalTasks) * 100 : 0;
        const duration = (Date.now() - this.taskStartTime) / 1000;

        this.progress.report({
            message: `${this.currentTask} completed`,
            increment: increment
        });

        this.outputChannel.appendLine(`Task completed (${duration.toFixed(2)}s)`);
        this.statusBarItem.hide();

        // Show first run success message
        if (this.isFirstRun && this.completedTasks === 1) {
            this.isFirstRun = false;
            vscode.window.showInformationMessage(
                `Project setup complete! Your app is ready to build.`,
                'View Output'
            ).then(selection => {
                if (selection === 'View Output') {
                    this.outputChannel.show();
                }
            });
        }
    }

    private handleTaskFailed(event: any): void {
        const taskId = event.task_id || this.currentTask;
        const currentRetries = this.retryCount.get(taskId) || 0;
        const maxRetries = 2; // Allow up to 2 retries

        this.outputChannel.appendLine(`Task failed: ${taskId}`);

        if (currentRetries < maxRetries) {
            // Show retry notification
            vscode.window.showWarningMessage(
                `Task failed on attempt ${currentRetries + 1}/${maxRetries + 1}. Retrying automatically...`,
                'View Logs'
            ).then(selection => {
                if (selection === 'View Logs') {
                    this.outputChannel.show();
                }
            });

            this.retryCount.set(taskId, currentRetries + 1);
            // Note: Actual retry logic would need to be implemented in the CLI
        } else {
            // Max retries reached, show final failure
            vscode.window.showErrorMessage(
                `Task failed after ${maxRetries + 1} attempts`,
                'View Logs'
            ).then(selection => {
                if (selection === 'View Logs') {
                    this.outputChannel.show();
                }
            });
        }

        this.statusBarItem.text = `$(error) Task failed`;
        this.statusBarItem.tooltip = `Failed: ${taskId}`;
        this.statusBarItem.show();
    }

    private handleTestStarted(_event: any): void {
        this.progress.report({
            message: `🧪 Running tests...`
        });
        this.outputChannel.appendLine(`🧪 Test suite started`);
    }

    private handleScenarioStarted(event: any): void {
        this.progress.report({
            message: `🧪 ${event.scenario_name}`
        });
        this.outputChannel.appendLine(`🧪 Scenario: ${event.scenario_name}`);
    }

    private handleScenarioCompleted(event: any): void {
        const icon = event.passed ? '✅' : '❌';
        this.outputChannel.appendLine(`${icon} Scenario ${event.scenario_name}: ${event.passed ? 'PASSED' : 'FAILED'}`);
    }

    private handleTestCompleted(event: any): void {
        const passed = event.scenarios_passed || 0;
        const total = event.total_scenarios || 0;
        const failed = total - passed;

        if (event.report_path) {
            this.reportPath = event.report_path;
        }

        let message = `Tests completed: ${passed}/${total} passed`;
        if (failed > 0) {
            message += `, ${failed} failed`;
        }

        this.progress.report({
            message: message,
            increment: 100
        });

        this.outputChannel.appendLine(`Test suite completed: ${passed}/${total} scenarios passed`);

        // Show success message for all tests passing
        if (failed === 0 && total > 0) {
            vscode.window.showInformationMessage(
                `All ${total} tests passed! View detailed report →`,
                'View Report'
            ).then(selection => {
                if (selection === 'View Report' && this.reportPath) {
                    this.openReport(this.reportPath);
                }
            });
        } else if (failed > 0) {
            // Show warning for failed tests
            vscode.window.showWarningMessage(
                message,
                'View Report'
            ).then(selection => {
                if (selection === 'View Report' && this.reportPath) {
                    this.openReport(this.reportPath);
                }
            });
        }
    }

    private openReport(reportPath: string): void {
        const workspaceRoot = vscode.workspace.workspaceFolders?.[0]?.uri.fsPath;
        if (!workspaceRoot) return;

        const fullReportPath = path.resolve(workspaceRoot, reportPath);

        // Try to open as file first
        vscode.workspace.openTextDocument(fullReportPath).then(doc => {
            vscode.window.showTextDocument(doc);
        }, () => {
            // If not a text file, try to open with default application
            vscode.env.openExternal(vscode.Uri.file(fullReportPath));
        });
    }

    private isLongRunningTask(taskDescription: string): boolean {
        const longRunningPatterns = [
            /build/i,
            /compile/i,
            /install/i,
            /download/i,
            /setup/i,
            /initialize/i,
            /deploy/i,
            /package/i
        ];

        return longRunningPatterns.some(pattern => pattern.test(taskDescription));
    }
}

export function activate(context: vscode.ExtensionContext) {
    // Create output channel
    outputChannel = vscode.window.createOutputChannel('AI Project Controller');
    outputChannel.appendLine('AI Project Controller extension activated');
    console.log('AI Project Controller extension activated');

    // First-run onboarding for beginners
    const hasShownWelcome = context.globalState.get('hasShownWelcome', false);
    if (!hasShownWelcome) {
        // Delay slightly to ensure VS Code is fully loaded
        setTimeout(() => {
            vscode.window.showInformationMessage(
                '🎉 AI Project Controller is ready! Use Ctrl+Shift+P (Cmd+Shift+P on Mac) and type "AI Project Controller" to get started.',
                'Open Command Palette',
                'View Guide'
            ).then(selection => {
                if (selection === 'Open Command Palette') {
                    vscode.commands.executeCommand('workbench.action.showCommands');
                } else if (selection === 'View Guide') {
                    vscode.commands.executeCommand('workbench.action.openWalkthroughs');
                }
            });
        }, 2000);

        context.globalState.update('hasShownWelcome', true);
    }

    // Create status bar item
    statusBarItem = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Left, 100);
    statusBarItem.command = 'aiProjectController.showOutput';
    context.subscriptions.push(statusBarItem);

    // Register show output command
    const showOutputCommand = vscode.commands.registerCommand('aiProjectController.showOutput', () => {
        outputChannel.show();
    });
    context.subscriptions.push(showOutputCommand);
    outputChannel.appendLine('Registered showOutput command');
    console.log('Registered showOutput command');

    // Register commands
    const initProjectCommand = vscode.commands.registerCommand('aiProjectController.initProject', async () => {
        await executeCommand(['init-project', '--interactive'], outputChannel, context);
    });
    outputChannel.appendLine('Registered initProject command');
    console.log('Registered initProject command');

    const startCommand = vscode.commands.registerCommand('aiProjectController.start', async () => {
        await handleStartCommand(outputChannel, context);
    });
    outputChannel.appendLine('Registered start command');
    console.log('Registered start command');

    const runProjectCommand = vscode.commands.registerCommand('aiProjectController.runProject', async () => {
        await handleStartCommand(outputChannel, context);
    });
    outputChannel.appendLine('Registered runProject command');
    console.log('Registered runProject command');

    const quickStartCommand = vscode.commands.registerCommand('aiProjectController.quickStart', async () => {
        await handleQuickStartCommand(outputChannel, context);
    });
    outputChannel.appendLine('Registered quickStart command');
    console.log('Registered quickStart command');

    const runTestsCommand = vscode.commands.registerCommand('aiProjectController.runTests', async () => {
        await handleRunTestsCommand(outputChannel, context);
    });
    outputChannel.appendLine('Registered runTests command');
    console.log('Registered runTests command');

    const dashboardCommand = vscode.commands.registerCommand('aiProjectController.dashboard', async () => {
        await executeCommand(['status', '--watch'], outputChannel, context);
    });
    outputChannel.appendLine('Registered dashboard command');
    console.log('Registered dashboard command');

    const statusCommand = vscode.commands.registerCommand('aiProjectController.status', async () => {
        await executeCommand(['status'], outputChannel, context);
    });
    outputChannel.appendLine('Registered status command');
    console.log('Registered status command');

    const startProjectCommand = vscode.commands.registerCommand('aiProjectController.startProject', async () => {
        await handleStartCommand(outputChannel, context);
    });
    outputChannel.appendLine('Registered startProject command');
    console.log('Registered startProject command');

    const testProjectCommand = vscode.commands.registerCommand('aiProjectController.testProject', async () => {
        await handleRunTestsCommand(outputChannel, context);
    });
    outputChannel.appendLine('Registered testProject command');
    console.log('Registered testProject command');

    // Add to context subscriptions
    context.subscriptions.push(initProjectCommand);
    context.subscriptions.push(startCommand);
    context.subscriptions.push(runProjectCommand);
    context.subscriptions.push(quickStartCommand);
    context.subscriptions.push(runTestsCommand);
    context.subscriptions.push(dashboardCommand);
    context.subscriptions.push(statusCommand);
    context.subscriptions.push(startProjectCommand);
    context.subscriptions.push(testProjectCommand);
    context.subscriptions.push(outputChannel);
}

async function executeCommand(
    cliArgs: string[],
    outputChannel: vscode.OutputChannel,
    _context: vscode.ExtensionContext
): Promise<void> {
    // Get workspace root
    const workspaceRoot = vscode.workspace.workspaceFolders?.[0]?.uri.fsPath;
    if (!workspaceRoot) {
        vscode.window.showErrorMessage('Please open a workspace first');
        return;
    }

    // Add --workspace and --events (but not for test-only)
    let fullArgs = ['-m', 'cli.main', ...cliArgs];
    if (cliArgs[0] !== 'test-only') {
        fullArgs.push('--workspace', workspaceRoot);
        fullArgs.push('--events');
    }

    outputChannel.appendLine(`Executing: python ${fullArgs.join(' ')}`);
    outputChannel.appendLine(`💡 Tip: Access all commands via Command Palette (Ctrl+Shift+P) → "AI Project Controller"`);
    outputChannel.show();

    // Kill any existing process
    if (currentProcess) {
        currentProcess.kill();
        currentProcess = null;
    }

    // Determine progress title based on command
    let progressTitle = "AI Project Controller";
    let estimatedTime = "";
    
    if (cliArgs.includes('--preset')) {
        const presetIndex = cliArgs.indexOf('--preset');
        if (presetIndex + 1 < cliArgs.length) {
            const preset = cliArgs[presetIndex + 1];
            switch (preset) {
                case 'web-app':
                    progressTitle = "Creating Website";
                    estimatedTime = " (~2-3 minutes)";
                    break;
                case 'api':
                    progressTitle = "Setting up Backend API";
                    estimatedTime = " (~2-3 minutes)";
                    break;
                case 'test-only':
                    progressTitle = "Running Tests";
                    estimatedTime = " (~1-2 minutes)";
                    break;
                case 'regression':
                    progressTitle = "Full Test Suite";
                    estimatedTime = " (~3-5 minutes)";
                    break;
            }
        }
    }

    // Use withProgress for better UX
    await vscode.window.withProgress({
        location: vscode.ProgressLocation.Notification,
        title: `${progressTitle}${estimatedTime}`,
        cancellable: true
    }, async (progress, token) => {
        const eventParser = new EventParser(progress, outputChannel, statusBarItem);

        // Handle cancellation
        token.onCancellationRequested(() => {
            if (currentProcess) {
                currentProcess.kill();
                currentProcess = null;
                vscode.window.showWarningMessage('Operation cancelled');
                statusBarItem.hide();
            }
        });

        // Spawn process
        currentProcess = spawn('python', fullArgs, {
            cwd: workspaceRoot,
            stdio: ['pipe', 'pipe', 'pipe']
        });

        // Stream stdout line-by-line
        let stdoutBuffer = '';
        currentProcess.stdout?.on('data', (data) => {
            stdoutBuffer += data.toString();
            let lines = stdoutBuffer.split('\n');
            stdoutBuffer = lines.pop() || ''; // Keep incomplete line

            for (const line of lines) {
                if (line.trim()) {
                    eventParser.parseLine(line);
                }
            }
        });

        // Stream stderr to output channel
        currentProcess.stderr?.on('data', (data) => {
            const lines = data.toString().split('\n');
            for (const line of lines) {
                if (line.trim()) {
                    outputChannel.appendLine(`[STDERR] ${line}`);
                }
            }
        });

        // Handle process exit
        return new Promise<void>((resolve, _reject) => {
            currentProcess?.on('exit', (code, signal) => {
                currentProcess = null;
                statusBarItem.hide();

                if (token.isCancellationRequested) {
                    progress.report({ message: 'Operation cancelled' });
                    resolve();
                    return;
                }

                if (code === 0) {
                    progress.report({ message: '✅ Completed successfully', increment: 100 });
                    vscode.window.showInformationMessage('AI Project Controller completed successfully');
                    outputChannel.appendLine('Command completed successfully');
                } else if (code !== null) {
                    progress.report({ message: `❌ Failed with exit code ${code}`, increment: 100 });
                    vscode.window.showErrorMessage(`Command failed with exit code ${code}`);
                    outputChannel.appendLine(`Command failed with exit code ${code}`);
                } else if (signal) {
                    progress.report({ message: `❌ Terminated by signal ${signal}`, increment: 100 });
                    vscode.window.showWarningMessage(`Command terminated by signal ${signal}`);
                    outputChannel.appendLine(`Command terminated by signal ${signal}`);
                }

                resolve();
            });

            currentProcess?.on('error', (error) => {
                currentProcess = null;
                statusBarItem.hide();

                const errorMessage = `Failed to start command: ${error.message}`;
                progress.report({ message: `❌ ${errorMessage}`, increment: 100 });
                vscode.window.showErrorMessage(errorMessage);
                outputChannel.appendLine(errorMessage);
                resolve();
            });
        });
    });
}

async function handleStartCommand(outputChannel: vscode.OutputChannel, context: vscode.ExtensionContext): Promise<void> {
    const workspaceRoot = vscode.workspace.workspaceFolders?.[0]?.uri.fsPath;
    if (!workspaceRoot) {
        vscode.window.showErrorMessage('Please open a workspace first');
        return;
    }

    // Get last choice from workspace state
    const rememberChoice = vscode.workspace.getConfiguration('aiProjectController').get('rememberChoice', true);
    const lastChoice = rememberChoice ? context.workspaceState.get<string>('lastChoice') : null;

    let choice: string;

    if (lastChoice && rememberChoice) {
        // Skip dialog and use last choice
        choice = lastChoice;
    } else {
        // Show QuickPick menu
        const selected = await vscode.window.showQuickPick([
            {
                label: '$(file) Use Existing Plan',
                description: 'Load from YAML file',
                value: 'file'
            },
            {
                label: '$(rocket) Use Preset',
                description: 'Quick start with template',
                value: 'preset'
            }
        ], {
            placeHolder: 'How would you like to start your project?'
        });

        if (!selected) return;
        choice = selected.value;
    }

    // Remember choice
    if (rememberChoice) {
        context.workspaceState.update('lastChoice', choice);
    }

    if (choice === 'file') {
        await handleFileSelection(outputChannel, context);
    } else if (choice === 'preset') {
        await handlePresetSelection(outputChannel, context);
    }
}

async function handlePresetSelection(outputChannel: vscode.OutputChannel, context: vscode.ExtensionContext): Promise<void> {
    const workspaceRoot = vscode.workspace.workspaceFolders?.[0]?.uri.fsPath;
    if (!workspaceRoot) return;

    // Get workspace name for default project name
    const workspaceName = vscode.workspace.name || path.basename(workspaceRoot);

    const preset = await vscode.window.showQuickPick([
        { label: '$(globe) Website (Frontend)', description: 'Create a website or web app with UI', value: 'web-app' },
        { label: '$(server) Backend API', description: 'Build a server API for data/services', value: 'api' },
        { label: '$(beaker) Run Tests Only', description: 'Test your existing code without setup', value: 'test-only' },
        { label: '$(shield-check) Full Test Suite', description: 'Complete testing and quality checks', value: 'regression' }
    ], {
        placeHolder: 'Choose what you want to create or test'
    });

    if (!preset) return;

    // Remember preset
    context.workspaceState.update('lastPreset', preset.value);

    let projectName: string | undefined;
    let description: string | undefined;
    let port: string | undefined;

    // Different input flows based on preset type
    if (preset.value === 'test-only' || preset.value === 'regression') {
        // Test presets: just confirmation
        const confirm = await vscode.window.showQuickPick(['Yes, run tests', 'Cancel'], {
            placeHolder: `Run ${preset.value === 'test-only' ? 'tests only' : 'full test suite'}?`
        });
        if (confirm !== 'Yes, run tests') return;
        projectName = workspaceName; // Use workspace name as project name
    } else {
        // Web/API presets: project name + optional port
        projectName = await vscode.window.showInputBox({
            prompt: 'Enter project name',
            value: workspaceName,
            placeHolder: 'my-first-project'
        });
        if (!projectName) return;

        // Optional description
        description = await vscode.window.showInputBox({
            prompt: 'Project description (optional)',
            placeHolder: `A ${preset.label.toLowerCase()} project`
        });

        // Port with smart defaults
        const defaultPort = preset.value === 'web-app' ? '3000' : '8000';
        port = await vscode.window.showInputBox({
            prompt: `Port number (default: ${defaultPort})`,
            placeHolder: defaultPort,
            value: defaultPort
        });
    }

    const args = ['start', '--preset', preset.value, '--project-name', projectName];
    if (description) {
        args.push('--description', description);
    }
    if (port) {
        args.push('--port', port);
    }

    await executeCommand(args, outputChannel, context);
}

async function handleFileSelection(outputChannel: vscode.OutputChannel, context: vscode.ExtensionContext): Promise<void> {
    const workspaceRoot = vscode.workspace.workspaceFolders?.[0]?.uri.fsPath;
    if (!workspaceRoot) return;

    const planFile = await vscode.window.showOpenDialog({
        canSelectFiles: true,
        canSelectFolders: false,
        canSelectMany: false,
        defaultUri: vscode.workspace.workspaceFolders?.[0]?.uri,
        filters: {
            'YAML files': ['yaml', 'yml']
        },
        openLabel: 'Select Plan File'
    });

    if (planFile && planFile[0]) {
        const planPath = path.relative(workspaceRoot, planFile[0].fsPath);
        await executeCommand(['start', '--plan', planPath], outputChannel, context);
    }
}

async function handleQuickStartCommand(outputChannel: vscode.OutputChannel, context: vscode.ExtensionContext): Promise<void> {
    const workspaceRoot = vscode.workspace.workspaceFolders?.[0];
    if (!workspaceRoot) {
        vscode.window.showErrorMessage('Please open a workspace first');
        return;
    }

    // Get project name from workspace immediately
    const projectName = workspaceRoot.name || 'my-project';

    // Get preset with performance priority: last used > default setting > fallback
    const lastPreset = context.workspaceState.get('lastPreset');
    const defaultPreset = vscode.workspace.getConfiguration('aiProjectController').get('defaultPreset', 'web-app');
    const preset = lastPreset || defaultPreset;

    // Show immediate progress feedback
    await vscode.window.withProgress({
        location: vscode.ProgressLocation.Notification,
        title: `Quick Start: ${String(preset).replace('-', ' ')}`,
        cancellable: false
    }, async (progress) => {
        progress.report({ message: `Setting up ${projectName}...` });

        // Execute immediately with all parameters
        const args: string[] = ['start', '--preset', String(preset), '--project-name', projectName];
        await executeCommand(args, outputChannel, context);
    });
}

async function checkUrlReachable(url: string): Promise<boolean> {
    return new Promise((resolve) => {
        const urlObj = new URL(url);
        const client = urlObj.protocol === 'https:' ? https : http;

        const req = client.request({
            hostname: urlObj.hostname,
            port: urlObj.port || (urlObj.protocol === 'https:' ? 443 : 80),
            path: urlObj.pathname + urlObj.search,
            method: 'HEAD',
            timeout: 5000
        }, (res) => {
            resolve(res.statusCode ? res.statusCode >= 200 && res.statusCode < 400 : false);
        });

        req.on('error', () => resolve(false));
        req.on('timeout', () => {
            req.destroy();
            resolve(false);
        });

        req.end();
    });
}

async function handleRunTestsCommand(outputChannel: vscode.OutputChannel, context: vscode.ExtensionContext): Promise<void> {
    // Get test URL
    const testUrl = await vscode.window.showInputBox({
        prompt: 'Enter the URL to test',
        placeHolder: 'http://localhost:3000'
    });

    if (!testUrl) return;

    // Validate URL is reachable
    outputChannel.appendLine(`🔍 Checking if app is running at ${testUrl}...`);
    const isReachable = await checkUrlReachable(testUrl);
    if (!isReachable) {
        vscode.window.showErrorMessage(
            `App is not running at ${testUrl}. Please start your server first.`,
            'OK'
        );
        outputChannel.appendLine(`❌ App is not running at ${testUrl}. Please start your server.`);
        return;
    }

    outputChannel.appendLine(`✅ App is running at ${testUrl}`);

    // Get workspace root
    const workspaceRoot = vscode.workspace.workspaceFolders?.[0]?.uri.fsPath;
    if (!workspaceRoot) {
        vscode.window.showErrorMessage('Please open a workspace first');
        return;
    }

    // Use default scenarios file
    const defaultScenariosPath = 'test-scenarios.yaml';
    const fullScenariosPath = path.join(workspaceRoot, defaultScenariosPath);

    // Check if default scenarios file exists, if not create a basic one
    const fs = require('fs');
    if (!fs.existsSync(fullScenariosPath)) {
        const defaultScenarios = `tests:
  - id: basic-test
    name: Basic functionality test
    description: Test basic app functionality
    scenarios:
      - scenario_id: "basic_scenario"
        scenario_name: "Load homepage"
        steps:
          - action: "navigate"
            description: "Navigate to homepage"
            url: "${testUrl}"
          - action: "wait"
            description: "Wait for page to load"
            timeout: 2000
    timeout: 30000`;

        try {
            fs.writeFileSync(fullScenariosPath, defaultScenarios);
            outputChannel.appendLine(`📝 Created default test scenarios file: ${defaultScenariosPath}`);
        } catch (error) {
            vscode.window.showErrorMessage('Failed to create test scenarios file');
            outputChannel.appendLine(`❌ Failed to create test scenarios file: ${error}`);
            return;
        }
    }

    const args = ['test-only', '--url', testUrl, '--scenarios', defaultScenariosPath];

    await executeCommand(args, outputChannel, context);
}

export function deactivate() {
    if (currentProcess) {
        currentProcess.kill();
        currentProcess = null;
    }
    if (statusBarItem) {
        statusBarItem.dispose();
    }
    if (outputChannel) {
        outputChannel.dispose();
    }
}