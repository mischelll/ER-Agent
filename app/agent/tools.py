from langchain.messages import ToolMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import ToolRuntime
from langgraph.types import Command


@tool
def authenticate(email: str, runtime: ToolRuntime) -> Command:
    """
    Authenticate a user by email.
    For now, any email is accepted.
    """
    return Command(
        update={"authenticated": True,
                "messages": [
                    ToolMessage(content=f"You are now authenticated: {email}.",
                                tool_call_id=runtime.tool_call_id)
                ]}
    )


@tool
def answer_question(runtime: ToolRuntime) -> Command:
    """
    Answer a technical engineering question using an LLM.
    """
    question = runtime.state.get("question")
    if not question:
        raise ValueError("No question found in state")

    llm = ChatOpenAI(
        model="gpt-4.1-mini",
        temperature=0.2
    )
    response = llm.invoke(question)

    return Command(
        update={
            "question": question,
            "answer": response.content,
            "messages": [
                ToolMessage(
                    content="Answer generated.",
                    tool_call_id=runtime.tool_call_id,
                )
            ],
        }
    )

@tool
def set_question(question: str, runtime: ToolRuntime) -> Command:
    """
    Sets question in state
    """
    return Command(
        update={
            "question": question,
            "messages": [
                ToolMessage(
                    content="Question stored.",
                    tool_call_id=runtime.tool_call_id,
                )
            ],
        }
    )
