import traceback
import sys
import logging

# Enable debug logging
logging.basicConfig(level=logging.DEBUG)

try:
    from cli.main import cli
    cli(['start', '--plan', 'plans/sample-todo-app.yaml'])
except KeyError as e:
    print(f"\nKeyError: {e}")
    print(f"Missing key: {e.args[0] if e.args else 'unknown'}")
    traceback.print_exc()
except Exception as e:
    print(f"\nError type: {type(e).__name__}")
    print(f"Error message: {e}")
    traceback.print_exc()
