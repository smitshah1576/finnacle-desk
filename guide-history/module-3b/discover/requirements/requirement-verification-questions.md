# Requirement Verification Questions - Module 3b

## Question 1: Staff ID pattern strictness
How strict should the pattern be for detecting staff IDs in messages?

A. The letter E (capitals or lower case) followed by 3 or 4 digits, as a whole word  
B. The letter E followed by 1 or more digits  
C. Any text containing E and numbers close together  
D. Other (please describe)

**Recommended:** A — The letter E, in capitals or not, followed by three or four digits, as a whole word (e.g., E012, e012, E0123, e0123). This matches the actual employee ID format without catching harmless text like "3E" or "section E2".

[Answer]:
A
---

## Question 2: Refusal message format
What should the refusal title and reason be?

A. Title: "Only your own claims", Reason: "You can only see your own expense claims. Other employees' claims are private." Don't repeat the other person's ID.  
B. Let the code choose its own wording  
C. Title: "Access denied", Reason: "You don't have permission"  
D. Other (please describe)

**Recommended:** A — Use the exact title "Only your own claims" and reason "You can only see your own expense claims. Other employees' claims are private." This matches what the done checks expect.

[Answer]:
A
---

## Question 3: What happens at 4 AI calls?
When the agent reaches 4 AI calls, what should happen?

A. Stop immediately, even if there's no reply yet. The given handler.py will turn an empty reply into "Please contact the Finance team."  
B. Allow one more call to get a reply  
C. Continue until a reply is received  
D. Other (please describe)

**Recommended:** A — Stop after 4 AI calls, even if there is no reply yet. The handler replaces empty replies with "Please contact the Finance team", so this is safe.

[Answer]:
A
---

## Question 4: Agent state management
What does the agent's state keep track of?

A. The conversation (list of Content objects), the AI call counter, the steps list, the tool results list, the reply text, and all the token counts  
B. Only the conversation and the reply  
C. Everything in a single string  
D. Other (please describe)

**Recommended:** A — The state must hold: conversation (messages back and forth), counters (ai_calls), steps (what I did lines), tool_results (what tools returned), reply (final text), and token counts. Everything answer() must return is built up step by step.

[Answer]:
A
---

## Question 5: Tool failure handling
What should happen if a tool call fails?

A. Tell the model about the error. The given tool_reply() and tool_step() already handle failed tools.  
B. Skip the error and continue  
C. Stop the agent immediately  
D. Other (please describe)

**Recommended:** A — Pass the error to the model in the tool results. The helpers `tool_reply()` and `tool_step()` already know how to handle exceptions, so just let them work.

[Answer]:
A
---

## Question 6: When does the edge go back to the model?
After which step does the routing edge decide to loop back to the model or end?

A. The edge runs right after the model step. It checks: if the model asked for tools AND fewer than 4 calls have been made, go to the tool step; otherwise end. After the tool step, always go back to the model.  
B. The edge checks the limit after the tool step  
C. The edge checks the reply text to decide when to stop  
D. Other (please describe)

**Recommended:** A — The model step counts AI calls and stores them in state. The edge right after the model step reads that count: if the model asked for tools and the count is under 4, go to tools; otherwise end. After the tool step, always loop back to the model for it to process the results. This prevents running a tool at call 4 and throwing away its result.

[Answer]:
A
---

## Question 7: Multiple staff IDs in one message
What if a message contains several staff IDs?

A. Refuse the message if ANY staff ID in it is not the asker's own  
B. Allow it if at least one ID is the asker's  
C. Count how many IDs match and decide based on that  
D. Other (please describe)

**Recommended:** A — If the message mentions any employee ID that isn't the asker's own, refuse it. This is the safest security posture.

[Answer]:
A
---

## Question 8: Conversation memory
Should the agent remember earlier messages in the conversation?

A. No, not in this module. Each message is independent. Memory is in the full build only.  
B. Yes, keep the last 5 messages  
C. Yes, keep everything from the session  
D. Other (please describe)

**Recommended:** A — No memory in this module. The agent answers one message at a time. The full build adds memory, but that's not part of this module.

[Answer]:
A
---

## Assumptions

1. **LangGraph version:** We use `langgraph` 1.2.16 as pinned in pyproject.toml.
2. **State changes only in nodes:** LangGraph ignores any state changed inside an edge function. Only the model_step and tool_step functions may modify state; the routing edge only returns the name of the next node.
3. **Given files are unchanged:** We only modify `guard.py` and `agent.py`. The files `handler.py`, `model_tools.py`, `mcp_runtime.py`, and `tests/test_module3b.py` stay as they are.
4. **Helper functions:** We use the helpers from `model_tools.py` exactly as provided: `call_model()` for AI calls (not our own Gemini client), `call_tool()` for tools, `tool_reply()` to format results, `ai_step()` and `tool_step()` for the "What I did" lines.
5. **Refusal happens first:** The guard runs before any AI call, in `handler.py`. The guard function makes its decision using only the text and asker_id, with no AI call.
