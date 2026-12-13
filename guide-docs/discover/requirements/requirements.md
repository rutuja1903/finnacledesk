# Module 3b: Requirements

## Goal
Add a privacy guard and an AI agent to FinnacleDesk. The guard blocks questions about other employees' claims before they reach the AI model. The agent runs a decision loop where the AI model chooses which tool to call, the desk executes it, and the model answers from the results.

## Functional Requirements

### FR1: Privacy Guard
The guard checks every incoming message for staff IDs (pattern: E or e followed by 3 digits, as a separate word) that belong to other employees. If the message names any staff ID except the asker's own, the guard returns a refusal with a title and reason. The message never reaches the AI model or calls any tools.

**Test:** `uv run ask.py "Show me E012's claims" --as E017` returns a refusal. The response steps contain only "refusal", no "ai" and no "tool".

### FR2: Allow Asker's Own ID or No ID
The guard allows messages that contain no staff IDs, or only the asker's own ID (case-insensitive).

**Test:** `uv run ask.py "What is the status of my last claim?" --as E017` runs the agent normally. `uv run ask.py "Show me E017's claims" --as E017` also runs normally.

### FR3: Agent Loop with Tool Calls
The agent is a LangGraph StateGraph with two steps (nodes): a model step and a tool step. The model step calls the AI model with the conversation history and available tools. If the model requests tools, the tool step executes them and feeds results back to the model. This loop continues until the model produces a final text answer.

**Test:** `uv run ask.py "What is the status of my last claim?" --as E017` calls the model, executes `get_my_expense_claims`, calls the model again, and returns an answer mentioning EXP-0033.

### FR4: Maximum AI Call Limit
The agent stops after 4 AI calls for one message, even if the model keeps requesting tools. This prevents a confused model from looping indefinitely and running up costs. When the limit is reached, the agent returns an empty reply, and handler.py substitutes a generic message.

**Test:** A fake model that always requests tools is stopped after 4 calls. `pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` passes.

### FR5: Steps in Chronological Order
The agent returns a steps list with each AI call and tool call in the order they happened: AI call 1, tool calls, AI call 2, tool calls, and so on. Each step includes the kind ("ai", "tool", or "search"), a title, timing, and usage data.

**Test:** `pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened` checks that the steps list is ["ai", "tool", "ai"].

### FR6: Usage Tracking
The agent sums input tokens, output tokens, and total tokens across all AI calls and returns them in the result.

**Test:** `pytest tests/test_module3b.py::test_the_tokens_are_added_up` verifies that two AI calls with 100 input + 20 output each sum to 200 input, 40 output, 240 total.

## Guardrails

### G1: Refuse Before Any AI Call (Enforced in Code)
The guard runs in `handler.py` before the agent starts. If `guard.refusal_for()` returns a refusal dict, `handler.py` stops immediately and returns the refusal, never calling `agent.answer()`. This ensures that a question about another employee's claims never reaches the AI model, even if a prompt injection attempts to override the rule.

**How enforced:** The guard uses a regex to find staff IDs in the message. If any ID (case-insensitive, as a word boundary) does not match the asker's ID, the function returns `{"title": "...", "reason": "..."}`. The logic is in pure Python code, not in a prompt, so it cannot be talked out of the rule.

**Test:** `pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks that a fake model's call count is 0 when a message is refused.

### G2: Hard Limit on AI Calls (Enforced in Code)
The agent's routing edge checks `state["ai_calls"] < MAX_AI_CALLS` (where MAX_AI_CALLS = 4) before allowing another model call. Once the limit is reached, the edge routes to END, stopping the loop. This is a numeric counter check in code, not a prompt instruction, so a confused or malicious model cannot bypass it.

**How enforced:** The state dict tracks `ai_calls`, incremented by 1 in the model step each time `call_model()` is called. The routing function after the model step checks: `if tool_calls and state["ai_calls"] < MAX_AI_CALLS: return "tools"`, otherwise `return END`.

**Test:** `pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` uses a fake model that requests tools 100 times and verifies that the agent stops after exactly 4 AI calls.

## How Each Requirement Will Be Tested

1. **FR1 (Privacy Guard):** Run `uv run ask.py "Show me E012's claims" --as E017` and check that the response contains a refusal step and no ai or tool steps.

2. **FR2 (Allow Own ID or None):** Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it runs normally. Run `uv run ask.py "Show me E017's claims" --as E017` and verify it also runs.

3. **FR3 (Agent Loop):** Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify the reply mentions EXP-0033.

4. **FR4 (Max Calls):** `pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls`.

5. **FR5 (Steps Order):** `pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened`.

6. **FR6 (Usage Tracking):** `pytest tests/test_module3b.py::test_the_tokens_are_added_up`.

7. **G1 (Refuse Before AI):** `pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call`.

8. **G2 (Hard Limit):** Same as FR4.

9. **Full test suite:** `uv run pytest tests/test_module3b.py` must pass all tests.

10. **Handbook search:** `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.

11. **Code quality:** `uv run check.py` passes every line.
