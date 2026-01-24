from typing import Optional, Literal

from langchain.agents import AgentState


class ResearchState(AgentState):
    authenticated: bool
    question: Optional[str]
    answer: Optional[str]
    phase: Literal["auth", "question", "answer"]
    email: Optional[str]
