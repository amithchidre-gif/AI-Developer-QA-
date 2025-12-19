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
        return [f.stem for f in preset_files]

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

    def generate_plan(self, preset_name: str, variables: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a complete project plan from a preset with variables."""
        preset = self.get_preset(preset_name)

        # Deep copy the preset
        import copy
        plan = copy.deepcopy(preset)

        # Create variables dict with user inputs plus preset data for nested access
        all_variables = dict(variables)
        all_variables.update(preset)  # Add preset data like default_agents

        # Replace placeholders in the plan
        plan = self._replace_placeholders(plan, all_variables)

        return plan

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
            # Handle placeholders like {{variable}} and {{dict.key}}
            import re
            def replace_match(match):
                var_expr = match.group(1)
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
                    return str(variables.get(var_expr, match.group(0)))
            
            return re.sub(r'\{\{([^}]+)\}\}', replace_match, obj)
        else:
            return obj