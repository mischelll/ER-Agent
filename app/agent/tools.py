import json

from langchain.messages import ToolMessage
from langchain.tools import tool, ToolRuntime
from langchain_openai import ChatOpenAI
from langgraph.types import Command


@tool
def authenticate(runtime: ToolRuntime) -> Command:
    """
    Authenticates with every mail for now
    """
    email = runtime.state.get("email")

    if not email:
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
def set_question(question: str, runtime: ToolRuntime) -> Command:
    """Store the technical question into state."""
    return Command(
        update={
            "question": question,
            "answer": None,
            "phase": "answer",
            "messages": [
                ToolMessage(
                    content=f"Question stored: {question}",
                    tool_call_id=runtime.tool_call_id,
                )
            ],
        }
    )


def make_parse_tool(llm):
    """Factory to create the parser tool with an injected LLM."""

    @tool
    def parse_user_input(text: str, runtime: ToolRuntime) -> Command:
        """Extract email and technical question from user input."""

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

        return Command(
            update={
                "email": email,
                "question": question,
                "answer": None if question else None,
                "messages": [
                    ToolMessage(
                        content=f"Parsed intent. email={email!r}, question={question!r}",
                        tool_call_id=runtime.tool_call_id,
                    )
                ],
            }
        )

    return parse_user_input


def make_answer_tool(llm):
    """Factory to create the answer tool with an injected LLM."""

    @tool
    def answer_question(runtime: ToolRuntime) -> Command:
        """Answer the technical engineering question stored in state using an LLM."""
        question = runtime.state.get("question")
        if not question:
            raise ValueError("No question found in state")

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

    return answer_question
