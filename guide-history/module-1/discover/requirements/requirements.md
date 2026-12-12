# Requirements - Module 1: Gemini API Call

## Goal

Implement the `call_gemini()` function in `gemini_client.py` to send user questions to Google's Gemini AI and return answers with accurate token counts for cost tracking. The function must handle transient API failures with automatic retries to ensure reliable service desk operation.

## Functional Requirements

### FR1: Call Gemini API with question and system instruction
- Accept `message_text` (the user's question) and `system_instruction` (the AI's role description)
- Create a Gemini client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call `client.models.generate_content()` with:
  - `model=MODEL_NAME` (the constant already defined)
  - `contents=message_text` (the user's question)
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the AI's role)
- **Test:** `test_it_sends_the_question_and_the_instruction()` verifies the model, contents, and config are passed correctly

### FR2: Return AI reply with real token counts
- Extract the reply text from `response.text` (use empty string `""` if no text)
- Read token counts from `response.usage_metadata`:
  - `prompt_token_count` → returned as `input_tokens`
  - `candidates_token_count` → returned as `output_tokens`
  - `total_token_count` → returned as `total_tokens`
- Return a dict with keys: `reply`, `usage_metadata` (with the three token fields), and `duration`
- **Test:** `test_it_returns_the_answer()` checks the reply text is returned, and `test_it_returns_the_real_token_counts()` validates the token counts match what Gemini reports

### FR3: Retry transient failures up to 3 attempts
- If `generate_content()` raises any exception, retry the call
- Allow maximum 3 attempts total (1 initial + 2 retries)
- Wait between retries using exponential backoff: start at 1 second, grow by multiplier, max 4 seconds
  - Implementation: use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- If all 3 attempts fail, raise `GeminiAPIError` with the last exception's message
- **Test:** `test_a_failure_is_retried()` verifies a single failure triggers a second attempt, and `test_it_gives_up_after_three_attempts()` confirms exactly 3 attempts occur before raising `GeminiAPIError`

### FR4: Measure total operation duration
- Record time from the start of the first attempt to the end of the final attempt (success or failure)
- Include all retry waits in the duration
- Return duration in seconds as a float
- **Test:** `test_it_reports_how_long_the_call_took()` verifies `duration` is a number >= 0

## Guardrails

### G1: API key security
- **What must never happen:** The Gemini API key must never appear in logs, error messages, or any file except `.env`
- **How code enforces it:** Read the key only via `os.getenv("GEMINI_API_KEY")`, never print or log it, and never write it to any file
- **Test:** At finish stage, `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files must find nothing

### G2: Accurate token reporting for cost tracking
- **What must never happen:** Token counts must never be estimated, invented, or hard-coded. LangSmith uses these for billing calculations
- **How code enforces it:** Always read token counts directly from `response.usage_metadata` fields; no fallback values or estimates
- **Test:** `test_it_returns_the_real_token_counts()` validates the exact counts from the mock response are returned

### G3: Preserve LangSmith tracing
- **What must never happen:** The `@traceable` decorator line must not be modified or removed, as it sends call metadata to LangSmith
- **How code enforces it:** Only the function body changes; the decorator and function signature stay as given
- **Test:** Manual inspection during code review confirms the decorator line is unchanged

## Testing Strategy

**Unit tests** (`tests/test_module1.py`):
- Use a fake Gemini client that simulates responses and errors
- No API key needed for unit tests
- 6 tests cover: answer return, token counts, request parameters, duration measurement, single retry, and 3-attempt limit

**Integration test** (success criteria):
- `uv run ask.py "What is FinnacleDesk?" --as E012` calls the real Gemini API
- Validates that a real response is received with token counts > 0
- Confirms end-to-end flow through CLI → handler → gemini_client

**System check** (`uv run check.py`):
- Verifies Gemini API connectivity
- Confirms handler returns reply with usage metadata
- Validates LangSmith tracing is configured

## Success Criteria

1. All unit tests pass: `uv run pytest tests/test_module1.py` (live test skipped by default)
2. Real API call works: `uv run ask.py "What is FinnacleDesk?" --as E012` returns a reply with real token counts
3. All system checks pass: `uv run check.py` shows PASS for every line

## Out of Scope

- Multi-turn conversations (history handling) - planned for Module 3
- Image input support - not in Module 1
- Streaming responses - not in Module 1
- Custom retry configuration - using fixed tenacity settings
- Response validation beyond reading usage_metadata - trust Gemini's API contract
