"""
List available presets command.
"""

import click

from ..utils import print_info, print_success, handle_cli_error


@click.command()
@click.pass_context
@handle_cli_error
def list_presets(ctx):
    """
    List all available project presets.

    Shows built-in presets that can be used with the --preset flag.
    """
    from controller.presets import PresetManager

    pm = PresetManager()
    presets = pm.list_presets()

    if not presets:
        print_info("No presets available")
        return 0

    print_success("Available presets:")
    for preset_name in sorted(presets):
        try:
            preset = pm.get_preset(preset_name)
            description = preset.get('display_description', 'No description available')
            print_info(f"  {preset_name}: {description}")
        except Exception:
            print_info(f"  {preset_name}: (unable to load description)")

    return 0