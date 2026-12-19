# Code Generation Plan - Module 3b

## Part 1: The Guard (guard.py)

### Step 1: Import regex module
- [x] Import `re` at the top of guard.py

**Why:** We need regex to find staff ID patterns in the message text.

---

### Step 2: Define the staff ID pattern
- [x] Create a regex pattern: `r'\b[Ee]\d{3,4}\b'`
- [x] This matches E or e, followed by 3 or 4 digits, as a whole word

**Why:** The pattern must catch both E012 and e012 (case-insensitive), with exactly 3 or 4 digits (not fewer, not more). The `\b` word boundaries prevent matching "3E" or "E12345".

---

### Step 3: Find all staff IDs in the text
- [x] Use `re.findall(pattern, text)` to get a list of all matches

**Why:** A message might contain multiple staff IDs, and we need to check each one.

---

### Step 4: Check each ID against the asker's ID
- [x] Loop through the found IDs
- [x] Compare each ID with asker_id using case-insensitive comparison (`.upper()`)
- [x] If any ID doesn't match the asker's ID, prepare the refusal

**Why:** The guard refuses if ANY ID in the message is not the asker's own. Case-insensitive comparison handles "E012", "e012", etc.

---

### Step 5: Return the refusal or None
- [x] If a non-matching ID was found, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
- [x] If no IDs were found, or all match the asker, return None

**Why:** The exact title and reason match what the done checks expect. Returning None lets handler.py proceed to the agent.

---

## Part 2: The Agent (agent.py)

### Step 6: Import LangGraph and types
- [x] Import `StateGraph`, `END` from `langgraph.graph`
- [x] Import `TypedDict` from `typing`
- [x] Import `types` from `google.genai`
- [x] Import the helpers: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step` from `model_tools`

**Why:** LangGraph needs these imports to build the state machine. The helpers are already implemented and tested.

---

### Step 7: Define the State structure
- [x] Create a `State` TypedDict with fields:
  - `conversation`: list (will hold types.Content objects)
  - `ai_calls`: int
  - `steps`: list
  - `tool_results`: list
  - `reply`: str
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int

**Why:** LangGraph needs a typed state so it knows what data flows through the graph. All fields that answer() must return are built up in state.

---

### Step 8: Implement model_step(state)
- [x] Call `await list_tools(session)` to get available tools
- [x] Call `await call_model(state["conversation"], tools)`
- [x] Increment `state["ai_calls"]` by 1
- [x] Append the returned Content to `state["conversation"]`
- [x] Create an `ai_step()` dict and append to `state["steps"]`
- [x] If the model returned text, set `state["reply"]` to it
- [x] Add the usage tokens to `state["input_tokens"]`, `state["output_tokens"]`, `state["total_tokens"]`
- [x] Return state

**Why:** This is where the AI model decides what to do. The state must be updated with the conversation history, counters, and tokens. The model's Content must be kept unchanged for Gemini's next call.

---

### Step 9: Implement tool_step(state)
- [x] Get the last message from `state["conversation"]` (the model's Content with tool calls)
- [x] For each tool call in that Content's parts:
  - [x] Call `await call_tool(session, call.name, call.args, asker_id)` wrapped in try/except
  - [x] Append `{"name": call.name, "data": result_or_exception}` to `state["tool_results"]`
  - [x] Call `tool_step(call.name, result_or_exception, seconds)` and append to `state["steps"]`
- [x] Create a list of `(call, result)` tuples
- [x] Call `tool_reply(calls_and_results)` to format the tool response message
- [x] Append that Content to `state["conversation"]`
- [x] Return state

**Why:** This runs the tools the model asked for. Each result goes into tool_results (for the return value) and into the conversation (so the model sees what happened). Timing each tool call gives accurate "What I did" reporting.

---

### Step 10: Implement should_continue(state)
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS`: if yes, return END
- [x] Get the last message from `state["conversation"]`
- [x] Check if that message has any tool calls (function_call parts)
- [x] If yes, return "tool_step"
- [x] Otherwise return END

**Why:** This routing edge decides whether to call tools (loop back through tool_step → model_step) or end. The 4-call limit is checked here, right after the model step, so we don't waste a tool call at the limit.

---

### Step 11: Build the StateGraph
- [x] Create `StateGraph(State)`
- [x] Add node: `graph.add_node("model_step", model_step)`
- [x] Add node: `graph.add_node("tool_step", tool_step)`
- [x] Add conditional edge: `graph.add_conditional_edges("model_step", should_continue, {"tool_step": "tool_step", END: END})`
- [x] Add edge: `graph.add_edge("tool_step", "model_step")`
- [x] Set entry point: `graph.set_entry_point("model_step")`

**Why:** This defines the agent's loop structure. Start at model_step, check if tools are needed, run tools if yes and loop back, or end if no tools or at limit.

---

### Step 12: Initialize and invoke the graph
- [x] Create the initial state dict with:
  - `conversation`: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - All counters at 0, empty lists for steps and tool_results, empty string for reply
- [x] Compile the graph: `app = graph.compile()`
- [x] Invoke it: `final_state = await app.ainvoke(initial_state)`

**Why:** The graph runs asynchronously, starting with the user's message and running until it reaches END. The final state has everything we need to return.

---

### Step 13: Extract and return the result
- [x] Return a dict with:
  - `reply`: `final_state["reply"]`
  - `steps`: `final_state["steps"]`
  - `ai_calls`: `final_state["ai_calls"]`
  - `input_tokens`, `output_tokens`, `total_tokens`: from final_state
  - `tool_results`: `final_state["tool_results"]`

**Why:** This is the format handler.py expects. All the work of building these values happened inside the graph nodes.

---

### Step 14: Pass session and asker_id to the steps
- [x] The model_step and tool_step need access to `session` and `asker_id` from the outer answer() function
- [x] Define them as nested functions inside answer() so they can access these variables via closure

**Why:** LangGraph passes only state to node functions. We need session (for MCP calls) and asker_id (for tool calls), so we define the nodes as inner functions that close over these values.

---

## Verification Steps

After writing the code:

1. Run `uv run pytest tests/test_module3b.py -v` to see which tests pass
2. If any fail, read the failure message and fix the code
3. Run the guard tests first (3 tests), then the agent tests (7 tests), then the integration test (2 messages through the chat page)
4. Run the ask.py commands to verify end-to-end behavior
5. Run check.py to verify the system still works
