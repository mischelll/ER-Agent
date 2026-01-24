import asyncio

from dotenv import load_dotenv

from app.agent.agent import build_agent

load_dotenv()


async def run():
    agent = build_agent()

    state = await agent.ainvoke(
        {"messages": ["My email is dev@example.com"],
         "authenticated": False,
         "question": None,
         "answer": None
         },
        config={"configurable": {"thread_id": "demo"}},
    )

    state = await agent.ainvoke(
        {"messages": ["Explain JVM garbage collectors."]},
        config={"configurable": {"thread_id": "demo"}},
    )

    print("\n=== FINAL ANSWER ===\n")
    print(state.get("answer"))


if __name__ == "__main__":
    asyncio.run(run())
