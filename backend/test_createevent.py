from datetime import datetime, timedelta

from app.services.calendar_service import CalendarService

calendar = CalendarService()

start = datetime(2026, 7, 25, 14, 0)

end = start + timedelta(hours=1)

event = calendar.create_event(
    candidate_name="Neha",
    start_datetime=start,
    end_datetime=end
)

print("=" * 50)

print("Calendar Event Created")

print("=" * 50)

print()

print("Event ID")

print(event["id"])

print()

print("Calendar Link")

print(event["htmlLink"])

print()

meet_link = event["conferenceData"]["entryPoints"][0]["uri"]

print("Google Meet Link")

print(meet_link)