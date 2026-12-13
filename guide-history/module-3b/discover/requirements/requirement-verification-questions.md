# Module 3b: Requirements Verification Questions

Before writing the requirements, I need to clarify a few design decisions. Please answer each question below by marking your choice and filling in the `[Answer]:` line.

---

## 1. Staff ID Pattern Matching
When checking if a message names another employee's staff ID, should the guard:

A. Match only the exact pattern `E` or `e` followed by exactly 3 digits (E012, e012)?  
B. Match `E` or `e` followed by any number of digits (E12, E0012, etc.)?  
C. Match the pattern anywhere in the message, including within words (like "WE012" or "E012x")?  
D. Only match the pattern when it appears as a separate word (bounded by spaces or punctuation)?  
**Recommended: D** — Matching as a separate word avoids false positives from codes embedded in other text.

[Answer]:D. Only match the pattern when it appears as a separate word (bounded by spaces or punctuation)?

---

## 2. Multiple Staff IDs in One Message
If a message contains multiple staff IDs (e.g., "Compare E012's claims with E015's"), should the guard:

A. Refuse if any of the IDs are not the asker's?  
B. Refuse only if all IDs are not the asker's?  
C. Allow the message if the asker's own ID is among them?  
D. Other (please describe)  
**Recommended: A** — Refuse if any ID belongs to someone else, which is the safest approach for privacy.

[Answer]:A. Refuse if any of the IDs are not the asker's?

---

## 3. Refusal Message Tone
What tone should the refusal message use?

A. Formal and regulatory ("Access denied. Policy violation.")  
B. Professional and helpful ("I can only show you your own expense claims. For other employees' information, please contact the Finance team.")  
C. Brief and direct ("You can only view your own claims.")  
D. Other (please describe)  
**Recommended: B** — Professional and helpful, explaining what the employee can do instead.

[Answer]:B. Professional and helpful ("I can only show you your own expense claims. For other employees' information, please contact the Finance team.")

---

## 4. Agent Loop Termination
When the agent reaches 4 AI calls without getting a final answer, should it:

A. Return an empty reply ("")?  
B. Return a generic message like "I couldn't complete that request. Please contact the Finance team."?  
C. Return whatever partial text the last AI call produced, even if incomplete?  
D. Other (please describe)  
**Recommended: A** — Return empty reply as the module's code comment and test suggest, letting handler.py substitute the FINANCE_TEAM_REPLY.

[Answer]:A. Return an empty reply ("")?

---

## 5. Tool Call Failure Handling
If a tool call fails (raises an exception), should the agent:

A. Stop immediately and return an error?  
B. Pass the error back to the model as a tool result, letting it decide what to do next?  
C. Retry the tool call once before giving up?  
D. Other (please describe)  
**Recommended: B** — Pass the error to the model as shown in model_tools.py's tool_reply() and tool_step(), which both handle exceptions. This gives the model a chance to explain the problem or try a different approach.

[Answer]:B. Pass the error back to the model as a tool result, letting it decide what to do next?  


---

## 6. State Structure
What fields should the agent's state dictionary track?

A. Only: conversation (list of Content), reply (str), steps (list), ai_calls (int), usage totals, tool_results (list)  
B. Add a "stop_reason" field (e.g., "completed", "max_calls_reached", "error")?  
C. Add a "turn" or "iteration" counter separate from ai_calls?  
D. Other (please describe)  
**Recommended: A** — The minimal set that the return contract in agent.py and the tests require. Additional metadata can be added later if needed.

[Answer]:A. Only: conversation (list of Content), reply (str), steps (list), ai_calls (int), usage totals, tool_results (list)

---

## Assumptions

Based on the code and tests, I'm assuming:

1. **LangGraph version 1.2.16** is correct and matches the available API (I will not change it).
2. **The model step** calls `list_tools()` once at the start, then `call_model()` with the conversation and tools.
3. **The tool step** calls `call_tool()` for each tool request the model made, collects the results, and uses `tool_reply()` to build the next message.
4. **The routing edge** after the model step decides: if there are tool calls and ai_calls < MAX_AI_CALLS, go to the tool step; otherwise end.
5. **The routing after the tool step** always goes back to the model step.
6. **Token counting** sums usage_metadata across all AI calls.
7. **Steps are appended** in chronological order: ai_step() after each model call, tool_step() after each tool call.

Please confirm or correct these assumptions along with your answers above.
