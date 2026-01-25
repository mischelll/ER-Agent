from typing import Callable

import aiosqlite
from langchain.agents import create_agent
from langchain.agents.middleware import wrap_model_call, dynamic_prompt
from langchain.agents.middleware import ModelRequest, ModelResponse
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

from .state import ResearchState
from .tools import authenticate, set_question, make_parse_tool, make_answer_tool
from .prompts import AUTH_PROMPT, RESEARCH_PROMPT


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
                + "\n\nCURRENT PHASE: Question Setting"
                + "\nYour goal is to record the user's technical question."
                + "\n- If the user provided a question, use `parse_user_input` or `set_question` to store it."
                + "\n- If the question is missing, ask the user for it."
        )

    if not answer:
        return (
                RESEARCH_PROMPT
                + "\n\nCURRENT PHASE: Answering"
                + "\nThe technical question is stored. You MUST now call the `answer_question` tool to generate the answer."
        )

    return RESEARCH_PROMPT


def build_agent():
    parser_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    solver_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)

    # 2. Create the tools with the dependencies injected
    parse_tool = make_parse_tool(parser_llm)
    answer_tool = make_answer_tool(solver_llm)

    @wrap_model_call
    async def tool_gating(
            request: ModelRequest,
            handler: Callable[[ModelRequest], ModelResponse]
    ) -> ModelResponse:
        """Gate tools based on state to enforce workflow."""
        authenticated = request.state.get("authenticated", False)
        email = request.state.get("email", "")

        if not authenticated:
            # Phase 1: Authentication
            if not email:
                tools = [parse_tool]
            else:
                tools = [authenticate]

        else:
            question = request.state.get("question")
            answer = request.state.get("answer")

            if not question:
                # Phase 2: Question Setting
                tools = [parse_tool, set_question]

            elif not answer:
                # Phase 3: Answering
                tools = [answer_tool]

            else:
                # Phase 4: Done
                tools = [parse_tool, set_question]

        request = request.override(tools=tools)
        return await handler(request)

    # 3. Pass the created tools to the agent
    saver = AsyncSqliteSaver(conn=aiosqlite.connect("er_agent_state.db"))
    return create_agent(
        model="gpt-4o-mini",
        tools=[authenticate, set_question, answer_tool, parse_tool],
        state_schema=ResearchState,
        middleware=[
            tool_gating,
            prompt_router
        ],
        checkpointer=saver,
    )
