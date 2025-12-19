#!/usr/bin/env python3
"""
Test script to verify wizard integration.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_wizard_integration():
    """Test that wizard is properly integrated."""
    try:
        # Test import
        from cli.init_wizard import ProjectWizard
        print("OK: Wizard imports successfully")

        # Test template loading
        wizard = ProjectWizard()
        templates = list(wizard.templates.keys())
        print(f"OK: Templates loaded: {templates}")

        # Test CLI integration by checking file content
        import cli.commands.init_project as init_mod
        with open(init_mod.__file__, 'r') as f:
            source = f.read()
        if 'run_wizard' in source:
            print("OK: Wizard integrated into CLI command")
        else:
            print("ERROR: Wizard not integrated into CLI")
            return False

        # Test that CLI can import wizard
        from cli.main import cli
        print("OK: CLI imports wizard successfully")

        print("\nWizard integration test PASSED")
        return True

    except Exception as e:
        print(f"ERROR: Wizard integration test FAILED: {e}")
        return False

if __name__ == "__main__":
    success = test_wizard_integration()
    sys.exit(0 if success else 1)