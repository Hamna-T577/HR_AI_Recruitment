# 11 — Email Notification System

## Overview

The HR AI Recruitment Platform automatically sends email notifications whenever a candidate successfully submits an application.

The notification system keeps both the HR team and the candidate informed without requiring any manual action.

This feature improves communication, reduces recruiter workload, and provides candidates with immediate confirmation that their application has been received.

---

# Why Notifications Are Important

Without notifications,

• HR may not know immediately when a new application arrives.

• Candidates may wonder whether their application was successfully submitted.

The notification service solves both problems automatically.

---

# Notification Flow

```
Candidate uploads resume
            │
            ▼
Resume Parsing
            │
            ▼
Candidate Details Saved
            │
            ▼
ATS Score Calculated
            │
            ▼
Candidate Record Updated
            │
            ▼
Notification Service
      │               │
      ▼               ▼
HR Email        Candidate Email
```

---

# Notification Service

All email-related functionality is implemented inside

```

app/services/notification_service.py

```

The NotificationService class contains three major methods.

```
NotificationService
│
├── send_email()
│
├── notify_hr()
│
└── notify_candidate()
```

---

# send_email()

This is the common email sending function used by every notification.

Responsibilities:

- Connects to Gmail SMTP Server
- Starts encrypted TLS connection
- Logs into the company email account
- Creates HTML email
- Sends the email
- Closes the SMTP connection

SMTP Server:

```
smtp.gmail.com
```

Port:

```
587
```

Encryption:

```
TLS (Transport Layer Security)
```

---

# HR Notification

After ATS scoring is completed, the system automatically sends an email to the HR team.

Information included:

- Candidate Name
- ATS Score
- Current Status

Example:

```
Subject:

New Candidate Application
```

Email Body:

```
Candidate Name

ATS Score

Status

Under Review
```

This allows recruiters to immediately know when a new application has been received.

---

# Candidate Notification

The candidate also receives an automatic email confirming that the application was submitted successfully.

Information included:

- Candidate Name
- Current Application Status
- HR Team Signature

Example Status

```
Under Review
```

Later this same function can also send

```
Shortlisted

Interview Scheduled

Rejected

Offer Released
```

without modifying the email sending logic.

---

# HTML Emails

Emails are generated using HTML.

Benefits:

- Professional appearance
- Better formatting
- Tables
- Headings
- Company branding
- Works across modern email clients

The service also sends a plain text version for email clients that do not support HTML.

---

# SMTP Configuration

Email credentials are stored securely inside the environment file.

Example:

```
SMTP_EMAIL=company@gmail.com

SMTP_PASSWORD=xxxxxxxxxxxxxxxx

HR_EMAIL=hr@company.com
```

The SMTP password is a Gmail App Password rather than the normal Gmail account password.

This improves security by avoiding direct use of the primary account password.

---

# Gmail SMTP Workflow

```
Application

      │

      ▼

NotificationService

      │

      ▼

Gmail SMTP

      │

      ▼

Recipient Mail Server

      │

      ▼

Inbox
```

---

# Current Implementation

The project currently uses Gmail SMTP for sending emails.

Advantages:

- Easy to configure
- No additional infrastructure
- Suitable for development
- Suitable for small organizations
- Free

---

# Limitation of Gmail SMTP

Although Gmail SMTP is simple, it has several limitations.

Examples:

- Daily sending limits
- Rate limits
- Lower sender reputation
- Emails may occasionally be marked as spam
- Not intended for large-scale production systems

Because of these limitations, Gmail SMTP is primarily recommended for development and testing.

---

# Production Improvement

For production deployment, Gmail SMTP can be replaced with dedicated email delivery platforms such as:

- SendGrid
- Amazon SES
- Mailgun
- Brevo

These providers offer:

- Higher delivery rates
- SPF authentication
- DKIM signing
- DMARC support
- Bounce handling
- Email analytics
- Better sender reputation

This significantly reduces the chance of emails being classified as spam.

The NotificationService is designed so that only the email sending implementation needs to change while the notification methods remain unchanged.

---

# Benefits of the Notification Module

The automated notification system provides several advantages:

- Immediate HR alerts
- Instant candidate confirmation
- Improved communication
- Reduced manual work
- Professional recruitment experience
- Easy integration with future email providers
- Reusable notification architecture

```

---

The notification module serves as the communication layer of the HR AI Recruitment Platform by automatically informing both recruiters and candidates whenever important recruitment events occur.