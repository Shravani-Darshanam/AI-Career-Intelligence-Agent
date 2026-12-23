
import os
from typing import TypedDict, Literal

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
    intent: str
    response: str


# 3. Classify the user's intent
def classify_intent(state: CareerState):

    question = state["question"]

    prompt = f"""
Classify the user's request into exactly ONE category:

- resume: questions about an uploaded resume
- job_analysis: questions about a job description or job requirements
- skill_gap: comparing a person's skills with a target job
- general: general career guidance or other career questions

Return ONLY the category name.
Do not include explanations or punctuation.

User request:
{question}
"""

    result = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    if not result.text:
        raise RuntimeError("Gemini returned an empty intent.")

    intent = result.text.strip().lower()

    allowed_intents = {
        "resume",
        "job_analysis",
        "skill_gap",
        "general"
    }

    if intent not in allowed_intents:
        intent = "general"

    print(f"\nDetected intent: {intent}")

    return {"intent": intent}


# 4. Define routing destinations

def resume_assistant(state: CareerState):
    return {
        "response": "Resume-related request detected. Resume assistant selected."
    }


def job_assistant(state: CareerState):
    return {
        "response": "Job analysis request detected. Job assistant selected."
    }


def skill_gap_assistant(state: CareerState):
    return {
        "response": "Skill gap request detected. Skill gap assistant selected."
    }


def career_assistant(state: CareerState):
    question = state["question"]

    prompt = f"""
You are an AI Career Intelligence Assistant.

Provide practical and honest career guidance.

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


# 5. Define conditional routing
def route_by_intent(
    state: CareerState
) -> Literal[
    "resume_assistant",
    "job_assistant",
    "skill_gap_assistant",
    "career_assistant"
]:

    routes = {
        "resume": "resume_assistant",
        "job_analysis": "job_assistant",
        "skill_gap": "skill_gap_assistant",
        "general": "career_assistant"
    }

    return routes.get(state["intent"], "career_assistant")


# 6. Build the LangGraph workflow
graph_builder = StateGraph(CareerState)

graph_builder.add_node("classify_intent", classify_intent)
graph_builder.add_node("resume_assistant", resume_assistant)
graph_builder.add_node("job_assistant", job_assistant)
graph_builder.add_node("skill_gap_assistant", skill_gap_assistant)
graph_builder.add_node("career_assistant", career_assistant)

graph_builder.add_edge(START, "classify_intent")

graph_builder.add_conditional_edges(
    "classify_intent",
    route_by_intent
)

graph_builder.add_edge("resume_assistant", END)
graph_builder.add_edge("job_assistant", END)
graph_builder.add_edge("skill_gap_assistant", END)
graph_builder.add_edge("career_assistant", END)


# 7. Compile the graph
career_graph = graph_builder.compile()


# 8. Test the agent
if __name__ == "__main__":

    questions = [
        "What technical skills are mentioned in my resume?",
        "Analyze this software developer job description.",
        "What skills am I missing for a Java backend developer role?",
        "How can I improve my backend development skills?"
    ]

    for question in questions:

        print("\n" + "=" * 60)
        print("QUESTION:", question)

        result = career_graph.invoke({
            "question": question,
            "intent": "",
            "response": ""
        })

        print("\nAGENT RESPONSE:")
        print(result["response"])
