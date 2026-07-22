import smtplib

from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from app.database.supabase_client import SMTP_EMAIL, SMTP_PASSWORD

class EmailService:

    def send_interview_email(
        self,
        candidate_email,
        candidate_name,
        interview_date,
        interview_time,
        meet_link,
        is_reschedule=False

    ):

        subject = (
            "Interview Rescheduled"
            if is_reschedule
            else "Interview Invitation"
        )

        body = f"""
Hello {candidate_name},

{"Your interview has been rescheduled." if is_reschedule else "Congratulations! Your interview has been scheduled."}

Interview Date : {interview_date}

Interview Time : {interview_time}

Google Meet Link:
{meet_link}

Please join 5 minutes before the scheduled time.

Best Regards,
HR Team
"""

        message = MIMEMultipart()

        message["From"] = SMTP_EMAIL
        message["To"] = candidate_email
        message["Subject"] = subject

        message.attach(MIMEText(body, "plain"))

        with smtplib.SMTP("smtp.gmail.com", 587) as server:

            server.starttls()

            server.login(SMTP_EMAIL, SMTP_PASSWORD)

            server.send_message(message)

        print("Interview email sent successfully.")



    
    def send_cancel_email(
        self,
        candidate_email,
        candidate_name,
        interview_date,
        interview_time,
    ):
        subject = "Interview Cancelled"

        body = f"""
    Hello {candidate_name},

    We regret to inform you that your scheduled interview has been cancelled.

    Interview Date:
    {interview_date}

    Interview Time:
    {interview_time}

    We sincerely apologize for the inconvenience.

    If another interview is scheduled, we will notify you by email.

    Best Regards,
    HR Team
    """

        message = MIMEMultipart()

        message["From"] = SMTP_EMAIL
        message["To"] = candidate_email
        message["Subject"] = subject

        message.attach(MIMEText(body, "plain"))

        with smtplib.SMTP("smtp.gmail.com", 587) as server:

            server.starttls()

            server.login(SMTP_EMAIL, SMTP_PASSWORD)

            server.send_message(message)

        print("Cancellation email sent.")