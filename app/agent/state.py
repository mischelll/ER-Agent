from typing import Optional, Literal, Annotated

from langchain.agents import AgentState

def reduce_overwrite(left, right):
    return right

class ResearchState(AgentState):
    authenticated: bool
    question: Annotated[Optional[str], reduce_overwrite]
    answer: Annotated[Optional[str], reduce_overwrite]
    phase: Literal["auth", "question", "answer"]
    email: Annotated[Optional[str], reduce_overwrite]
