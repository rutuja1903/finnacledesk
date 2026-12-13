# Module 3b: Audit Trail

## Start, 2026-12-13T06:43:24Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents work, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. In part 3a I added the MCP tool `get_my_expense_claims`; the MCP server also has `search_handbook` from Module 2.

In this part the desk gets an agent: a small loop in which the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. Two guardrails matter, and both must be enforced in code, because a prompt can be talked out of a rule and code cannot:

- a question about another employee's claims is refused before any AI call, so nothing about it ever reaches the model;

- the agent stops after 4 AI calls for one message, so a confused model can't loop and spend money.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `mcp_runtime.py`: runs one message's work with a fresh MCP connection, in its own event loop. Call it as `handler.py` already does; don't open connections yourself.

- `model_tools.py`: `list_tools(session)` lists the MCP server's tools; `call_model(contents, tools)` makes one traced Gemini call that can request tools, and returns Gemini's own reply to keep in the conversation; `call_tool(session, name, arguments, asker_id)` calls an MCP tool with the asker in `_meta`; `tool_reply()` turns tool results into Gemini's next message; `ai_step()` and `tool_step()` make the "What I did" lines.

- `handler.py`: already calls `guard.refusal_for(text, asker_id)` first, then `agent.answer(session, text, asker_id)`. You fill those two functions.

- `tests/test_module3b.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill the two empty functions:

1. `guard.refusal_for(text, asker_id)`: if the message names a staff ID other than the asker's (for example E012 or e012), return a refusal with a title and a reason; otherwise return None.

2. `agent.answer(session, text, asker_id)`: a LangGraph `StateGraph` with a model step, a tool step, and an edge that sends the work back to the model after a tool call, or ends it after the answer or after 4 AI calls.

</task>

<rules>

- Change state only inside the steps (nodes). An edge only chooses where to go next: LangGraph ignores any state an edge changes, which leaves the reply empty.

- Return the answer with the steps in the order they happened: each AI call and each tool call.

- Use the versions pinned in `pyproject.toml`: `langgraph` 1.2.16. If you think a version is wrong, check PyPI rather than your memory.

- Keep it to these two functions. Conversation memory, questions back to the user and a YAML allow-list are in the full build that your facilitator shows; they are not part of this module.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3b.py` passes, including two messages in a row through the chat page's route.

2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.

3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.

4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the guard and the agent; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read existing code and test files to understand the system.
**Decision:** Starting Module 3b from the Requirements stage.

## Requirements, 2026-12-13T06:54:04Z
**Student said:** "ive reviewed and answers, you can proceed"
**Done:** Received answers to all 6 requirement questions (D, A, B, A, B, A).
**Decision:** Proceeding to write requirements.md.

## Requirements Approval, 2026-12-13T07:00:58Z
**Student said:** "proceed"
**Done:** Requirements approved. Covers FR1-6 (privacy guard, allow own ID, agent loop, max calls, steps order, usage) and G1-2 (refuse in code, hard limit).
**Decision:** Moving to execution plan.

## Execution Plan Approval, 2026-12-13T07:07:13Z
**Student said:** "yes proceed"
**Done:** Execution plan approved. Will change only guard.py and agent.py in 4 steps.
**Decision:** Moving to code generation plan.

## Code Generation Plan Approval, 2026-12-13T07:14:51Z
**Student said:** "yes go ahead"
**Done:** Code generation plan approved. 10 tasks: guard function (Task 1), agent with LangGraph StateGraph (Tasks 2-10).
**Decision:** Starting code generation.

## Code and Test Run Approval, 2026-12-13T07:28:49Z
**Student said:** "proceed"
**Done:** Implemented guard.py and agent.py. All tests passed: pytest 12/12, ask.py manual checks (FIN-001 cited, EXP-0033 only, refusal with no AI call), check.py 8/8.
**Decision:** Moving to Finish stage.

## Finish, 2026-12-13T07:29:04Z
**What was built:**
- `guard.refusal_for()`: Uses regex `\b[Ee]\d{3}\b` to find staff IDs in messages. Refuses if any ID doesn't match the asker's (case-insensitive). Returns `{"title": "Access Restricted", "reason": "I can only show you your own expense claims. For other employees' information, please contact the Finance team."}` or None.
- `agent.answer()`: LangGraph StateGraph with model_step (calls list_tools and call_model, increments ai_calls, appends ai_step), tool_step (calls call_tool for each request, handles exceptions, appends tool_step), route_after_model (checks tool_calls and ai_calls < MAX_AI_CALLS). Loops until model answers or reaches 4 AI calls.

**Tests:**
- pytest: 12/12 passed (guard refusal, agent loop, steps order, tokens, 4-call limit, chat route)
- ask.py "What is my meal limit?" --as E012: Cited FIN-001 with confidence 0.71
- ask.py "What is the status of my last claim?" --as E017: Mentioned EXP-0033 only
- ask.py "Show me E012's claims" --as E017: Refused with no AI or tool call (steps: ["refusal"])
- check.py: 8/8 checks passed

**Files changed:**
- guard.py: Added refusal_for() function
- agent.py: Added answer() function with LangGraph StateGraph

**What was not built (as planned):**
- Conversation memory across messages
- Questions back to the user
- YAML allow-list for queries
- Any UI changes
- Any changes to MCP server or given files

**Ready for commit:** Yes, pending key check and student's approval of staged files.
