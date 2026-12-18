# Code Generation Plan: Module 1 - The Gemini Call

## Implementation Steps

### Step 1: Add the retry decorator
- [x] Add `@retry` decorator from tenacity above the inner function
- [x] Configure: `stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4)`
- [x] This handles automatic retries with exponential backoff (1s, 2s, 4s)

**Why:** Tenacity's decorator cleanly separates retry logic from business logic. It automatically handles the waiting and attempt counting.

### Step 2: Create the inner function that makes the API call
- [x] Define `_make_call()` inside `call_gemini()`
- [x] Create Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

**Why:** Separating the call into an inner function lets the retry decorator wrap just the API call, not the timing or response processing.

### Step 3: Add logging for retry visibility
- [x] Wrap `_make_call()` in try/except inside the decorator
- [x] On exception, log at INFO level: `logger.info(f"Gemini call failed (will retry): {e}")`
- [x] Re-raise the exception so tenacity can retry

**Why:** Logging each failure helps track when Gemini is having issues, without cluttering logs (INFO level is appropriate for expected retries).

### Step 4: Implement the main function body with timing
- [x] Record start time: `start_time = time.time()`
- [x] Call `_make_call()` inside a try/except block
- [x] On success: extract response text and token counts
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Return the required dict

**Why:** Timing from start to finish captures the total delay including all retries, which is what matters for user experience.

### Step 5: Extract response data
- [x] Get text: `reply = response.text if hasattr(response, 'text') else ""`
- [x] Get token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`

**Why:** Using `hasattr` for text handles edge cases gracefully. Token counts come directly from the API response, never estimated.

### Step 6: Build the return dictionary
- [x] Return dict with three keys:
  - `"reply"`: the response text (string)
  - `"usage_metadata"`: dict with `input_tokens`, `output_tokens`, `total_tokens`
  - `"duration"`: time in seconds (float)

**Why:** This structure matches what `handler.py` expects and what the `@traceable` decorator needs for LangSmith.

### Step 7: Handle exhausted retries
- [x] Catch tenacity's `RetryError` exception
- [x] Extract the last exception from it
- [x] Raise `GeminiAPIError(f"Gemini call failed: {last_exception}")`

**Why:** When all 3 attempts fail, tenacity raises `RetryError`. We convert it to `GeminiAPIError` with the actual error message for debugging.

### Step 8: Verify the implementation
- [x] Run `uv run pytest tests/test_module1.py` - all tests should pass
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012` - should print reply with token counts
- [x] Run `uv run check.py` - all checks should pass

**Why:** These three verifications prove the implementation works with fake Gemini (tests), real Gemini (ask.py), and the full system (check.py).

## Technical Notes

**About the retry decorator:** When you put `@retry(...)` on a function, tenacity will automatically call it again if it raises an exception, waiting between attempts. After the max attempts, it raises `RetryError`.

**About inner functions:** Python lets you define a function inside another function. The inner function can access variables from the outer function (like `message_text` and `system_instruction`), which is why we don't need to pass them as parameters.

**About timing:** `time.time()` returns the current time in seconds since 1970. Subtracting start time from end time gives you the elapsed seconds as a float.

**About usage_metadata:** Gemini's response object has a `usage_metadata` attribute that contains the token counts. We read these exact numbers and put them in our return dictionary.
