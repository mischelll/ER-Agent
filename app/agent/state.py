from typing import Optional

from langchain.agents import AgentState


class ResearchState(AgentState):
    authenticated: bool
    question: Optional[str]
    answer: Optional[str]
