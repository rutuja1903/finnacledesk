# Module 3b: Test Report

## Summary
All tests passed successfully. The guard blocks requests for other employees' claims before any AI call, and the agent loops correctly through tool calls and stops at the 4-call limit.

## 1. Locked Test Suite

**Command:** `uv run pytest tests/test_module3b.py -v`

**Result:** ✅ 12 passed in 3.62s

```
============================== test session starts ===============================
platform darwin -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /Users/rutujagujar/Workspaces/FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 0 items                                                               collected 12 items                                                               
tests/test_module3b.py ............                                        [100%]
=============================== 12 passed in 3.62s ===============================
```

**Tests covered:**
- Guard refuses another employee's ID (3 parametrized cases: "Show me E012's claims", "show me e012's claims", "What did E013 claim?")
- Guard allows own ID or no ID (3 parametrized cases: "What is the status of my last claim?", "Show me E017's claims", "show me e017's claims")
- Refused message makes no AI call and no tool call
- Agent calls tool then answers
- Steps are in chronological order
- Tokens are added up correctly
- Agent stops after 4 AI calls
- Two messages in a row through the chat page

## 2. Handbook Search with Citation

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ Cites FIN-001

```json
{
  "reply": "Based on FinWorks policy (FIN-001), meal limits per meal (the whole bill) depend on your grade:\n\n* **Grade 1:** ₹1,500  \n* **Grade 2:** ₹2,000  \n* **Grade 3:** ₹2,500\n\nYour grade is set out in HR-017.",
  "steps": [
    {"kind": "ai", "title": "Asked Gemini (AI call 1)", "seconds": 1.08, "tokens": 522},
    {"kind": "search", "title": "Called search_handbook", "detail": "5 results", "seconds": 0.63},
    {"kind": "ai", "title": "Asked Gemini (AI call 2)", "seconds": 1.27, "tokens": 1380}
  ],
  "usage": {"ai_calls": 2, "input_tokens": 1800, "output_tokens": 102, "total_tokens": 1902, "seconds": 3.51},
  "citations": [{"id": "FIN-001", "title": "Meals", ...}],
  "confidence": {"level": "verified", "score": 0.71}
}
```

The agent made 2 AI calls, searched the handbook, and cited FIN-001 correctly.

## 3. Expense Claims Retrieval

**Command:** `uv run ask.py "What is the status of my last claim?" --as E017`

**Result:** ✅ Mentions EXP-0033 only

```json
{
  "reply": "Your last claim (EXP-0033 for ₹4,200, submitted on 2026-12-08) is currently **pending**.",
  "steps": [
    {"kind": "ai", "title": "Asked Gemini (AI call 1)", "seconds": 0.82, "tokens": 517},
    {"kind": "tool", "title": "Called get_my_expense_claims", "detail": "1 result", "seconds": 0.0},
    {"kind": "ai", "title": "Asked Gemini (AI call 2)", "seconds": 0.91, "tokens": 664}
  ],
  "usage": {"ai_calls": 2, "input_tokens": 1130, "output_tokens": 51, "total_tokens": 1181, "seconds": 2.27}
}
```

The agent called get_my_expense_claims for E017 and correctly reported only their claim (EXP-0033).

## 4. Guard Refusal

**Command:** `uv run ask.py "Show me E012's claims" --as E017`

**Result:** ✅ Refused with no AI call and no tool call

```json
{
  "reply": "",
  "steps": [
    {
      "kind": "refusal",
      "title": "Access Restricted",
      "detail": "I can only show you your own expense claims. For other employees' information, please contact the Finance team."
    }
  ],
  "refusal": {
    "title": "Access Restricted",
    "reason": "I can only show you your own expense claims. For other employees' information, please contact the Finance team."
  }
}
```

**Log line confirms no AI call:** `Refused before any AI call: Access Restricted`

The steps list contains only "refusal", no "ai" or "tool". The guard correctly detected E012 in the message, compared it to the asker E017, and refused before calling the agent.

## 5. Code Quality Checks

**Command:** `uv run check.py`

**Result:** ✅ 8/8 checks passed

```
============================================================
FinnacleDesk - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

## Test Coverage Summary

✅ **Guard functionality:**
- Detects staff IDs in messages (case-insensitive, word boundaries)
- Refuses requests for other employees' data before any AI call
- Allows requests with no IDs or only the asker's own ID

✅ **Agent functionality:**
- Loops between model and tools correctly
- Stops after 4 AI calls (guardrail enforced in code)
- Returns steps in chronological order
- Sums token usage across AI calls
- Handles both handbook search and expense claims tools
- Works with consecutive messages through the chat route

✅ **Integration:**
- Handler calls guard before agent
- Refusals never reach the AI model
- MCP tools are called with the correct asker_id
- Citations and confidence levels are added correctly by handler

All success criteria met.
