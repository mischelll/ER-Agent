from typing import Optional, Literal, Annotated

from langchain.agents import AgentState
from langgraph.graph import add_messages


def reduce_overwrite(left, right):
    return right

class ResearchState(AgentState):
    messages: Annotated[list, add_messages]
    authenticated: bool
    question: Annotated[Optional[str], reduce_overwrite]
    answer: Annotated[Optional[str], reduce_overwrite]
    phase: Literal["auth", "question", "answer"]
    email: Annotated[Optional[str], reduce_overwrite]
