from dotenv import load_dotenv

from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from tools import calculator, word_count


load_dotenv()


model = ChatGoogleGenerativeAI(
    model="gemini-3.6-flash",
    
)


agent = create_agent(
    model=model,
    tools=[calculator,word_count],
    system_prompt="""
    You are a helpful AI assistant.

    Use the calculator tool whenever
    mathematical calculation is required.

    Always provide a clear final answer.
    """
)


result = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "'Explain what an AI agent is.'"

            }
        ]
    }
)
print("\n========== AGENT TRACE ==========\n")

for i, message in enumerate(result["messages"]):
    print(f"\n--- Message {i} ---")
    print("Type:", type(message).__name__)
    print("Content:", message.content)

    if hasattr(message, "tool_calls"):
        print("Tool calls:", message.tool_calls)

    if hasattr(message, "name"):
        print("Tool name:", message.name)

print("\n========== FINAL ANSWER ==========\n")
print(result["messages"][-1].content)

agent = create_agent(
    model=model,
    tools=[calculator, word_count],
    system_prompt="""
    You are a helpful AI assistant.

    Use the calculator tool for mathematical calculations.

    Use the word_count tool when the user asks
    you to count words.

    Always provide a clear final answer.
    """
)