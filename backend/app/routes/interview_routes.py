from fastapi import APIRouter
from pydantic import BaseModel
from datetime import datetime

from app.services.interview_service import InterviewService

router = APIRouter(
    prefix="/interviews",
    tags=["Interviews"]
)

service = InterviewService()



class InterviewRequest(BaseModel):

    candidate_id: str

    job_id: str

    candidate_name: str

    interview_datetime: datetime

class RescheduleRequest(BaseModel):
    interview_datetime: datetime

@router.get("/")
def get_interviews():

    return {
        "interviews": service.get_all_interviews()
    }
@router.post("/schedule")
def schedule_interview(request: InterviewRequest):

    

    event = service.schedule_interview(

        candidate_id=request.candidate_id,

        job_id=request.job_id,

        candidate_name=request.candidate_name,

        interview_datetime=request.interview_datetime


    )

    return event

@router.put("/{interview_id}/reschedule")
def reschedule_interview(
    interview_id: str,
    request: RescheduleRequest
):
    return service.reschedule_interview(
        interview_id=interview_id,
        interview_datetime=request.interview_datetime
    )




@router.delete("/{interview_id}")
def cancel_interview(interview_id: str):

    return service.cancel_interview(
        interview_id
    )