"""The Bank of Australia Concierge graph.

"""

from __future__ import annotations

import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import (
    HumanInTheLoopMiddleware,
    PIIMiddleware,
    before_model,
    wrap_tool_call,
)
from langchain_core.messages import ToolMessage
from langchain_openai import ChatOpenAI

from concierge.context import get_prompt
from concierge.tools import TOOLS

load_dotenv(override=True)

# The system prompt (AGENTS.md) is pulled from LangSmith Context Hub at module
# import; a hub edit is picked up on the next process start. Falls back to the
# seed in concierge.prompts.SYSTEM_PROMPT when the hub is unreachable.
SYSTEM_PROMPT = get_prompt()


@wrap_tool_call
def handle_tool_errors(request, handler):
    try:
        return handler(request)
    except Exception as error:
        return ToolMessage(
            content=f"Tool error: {error}",
            tool_call_id=request.tool_call["id"],
            status="error",
        )


@before_model
def recover_unanswered_tool_calls(state, runtime):
    messages = state["messages"]
    answered_call_ids = {
        message.tool_call_id for message in messages if isinstance(message, ToolMessage)
    }
    missing_responses = []
    for message in messages:
        for tool_call in getattr(message, "tool_calls", []):
            tool_call_id = tool_call["id"]
            if tool_call_id not in answered_call_ids:
                missing_responses.append(
                    ToolMessage(
                        content=(
                            f"Tool call to {tool_call['name']} has no recorded response. "
                            "Please retry the tool call or respond using available information."
                        ),
                        tool_call_id=tool_call_id,
                        status="error",
                    )
                )
                answered_call_ids.add(tool_call_id)
    if missing_responses:
        return {"messages": missing_responses}


graph = create_agent(
    model=ChatOpenAI(
        model=os.getenv("MODEL_NAME", "gpt-4o-mini"),
        base_url=os.getenv("BASE_URL"),
        temperature=0
    ),
    tools=TOOLS,
    middleware=[
        HumanInTheLoopMiddleware(
            interrupt_on={"transfer_funds": {
                "allowed_decisions": ["approve", "edit", "reject"]}}),
        PIIMiddleware(
            "credit_card", strategy="mask", apply_to_tool_results=True, apply_to_input=True),
        handle_tool_errors,
        recover_unanswered_tool_calls,
    ],
    system_prompt=SYSTEM_PROMPT
)
