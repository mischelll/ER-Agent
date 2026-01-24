from typing import Callable

from langchain.agents import create_agent
from langchain.agents.middleware import wrap_model_call, dynamic_prompt
from langchain.agents.middleware import ModelRequest, ModelResponse
from langgraph.checkpoint.memory import InMemorySaver

from .state import ResearchState
from .tools import authenticate, set_question, answer_question, parse_user_input
from .prompts import AUTH_PROMPT, RESEARCH_PROMPT


@wrap_model_call
async def tool_gating(
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse]
) -> ModelResponse:
    """Gate tools based on state to enforce a simple workflow.

    Workflow:
      If not authenticated -> only authenticate
      If authenticated and no question -> only set_question
      If authenticated and question set but no answer -> only answer_question
      If authenticated and answer already present -> no tools (model should respond)
    """
    authenticated = request.state.get("authenticated", False)

    if not authenticated:
        tools = [authenticate]
    else:

        question = request.state.get("question")
        answer = request.state.get("answer")

        if not question:
            tools = [set_question]
        elif not answer:
            tools = [answer_question]
        else:
            tools = []

    request = request.override(tools=tools)
    return await handler(request)


@dynamic_prompt
def prompt_router(request: ModelRequest) -> str:
    """Choose the system prompt based on state."""
    authenticated = request.state.get("authenticated", False)

    if not authenticated:
        return AUTH_PROMPT

    question = request.state.get("question")
    answer = request.state.get("answer")

    if not question:
        return (
                RESEARCH_PROMPT
                + "\n\nIMPORTANT: The user is authenticated. You MUST call the set_question tool to store the technical question before doing anything else."
        )

    if not answer:
        return (
                RESEARCH_PROMPT
                + "\n\nIMPORTANT: The question is already stored. You MUST call the answer_question tool now. Do not answer directly in text."
        )

    return RESEARCH_PROMPT


def build_agent():
    return create_agent(
        model="gpt-4.1-mini",
        tools=[authenticate, set_question, answer_question, parse_user_input],
        state_schema=ResearchState,
        middleware=[
            tool_gating,
            prompt_router
        ],
        checkpointer=InMemorySaver()
    )
