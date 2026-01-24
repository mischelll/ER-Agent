import json

from langchain.messages import ToolMessage
from langchain.tools import tool, ToolRuntime
from langchain_openai import ChatOpenAI
from langgraph.types import Command


@tool
def parse_user_input(text: str, runtime: ToolRuntime) -> Command:
    """Extract email and technical question from user input."""
    llm = ChatOpenAI(model="gpt-4.1-mini", temperature=0)

    prompt = f"""Return ONLY valid JSON (no markdown, no commentary).

    Schema:
    {{"email": string|null, "question": string|null}}

    Text:
    {text}
    """

    response = llm.invoke(prompt)

    try:
        data = json.loads(response.content)
    except Exception:
        data = {"email": None, "question": None}

    email = data.get("email")
    question = data.get("question")

    updates = {
        "phase": "auth",
        "email": email,
        "question": question,
        "messages": [
            ToolMessage(
                content=f"Parsed intent. email={email!r}, question={question!r}",
                tool_call_id=runtime.tool_call_id,
            )
        ],
    }

    return Command(update=updates)


@tool
def authenticate(runtime: ToolRuntime) -> Command:
    """
    Authenticates with every mail for now
    """
    email = runtime.state.get("email")

    if not email:
        # Stay in auth phase and ask for email.
        return Command(
            update={
                "authenticated": False,
                "phase": "auth",
                "messages": [
                    ToolMessage(
                        content="No email found. Please provide your email to continue.",
                        tool_call_id=runtime.tool_call_id,
                    )
                ],
            }
        )

    return Command(
        update={
            "authenticated": True,
            "phase": "question",
            "messages": [
                ToolMessage(
                    content=f"You are now authenticated: {email}.",
                    tool_call_id=runtime.tool_call_id,
                )
            ],
        }
    )


@tool
def answer_question(runtime: ToolRuntime) -> Command:
    """Answer the technical engineering question stored in state using an LLM."""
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
def set_question(runtime: ToolRuntime) -> Command:
    """
    Set question

    """
    question = runtime.state.get("question")

    if not question:
        # Stay in question phase and ask for the technical question.
        return Command(
            update={
                "phase": "question",
                "messages": [
                    ToolMessage(
                        content="No technical question found. Please provide your engineering question.",
                        tool_call_id=runtime.tool_call_id,
                    )
                ],
            }
        )

    return Command(
        update={
            "question": question,
            "phase": "answer",
            "messages": [
                ToolMessage(
                    content="Question stored.",
                    tool_call_id=runtime.tool_call_id,
                )
            ],
        }
    )
