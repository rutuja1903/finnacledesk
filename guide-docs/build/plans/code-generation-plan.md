# Code Generation Plan - Module 1: Gemini API Call

## Implementation Steps

### Step 1: Create retry-decorated inner function
- [x] Define an inner function that will contain the actual API call logic
- [x] Apply tenacity's `@retry` decorator with:
  - `stop=stop_after_attempt(3)` - maximum 3 attempts total
  - `wait=wait_exponential(multiplier=1, min=1, max=4)` - exponential backoff: 1s, 2s, 4s max
  - `reraise=True` - let the last exception bubble up after all retries fail
- **Why inner function:** The retry decorator needs to wrap the API call, but we need to measure total duration outside the retry loop

### Step 2: Implement the API call within the inner function
- [x] Create Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object
- **Why this structure:** Matches the exact API pattern specified in the rules and tested by `test_it_sends_the_question_and_the_instruction()`

### Step 3: Add timing measurement around the call
- [x] Record start time using `time.time()` before calling the inner function
- [x] Call the inner function (which may retry)
- [x] Calculate duration: `time.time() - start_time`
- **Why measure here:** The duration must include all retry attempts and waits (FR4)

### Step 4: Extract response data
- [x] Get reply text: `response.text` (the AI's answer)
- [x] Extract token counts from `response.usage_metadata`:
  - `prompt_token_count` → `input_tokens`
  - `candidates_token_count` → `output_tokens`
  - `total_token_count` → `total_tokens`
- [x] Build the usage_metadata dict with the three token fields
- **Why this structure:** LangSmith's `@traceable` decorator reads these exact field names from the returned dict

### Step 5: Return the result dict
- [x] Return dict with three keys:
  - `reply`: the text from the response
  - `usage_metadata`: dict with `input_tokens`, `output_tokens`, `total_tokens`
  - `duration`: float (seconds including all retries)
- **Why this format:** Matches what `handler.py` expects and what the tests verify

### Step 6: Add exception handling for retry exhaustion
- [x] Wrap the inner function call in try-except
- [x] Catch any exception after retries are exhausted
- [x] Raise `GeminiAPIError` with the exception's message: `raise GeminiAPIError(f"Gemini API failed: {str(e)}") from e`
- **Why this approach:** Preserves the original error for debugging while providing a clean exception type for the handler

## Code Structure Overview

```python
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """..."""  # docstring stays
    
    @retry(stop=stop_after_attempt(3), 
           wait=wait_exponential(multiplier=1, min=1, max=4),
           reraise=True)
    def _call_with_retry():
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=message_text,
            config=types.GenerateContentConfig(system_instruction=system_instruction)
        )
        return response
    
    start_time = time.time()
    
    try:
        response = _call_with_retry()
        duration = time.time() - start_time
        
        return {
            "reply": response.text,
            "usage_metadata": {
                "input_tokens": response.usage_metadata.prompt_token_count,
                "output_tokens": response.usage_metadata.candidates_token_count,
                "total_tokens": response.usage_metadata.total_token_count
            },
            "duration": duration
        }
    except Exception as e:
        duration = time.time() - start_time
        raise GeminiAPIError(f"Gemini API failed: {str(e)}") from e
```

## Validation After Each Step

After completing all steps:
1. Visual inspection: Verify `@traceable` line above function is unchanged
2. Run unit tests: `uv run pytest tests/test_module1.py`
3. Check specific test outcomes:
   - `test_it_returns_the_answer` - reply extracted correctly
   - `test_it_returns_the_real_token_counts` - token counts match expected
   - `test_it_sends_the_question_and_the_instruction` - API called with correct params
   - `test_it_reports_how_long_the_call_took` - duration is a positive number
   - `test_a_failure_is_retried` - single failure triggers second attempt
   - `test_it_gives_up_after_three_attempts` - exactly 3 attempts before giving up

## What Not to Add

- No additional logging (logging already configured at module level)
- No validation of usage_metadata fields (trust Gemini's API contract per G2)
- No special handling for empty responses (treat as success per requirements)
- No custom retry logic beyond tenacity decorator
- No modification to imports, MODEL_NAME, or GeminiAPIError class
