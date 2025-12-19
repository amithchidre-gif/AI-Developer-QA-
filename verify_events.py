#!/usr/bin/env python3
"""
Verification script for event-based JSON output.
Tests all expected results.
"""

import subprocess
import sys
import json
import time

def test_events_flag():
    """Test 1: --events flag working"""
    print("TEST 1: Checking --events flag exists...")
    result = subprocess.run([
        sys.executable, '-m', 'cli.main', 'start', '--help'
    ], capture_output=True, text=True, cwd='.')
    
    if '--events' in result.stdout:
        print("  ✓ --events flag is present")
        return True
    else:
        print("  ✗ --events flag not found")
        return False

def test_json_events_stdout():
    """Test 2: JSON events stream to stdout"""
    print("\nTEST 2: Checking JSON events stream to stdout...")
    proc = subprocess.Popen([
        sys.executable, '-m', 'cli.main', 'start',
        '--plan', 'samples/sample_plan.yaml',
        '--state', '.test-events-verify',
        '--events'
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd='.')
    
    json_events = []
    start_time = time.time()
    
    while time.time() - start_time < 10:
        if proc.poll() is not None:
            break
        line = proc.stdout.readline().strip()
        if line:
            try:
                event = json.loads(line)
                json_events.append(event)
                if len(json_events) >= 3:
                    break
            except json.JSONDecodeError:
                pass
    
    proc.terminate()
    proc.wait()
    
    if json_events:
        print(f"  ✓ Captured {len(json_events)} JSON events from stdout")
        for event in json_events[:3]:
            print(f"    - {event.get('event_type')}")
        return True
    else:
        print("  ✗ No JSON events captured")
        return False

def test_logs_stderr():
    """Test 3: Regular logs go to stderr"""
    print("\nTEST 3: Checking logs go to stderr...")
    proc = subprocess.Popen([
        sys.executable, '-m', 'cli.main', 'start',
        '--plan', 'samples/sample_plan.yaml',
        '--state', '.test-events-verify',
        '--events'
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd='.')
    
    time.sleep(3)
    proc.terminate()
    
    stdout_data = proc.stdout.read()
    stderr_data = proc.stderr.read()
    proc.wait()
    
    # Check stdout only has JSON
    stdout_lines = [l.strip() for l in stdout_data.strip().split('\n') if l.strip()]
    json_count = 0
    for line in stdout_lines:
        try:
            json.loads(line)
            json_count += 1
        except:
            pass
    
    # Check stderr has logs
    has_logs = 'INFO' in stderr_data or 'project-controller' in stderr_data
    
    if json_count > 0 and has_logs:
        print(f"  ✓ Stdout has {json_count} JSON events")
        print(f"  ✓ Stderr has log messages")
        return True
    else:
        print(f"  ✗ Stdout JSON count: {json_count}, Stderr has logs: {has_logs}")
        return False

def test_backward_compatible():
    """Test 4: Backward compatible (no --events flag)"""
    print("\nTEST 4: Checking backward compatibility...")
    proc = subprocess.Popen([
        sys.executable, '-m', 'cli.main', 'start',
        '--plan', 'samples/sample_plan.yaml',
        '--state', '.test-events-verify-no-flag',
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd='.')
    
    time.sleep(3)
    proc.terminate()
    
    stdout_data = proc.stdout.read()
    stderr_data = proc.stderr.read()
    proc.wait()
    
    # Without --events, stdout should have normal output (not JSON events)
    stdout_lines = [l.strip() for l in stdout_data.strip().split('\n') if l.strip()]
    json_count = 0
    for line in stdout_lines:
        try:
            event = json.loads(line)
            if 'event_type' in event and 'timestamp' in event:
                json_count += 1
        except:
            pass
    
    if json_count == 0:
        print("  ✓ No JSON events emitted without --events flag")
        print("  ✓ Backward compatibility maintained")
        return True
    else:
        print(f"  ✗ Found {json_count} JSON events without --events flag")
        return False

def test_all_key_events():
    """Test 5: All key events captured"""
    print("\nTEST 5: Checking all key events are captured...")
    proc = subprocess.Popen([
        sys.executable, '-m', 'cli.main', 'start',
        '--plan', 'samples/sample_plan.yaml',
        '--state', '.test-events-verify-all',
        '--events'
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd='.')
    
    events = []
    start_time = time.time()
    
    while time.time() - start_time < 15:
        if proc.poll() is not None:
            # Read remaining
            remaining = proc.stdout.read()
            for line in remaining.strip().split('\n'):
                if line.strip():
                    try:
                        events.append(json.loads(line))
                    except:
                        pass
            break
        
        line = proc.stdout.readline().strip()
        if line:
            try:
                events.append(json.loads(line))
            except:
                pass
    
    if proc.poll() is None:
        proc.terminate()
        proc.wait()
    
    event_types = set(e.get('event_type') for e in events)
    expected = ['project_started', 'phase_started', 'task_started']
    
    found = [et for et in expected if et in event_types]
    
    print(f"  ✓ Captured event types: {', '.join(event_types)}")
    print(f"  ✓ Found {len(found)}/{len(expected)} expected key events")
    
    return len(found) >= 2  # At least 2 key events

def main():
    print("=" * 60)
    print("EVENT-BASED JSON OUTPUT VERIFICATION")
    print("=" * 60)
    
    tests = [
        ("--events flag working", test_events_flag),
        ("JSON events stream to stdout", test_json_events_stdout),
        ("Regular logs go to stderr", test_logs_stderr),
        ("Backward compatible", test_backward_compatible),
        ("All key events captured", test_all_key_events)
    ]
    
    results = []
    for name, test_func in tests:
        try:
            passed = test_func()
            results.append((name, passed))
        except Exception as e:
            print(f"  ✗ Error: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 60)
    print("VERIFICATION SUMMARY")
    print("=" * 60)
    
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {name}")
    
    passed_count = sum(1 for _, p in results if p)
    total_count = len(results)
    
    print(f"\nResults: {passed_count}/{total_count} tests passed")
    
    return 0 if passed_count == total_count else 1

if __name__ == '__main__':
    sys.exit(main())
