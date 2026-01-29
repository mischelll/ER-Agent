from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

def build_agent(checkpointer):
    parser_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    # 3. Pass the created tools to the agent
    return create_agent(
        model="gpt-4o-mini",
        checkpointer=checkpointer,
    )
