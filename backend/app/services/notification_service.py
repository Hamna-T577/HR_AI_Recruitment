import smtplib

from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from email.utils import formatdate, make_msgid

from app.database.supabase_client import (
    SMTP_EMAIL,
    SMTP_PASSWORD,
    HR_EMAIL
)


class NotificationService:
    

    def send_email(
        self,
        to_email,
        subject,
        body
    ):

        try:

            message = MIMEMultipart("alternative")

            message["From"] = f"HR AI Recruitment <{SMTP_EMAIL}>"
            message["To"] = to_email
            message["Subject"] = subject

            message["Date"] = formatdate(localtime=True)
            message["Message-ID"] = make_msgid()

            plain_text = """
    HR AI Recruitment

    Please view this email in an HTML-compatible email client.
    """

            message.attach(MIMEText(plain_text, "plain"))
            message.attach(MIMEText(body, "html"))

            server = smtplib.SMTP("smtp.gmail.com", 587)
            server.starttls()
            server.login(SMTP_EMAIL, SMTP_PASSWORD)

            server.send_message(message)

            server.quit()

            print("Email Sent Successfully")

        except Exception as e:

            print(e)
    def notify_hr(
        self,
        candidate_name,
        ats_score
        ):

        print("notify_hr() called")

        subject = "New Candidate Application"

        body = f"""
<html>
<body style="font-family:Arial,sans-serif;">

<h2>New Candidate Application</h2>

<table border="1" cellpadding="8" cellspacing="0">

<tr>
<td><b>Candidate Name</b></td>
<td>{candidate_name}</td>
</tr>

<tr>
<td><b>ATS Score</b></td>
<td>{ats_score}</td>
</tr>

<tr>
<td><b>Status</b></td>
<td>Under Review</td>
</tr>

</table>

<br>

<p>Please log in to the HR Dashboard to review this application.</p>

<p>Regards,<br><b>HR AI Recruitment System</b></p>

</body>
</html>
"""

        self.send_email(
            HR_EMAIL,
            subject,
            body
        )



    def notify_candidate(
        self,
        email,
        name,
        status
    ):

        print("notify_candidate() called")

        print("Candidate Email :", email)

        subject = "Application Status Updated"

        body = f"""
<html>
<body style="font-family:Arial,sans-serif;color:#333;">

<h2>Application Status Update</h2>

<p>Dear <b>{name}</b>,</p>

<p>Thank you for applying through our HR AI Recruitment Platform.</p>

<p>Your current application status is:</p>

<h3 style="color:#1565C0;">{status}</h3>

<p>We will notify you about further updates.</p>

<br>

<p>Regards,</p>

<p>
<b>HR AI Recruitment Team</b><br>
Email: {SMTP_EMAIL}
</p>

</body>
</html>
"""

        self.send_email(
            email,
            subject,
            body
        )



notification_service = NotificationService()

        