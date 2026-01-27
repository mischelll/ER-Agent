from typing import Callable

from langchain.agents import create_agent
from langchain.agents.middleware import wrap_model_call, dynamic_prompt
from langchain.agents.middleware import ModelRequest, ModelResponse
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver

from .state import ResearchState
from .tools import authenticate, make_parse_tool
from .prompts import AUTH_PROMPT, RESEARCH_PROMPT


@dynamic_prompt
def prompt_router(request: ModelRequest) -> str:
    """Choose the system prompt based on state."""
    authenticated = request.state.get("authenticated", False)

    if not authenticated:
        return AUTH_PROMPT

    return RESEARCH_PROMPT


def build_agent():
    parser_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    # 2. Create the tools with the dependencies injected
    parse_tool = make_parse_tool(parser_llm)

    @wrap_model_call
    async def tool_gating(
            request: ModelRequest,
            handler: Callable[[ModelRequest], ModelResponse]
    ) -> ModelResponse:
        """Gate tools based on state to enforce workflow."""
        global tools
        authenticated = request.state.get("authenticated", False)
        email = request.state.get("email", "")

        if not authenticated:
            if not email:
                tools = [parse_tool]
            else:
                tools = [authenticate]

        request = request.override(tools=tools)
        return await handler(request)

    # 3. Pass the created tools to the agent
    return create_agent(
        model="gpt-4o-mini",
        tools=[authenticate, parse_tool],
        state_schema=ResearchState,
        middleware=[
            tool_gating,
            prompt_router
        ],
        checkpointer=InMemorySaver(),
    )
