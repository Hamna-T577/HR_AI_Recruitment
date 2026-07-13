# 02 — System Architecture

## Overview

The Candidate Module is responsible for handling the complete job application lifecycle from the candidate's perspective.

The system allows a candidate to:

1. Register/Login
2. Open the AI Recruitment Chat
3. Ask questions about the selected job
4. Upload a resume
5. Automatically extract candidate details
6. Calculate ATS score
7. Save candidate information
8. Notify both HR and Candidate through email

Unlike a traditional application form, the candidate communicates with an AI assistant that guides them throughout the application process.

---

# Overall Architecture

```
                Candidate
                    │
                    │
             Browser (Frontend)
                    │
                    │ HTTP
                    ▼
             FastAPI Backend
                    │
      ┌─────────────┼─────────────┐
      │             │             │
      │             │             │
      ▼             ▼             ▼
 Authentication   Chat Agent   Resume Upload
      │             │             │
      │             │             ▼
      │             │      Resume Parser
      │             │             │
      │             │             ▼
      │             │      LLM Information Extraction
      │             │             │
      │             │             ▼
      │             │      Candidate Profile
      │             │             │
      │             │             ▼
      │             │        ATS Evaluation
      │             │             │
      │             │             ▼
      │             │      Notification Service
      │             │
      ▼             ▼
              Supabase Database
```

---

# Major Components

The Candidate Module consists of six major subsystems.

## 1. Authentication Module

Responsible for

- Candidate Registration
- Candidate Login
- Session Management

The authentication system verifies user credentials before allowing access to the AI recruitment assistant.

Main files

```
app/api/auth.py
```

Responsibilities

- Register user
- Login user
- Store session
- Protect chat page

---

## 2. Candidate Chat Module

The chat module is the heart of the application.

Instead of filling a long application form, candidates communicate with an AI assistant.

The assistant can answer questions like

- Salary
- Required Skills
- Company Details
- Experience Required
- Responsibilities
- Benefits

The assistant always answers based only on the selected job description.

Main file

```
candidate.py
```

Responsibilities

- Maintain chat session
- Manage conversation state
- Handle application flow
- Guide candidate through resume upload
- Trigger ATS calculation
- Complete application

---

## 3. Resume Processing Module

Once the candidate uploads a resume,

the system automatically processes it.

Pipeline

```
PDF Resume

↓

Extract Text

↓

Parse Resume

↓

LLM Extraction

↓

Structured Candidate Data
```

Main files

```
resume_service.py

parser_service.py

llm_service.py

resume_nodes.py
```

Responsibilities

- Store uploaded resume
- Extract text
- Read PDF
- Generate structured candidate information

---

## 4. Candidate Profile Module

After parsing,

candidate information is stored inside Supabase.

Information stored

- Name
- Email
- Phone
- Skills
- Experience
- Education
- Certifications
- Projects
- Resume Text

Database Tables

```
candidates

candidate_profiles

candidate_resumes
```

Responsibilities

- Save candidate
- Save resume
- Save parsed profile
- Update ATS score

Main file

```
candidate_service.py
```

---

## 5. ATS Evaluation Module

The ATS Engine compares

Candidate Resume

with

Selected Job Description.

The engine evaluates

- Skills Match
- Experience Match
- Education Match
- Projects
- Certifications
- Resume Completeness

The result is a final ATS score.

Example

```
ATS Score

82.5 / 100
```

Main file

```
ats_service.py
```

Responsibilities

- Calculate ATS
- Save ATS score
- Update candidate record

---

## 6. Notification Module

After application completion,

emails are automatically sent.

Notifications

```
Candidate
```

Receives

- Application Submitted
- Status

```
HR
```

Receives

- New Candidate
- ATS Score

Main file

```
notification_service.py
```

Current implementation

```
Gmail SMTP
```

Future implementation

```
SendGrid

or

Amazon SES
```

Professional email services improve

- Deliverability

- Reliability

- Email reputation

- Spam protection

---

# AI Components

The project uses Groq LLM.

Model

```
llama-3.3-70b-versatile
```

The AI is responsible for

Resume Parsing

↓

Information Extraction

↓

Job Question Answering

↓

Conversation Generation

↓

Missing Field Detection

↓

Application Guidance

Unlike rule-based systems,

the assistant understands natural language.

Example

Candidate

```
Do I need React experience?
```

AI

```
Yes.

This position requires experience in React,
JavaScript and REST APIs.
```

---

# Database Layer

The application uses

Supabase PostgreSQL.

Major Tables

```
users

jobs

chat_sessions

candidate_resumes

candidates

candidate_profiles

candidate_scores
```

Each module communicates through the Candidate Service instead of directly accessing the database.

Benefits

- Clean Architecture

- Reusable code

- Easier maintenance

---

# Resume Processing Workflow

```
Upload Resume

↓

Save File

↓

Extract Text

↓

Parse Resume

↓

LLM Extraction

↓

Candidate Data

↓

Store Profile

↓

Calculate ATS

↓

Save ATS

↓

Send Notifications
```

---

# Candidate Chat Workflow

```
Candidate Message

↓

Conversation State

↓

LangGraph Node

↓

Generate SQL

↓

Execute SQL

↓

Retrieve Job Information

↓

Groq LLM

↓

Response

↓

Candidate
```

The chat assistant only answers questions related to the currently selected job.

It never recommends unrelated jobs.

---

# Email Notification Workflow

```
Application Completed

↓

Candidate Saved

↓

ATS Calculated

↓

Notification Service

↓

Send HR Email

↓

Send Candidate Email
```

This process happens automatically after the application is successfully submitted.

---

# Security Features

Current implementation

- Session Authentication

- SQL Safety Checks

- Resume Validation

- Parameterized Database Access

- Protected Chat Routes

Future Improvements

- JWT Authentication

- Rate Limiting

- SendGrid Email Verification

- Resume Virus Scanning

- Role-based Authorization

---

# High-Level Request Flow

```
Candidate

↓

Login

↓

Open Chat

↓

Ask Questions

↓

Upload Resume

↓

Resume Processing

↓

LLM Extraction

↓

Candidate Profile Saved

↓

ATS Evaluation

↓

Notification Sent

↓

Application Completed
```

---

# Summary

The Candidate Module integrates authentication, AI-powered conversation, resume parsing, ATS evaluation, candidate profile management, database storage, and automated notifications into a single workflow.

The architecture separates responsibilities into independent services, making the application modular, scalable, and easier to maintain while providing candidates with a conversational job application experience.