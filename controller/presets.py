import os
import yaml
from typing import Dict, List, Any
from pathlib import Path

class PresetManager:
    """Manages AI project controller presets."""

    def __init__(self, presets_dir: str = None):
        if presets_dir is None:
            # Default to controller/presets relative to this file
            current_dir = Path(__file__).parent
            self.presets_dir = current_dir / "presets"
        else:
            self.presets_dir = Path(presets_dir)

        self._presets_cache: Dict[str, Dict[str, Any]] = {}

    def list_presets(self) -> List[str]:
        """List all available preset names."""
        if not self.presets_dir.exists():
            return []

        preset_files = self.presets_dir.glob("*.yaml")
        return sorted([f.stem for f in preset_files])

    def get_preset(self, name: str) -> Dict[str, Any]:
        """Get a preset by name."""
        if name in self._presets_cache:
            return self._presets_cache[name]

        preset_file = self.presets_dir / f"{name}.yaml"
        if not preset_file.exists():
            raise ValueError(f"Preset '{name}' not found")

        with open(preset_file, 'r', encoding='utf-8') as f:
            preset = yaml.safe_load(f)

        self._presets_cache[name] = preset
        return preset

    def get_required_inputs(self, preset_name: str) -> List[str]:
        """Get the required input variables for a preset."""
        preset = self.get_preset(preset_name)
        return preset.get('required_inputs', [])

    def get_optional_inputs(self, preset_name: str) -> List[str]:
        """Get the optional input variables for a preset."""
        preset = self.get_preset(preset_name)
        return preset.get('optional_inputs', [])

    def generate_plan(self, preset_name: str, variables: Dict[str, Any]) -> 'ProjectPlan':
        """Generate a complete project plan from a preset with variables."""
        preset = self.get_preset(preset_name)

        # Deep copy the preset
        import copy
        plan_dict = copy.deepcopy(preset)

        # Remove preset metadata that's not part of the plan
        for key in ['display_description', 'default_agents', 'required_inputs', 'optional_inputs']:
            plan_dict.pop(key, None)

        # Apply defaults from preset
        defaults = {}
        if 'default_agents' in preset:
            defaults.update(preset['default_agents'])
        if 'config' in preset:
            defaults.update(preset['config'])

        # Merge variables: defaults <- preset values <- user variables
        all_variables = dict(defaults)
        all_variables.update(variables)  # User variables override defaults

        # Add preset data for nested access (but don't override user variables)
        for key, value in preset.items():
            if key not in all_variables:
                all_variables[key] = value

        # Replace placeholders in the plan
        plan_dict = self._replace_placeholders(plan_dict, all_variables)

        # Create and return ProjectPlan instance
        from .schema import ProjectPlan
        return ProjectPlan(**plan_dict)

    def validate_preset(self, preset_name: str) -> bool:
        """Validate that a preset is well-formed."""
        try:
            preset = self.get_preset(preset_name)

            # Check required fields
            required_fields = ['project', 'phases', 'default_agents', 'required_inputs']
            for field in required_fields:
                if field not in preset:
                    return False

            # Check project has name and description
            if 'name' not in preset['project'] or 'description' not in preset['project']:
                return False

            # Check phases have required fields
            for phase in preset['phases']:
                if not all(key in phase for key in ['id', 'name', 'tasks']):
                    return False

                for task in phase['tasks']:
                    if not all(key in task for key in ['id', 'name', 'assigned_agent']):
                        return False

            return True

        except Exception:
            return False

    def _replace_placeholders(self, obj: Any, variables: Dict[str, Any]) -> Any:
        """Recursively replace {{variable}} placeholders in the object."""
        if isinstance(obj, dict):
            return {key: self._replace_placeholders(value, variables) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._replace_placeholders(item, variables) for item in obj]
        elif isinstance(obj, str):
            # Handle placeholders like {{variable}} and {{variable|default}}
            import re
            
            # Process the string multiple times to handle nested replacements and defaults
            result = obj
            max_iterations = 10  # Prevent infinite loops
            for _ in range(max_iterations):
                original = result
                def replace_match(match):
                    var_expr = match.group(1)
                    if '|' in var_expr:
                        # Handle defaults like {{variable|default}}
                        var_name, default = var_expr.split('|', 1)
                        if '.' in var_name:
                            # Handle nested access like default_agents.simple
                            parts = var_name.split('.')
                            current = variables
                            try:
                                for part in parts:
                                    current = current[part]
                                return str(current)
                            except (KeyError, TypeError):
                                # If nested access fails, use the default (already processed)
                                return default
                        else:
                            # Simple variable with default
                            value = variables.get(var_name)
                            if value is not None:
                                return str(value)
                            else:
                                # Use the default (already processed in previous iterations)
                                return default
                    else:
                        # Simple variable replacement or nested access
                        if '.' in var_expr:
                            # Handle nested access like default_agents.simple
                            parts = var_expr.split('.')
                            current = variables
                            try:
                                for part in parts:
                                    current = current[part]
                                return str(current)
                            except (KeyError, TypeError):
                                # If nested access fails, return the original placeholder
                                return match.group(0)
                        else:
                            # Simple variable replacement
                            value = variables.get(var_expr)
                            if value is not None:
                                return str(value)
                            else:
                                return match.group(0)
                
                result = re.sub(r'\{\{([^}]+)\}\}', replace_match, result)
                if result == original:
                    break  # No more replacements
            
            return result
        else:
            return obj