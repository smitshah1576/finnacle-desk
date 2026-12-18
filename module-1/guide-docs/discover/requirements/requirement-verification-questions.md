# Requirements Verification Questions - Module 1

## Question 1: What should happen when Gemini returns an empty response text?
The API might return successfully but with no text content. How should we handle this?

**Options:**
- A. Return an empty string in the "reply" field (let the caller handle it)
- B. Raise GeminiAPIError as if the call failed
- C. Return a default message like "No response received"
- D. Other (please describe)

**Recommended:** A - Return an empty string in the "reply" field (let the caller handle it)  
**Why:** The handler already has logic to work with the response, so we should return what Gemini gives us, even if it's empty.

[Answer]:
A

## Question 2: How should we measure the duration?
The function needs to report how long the call took, including retries.

**Options:**
- A. Measure from first attempt to final success/failure (includes all retry waits)
- B. Measure only the actual API call time (excluding retry waits)
- C. Report average time per attempt
- D. Other (please describe)

**Recommended:** A - Measure from first attempt to final success/failure (includes all retry waits)  
**Why:** This gives the full picture of how long an employee waits for an answer, which matters for the user experience.

[Answer]:A


## Question 3: What should the GeminiAPIError message say?
When all 3 attempts fail, we raise this error. What should the message be?

**Options:**
- A. Generic: "Failed to get response from Gemini after 3 attempts"
- B. Include the last error: "Gemini call failed: [error message]"
- C. Count-based: "Gemini unavailable after 3 retries"
- D. Other (please describe)

**Recommended:** B - Include the last error: "Gemini call failed: [error message]"  
**Why:** Helps with debugging when things go wrong, while still being short.

[Answer]:
B

## Question 4: Should we log retry attempts?
When a call fails and we retry, should we log it?

**Options:**
- A. Yes, log each retry attempt with the error
- B. No, stay silent until all retries are exhausted
- C. Log only the final failure
- D. Other (please describe)

**Recommended:** A - Yes, log each retry attempt with the error  
**Why:** A logger is already set up in the file. Logging retries helps track when Gemini is having issues without breaking the flow.

[Answer]:
A

## Question 5: What exceptions should trigger a retry?
Not all failures should retry (e.g., bad API key won't fix itself).

**Options:**
- A. Retry all exceptions (simple, covers transient issues)
- B. Only retry specific exceptions like 503, timeouts, connection errors
- C. Retry everything except authentication/permission errors
- D. Other (please describe)

**Recommended:** A - Retry all exceptions (simple, covers transient issues)  
**Why:** With only 3 attempts and short waits, retrying everything is safe. If it's a permanent error (bad key), we'll know quickly.

[Answer]:
A

## Assumptions

Based on the provided code and tests, I'm assuming:

1. **The Gemini client is already configured correctly** - The test shows we just need to create `genai.Client(api_key=...)` and it will work.

2. **Token counts are always present** - The response's `usage_metadata` will always have the three counts we need.

3. **System instruction format is correct** - Passing `system_instruction` as a string in `GenerateContentConfig` is the right format.

4. **The @traceable decorator doesn't need configuration** - It's already set up with the right parameters and will automatically capture what we return.

5. **Duration can be measured in seconds as a float** - The test checks for `isinstance(duration, (int, float))` so either works.

6. **We don't need to validate inputs** - The handler already ensures message_text exists, so we can trust what we receive.
