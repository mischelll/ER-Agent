import asyncio

from dotenv import load_dotenv

from app.agent.agent import build_agent

load_dotenv()


# async def run():
#     agent = build_agent(checkpointer)
#
#     state = await agent.ainvoke(
#         {"messages": ["My email is dev@example.com. Explain JVM garbage collectors."]},
#         config={"configurable": {"thread_id": "demo"}},
#     )
#     print(state.get("messages")[-1])
#     state = await agent.ainvoke(
#         {"messages": state["messages"] + ["How should I answer such questions in an interview"]},
#         config={"configurable": {"thread_id": "demo"}},
#     )
#     print("\n ======== MID QUESTION =========\n")
#     print(state.get("messages")[-1])
#     state = await agent.ainvoke(
#         {"messages": state["messages"] + ["What was my first question"]},
#         config={"configurable": {"thread_id": "demo"}},
#     )
#     print("\n ======== END MID QUESTION =========\n")
#     print("\n=== FINAL ANSWER ===\n")
#     print(state.get("messages")[-1])
#
#
# if __name__ == "__main__":
#     asyncio.run(run())
