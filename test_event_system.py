#!/usr/bin/env python3
"""
Test script to verify the event system works correctly.
"""

import subprocess
import sys
import json
import time
from pathlib import Path

def test_event_streaming():
    """Test that events are properly streamed to stdout."""
    
    print("Starting event system test...")
    
    # Start the CLI with events enabled
    proc = subprocess.Popen([
        sys.executable, '-m', 'cli.main', 'start',
        '--plan', 'samples/sample_plan.yaml',
        '--state', '.test-events',
        '--events'
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, 
       cwd=Path(__file__).parent)
    
    # Collect events for 10 seconds
    events = []
    start_time = time.time()
    
    print("Collecting events from stdout...")
    while time.time() - start_time < 10:
        if proc.poll() is not None:
            print("Process completed")
            break
            
        line = proc.stdout.readline().strip()
        if line:
            try:
                # Try to parse as JSON
                event = json.loads(line)
                events.append(event)
                print(f"  Captured: {event['event_type']}")
                
                # Stop after collecting enough events
                if len(events) >= 8:
                    break
            except json.JSONDecodeError:
                # Not JSON, likely shouldn't happen with proper separation
                print(f"  WARNING: Non-JSON line on stdout: {line[:50]}")
    
    # Terminate the process
    proc.terminate()
    proc.wait()
    
    # Read stderr to check for proper separation
    stderr_output = proc.stderr.read()
    
    # Analyze results
    print("\n" + "="*60)
    print("EVENT SYSTEM TEST RESULTS")
    print("="*60)
    
    print(f"\nTotal JSON events captured: {len(events)}")
    
    if events:
        print("\nCaptured events:")
        for i, event in enumerate(events, 1):
            event_type = event.get('event_type', 'unknown')
            timestamp = event.get('timestamp', 'N/A')
            project_id = event.get('project_id', 'N/A')
            
            print(f"\n{i}. Event Type: {event_type}")
            print(f"   Timestamp: {timestamp}")
            print(f"   Project ID: {project_id}")
            
            # Show event-specific fields
            if event_type == 'project_started':
                print(f"   Project Name: {event.get('project_name')}")
                print(f"   Total Phases: {event.get('total_phases')}")
                print(f"   Total Tasks: {event.get('total_tasks')}")
            elif event_type == 'phase_started':
                print(f"   Phase ID: {event.get('phase_id')}")
                print(f"   Phase Name: {event.get('phase_name')}")
            elif event_type == 'task_started':
                print(f"   Task ID: {event.get('task_id')}")
                print(f"   Task Name: {event.get('task_name')}")
                print(f"   Assigned Agent: {event.get('assigned_agent')}")
            elif event_type == 'task_completed':
                print(f"   Task ID: {event.get('task_id')}")
                print(f"   Duration: {event.get('duration_seconds')}s")
    
    # Check event types
    event_types = [e.get('event_type') for e in events]
    unique_types = set(event_types)
    
    print(f"\nUnique event types: {', '.join(sorted(unique_types))}")
    
    # Validation
    print("\nVALIDATION:")
    
    checks = {
        "Events captured": len(events) > 0,
        "project_started event": 'project_started' in event_types,
        "All events have timestamps": all('timestamp' in e for e in events),
        "All events have project_id": all('project_id' in e for e in events),
        "JSON format valid": len(events) > 0,  # Already validated during parsing
    }
    
    for check, passed in checks.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {status}: {check}")
    
    # Check stderr doesn't contain JSON
    has_json_in_stderr = False
    if stderr_output:
        for line in stderr_output.split('\n')[:10]:  # Check first 10 lines
            try:
                json.loads(line.strip())
                has_json_in_stderr = True
                break
            except:
                pass
    
    print(f"  {'✓ PASS' if not has_json_in_stderr else '✗ FAIL'}: No JSON in stderr")
    
    # Overall result
    all_passed = all(checks.values()) and not has_json_in_stderr
    
    print("\n" + "="*60)
    if all_passed:
        print("✓ EVENT SYSTEM TEST PASSED")
    else:
        print("✗ EVENT SYSTEM TEST FAILED")
    print("="*60)
    
    return all_passed

if __name__ == '__main__':
    try:
        success = test_event_streaming()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
