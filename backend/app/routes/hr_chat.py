from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List

from app.graph.workflow import graph
from app.services.job_service import save_job
from app.services.chat_service import ChatService, get_empty_draft

from app.database.supabase_client import supabase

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
def chat(request: ChatRequest):
    """
    Process a chat message for a specific conversation.
    """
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

   
    result = graph.invoke(state)

    print("\nRESULT FROM GRAPH")
    print(result)


    for key in draft.keys():
        if key in result:
            draft[key] = result[key]

    ChatService.add_message(chat_id, "user", message)
    ChatService.add_message(chat_id, "assistant", result.get("reply", ""))

    ChatService.update_draft(chat_id, draft)


    if len(chat_data.get("messages", [])) <= 2:
        ChatService.auto_generate_title(chat_id, message)


    updated_chat = ChatService.get_chat(chat_id)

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
    chat_id = request.chat_id

    chat_data = ChatService.get_chat(chat_id)
    
    if not chat_data:
        raise HTTPException(
            status_code=404,
            detail="Chat not found."
        )

    draft = chat_data.get("draft", {})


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
        print("Experience Parse Error:", e)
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
        "status": "draft"
    }

    try:
        print("SAVING JOB TO SUPABASE")
        print(job_data)
        
        response = save_job(job_data)

# Newly created Job ID
        job_id = response.data[0]["id"]
        
        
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

# Retrieve saved questions
        saved_questions = get_questions(job_id)

        ChatService.mark_job_saved(
            chat_id,job_id
)

        print("JOB SAVED SUCCESSFULLY")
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
        print("SUPABASE ERROR:", e)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save job: {str(e)}"
        )


@router.post("/new-chat")
def create_new_chat():
    """
    Create a new chat conversation.
    """
    chat_data = ChatService.create_chat()
    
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
    chat_data = ChatService.get_chat(chat_id)
    
    if not chat_data:
        raise HTTPException(
            status_code=404,
            detail="Chat not found."
        )
    
    return {
        "chat_id": chat_id,
        "title": chat_data.get("title", "New Job"),
        "messages": chat_data.get("messages", []),
        "draft": chat_data.get("draft", get_empty_draft()),
        "jd_generated": chat_data.get("draft", {}).get("jd_generated", False)
    }


@router.get("/chats")
def list_chats():
    """
    List all chat conversations.
    """
    chats = ChatService.list_chats()
    
    return {
        "chats": chats
    }


@router.delete("/chat/{chat_id}")
def delete_chat(chat_id: str):
    """
    Delete a chat conversation.
    """
    success = ChatService.delete_chat(chat_id)
    
    if not success:
        raise HTTPException(
            status_code=404,
            detail="Chat not found."
        )
    
    return {
        "success": True,
        "message": "Chat deleted successfully."
    }
