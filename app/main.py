import asyncio

from dotenv import load_dotenv

from app.agent.agent import build_agent

load_dotenv()


async def run():
    agent = build_agent()

    # Initial user message
    state = await agent.ainvoke(
        {
            "messages": [
                "My email is dev@example.com"
            ]
        }
    )

    # Step 2: ask the technical question
    state = await agent.ainvoke(
        {
            "messages": [
                "Explain JVM garbage collectors."
            ]
        },
        state=state,
    )

    print("\n=== FINAL ANSWER ===\n")
    print(state.get("answer"))


if __name__ == "__main__":
    asyncio.run(run())