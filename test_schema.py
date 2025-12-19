#!/usr/bin/env python3

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from controller.schema import ProjectPlan

def test_load_and_validate():
    # Test valid YAML
    yaml_path = os.path.join(os.path.dirname(__file__), 'samples', 'sample_plan.yaml')
    try:
        plan = ProjectPlan.from_yaml(yaml_path)
        print("Valid YAML loaded successfully!")
        print(f"Project Name: {plan.project.name}")
        print(f"Number of phases: {len(plan.phases)}")
        print(f"First phase tasks: {len(plan.phases[0].tasks)}")

        # Test validate_plan method
        is_valid = plan.validate_plan()
        print(f"Plan validation: {'Passed' if is_valid else 'Failed'}")

    except Exception as e:
        print(f"Error loading valid YAML: {e}")
        return False

    # Test invalid YAML
    invalid_yaml_path = os.path.join(os.path.dirname(__file__), 'samples', 'invalid_plan.yaml')
    try:
        invalid_plan = ProjectPlan.from_yaml(invalid_yaml_path)
        print("ERROR: Invalid YAML should have failed!")
        return False
    except Exception as e:
        print(f"Invalid YAML correctly rejected with error: {e}")

    return True

if __name__ == "__main__":
    success = test_load_and_validate()
    sys.exit(0 if success else 1)