import re
from app.services.ats_service import ATSService
from fastapi import APIRouter, UploadFile, File, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
# from app.config.database import supabase
from app.database.supabase_client import supabase
from app.services.candidate_service import CandidateService
from app.services.evaluation_service import EvaluationService
from app.services.chat_state import get_or_create_session, load_session, SessionState
from app.graph.resume_graph import resume_graph
from app.graph.graph import graph
from app.services.notification_service import notification_service

router = APIRouter()
candidate_service = CandidateService()
evaluation_service = EvaluationService()
ats_service = ATSService()
APPLY_PHRASES = {
    "apply", "i am interested", "i'm interested", "im interested", "interested",
    "interest", "yes", "yes please", "sure", "continue", "ready", "start",
    "begin", "go ahead", "proceed", "ok", "okay", "lets apply", "let's apply",
    "start application", "lets start", "let's start",
}

def _is_apply_intent(message: str) -> bool:
    normalized = re.sub(r"[^a-z0-9\s']", "", message.lower()).strip()
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized in APPLY_PHRASES

# ============================================================
# Apply Link Entry Point
# ============================================================
from fastapi.responses import RedirectResponse
@router.get("/apply/{job_token}")
def open_job(job_token: str, request: Request):

    # Save the job token
    request.session.pop("user_email", None)
    request.session.pop("chat_session_id", None)           # Remove previous login
    request.session["job_token"] = job_token

    return RedirectResponse(
            f"/login?token={job_token}",
            status_code=303
        )

# ============================================================
# Greeting
# ============================================================



# ============================================================
# Save Job Token from React
# ============================================================

@router.post("/save-job-token/{token}")
def save_job_token(token: str, request: Request):

    request.session["job_token"] = token
    print("Saving token:", token)

    print("Saved Job Token:", token)
    print("SESSION AFTER SAVE")
    print(dict(request.session))

    return {
        "success": True
    }

@router.get("/chat/greeting")
def get_greeting(request: Request):

    print("=" * 60)
    print("SESSION :", dict(request.session))
    print("=" * 60)

    if "user_email" not in request.session:
        return {
            "message": ""
        }

    token = request.session.get("job_token")
    email = request.session.get("user_email")

    print("TOKEN :", token)
    print("EMAIL :", email)

    if not token or not email:
        return {
            "message": "",
            "history": [],
            "session_id": None,
            "show_upload": False,
        }

    job = candidate_service.get_job_by_token(token)

    print("JOB :", job)

    if not job:
        return {
            "message": "",
            "history": [],
            "session_id": None,
            "show_upload": False,
        }

    session = get_or_create_session(job["id"], email)

    print("PHASE :", session.phase)
    print("HISTORY :", session.ctx.get("history"))

    if session.phase == "APPLICATION_COMPLETE":
        request.session.pop("job_token", None)
        request.session.pop("chat_session_id", None)

        return {
            "redirect": "/"
        }

    request.session["chat_session_id"] = session.session_id

    history = session.ctx.get("history", [])
    greeting = ""

    # Create greeting ONLY for a brand-new session
    if session.phase == "WAITING_TO_START" and len(history) == 0:

        greeting = (
            f"Hi! Welcome to the **{job['title']}** application.\n\n"
            f"I see you're applying for **{job['title']}** "
            f"at **{job.get('company_name', 'the company')}**.\n\n"
            f"I'm here to answer any questions about this position — "
            f"salary, responsibilities, experience, skills, benefits, or the hiring process.\n\n"
            f'Whenever you\'re ready, just say **"Apply"** to begin.'
        )

        print("GREETING CREATED")

        session.add_message("bot", greeting)
        session.save()

        history = session.ctx.get("history", [])

    print("RETURNING")
    print("Greeting:", greeting)
    print("History:", history)

    return {
        "message": greeting,
        "history": history,
        "session_id": session.session_id,
        "show_upload": session.phase == "RESUME_UPLOAD",
    }
# ============================================================
# Resume Upload
# ============================================================
@router.post("/upload-resume")
async def upload_resume(request: Request, file: UploadFile = File(...)):
    session_id = request.session.get("chat_session_id")
    if not session_id:
        return {"message": "No active session. Please start from the apply link."}

    session = load_session(session_id)

    if session.phase != "RESUME_UPLOAD":
        return {"message": "Resume upload is not expected at this stage."}

    result = await resume_graph.ainvoke(
    {
        "file": file,
        "chat_session_id": session.session_id
    }
)

    candidate_data = session.ctx.get("candidate_data", {})
    for key, val in result.get("candidate", {}).items():
        if val and str(val).strip():
            candidate_data[key] = val
    session.ctx["candidate_data"] = candidate_data
    session.ctx["resume_uploaded"] = True

    # ---- duplicate check as soon as we know the email ----
    dup_reply = _check_duplicate_if_needed(session, candidate_data.get("email"))
    if dup_reply:
        session.save()
        return {"message": dup_reply, "show_upload": False}

    missing = candidate_service.get_missing_fields(candidate_data)

    if missing:
        session.ctx["missing_fields"] = missing
        session.ctx["current_missing_index"] = 0
        session.phase = "RESUME_VALIDATION"
        first_field = missing[0].replace("_", " ")
        msg = (
            "Resume uploaded successfully.\n\n"
            "I still need a few details.\n\n"
            f"Please enter your **{first_field}**."
        )
        session.add_message("bot", msg)
        session.save()
        return {"message": msg, "show_upload": False}

    _save_final_application(session)
    msg = "Resume uploaded successfully. Your application is now complete. Thank you!"
    session.add_message("bot", msg)
    session.save()
    return {"message": msg, "show_upload": False}

# ============================================================
# Chat Endpoint - Deterministic Phase Router
# ============================================================
class ChatRequest(BaseModel):
    message: str

@router.post("/chat")
def candidate_chat(request: Request, body: ChatRequest):
    session_id = request.session.get("chat_session_id")
    if not session_id:
        return {"answer": "Please open a valid apply link to start.", "show_upload": False}

    session = load_session(session_id)
    user_msg = body.message.strip()
    session.add_message("user", user_msg)

    phase = session.phase

    if phase == "WAITING_TO_START":
        return _handle_waiting(session, user_msg)
    elif phase == "SCREENING":
        return _handle_screening(session, user_msg)
    elif phase == "RESUME_UPLOAD":
        reply = "Please upload your resume using the upload button above."
        session.add_message("bot", reply)
        session.save()
        return {"answer": reply, "show_upload": True}
    elif phase == "RESUME_VALIDATION":
        return _handle_resume_validation(session, user_msg)
    elif phase in ("APPLICATION_COMPLETE", "REJECTED", "STATUS_ENQUIRY"):
        reply = "Your application process has already been completed. Thank you!"
        session.add_message("bot", reply)
        session.save()
        return {"answer": reply, "show_upload": False}

    return {"answer": "Something went wrong. Please try again.", "show_upload": False}

# ============================================================
# Phase Handlers
# ============================================================
def _handle_waiting(session: SessionState, user_msg: str):
    if _is_apply_intent(user_msg):
        return _start_screening(session)

    job = candidate_service.get_job_details(session.job_id)
    if not job:
        reply = "I couldn't load the job details. Please try again."
        session.add_message("bot", reply)
        session.save()
        return {"answer": reply, "show_upload": False}

    history_texts = [m["content"] for m in session.ctx.get("history", []) if m["role"] == "user"]

    result = graph.invoke({
        "message": user_msg,
        "history": history_texts,
        "answer": "",
        "job": job,
    })

    reply = result.get("answer", "I'm not sure about that. Feel free to ask something else.")
    session.add_message("bot", reply)
    session.save()
    return {"answer": reply, "show_upload": False}

def _start_screening(session: SessionState):
    questions = candidate_service.get_screening_questions(session.job_id)

    if not questions:
        session.phase = "RESUME_UPLOAD"
        reply = (
            "Great! Let's begin your application.\n\n"
            "No screening questions are configured for this role.\n\n"
            "Please upload your resume to continue."
        )
        session.add_message("bot", reply)
        session.save()
        return {"answer": reply, "show_upload": True}

    session.phase = "SCREENING"
    session.ctx["screening_questions"] = questions
    session.ctx["current_screening_index"] = 0
    session.ctx["screening_answers"] = []

    first_q = questions[0]["question"]
    reply = (
        "Great! Let's begin the screening round.\n\n"
        f"**Question 1 of {len(questions)}**\n\n{first_q}"
    )
    session.add_message("bot", reply)
    session.save()
    return {"answer": reply, "show_upload": False}

def _handle_screening(session: SessionState, user_msg: str):
    questions = session.ctx.get("screening_questions", [])
    idx = session.ctx.get("current_screening_index", 0)
    answers = session.ctx.setdefault("screening_answers", [])

    if idx >= len(questions):
        return _handle_scoring(session)

    current_q = questions[idx]
    answers.append(user_msg)
    session.ctx["screening_answers"] = answers

    candidate_service.save_screening_answer(session.session_id, current_q["id"], user_msg)

    idx += 1
    session.ctx["current_screening_index"] = idx

    if idx < len(questions):
        next_q = questions[idx]["question"]
        reply = f"**Question {idx + 1} of {len(questions)}**\n\n{next_q}"
        session.add_message("bot", reply)
        session.save()
        return {"answer": reply, "show_upload": False}

    session.phase = "SCORING"
    session.save()
    return _handle_scoring(session)

def _handle_scoring(session: SessionState):
    job_details = candidate_service.get_job_details(session.job_id)
    questions = session.ctx.get("screening_questions", [])
    answers = session.ctx.get("screening_answers", [])

    result = evaluation_service.evaluate_candidate(
        job_details=job_details, questions=questions, answers=answers
    )

    session.ctx["evaluation_score"] = result["score"]
    session.ctx["evaluation_reason"] = result["reason"]
    session.ctx["candidate_passed"] = result["passed"]

    if not result["passed"]:
        session.phase = "REJECTED"
        reply = (
            "Thank you for completing the screening.\n\n"
            f"**Screening Score:** {result['score']}/100\n\n"
            f"**Result:** Not Qualified\n\n"
            f"**Reason:** {result['reason']}\n\n"
            "We appreciate your interest and encourage you to apply again in the future."
        )
        session.add_message("bot", reply)
        session.save()
        return {"answer": reply, "show_upload": False}

    session.phase = "RESUME_UPLOAD"
    reply = (
        "Congratulations! 🎉\n\n"
        f"**Screening Score:** {result['score']}/100\n\n"
        "You have successfully cleared the screening round.\n\n"
        "Please upload your resume to continue your application."
    )
    session.add_message("bot", reply)
    session.save()
    return {"answer": reply, "show_upload": True}

def _handle_resume_validation(session: SessionState, user_msg: str):
    missing = session.ctx.get("missing_fields", [])
    idx = session.ctx.get("current_missing_index", 0)
    candidate_data = session.ctx.get("candidate_data", {})

    if idx >= len(missing):
        _save_final_application(session)
        reply = "Your application is now complete. Thank you!"
        session.add_message("bot", reply)
        session.save()
        return {"answer": reply, "show_upload": False}

    

    current_field = missing[idx]
    value = user_msg.strip()

    # -----------------------------
    # Validation
    # -----------------------------
    if current_field == "name":
        if not re.fullmatch(r"[A-Za-z ]{2,50}", value):
            return {
                "answer": "❌ Invalid name. Please enter a valid name using only letters.",
                "show_upload": False
            }

    elif current_field == "phone":
        if not re.fullmatch(r"\d{10}", value):
            return {
                "answer": "❌ Invalid phone number. Please enter a valid 10-digit phone number.",
                "show_upload": False
            }

    elif current_field == "email":
        if not re.fullmatch(r"[^@]+@[^@]+\.[^@]+", value):
            return {
                "answer": "❌ Invalid email address. Please enter a valid email.",
                "show_upload": False
            }

    elif current_field == "total_experience_years":
        try:
            exp = float(value)
            if exp < 0 or exp > 50:
                raise ValueError
            value = exp
        except:
            return {
                "answer": "❌ Invalid experience. Please enter the number of years (Example: 2 or 3.5).",
                "show_upload": False
            }

    elif current_field == "notice_period_days":
        try:
            days = int(value)
            if days < 0 or days > 365:
                raise ValueError
            value = days
        except:
            return {
                "answer": "❌ Invalid notice period. Please enter the number of days.",
                "show_upload": False
            }

    elif current_field == "expected_salary":
        if not re.fullmatch(r"\d+", value.replace(",", "")):
            return {
                "answer": "❌ Invalid salary. Please enter only numbers.\nExample: 600000",
                "show_upload": False
            }
    elif current_field == "location":
        if not re.fullmatch(r"[A-Za-z][A-Za-z\s,.-]{1,49}", value):
            return {
                "answer": "❌ Invalid location. Please enter a valid city or location name.",
                "show_upload": False
            }
    elif current_field == "current_company":
        if value.lower() in ["fresher", "none", "nil", "na", "n/a"]:
            value = "Fresher"
        elif not re.fullmatch(r"[A-Za-z][A-Za-z0-9\s&.,'-]{1,99}", value):
            return {
                "answer": "❌ Invalid company name. Please enter a valid company name or type 'Fresher'.",
                "show_upload": False
            }

    
    # Save only after validation passes
    candidate_data[current_field] = value
    session.ctx["candidate_data"] = candidate_data

    if current_field == "email":
        dup_reply = _check_duplicate_if_needed(session, user_msg)
        if dup_reply:
            session.save()
            return {"answer": dup_reply, "show_upload": False}

    idx += 1
    session.ctx["current_missing_index"] = idx

    if idx < len(missing):
        next_field = missing[idx].replace("_", " ")
        reply = f"Thank you. Please enter your **{next_field}**."
        session.add_message("bot", reply)
        session.save()
        return {"answer": reply, "show_upload": False}

    _save_final_application(session)
    reply = "Thank you! Your profile is now complete. Your application has been submitted successfully. ✅"
    session.add_message("bot", reply)
    session.save()
    return {"answer": reply, "show_upload": False}

# ============================================================
# Helpers
# ============================================================
def _check_duplicate_if_needed(session: SessionState, email: str | None):
    if not email or session.ctx.get("duplicate_checked"):
        return None

    session.ctx["duplicate_checked"] = True
    existing = candidate_service.check_duplicate_application(email, session.job_id)
    if not existing:
        return None

    session.phase = "STATUS_ENQUIRY"
    reply = (
        f"It looks like you've already applied for this position with **{email}**.\n\n"
        f"Your current application status: **{existing.get('pipeline_status', 'Applied')}**.\n\n"
        "Thank you!"
    )
    session.add_message("bot", reply)
    return reply


def _save_final_application(session: SessionState):

    resume_data = session.ctx.get("candidate_data", {})

    merged = {}

    for field in [
        "name",
        "email",
        "phone",
        "location",
        "total_experience_years",
        "current_company",
        "notice_period_days",
        "expected_salary",
    ]:
        merged[field] = resume_data.get(field) or ""

    merged["job_id"] = session.job_id
    merged["chat_session_id"] = session.session_id

    # Save candidate
    saved_candidate = candidate_service.save_candidate(merged)

    candidate_id = saved_candidate["id"]

    # Link uploaded resume
    candidate_service.update_resume_candidate(
        session.session_id,
        candidate_id
    )

    # Save candidate profile
    if resume_data.get("skills") or resume_data.get("experience"):

        candidate_service.save_candidate_profile(
            candidate_id,
            resume_data,
            resume_data.get("raw_text", "")
        )


        # -----------------------------------
# Calculate ATS Score
# -----------------------------------

    job = candidate_service.get_job_details(session.job_id)

    evaluation_score = session.ctx.get("evaluation_score", 0)

    resume_data.update({
    "total_experience_years": merged["total_experience_years"],
    "current_company": merged["current_company"],
    "notice_period_days": merged["notice_period_days"],
    "expected_salary": merged["expected_salary"],
    })

    ats = ats_service.calculate_ats_score(
        candidate=resume_data,
        job=job,
        evaluation_score=evaluation_score
    )

    candidate_service.save_candidate_score(
        candidate_id,
        ats
    )
    print("=" * 50)
    print("Updating ATS Score")
    # print("Candidate ID:", candidate["id"])
    print("ATS Score:", ats["total_score"])
    candidate_service.update_candidate_ats_score(
        candidate_id,
        ats["total_score"]
    )
    notification_service.notify_hr(
    saved_candidate["name"],
    ats["total_score"]
    )

    notification_service.notify_candidate(
        saved_candidate["email"],
        saved_candidate["name"],
        "Under Review"
    )



    session.phase = "APPLICATION_COMPLETE"
    session.save()


