from datetime import timedelta

from app.services.calendar_service import CalendarService
from app.database.supabase_client import supabase
from app.services.email_service import EmailService

email_service = EmailService()

class InterviewService:

    def __init__(self):
        self.calendar = CalendarService()

    def schedule_interview(
        self,
        candidate_id,
        job_id,
        candidate_name,
        interview_datetime,
    ):

        end_time = interview_datetime + timedelta(hours=1)

        event = self.calendar.create_event(
            candidate_name,
            interview_datetime,
            end_time,
        )

        meet_link = event["meet_link"]

        supabase.table("interviews").insert({

            "candidate_id": candidate_id,

            "job_id": job_id,

            "calendar_event_id": event["event_id"],

            "meet_link": meet_link,

            "interview_date": interview_datetime.date().isoformat(),

            "interview_time": interview_datetime.time().isoformat(),

            "status": "Scheduled"

        }).execute()
        candidate = (
            supabase
            .table("candidates")
            .select("email,name")
            .eq("id", candidate_id)
            .single()
            .execute()
        )

        candidate_email = candidate.data["email"]
        candidate_name = candidate.data["name"]

        email_service.send_interview_email(
            candidate_email=candidate_email,
            candidate_name=candidate_name,
            interview_date=interview_datetime.date(),
            interview_time=interview_datetime.strftime("%I:%M %p"),
            meet_link=event["meet_link"],
        )

        return {

            "message": "Interview Scheduled Successfully",

            "calendar_event_id": event["event_id"],

            "meet_link": event["meet_link"],

            "calendar_link": event["event_link"]

        }
            # 2026-12-12T14:00:00


    def get_all_interviews(self):

        response = (
            supabase
            .table("interviews")
            .select("""
                *,
                candidates(name,email),
                jobs(title)
            """)
            .order("created_at", desc=True)
            .execute()
        )

        return response.data
    
    

    def reschedule_interview(
        self,
        interview_id,
        interview_datetime
        ):
        # New end time
        end_time = interview_datetime + timedelta(hours=1)

        # Get interview details
        interview = (
            supabase
            .table("interviews")
            .select("*")
            .eq("id", interview_id)
            .single()
            .execute()
        )

        if not interview.data:
            raise Exception("Interview not found")

        interview = interview.data

        # Update Google Calendar Event
        self.calendar.update_event(
            event_id=interview["calendar_event_id"],
            start_time=interview_datetime,
            end_time=end_time
        )

        # Update Interview Table
        supabase.table("interviews").update({

            "interview_date": interview_datetime.date().isoformat(),

            "interview_time": interview_datetime.time().isoformat()

        }).eq("id", interview_id).execute()

        # Candidate Details
        candidate = (
            supabase
            .table("candidates")
            .select("name,email")
            .eq("id", interview["candidate_id"])
            .single()
            .execute()
        )

        candidate = candidate.data

        # Send Updated Email
        email_service.send_interview_email(

            candidate_email=candidate["email"],

            candidate_name=candidate["name"],

            interview_date=interview_datetime.date(),

            interview_time=interview_datetime.strftime("%I:%M %p"),

            meet_link=interview["meet_link"],
            is_reschedule=True


        )

        return {
            "message": "Interview Rescheduled Successfully"
        }


    
    def cancel_interview(
        self,
        interview_id
        ):

        interview = (
            supabase
            .table("interviews")
            .select("*")
            .eq("id", interview_id)
            .single()
            .execute()
        )

        if not interview.data:
            raise Exception("Interview not found")

        interview = interview.data

        # Delete Google Calendar Event
        self.calendar.delete_event(
            interview["calendar_event_id"]
        )

        # Candidate Details
        candidate = (
            supabase
            .table("candidates")
            .select("name,email")
            .eq("id", interview["candidate_id"])
            .single()
            .execute()
        )

        candidate = candidate.data

        # Send cancellation email

        email_service.send_cancel_email(

            candidate_email=candidate["email"],

            candidate_name=candidate["name"],

            interview_date=interview["interview_date"],

            interview_time=interview["interview_time"]

        )

        # Delete Interview Record

        (
            supabase
            .table("interviews")
            .delete()
            .eq("id", interview_id)
            .execute()
        )

        return {
            "message": "Interview Cancelled Successfully"
        }