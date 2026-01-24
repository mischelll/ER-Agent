import asyncio

from dotenv import load_dotenv

from app.agent.agent import build_agent

load_dotenv()


async def run():
    agent = build_agent()

    state = await agent.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "My email is dev@example.com. Please answer this technical question: Explain JVM garbage collectors.",
                }
            ]
        }
    )

    print("\n=== FINAL ANSWER ===\n")
    print(state.get("answer"))


if __name__ == "__main__":
    asyncio.run(run())