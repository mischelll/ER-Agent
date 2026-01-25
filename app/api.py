from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI
from pydantic import BaseModel

from app.agent.agent import build_agent
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Engineering Research Agent")
agent = build_agent()


class ChatRequest(BaseModel):
    message: str
    thread_id: str
    user_id: str


class ChatResponse(BaseModel):
    answer: Optional[str]
    authenticated: bool
    question: Optional[str]


@asynccontextmanager
async def lifespan(app: FastAPI):

    await agent.checkpointer.setup()
    yield

app = FastAPI(title="Engineering Research Agent", lifespan=lifespan)


@app.post("/chat")
async def chat(request: ChatRequest) -> ChatResponse:
    convo_id = f"{request.user_id}:{request.thread_id}"
    state = await agent.ainvoke(
        {"messages": {"role": "user", "content": request.message}},
        config={"configurable": {"thread_id": convo_id}},
    )
    return ChatResponse(
        answer=state.get("answer"),
        authenticated=state.get("authenticated", False),
        question=state.get("question"),
    )
