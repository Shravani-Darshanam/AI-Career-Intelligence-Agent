
import os
from typing import TypedDict

from dotenv import load_dotenv
from google import genai
from langgraph.graph import StateGraph, START, END


# 1. Load Gemini API key
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = genai.Client(api_key=api_key)


# 2. Define the agent state
class CareerState(TypedDict):
    question: str
    response: str


# 3. Define the Gemini-powered node
def career_assistant(state: CareerState):

    question = state["question"]

    prompt = f"""
You are an AI Career Intelligence Assistant.

Help users with:
- Career planning
- Technical skill development
- Resume improvement
- Interview preparation
- Job readiness

Provide practical, structured and honest guidance.

User question:
{question}
"""

    result = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    if not result.text:
        raise RuntimeError("Gemini returned an empty response.")

    return {"response": result.text}


# 4. Build the LangGraph workflow
graph_builder = StateGraph(CareerState)

graph_builder.add_node("career_assistant", career_assistant)

graph_builder.add_edge(START, "career_assistant")
graph_builder.add_edge("career_assistant", END)


# 5. Compile the graph
career_graph = graph_builder.compile()


# 6. Test the agent
if __name__ == "__main__":

    result = career_graph.invoke({
        "question": "How can I improve my backend development skills?"
    })

    print("\nCareer Intelligence Agent Response:")
    print(result["response"])
