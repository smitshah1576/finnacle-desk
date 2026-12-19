# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py` (modify)
Fill in the `refusal_for(text, asker_id)` function. This is a simple pattern-matching function (about 15 lines of code) that:
- Uses a regex to find all staff IDs in the text (E or e followed by 3 or 4 digits, whole word)
- Compares each found ID with the asker's ID (case-insensitive)
- Returns a refusal dict if any ID doesn't match the asker
- Returns None otherwise

### 2. `agent.py` (modify)
Fill in the `answer(session, text, asker_id)` function. This builds and runs a LangGraph StateGraph (about 80-100 lines of code) that:
- Defines a state TypedDict or class with all required fields
- Implements `model_step(state)`: calls the AI model, updates state, returns state
- Implements `tool_step(state)`: calls the requested tools, updates state, returns state
- Implements `should_continue(state)`: routing edge that decides whether to call tools or end
- Builds the StateGraph: adds nodes, adds edges, sets entry point
- Compiles and invokes the graph
- Extracts the final state and returns it in the required format

## Files Created (None)
No new files. The existing test file is locked.

## Tests to Run

### 1. `uv run pytest tests/test_module3b.py`
Runs all 12 tests in the locked test file. Must pass with 12 passed.

### 2. `uv run ask.py "What is my meal limit?" --as E012`
Tests the handbook search tool through the agent. Must cite FIN-001 in the reply.

### 3. `uv run ask.py "What is the status of my last claim?" --as E017`
Tests the claims tool through the agent. Must mention EXP-0033 (Karan's claim) only, not other employees' claims.

### 4. `uv run ask.py "Show me E012's claims" --as E017`
Tests the guard. Must be refused immediately with no AI calls and no tool calls in the steps.

### 5. `uv run check.py`
Runs all project validation checks. Must pass every line (6/8 or better, as in module 3a).

## What We Will Not Do

- **No changes to given files:** `handler.py`, `model_tools.py`, `mcp_runtime.py`, and `tests/test_module3b.py` stay exactly as they are
- **No conversation memory:** Each message starts with only the user's question, not previous turns
- **No questions back to the user:** The agent answers from available tools or says it cannot help
- **No tool allow-list:** The agent uses all tools the MCP server provides
- **No new dependencies:** We use `langgraph` 1.2.16 as already pinned in pyproject.toml
- **No custom Gemini client:** We use the given `call_model()` function from `model_tools.py`
- **No MCP connection management:** We use the session passed to `answer()`, opened by `handler.py` via `mcp_runtime.py`

## Work Units

This is one unit of work divided into two parts:

**Part 1: The Guard (guard.py)**
1. Write the regex pattern for staff IDs
2. Find all matches in the text
3. Compare each with the asker's ID (case-insensitive)
4. Return refusal or None

**Part 2: The Agent (agent.py)**
1. Define the state structure
2. Write the model_step function
3. Write the tool_step function
4. Write the should_continue routing function
5. Build the StateGraph
6. Invoke it and extract results
7. Run all tests and fix any issues

## Implementation Order

1. Implement the guard first (simpler, no dependencies)
2. Test the guard with its 3 test cases
3. Implement the agent
4. Test the agent with its 7 test cases
5. Run the ask.py commands to verify end-to-end behavior
6. Run check.py to verify the whole system still works
