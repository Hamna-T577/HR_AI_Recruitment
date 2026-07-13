# 05 — Backend Architecture

# Overview

The Candidate Module backend is developed using **FastAPI** and follows a service-oriented architecture. Instead of placing all business logic inside API routes, the application separates responsibilities into independent services, LangGraph workflows, and database operations.

This modular architecture makes the application scalable, maintainable, and easier to extend.

The backend is responsible for:

- User Authentication
- Candidate Chat
- Resume Upload
- Resume Parsing
- AI-based Information Extraction
- Candidate Profile Management
- ATS Score Calculation
- Email Notifications
- Database Communication

---

# High-Level Backend Architecture

```
                 Candidate Browser
                        │
                        │ HTTP Request
                        ▼
                 FastAPI Application
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ▼               ▼               ▼
 Authentication      Candidate API    Resume API
        │               │               │
        └───────────────┼───────────────┘
                        ▼
                 LangGraph Workflow
                        │
      ┌─────────────────┼──────────────────┐
      │                 │                  │
      ▼                 ▼                  ▼
 Resume Parser      Groq LLM         SQL Generator
      │                 │                  │
      └─────────────────┼──────────────────┘
                        ▼
                Candidate Services
                        │
      ┌─────────────────┼──────────────────┐
      │                 │                  │
      ▼                 ▼                  ▼
 ATS Service     Notification Service  Candidate Service
                        │
                        ▼
                Supabase PostgreSQL
```

---

# Backend Layers

The backend consists of five layers.

```
Presentation Layer

↓

API Layer

↓

Workflow Layer

↓

Business Logic Layer

↓

Database Layer
```

Each layer has a dedicated responsibility.

---

# 1. Presentation Layer

The Presentation Layer consists of HTML templates and JavaScript that interact with the FastAPI backend.

Responsibilities

- Display Login Page
- Display Registration Page
- Display Chat Interface
- Upload Resume
- Send Chat Messages
- Display AI Responses

Files

```
login.html

register.html

candidate_chat.html
```

---

# 2. API Layer

The API layer receives every request from the frontend.

Main files

```
auth.py

candidate.py
```

Responsibilities

- Handle HTTP Requests
- Validate Input
- Start Candidate Session
- Trigger LangGraph
- Return JSON Responses

The API layer contains very little business logic.

Instead,

it delegates work to services.

---

# Authentication API

Handles

- User Registration
- User Login
- Session Creation

Flow

```
Browser

↓

POST /login

↓

Validate Credentials

↓

Create Session

↓

Return Success
```

---

# Candidate API

Handles

- Candidate Chat
- Resume Upload
- Resume Submission
- ATS Calculation Trigger
- Notification Trigger

This API controls the entire candidate workflow.

---

# 3. Workflow Layer

The Candidate Module uses LangGraph to organize AI workflows.

Instead of one long function,

the application divides work into nodes.

Examples

```
Generate SQL

↓

Execute SQL

↓

Generate Response
```

Resume Processing

```
Save Resume

↓

Parse Resume

↓

Extract Candidate

↓

Save Profile
```

Advantages

- Easy debugging
- Modular workflow
- Reusable nodes
- Better readability

---

# Chat Workflow

```
Candidate Question

↓

Generate SQL Node

↓

Execute SQL Node

↓

Generate Answer Node

↓

Candidate Response
```

This allows natural-language interaction with job information.

---

# Resume Workflow

```
Upload Resume

↓

Save Resume Node

↓

Parse Resume Node

↓

Extract Candidate Node

↓

Save Profile Node
```

Each node performs only one task.

---

# 4. Business Logic Layer

Business logic is implemented inside services.

The API layer never communicates directly with the database.

Instead,

all database operations happen through services.

Services included

```
Candidate Service

ATS Service

Parser Service

Resume Service

Notification Service

LLM Service
```

---

# Candidate Service

Responsible for

- Save Candidate
- Update Candidate
- Save Candidate Profile
- Save Resume Information
- Update ATS Score
- Retrieve Job Details
- Detect Missing Fields

This service acts as the communication layer between FastAPI and Supabase.

---

# Resume Service

Responsible for

```
Upload Resume

↓

Store Resume

↓

Return File Path
```

The uploaded file is saved locally before further processing.

---

# Parser Service

Responsible for converting

```
PDF

↓

Plain Text
```

The extracted text becomes the input for the LLM.

---

# LLM Service

Uses

```
Groq

↓

Llama-3.3-70B-Versatile
```

Responsibilities

- Resume Parsing
- Candidate Information Extraction

Input

Resume Text

Output

Structured JSON

Example

```json
{
  "name":"John",
  "skills":["Python","FastAPI"],
  "experience":[...],
  "education":[...]
}
```

---

# ATS Service

Responsible for evaluating

Candidate Resume

against

Selected Job Description.

Evaluation includes

- Skills
- Experience
- Education
- Resume Completeness
- AI Evaluation Score

Final output

```
ATS Score

Example

84.5
```

The score is saved into the Candidates table.

---

# Notification Service

Responsible for

```
Candidate Email

HR Email
```

Current implementation

```
Gmail SMTP
```

Future implementation

```
SendGrid

Amazon SES
```

Notifications are sent automatically after successful application submission.

---

# Database Layer

The Candidate Module uses Supabase PostgreSQL.

Main tables

```
users

jobs

candidate_resumes

candidates

candidate_profiles

candidate_scores

chat_sessions
```

Each service communicates with Supabase through the Python client.

No SQL is written directly inside the frontend.

---

# Request Flow

The following diagram shows a complete request.

```
Candidate

↓

Chat Message

↓

Candidate API

↓

LangGraph

↓

Generate SQL

↓

Supabase

↓

Job Information

↓

Groq LLM

↓

Final Answer

↓

Candidate
```

---

# Resume Processing Flow

```
Upload Resume

↓

Resume Service

↓

Parser Service

↓

LLM Service

↓

Candidate Service

↓

ATS Service

↓

Notification Service

↓

Application Complete
```

---

# Email Workflow

```
Application Submitted

↓

Candidate Saved

↓

ATS Calculated

↓

Notification Service

↓

SMTP Server

↓

HR Email

↓

Candidate Email
```

---

# Error Handling

The backend validates every stage.

Examples

Authentication

- Invalid Credentials
- Duplicate Registration

Resume Upload

- Unsupported File Type
- Missing Resume

Resume Parsing

- Empty PDF
- Corrupted File

Database

- Connection Failure
- Foreign Key Violation

Email

- SMTP Login Failure
- Invalid Recipient
- Network Failure

Errors are logged without exposing sensitive information to the user.

---

# Security Features

Current implementation

- Session Authentication
- Environment Variables
- SQL Validation
- Input Validation
- Protected Chat Routes

Future improvements

- JWT Authentication
- Refresh Tokens
- Rate Limiting
- SendGrid Email Verification
- Role-based Access Control

---

# Advantages of the Architecture

The backend architecture provides several advantages:

- Modular Design
- Clear Separation of Responsibilities
- Reusable Services
- Easy Maintenance
- AI Workflow Isolation
- Scalable Database Access
- Independent ATS Engine
- Independent Notification Service

Each component can be modified independently without affecting the rest of the application.

---

# Summary

The Candidate Module backend is organized into independent layers that separate APIs, AI workflows, business logic, and database access. FastAPI handles client requests, LangGraph orchestrates AI workflows, services implement core business logic, Supabase stores persistent data, and the Notification Service communicates application updates through email. This modular design improves scalability, readability, maintainability, and future extensibility.