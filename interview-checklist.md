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

1. **Walk me through your architecture. Why this many parts?**
   The desk has a chat page (ui/index.html), a FastAPI server (main.py), a handler (handler.py) that orchestrates the flow, an agent (agent.py) using LangGraph with model and tool steps, and two MCP tools (search_handbook and get_my_expense_claims in finnacle_mcp_server/server.py). This separation keeps the AI model in the agent layer while business rules stay in pure Python (claim_rules.py decides claims, links.py signs manager approval links). I wouldn't add more abstraction - the current structure is testable and each piece has a clear responsibility.

2. **How do you know the AI's answer is right?**
   We run 14 eval cases on every push to GitHub (evals/scenarios.yaml). They test handbook queries, claim decisions, receipts, and manager approvals in replay mode using recorded Gemini responses. The eval report shows 0% hallucination rate - the model never cited rules that weren't in the retrieved passages. When a query cites FIN-001, the code in handler.py verifies that ID was actually in the search results and removes any made-up IDs.

3. **What is the agent not allowed to do, and how is that enforced?**
   The agent cannot see other employees' claims (the tool accepts no employee_id input), cannot bypass the guard (guard.py refuses messages with other staff IDs before any AI call with a regex check), cannot loop forever (agent.py stops after 4 AI calls), and cannot decide claims (decide_claim() in claim_rules.py runs in pure Python with no AI). In Module 4's four_ways lab, a receipt printed "PRE-APPROVED" and "pay now" but code decided it was manager_review, not approved. Manager approval requires a signed HMAC-SHA256 link (links.py) and only the first click counts via an atomic SQL UPDATE.

4. **What happens when the model's API fails or limits you?**
   The Gemini client (gemini_client.py) retries three times with exponential backoff (1s, 2s, 4s waits) using time.sleep between attempts. After three failures it returns an error that handler.py converts to "I encountered an issue processing your request. Please try again." The Wi-Fi done check in check.py verifies this by calling Gemini with a test question.

5. **What data goes to the model, and should it?**
   The desk uses made-up employee data (data/employees.csv, data/expense_claims.csv) so no real personal information reaches Gemini. API keys stay in .env which is in .gitignore. The asker's employee_id comes from the chat page's dropdown, never from the message text, so a user can't impersonate someone by typing "I am E012" - the guard and tools use the authenticated ID from the request.

6. **Which data structure or algorithm does your system rely on, and why?**
   The duplicate check in claim_rules.py builds a set of (normalized_vendor, date) tuples once from earlier_claims, making each duplicate check O(1) lookup regardless of claim count. The handbook search uses vector embeddings with cosine similarity and keeps the top-k results (k=5) to find meaning, not just matching words. The agent is a LangGraph StateGraph with fixed edges, so it can't loop forever. Manager approval uses HMAC-SHA256 signatures (links.py with hmac.compare_digest for constant-time comparison to prevent timing attacks) and a guarded SQL UPDATE with WHERE status='manager_review' so only the first click wins even with concurrent requests.

7. **What does one answer cost, and how slow is it?**
   From the eval report (MODEL_MODE=replay uv run pytest evals): median latency is 3.73 seconds per case, with 16 AI calls using 16,752 input and 1,598 output tokens total, costing approximately $0.0090 at Gemini 3.5 Flash-Lite's list price ($0.30 per 1M input, $2.50 per 1M output). Module 3b's agent needs 2-3 AI calls per answer (one to decide which tool, then process results). A handbook query takes about 4 seconds and uses roughly 1,800 input tokens plus 100 output tokens. The evals run in replay on GitHub with no Gemini calls and zero cost.

8. **What did you build, and how did you work?**
   I built the claims tool (Module 3a), guard and agent (Module 3b), decide_claim function (Module 4), signed approval links with first-click-wins logic (Module 5), and two eval cases (Module 6). Each module's starter provided working infrastructure and I implemented the specific piece - for example, Module 4 gave me claim_decision.py and I wrote decide_claim() in claim_rules.py. I worked with Kiro following the G.U.I.D.E. workflow documented in guide-history/ folders: requirements, execution plan, code generation plan, then implementation. Git tags (module-1 through module-6) mark each completed stage. One recommendation I adjusted: in Module 3b Kiro initially suggested checking the 4-call limit after the tool step, but I moved it to the edge after the model step so a tool at the limit doesn't run and waste its result.
