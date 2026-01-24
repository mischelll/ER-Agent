import asyncio

from dotenv import load_dotenv

from app.agent.agent import build_agent

load_dotenv()


async def run():
    agent = build_agent()

    state = await agent.ainvoke(
        {"messages": ["My email is dev@example.com. Explain JVM garbage collectors."]},
        config={"configurable": {"thread_id": "demo"}},
    )
    print(state.get("answer"))
    state = await agent.ainvoke(
        {"messages": ["Explain Shenandoah vs ZGC"]},
        config={"configurable": {"thread_id": "demo"}},
    )

    print("\n=== FINAL ANSWER ===\n")
    print(state.get("answer"))


if __name__ == "__main__":
    asyncio.run(run())
