# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.
Module 1:

1. used tenacity's decorator on an inner function, which automatically retries any exception uo to 3 times with ecponential backoffs.
2.
3.
4 Include the error from the final attempt as The last exception usually has the most useful diagnostic information. Keeping it short (as the rules require) helps the handler turn it into a friendly reply. no validation or fallback values r taken care of, if they r missing the code fails rather than reporting wrong numbers.
5.
5.
6.
7.measures outside to capture the total user wait time including all retry delays, not just the successful call duration
8.

module 2:
2. after the AI cites a rule id like "FIN-001", the code verifies that ID was actually in the search results, rejecting any made-up IDs the model hallucinates.
6. Module 2 uses vector embeddings in ChromeDB for semantic search to find relevant rules by meaning rather tha keyword matching, and a set of rule IDs from the results than keyword matching, and a set of rule IDs from the results for O(1) verification that citied rules are real.
7. A handbook question lke"What is my meal limit?" takes 2 AI calls and 1902 total tokens, first call decides to search, search runs and finds 5 passages with score 0.71, second call answers with citation.
8.i built handbook_search.py with the vector embedding and top-k retrieval logic, and the rule-ID verification in handler.py that removes hallucination citation.


Module 3a:
1. The agent has a claims tool that the model can call to get the asker's own expense data only(no employee-ID input parameter) so that the sensitive data is restricted. The tool decides who can access what, not the AI prompt.
3.The model cant see other employees' claim because the tool acceppts no employee-ID parameter and only return data for the asked_id passed in _meta. The 4 call limit stops a confused model from looping. A counter in the agent state is enforced that the routing egde checks before allowing model call. 
5.Only the asker's own expense claims and the message text go to Gemini, never raw databases or other emplooyees' data. The API key stays in .env and never leaves the laptop
7.Each answer to a claim question takes 2 AI calls and about 2-3 seconds total. The first call asks which tool to use, the tool runs, the second all answers from the results.
8.I built the claim tool and the agent loop that routes between model and tool nodes and conditional routing.

Module 3b:
1. The guard runs before the agent and uses regex to find staff IDs in the message, if any ID belongs to someone else, the message is refused before reaching the AI. This layering keeps privacy enforcement in code in the form of a regex check rather than relying on the model to follow instructions.
3 The moodel never sees questions about other employees' claims because the guard detects them first and returns a refusal. The 4 call limit is enforced by the rounting edge checking before allowing another model call, stopping infinite loops.
6 the agent iis a LangGraph StateGraph: model step -> conditional routing edge->tool step->back to model step-> or end
7 first call decides to search the handbook, search runs, second call answers. Refused messages take 0 calls and <100ms (guard rejects before agent runs).
8 I built guard using regex \b[Ee]\d{3}\b to detect staff IDs, and agent.aswer() with the LangGraph StateGraph including model/tool modes and routing logic.This gives files provided the model and tool call helpers, the core agent loop was my work. 

Module 4:
3 the model never makes the approve/refuse decision - that logic is pure python in decide_claim() checking three rules in code (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicates) Anything unclear goes to manager review, never auto-approval, enforcing the principle that money decisions stay in code.

6  Module 4 uses a set of (normalized_vendor, date) tuples built from earlier claims, so duplicate detection is O(1) lookup per claim, however many claims exist. Vendor names are normalized (uppercase, single spaces) so "Cafe Aroma" matches "CAFE AROMA".

7 Filing RC-14 takes 0 AI calls for the decision (the receipt read was 1 call, then decide_claim() runs in pure Python). The claim (₹1,800 meal on 2026-12-08) passed all three rules and was approved automatically (AUTO-001) in <100ms with 6 checks.

8  I built decide_claim() in claim_rules.py with the three-rule logic, duplicate set construction, and priority enforcement (FIN-008 > FIN-003 > FIN-001 when multiple fail). The rule card loading and AUTO-001 guardrails in claim_decision.py were given.

Module 5:
3 the manager's decision is recorded exactly once using a guarded UPDATE (WHERE status = 'manager_review) whose row count returns True only o the first click, a second click finds status already changed and returns False, preventing duplicate decisions even if requests arrive simultaneuosly.

6 Module 5 uses HMAC-SHA256 signatures on tokens and a conditional UPDATE in the database: the signature prevents link forgery (changing even one character breaks it), and the guarded WHERE claude ensures the first decision wins in a race condition.

8 I built all four functions in Links.py (sign(), make_token(), check_token(), record_decision() using hmac.compare_digest for timing-safe comparision and SQLite's atomic UPDATE to enforce "first click wins", approvals.py manages the transaction and links expire after 48 hours using real UTC time.

Module 6:
1 The desk has a web chat on the front end, a handler that routes between AI and tools in the middle, and a claims database with approval links in the back. We kept it this way because separating concerns means the AI can't accidentally approve claims—that logic stays pure Python in the decision layer.

2 We record Gemini's answers once during development, then replay them in CI so every test run gives identical results without burning API quota. The hallucination check catches made-up rule IDs before they reach users.

7 A typical claim question takes about 3 seconds end-to-end, with 2 AI calls and roughly 2000 tokens. The first call decides which tool to use, then the tool fetches data, then the second call answers. Filing a receipt with automatic approval costs basically nothing because it's pure Python checks—no AI involved.

8 I built the eval cases for automatic approval and hidden instruction detection, mapping the manual checks we did in Modules 2–5 into scenarios that run automatically. Kiro suggested adding a rule-card parameter to test dynamic thresholds, which I didn't do because the fixed card is simpler and catches the real bugs we care about.