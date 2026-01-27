from typing import Optional

from fastapi import FastAPI
from langchain_core.messages import HumanMessage, AIMessage
from pydantic import BaseModel

from app.agent.agent import build_agent
from dotenv import load_dotenv

load_dotenv()
agent = build_agent()


class ChatRequest(BaseModel):
    message: str
    thread_id: str
    user_id: str


class ChatResponse(BaseModel):
    answer: Optional[str]
    authenticated: bool


app = FastAPI(title="Engineering Research Agent")


@app.post("/chat")
async def chat(request: ChatRequest) -> ChatResponse:
    convo_id = f"{request.user_id}:{request.thread_id}"
    state = await agent.ainvoke(
        {"messages": [HumanMessage(content=request.message)]},
        config={"configurable": {"thread_id": convo_id}},
    )

    last_ai_message = next(
        msg for msg in reversed(state["messages"])
        if isinstance(msg, AIMessage)
    )

    return ChatResponse(
        answer=last_ai_message.content,
        authenticated=state.get("authenticated", False)
    )
