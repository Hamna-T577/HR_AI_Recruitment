from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from app.core.logger import logger
import time
from app.graph.workflow import graph
from app.services.job_service import save_job
from app.services.chat_service import ChatService, get_empty_draft

from app.database.supabase_client import supabase
from fastapi import Depends
from app.dependencies.auth import get_current_user
from app.agents.screening_question_agent import (
    generate_screening_questions
)

from app.services.question_service import (
    save_questions,
    get_questions
)


router = APIRouter()


class ChatRequest(BaseModel):
    chat_id: str
    message: str


class SaveJobRequest(BaseModel):
    chat_id: str


@router.post("/chat")
def chat(request: ChatRequest,
         current_user= Depends(get_current_user)):
    """
    Process a chat message for a specific conversation.
    """

    start_time = time.time()

    logger.info("=" * 80)
    logger.info("NEW HR CHAT REQUEST")
    logger.info(f"Chat ID: {request.chat_id}")
    logger.info(f"User Message: {request.message}")


    chat_id = request.chat_id
    message = request.message

   
    chat_data = ChatService.get_chat(chat_id)
    
    if not chat_data:
        chat_data = ChatService.create_chat(chat_id)

    draft = chat_data.get("draft", get_empty_draft())

  
    state = {
        **draft,
        "current_message": message,
        "reply": "",
        "missing_fields": []
    }
    logger.info("Invoking LangGraph workflow...")
   
    result = graph.invoke(state)

    print("\nRESULT FROM GRAPH")
    logger.info("LangGraph execution completed.")
    logger.debug(f"Graph Result: {result}")


    for key in draft.keys():
        if key in result:
            draft[key] = result[key]

    ChatService.add_message(chat_id, "user", message)
    ChatService.add_message(chat_id, "assistant", result.get("reply", ""))

    ChatService.update_draft(chat_id, draft)


    if len(chat_data.get("messages", [])) <= 2:
        ChatService.auto_generate_title(chat_id, message)

    logger.info("Updating conversation history...")
    updated_chat = ChatService.get_chat(chat_id)
    execution_time = round(time.time() - start_time, 2)

    logger.info(f"Chat completed successfully in {execution_time} seconds.")
    logger.info("=" * 80)
    return {
        "reply": result.get("reply", ""),
        "draft": draft,
        "jd_generated": draft.get("jd_generated", False),
        "chat_id": chat_id,
        "title": updated_chat.get("title", "New Job")
    }


@router.post("/save-job")
def save_job_endpoint(request: SaveJobRequest):
    """
    Save the final approved JD to Supabase.
    This should only be called when HR clicks Submit Job.
    """


    start_time = time.time()

    logger.info("=" * 80)
    logger.info("SAVE JOB REQUEST")
    logger.info(f"Chat ID: {request.chat_id}")
    chat_id = request.chat_id

    chat_data = ChatService.get_chat(chat_id)
    logger.info("Fetching draft from chat session...")
    if not chat_data:
        raise HTTPException(
            status_code=404,
            detail="Chat not found."
        )
    logger.warning("Job description not generated.")
    draft = chat_data.get("draft", {})

    print("====================================")
    print("DRAFT CONTENT:")
    print(draft)
    print("Education:", draft.get("education_requirement"))
    print("====================================")
    if not draft.get("jd_generated"):
        raise HTTPException(
            status_code=400,
            detail="No job description has been generated yet."
        )

    if not draft.get("title"):
        raise HTTPException(
            status_code=400,
            detail="Job title is required."
        )


    employment_type = (
        draft.get("employment_type", "")
        .lower()
        .strip()
    )

    mapping = {
        "fulltime": "full_time",
        "full time": "full_time",
        "parttime": "part_time",
        "part time": "part_time",
        "contract": "contract",
        "intern": "internship",
        "internship": "internship"
    }

    employment_type = mapping.get(
        employment_type,
        employment_type
    )

  
    experience = 0
    try:
        exp_text = str(
            draft.get("experience_years", "0")
        ).lower()

        if "fresher" in exp_text:
            experience = 0
        else:
            digits = "".join(
                filter(str.isdigit, exp_text)
            )
            experience = int(digits) if digits else 0

    except Exception as e:
        logger.exception("Failed to parse experience.")
        experience = 0


    job_data = {
    "chat_id": chat_id,
    "created_by": "11111111-1111-1111-1111-111111111111",
    "title": draft.get("title"),
    "company_name": draft.get("company_name"),
    "summary": draft.get("jd_summary", ""),
    "responsibilities": draft.get("jd_responsibilities", ""),
    "requirements": draft.get("jd_requirements", ""),
    "benefits": draft.get("jd_benefits", ""),
    "location": draft.get("location"),
    "salary_range": draft.get("salary_range"),
    "experience_years": experience,
    "employment_type": employment_type,
    "required_skills": draft.get("required_skills", []),

    # NEW FIELD
    "education_requirement": ", ".join(
        draft.get("education_requirement", [])
    ),

    "status": "draft"
}

    try:
        print("SAVING JOB TO SUPABASE")
        logger.info("Saving job to Supabase...")
        logger.debug(f"Job Data: {job_data}")
        
        response = save_job(job_data)

# Newly created Job ID
        job_id = response.data[0]["id"]
        
        logger.info(f"Job saved successfully. Job ID: {job_id}")

# Newly created Job ID
        
        
        draft["job_saved"] = True
        draft["job_id"] = job_id
        draft["questions_generated"] = True

        ChatService.update_draft(chat_id, draft)
        print("JOB ID:", job_id)

# Fetch complete job details from Supabase
        job = (
    supabase
    .table("jobs")
    .select("*")
    .eq("id", job_id)
    .single()
    .execute()
)

# Generate screening questions using AI
        questions = generate_screening_questions(job.data)

# Save generated questions
        save_questions(job_id, questions)


        saved_questions = get_questions(job_id)
        logger.info("Loading saved screening questions...")
        ChatService.mark_job_saved(
            chat_id,job_id
)

        execution_time = round(time.time() - start_time, 2)

        logger.info("Job workflow completed successfully.")
        logger.info(f"Execution Time: {execution_time} sec")
        logger.info("=" * 80)
        print("QUESTIONS GENERATED")

        return {
    "success": True,
    "message": "Job saved successfully!",
    "job_id": job_id,
    "chat_id": chat_id,
    "job_data": job.data,
    "questions": saved_questions
}

    except Exception as e:
        logger.exception("Failed while saving job.")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save job: {str(e)}"
        )


@router.post("/new-chat")
def create_new_chat():
    """
    Create a new chat conversation.
    """

    logger.info("Creating new chat...")
    chat_data = ChatService.create_chat()
    logger.info(f"New Chat Created: {chat_data['chat_id']}")
    return {
        "success": True,
        "chat_id": chat_data["chat_id"],
        "title": chat_data["title"],
        "draft": chat_data["draft"]
    }


@router.get("/chat/{chat_id}")
def get_chat(chat_id: str):
    """
    Get a specific chat by ID.
    """
    logger.info(f"Loading chat: {chat_id}")
    chat_data = ChatService.get_chat(chat_id)
    
    if not chat_data:
        raise HTTPException(
            status_code=404,
            detail="Chat not found."
        )
    logger.warning(f"Chat not found: {chat_id}")
    
    return {
        "chat_id": chat_id,
        "title": chat_data.get("title", "New Job"),
        "messages": chat_data.get("messages", []),
        "draft": chat_data.get("draft", get_empty_draft()),
        "jd_generated": chat_data.get("draft", {}).get("jd_generated", False)
        
    }
logger.info("Chat loaded successfully.")



@router.get("/chats")
def list_chats():
    """
    List all chat conversations.
    """
    logger.info("Fetching all chats...")
    chats = ChatService.list_chats()
    logger.info(f"Total Chats: {len(chats)}")
    return {
        "chats": chats
    }


@router.delete("/chat/{chat_id}")
def delete_chat(chat_id: str):
    """
    Delete a chat conversation.
    """

    
    logger.info(f"Deleting Chat: {chat_id}")
    success = ChatService.delete_chat(chat_id)
    
    if not success:
        raise HTTPException(
            status_code=404,
            detail="Chat not found."
        )
    logger.warning(f"Chat not found: {chat_id}")
    return {
        "success": True,
        "message": "Chat deleted successfully."
    }
logger.info("Chat deleted successfully.")
