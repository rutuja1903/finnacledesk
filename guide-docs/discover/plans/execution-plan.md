# Execution Plan - Module 1: Gemini API Call

## Overview

This module implements the single missing function `call_gemini()` in `gemini_client.py`. All other files are already complete and working. The implementation requires calling Gemini's API with retry logic and returning the response with accurate token counts.

## Files to Change

### 1. `gemini_client.py` - Add function body
**What changes:** Fill the body of `call_gemini(message_text, system_instruction)` (currently raises `NotImplementedError`)

**What stays the same:**
- All imports (already correct)
- `MODEL_NAME` constant
- `GeminiAPIError` class
- `@traceable` decorator line above the function
- Function signature (parameters and return type annotation)

**Implementation approach:**
1. Wrap the API call logic in a retry decorator from tenacity
2. Record start time before first attempt
3. Create Gemini client with API key from environment
4. Call `generate_content()` with the specified parameters
5. Extract reply text and token counts from response
6. Calculate duration and return dict with all required fields
7. If all retries exhausted, raise `GeminiAPIError` with last error message

**Why this file:** This is the only incomplete file in the module; the docstring already describes what to implement.

## Tests to Write

No new test files needed. The existing `tests/test_module1.py` is locked and complete:
- 6 unit tests using a fake Gemini client (no API key needed)
- 1 live test (skipped by default) that calls the real Gemini API

**Verification approach:**
1. Run unit tests: `uv run pytest tests/test_module1.py` (live test skipped)
2. Run integration test: `uv run ask.py "What is FinnacleDesk?" --as E012`
3. Run system checks: `uv run check.py`

All three must pass for the module to be complete.

## Files That Will NOT Change

These files are given and working correctly:
- `handler.py` - Calls `call_gemini()` and formats the response
- `main.py` - FastAPI server with chat endpoints
- `ask.py` - CLI tool for terminal testing
- `check.py` - System validation script
- `ui/` directory - Chat page frontend
- `tests/test_module1.py` - Locked test file
- `pyproject.toml` - Dependencies already correct
- `.env` - API keys (never modified by code)

**Why no changes:** The module prompt explicitly states these files are given and work as-is. Only `call_gemini()`'s implementation is missing.

## Work Breakdown

This is a single unit of work:

**Unit 1: Implement `call_gemini()` function**
- Estimated complexity: Small (one function, ~20-30 lines)
- Dependencies: None (all imports and constants already present)
- Validation: 3-step verification (unit tests, CLI test, system checks)

## Implementation Order

1. Write the function body in `gemini_client.py`
2. Run unit tests to verify logic with fake client
3. Run CLI test with real Gemini API
4. Run full system check
5. Fix any failures and re-verify

## What We Will NOT Do

- Modify any files except `gemini_client.py`
- Change the `@traceable` decorator or function signature
- Add new dependencies to `pyproject.toml`
- Create additional test files (unless we want extra tests beyond the locked ones)
- Implement features beyond the docstring's specification (streaming, multi-turn, image support)
- Add custom logging or error handling beyond what's specified

## Success Criteria

The execution is complete when:
1. `uv run pytest tests/test_module1.py` shows all tests passed (live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` returns JSON with a reply and usage showing real token counts > 0
3. `uv run check.py` shows "PASS" for all 7 checks
