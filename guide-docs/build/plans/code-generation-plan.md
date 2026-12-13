# Module 3b: Code Generation Plan

# Module 3b: Code Generation Plan

## Task 1: Implement guard.refusal_for() in guard.py
- [x] Import `re` module for regex pattern matching
- [x] Define the staff ID regex pattern: `\b[Ee]\d{3}\b` (matches E012, e012, etc. as separate words)
- [x] Use `re.findall()` to extract all staff IDs from the text
- [x] Normalize the asker_id to uppercase for comparison
- [x] Loop through each found ID and check if it matches the asker's ID (case-insensitive)
- [x] If any ID does not match, return `{"title": "Access Restricted", "reason": "I can only show you your own expense claims. For other employees' information, please contact the Finance team."}`
- [x] If all IDs match the asker's (or no IDs found), return `None`

## Task 2: Set up agent.answer() structure in agent.py
- [x] Import required modules: `from typing import TypedDict`, `from langgraph.graph import StateGraph, END`
- [x] Import the helpers from model_tools: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define a `State` TypedDict with fields: `conversation` (list), `reply` (str), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list), `tools` (list), `asker_id` (str)
- [x] Create the main `answer()` async function that takes session, text, asker_id

## Task 3: Implement the model_step node
- [x] Define `async def model_step(state: State) -> State`
- [x] If `state["tools"]` is empty (first call), call `await list_tools(session)` and store in state
- [x] Call `result = await call_model(state["conversation"], state["tools"])`
- [x] Increment `state["ai_calls"]` by 1
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Add `result["usage_metadata"]` tokens to state's input_tokens, output_tokens, total_tokens
- [x] If `result["text"]` is not empty, store it in `state["reply"]`
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Store `result["tool_calls"]` in state (new field or return it for routing)
- [x] Return the updated state

## Task 4: Implement the tool_step node
- [x] Define `async def tool_step(state: State) -> State`
- [x] Get the tool_calls from the state (passed from model_step)
- [x] Create an empty list `calls_and_results = []`
- [x] Loop through each tool call:
  - [x] Use try/except to call `result = await call_tool(session, call.name, call.args, state["asker_id"])`
  - [x] If exception, store the exception object as the result
  - [x] Append `tool_step(call.name, result, seconds=0.01)` to `state["steps"]` (seconds is in result metadata if available)
  - [x] If result is not an exception, append `{"name": call.name, "data": result}` to `state["tool_results"]`
  - [x] Append `(call, result)` to `calls_and_results`
- [x] Create the tool reply message: `tool_message = tool_reply(calls_and_results)`
- [x] Append `tool_message` to `state["conversation"]`
- [x] Return the updated state

## Task 5: Implement the routing edges
- [x] Define `def route_after_model(state: State) -> str`
- [x] Check if the last model call requested tools (non-empty tool_calls list in state)
- [x] Check if `state["ai_calls"] < MAX_AI_CALLS`
- [x] If both true, return `"tools"` (the name of the tool_step node)
- [x] Otherwise return `END`
- [x] (No routing function needed after tool_step; it always goes back to "model")

## Task 6: Build and compile the LangGraph
- [x] Create `graph = StateGraph(State)`
- [x] Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tools", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model")`
- [x] Add conditional edge from model: `graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})`
- [x] Add edge from tools back to model: `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`

## Task 7: Initialize and invoke the graph
- [x] Create initial state dict with:
  - [x] `conversation`: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - [x] `reply`: `""`
  - [x] `steps`: `[]`
  - [x] `ai_calls`: `0`
  - [x] `input_tokens`, `output_tokens`, `total_tokens`: all `0`
  - [x] `tool_results`: `[]`
  - [x] `tools`: `[]` (will be loaded in first model_step)
  - [x] `asker_id`: `asker_id`
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] Return a dict with the required fields: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`

## Task 8: Handle tool_calls storage and passing
- [x] Since LangGraph nodes can only return State updates, store `tool_calls` in the state dict itself
- [x] Add `tool_calls` field to State TypedDict (list type)
- [x] In model_step, set `state["tool_calls"] = result["tool_calls"]`
- [x] In tool_step, read from `state["tool_calls"]`
- [x] In route_after_model, check `state["tool_calls"]`

## Task 9: Import types.Content and types.Part
- [x] Add `from google.genai import types` at the top of agent.py
- [x] Use `types.Content(role="user", parts=[types.Part(text=text)])` for the initial message

## Task 10: Handle session closure scope
- [x] The session is passed to answer() and needs to be accessible in model_step and tool_step
- [x] Since LangGraph nodes are separate functions, they can't access the session from answer()'s scope directly
- [x] Solution: Either make model_step and tool_step inner functions of answer() so they close over session, OR store session in state (but ClientSession might not be serializable)
- [x] Use inner functions approach: define model_step and tool_step inside answer() after receiving session

Each checkbox will be ticked as the step is completed during code generation.
