
import os
import sqlite3
from typing import TypedDict, Literal, Annotated

from dotenv import load_dotenv
from google import genai
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage, HumanMessage, AIMessage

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
    messages: Annotated[list[AnyMessage], add_messages]


# 3. Classify user intent
def classify_intent(state: CareerState):

    question = state["question"]

    previous_messages = state.get("messages", [])[:-1]

    history = "\n".join(
        f"{message.type}: {message.content}"
        for message in previous_messages
    )

    prompt = f"""
Classify the user's latest request into exactly ONE category:

- resume: questions about an uploaded resume
- job_analysis: questions about a job description or job requirements
- skill_gap: comparing a person's skills with a target job
- general: general career guidance or other career questions

Consider previous conversation context when interpreting
follow-up questions.

Return ONLY the category name.
Do not include explanations or punctuation.

Previous conversation:
{history}

Latest user request:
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
        response = "Please provide a valid user ID and document ID."

    else:
        response = answer_with_context(
            question=question,
            document_id=document_id,
            user_id=user_id
        )

    return {
        "response": response,
        "messages": [AIMessage(content=response)]
    }


# 5. Job assistant
def job_assistant(state: CareerState):

    job_description = state.get("job_description", "")

    if not job_description.strip():
        response = "Please provide a job description."

    else:
        try:
            response = analyze_job_description(job_description)

        except Exception as e:
            print("Job assistant error:", repr(e))
            response = "Unable to analyze the job description."

    return {
        "response": response,
        "messages": [AIMessage(content=response)]
    }


# 6. Skill gap assistant
def skill_gap_assistant(state: CareerState):

    resume_text = state.get("resume_text", "")
    job_description = state.get("job_description", "")

    if not resume_text.strip():
        response = "Please provide resume text."

    elif not job_description.strip():
        response = "Please provide a job description."

    else:
        try:
            response = analyze_skill_gap(
                resume_text=resume_text,
                job_description=job_description
            )

        except Exception as e:
            print("Skill gap assistant error:", repr(e))
            response = "Unable to complete skill gap analysis."

    return {
        "response": response,
        "messages": [AIMessage(content=response)]
    }


# 7. General career assistant with conversation history
def career_assistant(state: CareerState):

    question = state["question"]

    previous_messages = state.get("messages", [])[:-1]

    history = "\n".join(
        f"{message.type}: {message.content}"
        for message in previous_messages
    )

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

    result = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    if not result.text:
        raise RuntimeError("Gemini returned an empty response.")

    response = result.text

    return {
        "response": response,
        "messages": [AIMessage(content=response)]
    }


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


# 10. Add persistent SQLite conversation memory

# This database file is created automatically if it doesn't exist.
sqlite_connection = sqlite3.connect(
    "career_memory.sqlite",
    check_same_thread=False
)

memory = SqliteSaver(sqlite_connection)

career_graph = graph_builder.compile(
    checkpointer=memory
)


# 11. Test persistent conversational memory
if __name__ == "__main__":

    thread_config = {
        "configurable": {
            "thread_id": "career-conversation-001"
        }
    }

    # First conversation message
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

    # Second message in the SAME conversation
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

    # Inspect saved conversation messages
    saved_state = career_graph.get_state(thread_config)

    print("\nSAVED CONVERSATION MESSAGE COUNT:")
    print(len(saved_state.values["messages"]))

    print("\nSQLite database: career_memory.sqlite")
