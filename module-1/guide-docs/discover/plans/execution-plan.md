# Execution Plan: Module 1 - The Gemini Call

## Files to Change

### gemini_client.py
**What:** Fill in the body of `call_gemini(message_text, system_instruction)` function (currently raises `NotImplementedError`)

**Changes:**
1. Add retry decorator using tenacity: `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
2. Create inner function `_make_call()` that:
   - Creates Gemini client with API key from environment
   - Calls `generate_content()` with the message, model name, and system instruction config
   - Logs any exceptions before re-raising (for retry visibility)
3. Main function body:
   - Records start time
   - Wraps `_make_call()` in try/except to catch exhausted retries
   - Extracts response text and token counts from successful response
   - Calculates duration
   - Returns dict with reply, usage_metadata, and duration
   - If all retries fail, raises `GeminiAPIError` with the last error message

**Why this file:** This is the only file that needs implementation. All other files are complete and working.

## Tests to Write

No new test files needed. The existing `tests/test_module1.py` is locked and contains all required tests:
- Returns the answer text
- Returns real token counts
- Sends question and instruction correctly
- Reports duration
- Retries on failure
- Gives up after 3 attempts
- Live test (skipped unless RUN_LIVE=1)

## What We Will NOT Do

- Change any other files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/*`, `tests/test_module1.py`)
- Modify the `@traceable` decorator line or its parameters
- Change library versions in `pyproject.toml`
- Add input validation (handler already does this)
- Add custom exception types beyond the given `GeminiAPIError`
- Create configuration files or settings
- Modify the function signature or return structure

## Implementation Strategy

This is a single, focused change. The strategy is:
1. Use tenacity's retry decorator to handle the retry logic cleanly
2. Separate the actual API call into an inner function so the retry decorator can wrap it
3. Use Python's `time.time()` to measure duration from start to finish
4. Let tenacity handle the exponential backoff automatically
5. Log failures at INFO level since retries are normal operations
6. Keep the error message simple but informative

The entire implementation fits in one function body, approximately 30-40 lines of code.
