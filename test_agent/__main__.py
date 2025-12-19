#!/usr/bin/env python3
"""
Main entry point for the test-agent package.

Allows running the standalone test agent as a module:
python -m test-agent.standalone
"""

from .cli import main

if __name__ == "__main__":
    exit(main())