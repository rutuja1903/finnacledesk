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


class State(TypedDict):
    """State for the agent graph."""
    conversation: list[types.Content]
    reply: str
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    tools: list[dict]
    asker_id: str
    tool_calls: list  # Stores the tool calls from the model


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
    
    # Define the model step as an inner function to access session
    async def model_step(state: State) -> State:
        """Call the model with the conversation and tools."""
        # Load tools on first call
        if not state["tools"]:
            state["tools"] = await list_tools(session)
        
        # Call the model
        result = await call_model(state["conversation"], state["tools"])
        
        # Increment AI call counter
        state["ai_calls"] += 1
        
        # Append AI step
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # Update token counts
        usage = result["usage_metadata"]
        state["input_tokens"] += usage["input_tokens"]
        state["output_tokens"] += usage["output_tokens"]
        state["total_tokens"] += usage["total_tokens"]
        
        # Store reply text if present
        if result["text"]:
            state["reply"] = result["text"]
        
        # Append model's response to conversation
        state["conversation"].append(result["content"])
        
        # Store tool calls for routing
        state["tool_calls"] = result["tool_calls"]
        
        return state
    
    # Define the tool step as an inner function to access session
    async def tool_step_node(state: State) -> State:
        """Execute the tools the model requested."""
        calls_and_results = []
        
        for call in state["tool_calls"]:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, state["asker_id"])
                # Append to tool_results for the final return
                state["tool_results"].append({"name": call.name, "data": result})
            except Exception as e:
                result = e
            
            seconds = round(time.time() - start, 2)
            # Append tool step
            state["steps"].append(tool_step(call.name, result, seconds))
            
            # Collect for tool_reply
            calls_and_results.append((call, result))
        
        # Create tool reply message and append to conversation
        tool_message = tool_reply(calls_and_results)
        state["conversation"].append(tool_message)
        
        return state
    
    # Define the routing function
    def route_after_model(state: State) -> str:
        """Route to tools if model requested them and we haven't hit the limit, otherwise end."""
        if state["tool_calls"] and state["ai_calls"] < MAX_AI_CALLS:
            return "tools"
        return END
    
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step_node)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    # Compile the graph
    app = graph.compile()
    
    # Initialize state
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "tools": [],
        "asker_id": asker_id,
        "tool_calls": [],
    }
    
    # Invoke the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
