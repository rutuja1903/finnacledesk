# Module 3b: Execution Plan

## Files to Change

This module changes only two files:

1. **guard.py** - Add the `refusal_for()` function
2. **agent.py** - Add the `answer()` function with LangGraph StateGraph

No other application files will be modified. The given files (`mcp_runtime.py`, `model_tools.py`, `handler.py`) and the locked test file (`tests/test_module3b.py`) remain unchanged.

## Implementation Order

### Step 1: Implement guard.py
Fill in `guard.refusal_for(text, asker_id)`:
- Use a regex pattern to find staff IDs: `\b[Ee]\d{3}\b` (word boundary, E or e, exactly 3 digits, word boundary)
- Extract all staff IDs from the text (case-insensitive)
- If any ID found does not match the asker's ID (case-insensitive comparison), return a refusal dict with title and reason
- Otherwise return None

The refusal message will be professional and helpful: "I can only show you your own expense claims. For other employees' information, please contact the Finance team."

### Step 2: Implement agent.py
Fill in `answer(session, text, asker_id)`:
- Build a LangGraph `StateGraph` with:
  - **State schema:** TypedDict with conversation (list), reply (str), steps (list), ai_calls (int), usage totals (int), tool_results (list), plus internal fields like tools (list) and asker_id (str)
  - **model_step node:** Calls `list_tools()` on first call, then `call_model()`, increments ai_calls, appends ai_step(), extracts text reply and tool calls, updates usage totals
  - **tool_step node:** Calls `call_tool()` for each tool request, appends tool_step() for each, collects results in tool_results list, creates tool_reply() message and appends to conversation
  - **route_after_model edge:** If model requested tools AND ai_calls < MAX_AI_CALLS, go to "tools"; otherwise go to END
  - **route_after_tools edge:** Always go back to "model"
- Initialize state with the user's message as the first conversation turn
- Compile and invoke the graph
- Return the final state as a dict with reply, steps, ai_calls, token counts, and tool_results

### Step 3: Run Tests
Run the locked test suite:
- `uv run pytest tests/test_module3b.py` - all tests must pass
- Verify the fake model integration works correctly
- Check that refused messages make no AI calls
- Check that the agent loops correctly and stops at 4 calls

### Step 4: Manual Verification
Run the success criteria commands:
- `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
- `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033 only
- `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI or tool calls
- `uv run check.py` - should pass all checks

## Tests to Write

No new test files needed. The locked test file `tests/test_module3b.py` provides complete coverage:
- Guard refusal logic (parametrized tests)
- Guard allows own ID or no ID
- Refused messages make no AI call
- Agent calls tools then answers
- Steps in chronological order
- Token counting
- 4-call limit enforcement
- Two messages in a row through the chat route

## What Will Not Be Done

The following features are mentioned in the task description as being in the "full build" but are explicitly excluded from this module:
- Conversation memory across multiple messages
- Asking clarifying questions back to the user
- A YAML allow-list for approved queries
- Any UI changes
- Any changes to the MCP server
- Any changes to handler.py, mcp_runtime.py, or model_tools.py

These two functions (guard and agent) are the complete scope of Module 3b.
