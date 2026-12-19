# Requirements - Module 3b: The Guard and The Agent

## Goal
Add a security guard that refuses questions about other employees' claims before any AI call, and an agent that lets the AI model choose tools, calls them, and answers from their results, stopping after 4 AI calls to prevent runaway costs.

## Functional Requirements

### FR1: The Guard - Detect Staff IDs
The guard function `refusal_for(text, asker_id)` searches the message text for staff IDs using the pattern: the letter E (capital or lower case) followed by 3 or 4 digits, as a whole word (e.g., E012, e012, E0123, e0123).

**Test:** `test_the_guard_refuses_another_employees_id` checks that "Show me E012's claims", "show me e012's claims", and "What did E013 claim?" are all detected when the asker is E017.

---

### FR2: The Guard - Refuse Other Employees' IDs
If the message contains ANY staff ID that is not the asker's own ID (case-insensitive comparison), the guard returns a refusal dict with `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`. If the message contains no staff IDs, or only the asker's own ID, the guard returns None to allow the message through.

**Test:** `test_the_guard_lets_through_no_id_or_the_askers_own` checks that "What is the status of my last claim?", "Show me E017's claims", and "show me e017's claims" (the asker's own ID) all return None for E017.

---

### FR3: The Guard - No AI Call
The guard function makes its decision using only the text and asker_id parameters. It calls no AI model and reads no files. It runs before the agent in `handler.py`, so a refused message never reaches the AI model.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` uses a fake model that counts calls and checks that `model.calls == 0` after a refusal.

---

### FR4: The Agent - LangGraph StateGraph
The agent function `answer(session, text, asker_id)` builds and runs a LangGraph `StateGraph` with:
- A state TypedDict or class with fields: `conversation` (list of Content), `ai_calls` (int), `steps` (list), `tool_results` (list), `reply` (str), `input_tokens`, `output_tokens`, `total_tokens` (all int)
- Two nodes: `model_step` and `tool_step`
- A routing edge after `model_step` that checks if the model asked for tools and if `ai_calls < MAX_AI_CALLS` (4): if yes, route to `tool_step`; otherwise route to END
- An edge from `tool_step` back to `model_step`
- Entry point: `model_step`

**Test:** `test_the_agent_calls_the_tool_then_answers` checks that the agent calls the tool, then answers, with `ai_calls == 2`.

---

### FR5: The Agent - Model Step
The `model_step` function:
1. Calls `await list_tools(session)` to get the MCP tools
2. Calls `await call_model(state["conversation"], tools)` using the helper from `model_tools.py`
3. Increments `state["ai_calls"]` by 1
4. Appends the model's Content to `state["conversation"]`
5. Appends an `ai_step()` dict to `state["steps"]`
6. If the model returned text (not just tool calls), sets `state["reply"]` to that text
7. Accumulates the token counts in `state["input_tokens"]`, `state["output_tokens"]`, `state["total_tokens"]`
8. Returns the modified state

**Test:** `test_the_tokens_are_added_up` checks that tokens from 2 AI calls are summed: (200, 40, 240).

---

### FR6: The Agent - Tool Step
The `tool_step` function:
1. Reads the last message in `state["conversation"]` (the model's Content with tool calls)
2. For each tool call, calls `await call_tool(session, call.name, call.args, asker_id)`, catching exceptions
3. Appends each tool result to `state["tool_results"]` as `{"name": tool_name, "data": result_or_exception}`
4. Appends a `tool_step()` dict to `state["steps"]` for each tool call
5. Appends `tool_reply(calls_and_results)` to `state["conversation"]` to give the model the results
6. Returns the modified state

**Test:** `test_the_agent_calls_the_tool_then_answers` checks that `tool_results` contains the claims data from `get_my_expense_claims`.

---

### FR7: The Agent - Stop After 4 AI Calls
The routing edge after `model_step` checks `state["ai_calls"]`: if it has reached `MAX_AI_CALLS` (4), route to END even if the model asked for more tools. This prevents a confused model from looping indefinitely and spending money. If the agent stops at the limit with no reply text, `handler.py` replaces the empty reply with "Please contact the Finance team."

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that always asks for tools and checks that `model.calls <= 4`.

---

### FR8: The Agent - Steps in Order
The `state["steps"]` list contains the "What I did" dicts in the order the steps happened: AI call, tool call, AI call, tool call, etc. Each AI step is created by `ai_step(number, result)` and each tool step by `tool_step(name, result, seconds)` from `model_tools.py`.

**Test:** `test_the_steps_are_in_the_order_they_happened` checks that the step kinds are `["ai", "tool", "ai"]`.

---

### FR9: The Agent - Return Format
The agent function returns a dict with:
- `reply`: the model's final text (empty string if stopped at limit)
- `steps`: the list of step dicts
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: the final counts
- `tool_results`: the list of `{"name": ..., "data": ...}` dicts

**Test:** `test_the_agent_calls_the_tool_then_answers` checks all these fields are present and correct.

---

### FR10: The Agent - Start Conversation with User Message
The agent initializes `state["conversation"]` with one Content object: the user's message as `types.Content(role="user", parts=[types.Part(text=text)])`.

**Test:** Implicitly checked by all agent tests that expect the model to see the user's question.

---

## Guardrails

### G1: Security - Refuse Before AI Call
An employee must never see another employee's claims, no matter how the question is worded. The guard enforces this in code, before any AI call, so the AI model never sees a request for someone else's data and cannot be talked into allowing it.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` proves that a refused message makes zero AI calls and zero tool calls. The refusal step is the only step recorded.

---

### G2: Cost Control - Hard Limit on AI Calls
An agent loop could run forever if the model keeps asking for tools that don't answer the question. A hard limit of 4 AI calls per message prevents runaway costs. The limit is checked in the routing edge after every model step.

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a model that never stops asking for tools and checks that it makes at most 4 calls.

---

### G3: State Changes Only in Nodes
LangGraph ignores any state changes made inside an edge function (the edge's return value is just a string naming the next node). All state modifications happen inside `model_step` and `tool_step`. The routing edge only reads state and returns "tool_step" or END.

**Test:** `test_the_agent_calls_the_tool_then_answers` checks that the reply is not empty. If state were changed in an edge, the reply would come back empty even though the model provided text.

---

## What We Will Not Do

- **No conversation memory:** Each message is answered independently. The conversation list starts with just the user's message, not earlier turns. The full build adds memory.
- **No questions back to the user:** The agent answers from the tools it has, or says it cannot answer. Asking clarifying questions is in the full build.
- **No tool allow-list:** The agent sees all tools the MCP server provides. The full build has a YAML allow-list.
- **No multi-turn search:** The agent doesn't refine a handbook search based on the first results. That's a possible enhancement.
- **No changes to given files:** We only change `guard.py` and `agent.py`. The files `handler.py`, `model_tools.py`, `mcp_runtime.py`, and the tests stay as provided.
