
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


# 2. Define agent state
class CareerState(TypedDict):
    question: str
    intent: str
    response: str
    user_id: str
    document_id: str
    job_description: str
    resume_text: str


# 3. Classify user intent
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


# 4. Resume assistant
def resume_assistant(state: CareerState):

    question = state["question"]
    user_id = state.get("user_id", "")
    document_id = state.get("document_id", "")

    if not user_id or not document_id:
        return {
            "response": "Please provide a valid user ID and document ID."
        }

    response = answer_with_context(
        question=question,
        document_id=document_id,
        user_id=user_id
    )

    return {"response": response}


# 5. Job assistant
def job_assistant(state: CareerState):

    job_description = state.get("job_description", "")

    if not job_description.strip():
        return {
            "response": "Please provide a job description."
        }

    try:
        analysis = analyze_job_description(job_description)
        return {"response": analysis}

    except Exception as e:
        print("Job assistant error:", repr(e))
        return {
            "response": "Unable to analyze the job description."
        }


# 6. Skill gap assistant
def skill_gap_assistant(state: CareerState):

    resume_text = state.get("resume_text", "")
    job_description = state.get("job_description", "")

    if not resume_text.strip():
        return {
            "response": "Please provide resume text."
        }

    if not job_description.strip():
        return {
            "response": "Please provide a job description."
        }

    try:
        analysis = analyze_skill_gap(
            resume_text=resume_text,
            job_description=job_description
        )

        return {"response": analysis}

    except Exception as e:
        print("Skill gap assistant error:", repr(e))
        return {
            "response": "Unable to complete skill gap analysis."
        }


# 7. General career assistant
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


# 8. Conditional routing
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

    return routes.get(
        state["intent"],
        "career_assistant"
    )


# 9. Build LangGraph workflow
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

career_graph = graph_builder.compile()


# 10. Test all four routes
if __name__ == "__main__":

    sample_resume = """
    Candidate Profile:
    B.Tech student.
    Programming: Java, Python.
    Backend: Spring Boot, REST APIs.
    Database: MySQL, SQL.
    Project: Student Management System using Spring Boot.
    """

    sample_job_description = """
    Java Backend Developer.

    Required skills:
    Java, OOP, Spring Boot, REST APIs,
    MySQL, SQL, DSA, Git and Docker.

    Freshers can apply.
    """

    test_cases = [
        {
            "name": "RESUME TEST",
            "question": "What technologies are mentioned in my resume?",
            "user_id": "user_001",
            "document_id": "7cee455fe926465b943d60ce5f9f1514",
            "job_description": "",
            "resume_text": ""
        },
        {
            "name": "JOB ANALYSIS TEST",
            "question": "Analyze this job description and identify its requirements.",
            "user_id": "",
            "document_id": "",
            "job_description": sample_job_description,
            "resume_text": ""
        },
        {
            "name": "SKILL GAP TEST",
            "question": "Compare my resume with this job description and identify my skill gaps.",
            "user_id": "",
            "document_id": "",
            "job_description": sample_job_description,
            "resume_text": sample_resume
        },
        {
            "name": "GENERAL CAREER TEST",
            "question": "How should a fresher prepare for a Java backend developer role?",
            "user_id": "",
            "document_id": "",
            "job_description": "",
            "resume_text": ""
        }
    ]

    for test in test_cases:

        print("\n" + "=" * 70)
        print(test["name"])
        print("=" * 70)

        initial_state: CareerState = {
            "question": test["question"],
            "intent": "",
            "response": "",
            "user_id": test["user_id"],
            "document_id": test["document_id"],
            "job_description": test["job_description"],
            "resume_text": test["resume_text"]
        }

        try:
            result = career_graph.invoke(initial_state)

            print("\nFINAL RESPONSE:")
            print(result["response"])

        except Exception as e:
            print("\nTEST FAILED:")
            print(repr(e))
