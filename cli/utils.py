"""
CLI utilities for the AI Project Controller.
"""

import logging
import sys
from pathlib import Path
from typing import Optional, Any, Union, Dict
from functools import wraps

import click
from colorama import Fore, Back, Style
from tqdm import tqdm
import time

from controller.main import ProjectController


# Colored output functions
def success(text: str) -> str:
    """Return text with green color for success."""
    return f"{Fore.GREEN}{text}{Style.RESET_ALL}"


def error(text: str) -> str:
    """Return text with red color for errors."""
    return f"{Fore.RED}{text}{Style.RESET_ALL}"


def warning(text: str) -> str:
    """Return text with yellow color for warnings."""
    return f"{Fore.YELLOW}{text}{Style.RESET_ALL}"


def info(text: str) -> str:
    """Return text with blue color for info."""
    return f"{Fore.BLUE}{text}{Style.RESET_ALL}"


def bold(text: str) -> str:
    """Return bold text."""
    return f"{Style.BRIGHT}{text}{Style.RESET_ALL}"


def print_success(text: str, err: bool = False):
    """Print success message."""
    click.echo(success(text), err=err)


def print_error(text: str, err: bool = True):
    """Print error message."""
    click.echo(error(text), err=err)


def print_warning(text: str, err: bool = True):
    """Print warning message."""
    click.echo(warning(text), err=err)


def print_info(text: str, err: bool = False):
    """Print info message."""
    click.echo(info(text), err=err)


# Logging setup
def setup_logging(level: str = 'INFO', log_file: Optional[str] = None):
    """Setup logging configuration."""
    numeric_level = getattr(logging, level.upper(), logging.INFO)

    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Setup root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(numeric_level)

    # Remove existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    # File handler if specified
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(numeric_level)
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance."""
    return logging.getLogger(name)


# Progress indicators
class Spinner:
    """Simple spinner for long operations."""

    def __init__(self, message: str = "Working..."):
        self.message = message
        self.spinner_chars = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
        self.stop_spinner = False

    def spin(self):
        """Run the spinner."""
        i = 0
        while not self.stop_spinner:
            char = self.spinner_chars[i % len(self.spinner_chars)]
            click.echo(f'\r{char} {self.message}', nl=False, err=True)
            time.sleep(0.1)
            i += 1
        click.echo('', err=True)  # New line

    def stop(self):
        """Stop the spinner."""
        self.stop_spinner = True


def with_spinner(message: str = "Working..."):
    """Decorator to show spinner during function execution."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            spinner = Spinner(message)
            import threading
            spinner_thread = threading.Thread(target=spinner.spin, daemon=True)
            spinner_thread.start()

            try:
                result = func(*args, **kwargs)
                spinner.stop()
                return result
            except Exception as e:
                spinner.stop()
                raise e
        return wrapper
    return decorator


def progress_bar(iterable, desc: str = "Progress", unit: str = "it"):
    """Create a progress bar for iterations."""
    return tqdm(iterable, desc=desc, unit=unit, colour='green')


# Interactive prompts
def confirm_action(message: str, default: bool = False) -> bool:
    """Ask user to confirm an action."""
    return click.confirm(message, default=default)


def prompt_input(message: str, default: str = "", required: bool = False) -> str:
    """Prompt user for input."""
    while True:
        value = click.prompt(message, default=default)
        if value or not required:
            return value
        print_error("This field is required.")


def select_option(message: str, options: list, default: Optional[str] = None) -> str:
    """Let user select from options."""
    if default and default in options:
        default_idx = options.index(default)
    else:
        default_idx = None

    click.echo(message)
    for i, option in enumerate(options, 1):
        click.echo(f"  {i}. {option}")

    while True:
        try:
            choice = click.prompt("Select option", type=int, default=default_idx + 1 if default_idx is not None else None)
            if 1 <= choice <= len(options):
                return options[choice - 1]
            else:
                print_error(f"Please select a number between 1 and {len(options)}")
        except (ValueError, TypeError):
            print_error("Please enter a valid number")


# Project controller utilities
def load_controller(plan_path_or_dict: Union[str, Dict[str, Any]], state_path: str, log_level: str = 'INFO', demo_mode: bool = True, events: bool = False) -> ProjectController:
    """Load and initialize a project controller."""
    from controller.schema import ProjectPlan
    
    if isinstance(plan_path_or_dict, str):
        # Load from file path
        plan = ProjectPlan.from_yaml(plan_path_or_dict)
    elif isinstance(plan_path_or_dict, dict):
        # Load from dict (generated from preset)
        plan = ProjectPlan.model_validate(plan_path_or_dict)
    else:
        raise ValueError("plan_path_or_dict must be either a string path or a dict")
    
    # For now, we'll still save the plan to a temporary file since ProjectController expects a path
    # TODO: Modify ProjectController to accept a ProjectPlan object directly
    import tempfile
    import os
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        plan.to_yaml(f.name)
        temp_plan_path = f.name
    
    controller = ProjectController(
        plan_path=temp_plan_path,
        state_path=state_path,
        log_level=log_level,
        demo_mode=demo_mode,
        events=events
    )
    
    # Store the temp file path for cleanup if needed
    controller._temp_plan_file = temp_plan_path
    
    return controller


def validate_plan_file(plan_path: str) -> bool:
    """Validate that plan file exists and is readable."""
    path = Path(plan_path)
    if not path.exists():
        print_error(f"Plan file not found: {plan_path}")
        return False
    if not path.is_file():
        print_error(f"Plan path is not a file: {plan_path}")
        return False
    return True


def validate_state_path(state_path: str) -> bool:
    """Validate and create state directory if needed."""
    path = Path(state_path)
    try:
        path.mkdir(parents=True, exist_ok=True)
        return True
    except Exception as e:
        print_error(f"Cannot create state directory: {e}")
        return False


# Error handling
def handle_cli_error(func):
    """Decorator to handle CLI errors gracefully."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except KeyboardInterrupt:
            print_warning("\nOperation cancelled by user")
            sys.exit(130)
        except Exception as e:
            print_error(f"Error: {e}")
            if click.get_current_context().obj.get('verbose', False):
                import traceback
                traceback.print_exc()
            sys.exit(1)
    return wrapper