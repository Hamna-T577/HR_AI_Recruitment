from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import os
import datetime
from google.auth.transport.requests import Request

SCOPES = ["https://www.googleapis.com/auth/calendar"]


class CalendarService:

    def __init__(self):

        creds = None


        if os.path.exists("token.json"):
            creds = Credentials.from_authorized_user_file(
                "token.json",
                SCOPES
            )

        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())

        elif not creds:
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json",
                SCOPES
            )

            creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:
            token.write(creds.to_json())

        

        self.service = build(
            "calendar",
            "v3",
            credentials=creds
        )

    def create_event(
        self,
        candidate_name,
        start_datetime,
        end_datetime
        ):

        event = {

            "summary": f"Interview with {candidate_name}",

            "description": "HR Interview",

            "start": {
                "dateTime": start_datetime.isoformat(),
                "timeZone": "Asia/Kolkata",
            },

        "end": {
            "dateTime": end_datetime.isoformat(),
            "timeZone": "Asia/Kolkata",
        },

        "conferenceData": {
            "createRequest": {
                "requestId": f"{candidate_name}-{start_datetime.timestamp()}",
                "conferenceSolutionKey": {
                    "type": "hangoutsMeet"
                }
            }
        }
    }

        created_event = (
            self.service.events()
            .insert(
                calendarId="primary",
                body=event,
                conferenceDataVersion=1
            )
            .execute()
        )

        return {
            "event_id": created_event["id"],
            "event_link": created_event["htmlLink"],
            "meet_link": created_event.get("hangoutLink"),
            "summary": created_event["summary"],
            "start": created_event["start"]["dateTime"],
            "end": created_event["end"]["dateTime"]
        }
    def update_event(
        self,
        event_id,
        start_time,
        end_time
    ):

        # Fetch existing event
        event = (
            self.service.events()
            .get(
                calendarId="primary",
                eventId=event_id
            )
            .execute()
        )

        # Update start & end time
        event["start"]["dateTime"] = start_time.isoformat()
        event["end"]["dateTime"] = end_time.isoformat()

        updated_event = (
            self.service.events()
            .update(
                calendarId="primary",
                eventId=event_id,
                body=event,
                conferenceDataVersion=1
            )
            .execute()
        )

        return updated_event



    
    def delete_event(
        self,
        event_id
        ):

        self.service.events().delete(
            calendarId="primary",
            eventId=event_id
        ).execute()

        return True
        