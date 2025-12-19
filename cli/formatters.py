"""
Output formatting utilities for the CLI dashboard using Rich.
"""

import os
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional

from rich.console import Console, Group
from rich.panel import Panel
from rich.progress import Progress, BarColumn, TextColumn, TaskID
from rich.table import Table
from rich.text import Text
from rich.live import Live
from rich.columns import Columns
from rich.tree import Tree

from .utils import print_success, print_error, print_warning, print_info


class StatusFormatter:
    """Format project status for display using Rich."""

    def __init__(self, width: int = 80):
        self.width = width
        self.console = Console()
        self.colors = {
            'DONE': 'green',
            'IN_PROGRESS': 'blue',
            'PENDING': 'dim white',
            'ERROR': 'red',
            'FAILED': 'red',
            'PASSED': 'green',
            'SKIPPED': 'yellow',
            'RUNNING': 'blue',
        }

    def format_header(self, project_name: str, status: str, started_at: Optional[str] = None) -> Panel:
        """Format the project header."""
        header_text = f"Project: {project_name}\nStatus: {status}"

        if started_at:
            try:
                started = datetime.fromisoformat(started_at.replace('Z', '+00:00'))
                duration = datetime.now() - started
                duration_str = self._format_duration(duration)
                header_text += f"\nDuration: {duration_str}"
            except:
                pass

        color = self.colors.get(status, 'white')
        return Panel(header_text, title="Project Status", border_style=color)

    def format_phase(self, phase: Dict[str, Any], phase_index: int, is_current: bool = False) -> str:
        """Format a phase with progress bar."""
        phase_id = phase.get('id', 'unknown')
        phase_name = phase.get('name', 'Unknown Phase')
        phase_status = phase.get('status', 'PENDING')

        # Calculate progress
        tasks = phase.get('tasks', [])
        if tasks:
            completed_tasks = sum(1 for task in tasks.values() if task.get('status') == 'DONE')
            total_tasks = len(tasks)
            progress_pct = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
        else:
            progress_pct = 100 if phase_status == 'DONE' else 0
            total_tasks = 0
            completed_tasks = 0

        # Status indicator
        status_icon = self._get_status_icon(phase_status)

        # Color
        color = self.colors.get(phase_status, 'white')

        # Progress bar using Rich
        progress = Progress(
            TextColumn(f"Phase {phase_index}: {phase_name}"),
            BarColumn(bar_width=20),
            TextColumn(f"{completed_tasks}/{total_tasks} ({progress_pct:.0f}%) {status_icon}"),
            console=self.console
        )

        task_id = progress.add_task("", total=total_tasks, completed=completed_tasks)

        # Format line
        prefix = "▶ " if is_current else "  "

        return f"{prefix}{phase_name} [{status_icon}] {progress_pct:.0f}%"

    def format_task(self, task: Dict[str, Any], is_last: bool = False) -> str:
        """Format a task line."""
        task_id = task.get('id', 'unknown')
        task_name = task.get('name', 'Unknown Task')
        task_status = task.get('status', 'PENDING')

        # Status indicator
        status_icon = self._get_status_icon(task_status)

        # Tree character
        tree_char = "└─" if is_last else "├─"

        line = f"  {tree_char} {task_id}: {task_name} [{status_icon}]"
        return line

    def format_test(self, test: Dict[str, Any], is_last: bool = False) -> str:
        """Format a test line."""
        test_id = test.get('id', 'unknown')
        test_name = test.get('name', 'Unknown Test')
        test_status = test.get('status', 'PENDING')

        # Status indicator
        status_icon = self._get_status_icon(test_status)

        # Tree character
        tree_char = "└─" if is_last else "├─"

        line = f"  {tree_char} {test_id}: {test_name} [{status_icon}]"
        return line

    def format_summary(self, total_tasks: int, completed_tasks: int,
                       total_tests: int, passed_tests: int) -> Panel:
        """Format summary statistics."""
        task_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
        test_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0

        summary_text = f"Tasks: {completed_tasks}/{total_tasks} ({task_rate:.1f}%)"
        if total_tests > 0:
            summary_text += f"\nTests: {passed_tests}/{total_tests} ({test_rate:.1f}%)"

        return Panel(summary_text, title="Summary", border_style="blue")

    def _get_status_icon(self, status: str) -> str:
        """Get status icon."""
        icons = {
            'DONE': '✓',
            'PASSED': '✓',
            'IN_PROGRESS': '⏳',
            'RUNNING': '⏳',
            'PENDING': '⏸',
            'ERROR': '✗',
            'FAILED': '✗',
            'SKIPPED': '⊘'
        }
        return icons.get(status, '?')

    def _format_duration(self, duration: timedelta) -> str:
        """Format duration as string."""
        total_seconds = int(duration.total_seconds())
        hours, remainder = divmod(total_seconds, 3600)
        minutes, seconds = divmod(remainder, 60)

        if hours > 0:
            return f"{hours}h {minutes}m"
        elif minutes > 0:
            return f"{minutes}m {seconds}s"
        else:
            return f"{seconds}s"


class LiveDashboard:
    """Live dashboard for monitoring project execution using Rich."""

    def __init__(self, state_path: str, interval: int = 2):
        self.state_path = state_path
        self.interval = interval
        self.formatter = StatusFormatter()
        self.console = Console()

    def watch(self):
        """Watch project status and update display."""
        try:
            with Live(console=self.console, refresh_per_second=1) as live:
                while True:
                    content = self._get_dashboard_content()
                    live.update(content)
                    time.sleep(self.interval)

        except KeyboardInterrupt:
            self.console.print("\n[bold green]Stopped watching project status.[/bold green]")
        except Exception as e:
            self.console.print(f"[bold red]Error watching status: {e}[/bold red]")

    def show_once(self, detailed: bool = False):
        """Show dashboard once."""
        content = self._get_dashboard_content(detailed)
        self.console.print(content)

    def _get_dashboard_content(self, detailed: bool = False):
        """Get current dashboard content."""
        try:
            # Load state
            import json
            with open(self.state_path, 'r') as f:
                state_data = json.load(f)

            # Extract data
            project_name = state_data.get('project_id', 'Unknown Project')
            status = state_data.get('status', 'UNKNOWN')
            started_at = state_data.get('started_at')
            phases = state_data.get('phases', {})

            # Build content
            layout = []

            # Header
            header_panel = self.formatter.format_header(project_name, status, started_at)
            layout.append(header_panel)
            layout.append("")  # spacing

            # Calculate current phase
            current_phase_id = None
            for phase_id, phase_data in phases.items():
                if phase_data.get('status') == 'IN_PROGRESS':
                    current_phase_id = phase_id
                    break

            # Phases
            for i, (phase_id, phase_data) in enumerate(phases.items(), 1):
                is_current = (phase_id == current_phase_id)
                phase_text = self.formatter.format_phase(phase_data, i, is_current)
                layout.append(phase_text)

                if detailed or is_current:
                    # Show tasks
                    tasks = phase_data.get('tasks', {})
                    for j, (task_id, task_data) in enumerate(tasks.items()):
                        is_last_task = (j == len(tasks) - 1 and not phase_data.get('tests', {}))
                        task_text = self.formatter.format_task(task_data, is_last_task)
                        layout.append(f"  {task_text}")

                    # Show tests
                    tests = phase_data.get('tests', {})
                    for j, (test_id, test_data) in enumerate(tests.items()):
                        is_last = (j == len(tests) - 1)
                        test_text = self.formatter.format_test(test_data, is_last)
                        layout.append(f"  {test_text}")

                layout.append("")  # spacing between phases

            # Summary
            total_tasks = sum(len(phase.get('tasks', {})) for phase in phases.values())
            completed_tasks = sum(
                len([t for t in phase.get('tasks', {}).values() if t.get('status') == 'DONE'])
                for phase in phases.values()
            )

            total_tests = sum(len(phase.get('tests', {})) for phase in phases.values())
            passed_tests = sum(
                len([t for t in phase.get('tests', {}).values() if t.get('status') == 'PASSED'])
                for phase in phases.values()
            )

            summary_panel = self.formatter.format_summary(total_tasks, completed_tasks, total_tests, passed_tests)
            layout.append(summary_panel)

            return Group(*layout)

        except FileNotFoundError:
            return "[bold red]No project state found. Use 'start' command to begin execution.[/bold red]"
        except Exception as e:
            return f"[bold red]Error loading status: {e}[/bold red]"