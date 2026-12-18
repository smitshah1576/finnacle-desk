# Requirements: Module 1 - The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send questions to Google's Gemini AI and return answers with accurate token counts. The function must handle temporary failures by retrying, ensuring the help desk stays reliable even when the AI service is busy.

## Functional Requirements

### FR1: Send message to Gemini and return the answer
The function receives a text message and system instruction, sends them to Gemini using `genai.Client`, and returns the AI's reply text.

**How it's tested:** Test suite verifies the function returns the text from Gemini's response.

### FR2: Return real token counts from the API response
Extract and return three token counts from the response's `usage_metadata`: input tokens (prompt_token_count), output tokens (candidates_token_count), and total tokens (total_token_count). Never estimate or calculate these—read them directly from what Gemini returns.

**How it's tested:** Test suite checks that returned counts match the exact values in the response's usage_metadata. The `@traceable` decorator sends these counts to LangSmith for cost tracking.

### FR3: Retry failed calls automatically
If a call to Gemini fails (network error, overloaded server, etc.), retry it. Allow at most 3 attempts total, with exponential backoff (wait 1 second before retry 1, 2 seconds before retry 2, etc., up to 4 seconds max). After 3 failures, raise `GeminiAPIError` with the last error message.

**How it's tested:** Test suite simulates failures and verifies exactly 3 attempts are made. It also checks that a single failure is retried and succeeds on the second attempt.

### FR4: Measure total duration including retries
Track how long the entire operation takes, from the first attempt to the final success or failure. This includes all retry waits, showing the actual delay an employee experiences.

**How it's tested:** Test suite checks that duration is returned as a number (int or float) and is non-negative.

### FR5: Log retry attempts for observability
When a call fails and will be retried, log it using the existing logger. This helps track intermittent Gemini issues without disrupting the application flow.

**How it's tested:** Manual observation during development. The logger is already configured in `gemini_client.py`.

## Guardrails

### G1: API key security
The API key must stay in the `.env` file and never appear in code, logs, or any committed file.

**How code enforces it:** The key is read only via `os.getenv("GEMINI_API_KEY")`. No logging of the key. Final check before commit uses git grep on staged files to detect any leaked keys.

### G2: Never fabricate token counts
Token counts must always come from Gemini's response. Creating, estimating, or calculating them would corrupt LangSmith's cost tracking.

**How code enforces it:** Direct assignment from `response.usage_metadata` fields to the return dictionary. No arithmetic or defaults.

### G3: Preserve existing integrations
The `@traceable` decorator, library versions, and function signature are given and must not change. Other files (`handler.py`, `main.py`, tests) must not be modified.

**How code enforces it:** Only the function body changes. The decorator line and imports stay exactly as provided.

## Edge Cases

**Empty response text:** Return empty string in the "reply" field. The handler knows how to work with any string Gemini returns.

**All retries exhausted:** Raise `GeminiAPIError` with a message like "Gemini call failed: [last error]". The handler catches this and shows the employee a friendly message.

**Any exception type:** Retry all exceptions. With only 3 quick attempts, this is safe and handles transient issues broadly.
