"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


# Step 7: Define the State structure
class State(TypedDict):
    conversation: list
    ai_calls: int
    steps: list
    tool_results: list
    reply: str
    input_tokens: int
    output_tokens: int
    total_tokens: int


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    
    # Step 14: Get available tools once at the start
    tools = await list_tools(session)
    
    # Step 8: Implement model_step (as nested function to access session, tools, asker_id)
    async def model_step(state: State) -> State:
        """Call the AI model and update state."""
        # Call the model with current conversation
        result = await call_model(state["conversation"], tools)
        
        # Increment AI call counter
        state["ai_calls"] += 1
        
        # Append the model's Content to conversation (unchanged, for Gemini's next call)
        state["conversation"].append(result["content"])
        
        # Add an AI step to the steps list
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # If the model returned text, set it as the reply
        if result["text"]:
            state["reply"] = result["text"]
        
        # Accumulate token counts
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        
        return state
    
    # Step 9: Implement tool_step (as nested function to access session, asker_id)
    async def run_tools(state: State) -> State:
        """Call the tools the model requested and update state."""
        # Get the last message (the model's Content with tool calls)
        last_message = state["conversation"][-1]
        
        # Extract tool calls from the message parts
        tool_calls = [part.function_call for part in last_message.parts if part.function_call]
        
        # Call each tool and collect results
        calls_and_results = []
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
            except Exception as e:
                result = e
            seconds = round(time.time() - start, 2)
            
            # Store in tool_results for return value
            state["tool_results"].append({"name": call.name, "data": result})
            
            # Add a tool step to the steps list
            state["steps"].append(tool_step(call.name, result, seconds))
            
            # Collect for tool_reply
            calls_and_results.append((call, result))
        
        # Create the tool reply message for the model
        reply_content = tool_reply(calls_and_results)
        state["conversation"].append(reply_content)
        
        return state
    
    # Step 10: Implement should_continue routing function
    def should_continue(state: State) -> str:
        """Decide whether to call tools, or end."""
        # Check if we've reached the AI call limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if the last message has tool calls
        last_message = state["conversation"][-1]
        has_tool_calls = any(part.function_call for part in last_message.parts)
        
        if has_tool_calls:
            return "run_tools"
        else:
            return END
    
    # Step 11: Build the StateGraph
    graph = StateGraph(State)
    
    # Add nodes
    graph.add_node("model_step", model_step)
    graph.add_node("run_tools", run_tools)
    
    # Add conditional edge from model_step
    graph.add_conditional_edges(
        "model_step",
        should_continue,
        {
            "run_tools": "run_tools",
            END: END
        }
    )
    
    # Add edge from run_tools back to model_step
    graph.add_edge("run_tools", "model_step")
    
    # Set entry point
    graph.set_entry_point("model_step")
    
    # Step 12: Initialize and invoke the graph
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
    }
    
    # Compile and invoke
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Step 13: Extract and return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }

