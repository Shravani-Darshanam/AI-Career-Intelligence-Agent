
import os
from typing import TypedDict, Literal

from dotenv import load_dotenv
from google import genai
from langgraph.graph import StateGraph, START, END

from rag_pipeline import answer_with_context
from job_analysis import analyze_job_description
from skill_gap import analyze_skill_gap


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
    user_id: str
    document_id: str
    job_description: str
    resume_text: str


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


# 4. Define the specialist nodes

def resume_assistant(state: CareerState):

    question = state["question"]
    user_id = state.get("user_id", "")
    document_id = state.get("document_id", "")

    if not user_id or not document_id:
        return {
            "response": (
                "Please provide a valid user ID and document ID "
                "to query an indexed resume."
            )
        }

    response = answer_with_context(
        question=question,
        document_id=document_id,
        user_id=user_id
    )

    return {"response": response}


def job_assistant(state: CareerState):

    job_description = state.get("job_description", "")

    if not job_description or not job_description.strip():
        return {
            "response": (
                "Please provide a job description so I can "
                "analyze its requirements."
            )
        }

    try:
        analysis = analyze_job_description(job_description)

        return {
            "response": analysis
        }

    except ValueError as e:
        return {
            "response": str(e)
        }

    except Exception as e:
        print("Job assistant error:", repr(e))

        return {
            "response": (
                "Unable to analyze the job description. "
                "Please try again."
            )
        }


def skill_gap_assistant(state: CareerState):

    resume_text = state.get("resume_text", "")
    job_description = state.get("job_description", "")

    if not resume_text or not resume_text.strip():
        return {
            "response": (
                "Please provide your resume text so I can "
                "compare your skills with the target job."
            )
        }

    if not job_description or not job_description.strip():
        return {
            "response": (
                "Please provide a job description so I can "
                "identify your skill gaps."
            )
        }

    try:
        analysis = analyze_skill_gap(
            resume_text=resume_text,
            job_description=job_description
        )

        return {
            "response": analysis
        }

    except ValueError as e:
        return {
            "response": str(e)
        }

    except Exception as e:
        print("Skill gap assistant error:", repr(e))

        return {
            "response": (
                "Unable to complete the skill gap analysis. "
                "Please try again."
            )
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

    sample_resume = """
    Candidate Profile:
    - B.Tech student
    - Programming: Java, Python
    - Backend: Spring Boot, REST APIs
    - Database: MySQL, SQL
    - Projects: Student Management System using Spring Boot
    - Tools: IntelliJ IDEA, VS Code
    """

    sample_job_description = """
    We are hiring a Java Backend Developer.

    Required skills:
    - Java and Object-Oriented Programming
    - Spring Boot
    - REST APIs
    - MySQL and SQL
    - Data Structures and Algorithms
    - Git
    - Docker

    Freshers can apply.
    """

    result = career_graph.invoke({
        "question": (
            "Compare my resume with this job description "
            "and identify my skill gaps."
        ),
        "intent": "",
        "response": "",
        "user_id": "",
        "document_id": "",
        "job_description": sample_job_description,
        "resume_text": sample_resume
    })

    print("\nCareer Intelligence Agent Response:")
    print(result["response"])
