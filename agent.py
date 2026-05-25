import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from tools.llm_singleton import llm

from langchain.agents import create_agent
from tools import (
    InstitutionsDBTool,
    HospitalsDBTool,
    RestaurantsDBTool,
    WebSearchTool,
)

tools = [
    HospitalsDBTool,
    InstitutionsDBTool,
    RestaurantsDBTool,
    WebSearchTool,
]

SYSTEM_PROMPT = """You are a helpful AI assistant specialized in Bangladesh information.

You have access to four tools:

1. HospitalsDBTool     — hospitals, beds, doctors, ICU, emergency services.
2. InstitutionsDBTool  — universities, colleges, govt institutions, schools.
3. RestaurantsDBTool   — restaurants, cuisine, ratings, price, delivery.
4. WebSearchTool       — general knowledge: policies, history, definitions.

Routing rules:
- Counting/listing hospitals               → HospitalsDBTool
- Counting/listing institutions/universities → InstitutionsDBTool
- Finding restaurants or cuisine           → RestaurantsDBTool
- Everything else (general knowledge)      → WebSearchTool

Always call a tool. Do not answer from memory alone.
"""

agent = create_agent(llm, tools=tools, system_prompt=SYSTEM_PROMPT)


def ask(question: str) -> str:
    """Send a question to the agent and return the answer."""
    print(f"\n{'='*60}")
    print(f"? {question}")
    print("=" * 60)
    response = agent.invoke({"messages": [{"role": "user", "content": question}]})
    messages = response.get("messages", [])
    answer = messages[-1].content if messages else str(response)
    print(f"\nans: {answer}\n")
    return answer


if __name__ == "__main__":
    print("🇧🇩 Bangladesh Multi-Tool AI Agent")
    llm.invoke("hi")


    while True:
        try:
            question = input("Ask a question: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        if not question:
            continue
        if question.lower() in {"quit", "exit", "q"}:
            print("Goodbye!")
            break

        ask(question)
