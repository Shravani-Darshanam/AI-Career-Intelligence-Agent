
import os
import sqlite3
import time
from typing import TypedDict, Literal, Annotated

from google import genai
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage, HumanMessage, AIMessage

from config import GEMINI_API_KEY
from rag_pipeline import answer_with_context
from job_analysis import analyze_job_description
from skill_gap import analyze_skill_gap


# 1. Initialize Gemini using centralized configuration
client = genai.Client(api_key=GEMINI_API_KEY)

MAX_HISTORY_MESSAGES = 10

MAX_GEMINI_ATTEMPTS = 3
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


# 2. Shared Gemini request helper with retry handling
def generate_gemini_content(prompt: str):

    for attempt in range(1, MAX_GEMINI_ATTEMPTS + 1):

        try:
            return client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

        except Exception as error:

            status = (
                getattr(error, "code", None)
                or getattr(error, "status_code", None)
            )

            try:
                status_code = int(status)
            except (TypeError, ValueError):
                status_code = None

            error_text = str(error).upper()

            is_retryable = (
                status_code in RETRYABLE_STATUS_CODES
                or any(
                    marker in error_text
                    for marker in (
                        "429",
                        "500",
                        "502",
                        "503",
                        "504",
                        "UNAVAILABLE",
                        "RESOURCE_EXHAUSTED",
                        "INTERNAL"
                    )
                )
            )

            if not is_retryable or attempt == MAX_GEMINI_ATTEMPTS:

                print(
                    f"Gemini request failed after {attempt} attempt(s):",
                    repr(error)
                )

                raise

            delay = 1.5 * attempt

            print(
                f"Temporary Gemini error. "
                f"Retrying in {delay} seconds "
                f"(attempt {attempt}/{MAX_GEMINI_ATTEMPTS})."
            )

            time.sleep(delay)

    raise RuntimeError("Gemini request could not be completed.")


# 3. Define agent state
class CareerState(TypedDict):
    question: str
    intent: str
    response: str
    user_id: str
    document_id: str
    job_description: str
    resume_text: str
    messages: Annotated[list[AnyMessage], add_messages]


# 4. Get recent conversation history
def get_recent_history(state: CareerState) -> str:

    messages = state.get("messages", [])

    previous_messages = messages[:-1]

    recent_messages = previous_messages[-MAX_HISTORY_MESSAGES:]

    return "\n".join(
        f"{message.type}: {message.content}"
        for message in recent_messages
    )


# 5. Classify user intent
def classify_intent(state: CareerState):

    question = state["question"]
    history = get_recent_history(state)

    prompt = f"""
Classify the user's latest request into exactly ONE category:

- resume: questions about information explicitly present in an uploaded resume
- job_analysis: questions about a job description or job requirements
- skill_gap: questions about candidate eligibility, role suitability,
  missing skills, skill improvement, strengths, or readiness for a target role
- general: general career guidance or other career questions

Important:
- Questions like "Am I eligible for an AI Engineer role?"
  are skill_gap questions.
- Questions like "What skills should I improve?"
  are skill_gap questions.
- Questions about a candidate's strengths or weaknesses
  are skill_gap questions.
- Consider previous conversation context when interpreting follow-ups.

Return ONLY the category name.
Do not include explanations or punctuation.

Previous conversation:
{history}

Latest user request:
{question}
"""

    try:

        result = generate_gemini_content(prompt)

        if not result.text:
            raise RuntimeError("Gemini returned an empty intent.")

        intent = result.text.strip().lower()

    except Exception as error:

        print(
            "Intent classification failed. "
            "Using general assistant:",
            repr(error)
        )

        intent = "general"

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


# 6. Resume assistant
def resume_assistant(state: CareerState):

    question = state["question"]
    user_id = state.get("user_id", "")
    document_id = state.get("document_id", "")

    if not user_id or not document_id:

        response = (
            "Please upload and index your resume before "
            "asking questions about it."
        )

    else:

        try:

            response = answer_with_context(
                question=question,
                document_id=document_id,
                user_id=user_id
            )

        except Exception as error:

            print("Resume assistant error:", repr(error))

            response = (
                "Unable to retrieve information from your resume. "
                "Please try again."
            )

    return {
        "response": response,
        "messages": [AIMessage(content=response)]
    }


# 7. Job assistant
def job_assistant(state: CareerState):

    job_description = state.get("job_description", "")

    if not job_description.strip():

        response = "Please provide a job description."

    else:

        try:

            response = analyze_job_description(job_description)

        except Exception as error:

            print("Job assistant error:", repr(error))

            response = (
                "Unable to analyze the job description. "
                "Please try again."
            )

    return {
        "response": response,
        "messages": [AIMessage(content=response)]
    }


# 8. Resume-aware skill gap assistant
def skill_gap_assistant(state: CareerState):

    question = state["question"]

    resume_text = state.get("resume_text", "")
    job_description = state.get("job_description", "")

    user_id = state.get("user_id", "")
    document_id = state.get("document_id", "")

    try:

        # Case 1: Both resume text and job description are supplied.
        # Preserve the existing dedicated skill gap analyzer.
        if resume_text.strip() and job_description.strip():

            response = analyze_skill_gap(
                resume_text=resume_text,
                job_description=job_description
            )

        # Case 2: An indexed resume is available.
        # Retrieve resume context through the existing RAG pipeline.
        elif user_id.strip() and document_id.strip():

            contextual_question = f"""
The user is asking for career guidance based on their uploaded resume.

User's question:
{question}

Target job description, if provided:
{job_description if job_description.strip() else "No specific job description was provided."}

Analyze the retrieved resume context and answer the user's question.

Instructions:
- Use the retrieved resume as the primary evidence.
- Identify skills and experience actually supported by the resume.
- Distinguish demonstrated skills from skills the candidate should learn.
- If a target role is mentioned, assess the candidate's current readiness
  against typical requirements for that role.
- Identify relevant missing or insufficiently demonstrated skills.
- Give practical next steps in priority order.
- Do not invent qualifications, projects, or work experience.
- Do not claim the candidate is eligible or ineligible for a particular
  employer without its actual eligibility criteria.
- Be honest about information that is not available in the resume.
"""

            response = answer_with_context(
                question=contextual_question,
                document_id=document_id,
                user_id=user_id
            )

        # Case 3: Resume text is available without an indexed document.
        elif resume_text.strip():

            prompt = f"""
You are an AI Career Intelligence Assistant.

Answer the user's question using the supplied resume.

Resume:
{resume_text}

User's question:
{question}

Target job description:
{job_description if job_description.strip() else "Not provided."}

Instructions:
- Use the resume as your primary evidence.
- Identify demonstrated skills and experience.
- Explain relevant skill gaps and practical learning priorities.
- Do not invent skills, projects, or qualifications.
- Distinguish current readiness from skills that can be learned.
- Be honest when information is unavailable.
"""

            result = generate_gemini_content(prompt)

            if not result.text:
                raise RuntimeError("Gemini returned an empty response.")

            response = result.text

        # Case 4: No usable resume source is available.
        else:

            response = (
                "Please upload and index your resume first. "
                "Then I can assess your skills, role suitability, "
                "and areas for improvement."
            )

    except Exception as error:

        print("Skill gap assistant error:", repr(error))

        response = (
            "Unable to complete the resume-based skill assessment "
            "right now. Please try again."
        )

    return {
        "response": response,
        "messages": [AIMessage(content=response)]
    }


# 9. General career assistant with conversation history
def career_assistant(state: CareerState):

    question = state["question"]
    history = get_recent_history(state)

    prompt = f"""
You are an AI Career Intelligence Assistant.

Provide practical, honest and context-aware career guidance.

Use the previous conversation to understand follow-up questions.
Do not ask the user to repeat information they have already provided.

Previous conversation:
{history}

Latest user question:
{question}
"""

    try:

        result = generate_gemini_content(prompt)

        if not result.text:
            raise RuntimeError("Gemini returned an empty response.")

        response = result.text

    except Exception as error:

        print("Career assistant error:", repr(error))

        response = (
            "CareerIQ's AI service is temporarily unavailable. "
            "Please try sending your question again in a little while."
        )

    return {
        "response": response,
        "messages": [AIMessage(content=response)]
    }


# 10. Conditional routing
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


# 11. Build LangGraph workflow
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


# 12. Add persistent SQLite conversation memory
MEMORY_DB_PATH = os.getenv("MEMORY_DB_PATH", os.path.join(os.path.dirname(__file__), "career_memory.sqlite"))
sqlite_connection = sqlite3.connect(
    MEMORY_DB_PATH,
    check_same_thread=False
)

memory = SqliteSaver(sqlite_connection)

career_graph = graph_builder.compile(
    checkpointer=memory
)


# 13. Test persistent conversational memory
if __name__ == "__main__":

    thread_config = {
        "configurable": {
            "thread_id": "career-conversation-001"
        }
    }

    first_question = "I am learning Java and Spring Boot."

    first_result = career_graph.invoke(
        {
            "question": first_question,
            "messages": [HumanMessage(content=first_question)],
            "intent": "",
            "response": "",
            "user_id": "",
            "document_id": "",
            "job_description": "",
            "resume_text": ""
        },
        config=thread_config
    )

    print("\nFIRST RESPONSE:")
    print(first_result["response"])

    second_question = "What should I learn next?"

    second_result = career_graph.invoke(
        {
            "question": second_question,
            "messages": [HumanMessage(content=second_question)]
        },
        config=thread_config
    )

    print("\nSECOND RESPONSE:")
    print(second_result["response"])

    saved_state = career_graph.get_state(thread_config)

    print("\nSAVED CONVERSATION MESSAGE COUNT:")
    print(len(saved_state.values["messages"]))

    print("\nSQLite database: career_memory.sqlite")
