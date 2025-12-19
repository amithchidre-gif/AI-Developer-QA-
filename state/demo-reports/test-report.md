# Test Report Summary

**Test Run ID**: run-1766019275
**Generated**: 2025-12-18 06:24:35
**Status**: ❌ FAILED
**Duration**: 7.60s
**Tests**: 1 passed, 1 failed, 0 skipped

## Summary

- **Total Tests**: 2
- **Passed**: 1
- **Failed**: 1
- **Skipped**: 0
- **Success Rate**: 50.0%

## Test Results

### ✅ test-1: Homepage Navigation Test
- **Duration**: 2.50s
- **Status**: PASSED
- **Screenshots**:
  - [test-1-homepage.png](screenshots/test-1-homepage.png)
  - [test-1-title.png](screenshots/test-1-title.png)
- **Video**: [test-1-recording.mp4](videos/test-1-recording.mp4)
- **Scenarios**:
  - ✅ Navigate to homepage (1.20s)
  - ✅ Verify page title (1.30s)

### ❌ test-2: Login Form Test
- **Duration**: 5.10s
- **Status**: FAILED
- **Error**: Element 'login-button' not found after 10 seconds
- **Screenshots**:
  - [test-2-login-page.png](screenshots/test-2-login-page.png)
  - [test-2-form-filled.png](screenshots/test-2-form-filled.png)
  - [test-2-error.png](screenshots/test-2-error.png)
- **Video**: [test-2-failure.mp4](videos/test-2-failure.mp4)
- **Scenarios**:
  - ✅ Navigate to login page (2.10s)
  - ❌ Fill login form (3.00s)
