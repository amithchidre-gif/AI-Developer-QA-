export interface Preset {
    name: string;
    description: string;
    phases: Phase[];
    default_agents: { [complexity: string]: string };
    required_inputs: string[];
    optional_inputs: string[];
}

export interface Phase {
    id: string;
    name: string;
    description?: string;
    depends_on: string[];
    completion_criteria: string;
    tasks: Task[];
}

export interface Task {
    id: string;
    name: string;
    description?: string;
    assigned_agent: string;
    assigned_model?: string;
    depends_on: string[];
    acceptance_criteria?: string[];
    files_to_create?: string[];
    commands?: string[];
}

export interface PresetManager {
    listPresets(): Promise<string[]>;
    getPreset(name: string): Promise<Preset>;
    generatePlan(presetName: string, variables: { [key: string]: any }): Promise<any>;
    validatePreset(presetName: string): Promise<boolean>;
}