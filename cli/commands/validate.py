"""
Validate project plan command.
"""

import click

from ..utils import (
    print_success, print_error, print_warning, print_info,
    validate_plan_file, handle_cli_error
)


@click.command()
@click.argument('plan', required=True)
@click.option('--strict', is_flag=True, help='Strict validation - fail on warnings')
@click.pass_context
def validate(ctx, plan, strict):
    """
    Validate project plan.

    Checks the YAML structure, dependencies, and configuration.
    """
    logger = ctx.obj['logger']
    quiet = ctx.obj['quiet']
    workspace = ctx.obj['workspace']
    json_output = ctx.obj['json']

    # Resolve plan path relative to workspace
    plan = str(workspace / plan)

    # Validate file exists
    if not validate_plan_file(plan):
        return 1

    if not json_output:
        logger.info(f"Validating project plan: {plan}")

    try:
        # Load and validate plan
        from controller.schema import ProjectPlan
        from pydantic import ValidationError
        
        try:
            project_plan = ProjectPlan.from_yaml(plan)
        except ValidationError as ve:
            if json_output:
                import json
                errors = []
                for error in ve.errors():
                    loc = '.'.join(str(x) for x in error['loc'] if x != '__root__')
                    errors.append(f"{loc}: {error['msg']}")
                click.echo(json.dumps({"valid": False, "errors": errors}, indent=2))
                return 1
            else:
                raise

        # Basic validation
        errors = []
        warnings = []

        # Check required fields
        if not project_plan.project.name:
            errors.append("Project name is required")

        if not project_plan.phases:
            errors.append("At least one phase is required")

        # Validate phases
        phase_ids = set()
        for phase in project_plan.phases:
            if phase.id in phase_ids:
                errors.append(f"Duplicate phase ID: {phase.id}")
            phase_ids.add(phase.id)

            if not phase.tasks:
                warnings.append(f"Phase '{phase.id}' has no tasks")

            # Check dependencies
            for dep in phase.depends_on:
                if dep not in phase_ids:
                    errors.append(f"Phase '{phase.id}' depends on unknown phase '{dep}'")

        # Validate tasks within phases
        for phase in project_plan.phases:
            task_ids = {task.id for task in phase.tasks}
            for task in phase.tasks:
                for dep in task.depends_on:
                    if dep not in task_ids:
                        errors.append(f"Task '{task.id}' in phase '{phase.id}' depends on unknown task '{dep}'")

        # Report results
        if json_output:
            result = {
                "valid": len(errors) == 0 and (not strict or len(warnings) == 0),
                "errors": errors,
                "warnings": warnings,
                "project": {
                    "name": project_plan.project.name,
                    "phases": len(project_plan.phases),
                    "tasks": sum(len(p.tasks) for p in project_plan.phases)
                }
            }
            import json
            click.echo(json.dumps(result, indent=2))
            return 0 if result["valid"] else 1

        if not quiet:
            print_success(f"Plan loaded: {project_plan.project.name}")
            print_info(f"Phases: {len(project_plan.phases)}")
            print_info(f"Tasks: {sum(len(p.tasks) for p in project_plan.phases)}")

        if errors:
            for error in errors:
                print_error(f"ERROR: {error}")
            return 1

        if warnings and (strict or not quiet):
            for warning in warnings:
                print_warning(f"WARNING: {warning}")

        if strict and warnings:
            print_error("Strict mode: failing due to warnings")
            return 1

        print_success("Plan validation passed!")
        if not json_output:
            logger.info("Plan validation completed successfully")
        return 0

    except Exception as e:
        print_error(f"Plan validation failed: {e}")
        if not json_output:
            logger.error(f"Validation error: {e}")
        return 1