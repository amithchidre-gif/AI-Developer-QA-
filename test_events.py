#!/usr/bin/env python3
"""Test script to verify event-based JSON output from CLI."""

import subprocess
import sys
import json
import time

def test_event_output():
    """Test that the CLI emits JSON events to stdout."""
    print("Starting event output test...")
    
    # Start the process
    proc = subprocess.Popen([
        sys.executable, '-m', 'cli.main', 'start',
        '--plan', 'samples/sample_plan.yaml',
        '--state', '.test-events',
        '--events'
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd='.')

    # Collect events
    events = []
    start_time = time.time()
    while time.time() - start_time < 15:  # 15 second timeout
        if proc.poll() is not None:
            # Process finished, read remaining output
            remaining = proc.stdout.read()
            for line in remaining.strip().split('\n'):
                if line:
                    try:
                        event = json.loads(line)
                        events.append(event)
                    except json.JSONDecodeError:
                        pass
            break
        
        line = proc.stdout.readline().strip()
        if line:
            try:
                event = json.loads(line)
                events.append(event)
                print(f"  Event: {event.get('event_type', 'unknown')}")
            except json.JSONDecodeError:
                # Not JSON, likely log output leaking to stdout
                print(f"  (non-JSON): {line[:50]}...")
    
    # Terminate if still running
    if proc.poll() is None:
        proc.terminate()
        proc.wait()

    # Report results
    print(f"\n=== TEST RESULTS ===")
    print(f"Total JSON events captured: {len(events)}")
    
    # Check for expected event types
    event_types = [e.get('event_type') for e in events]
    expected_types = ['project_started', 'phase_started', 'task_started', 'task_completed', 'phase_completed']
    
    print(f"\nEvent types found: {set(event_types)}")
    
    for expected in expected_types:
        if expected in event_types:
            print(f"  ✓ {expected}")
        else:
            print(f"  ✗ {expected} (missing)")
    
    # Show sample events
    if events:
        print(f"\n=== SAMPLE EVENTS ===")
        for event in events[:3]:
            print(json.dumps(event, indent=2))
    
    return len(events) > 0

if __name__ == '__main__':
    success = test_event_output()
    sys.exit(0 if success else 1)
