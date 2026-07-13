# 08 — API Documentation

# Overview

The Candidate Module exposes RESTful APIs built using **FastAPI**. These APIs allow candidates to register, log in, chat with the AI assistant, upload resumes, submit applications, and retrieve job-related information.

All endpoints exchange data using JSON except resume upload, which uses multipart/form-data.

---

# API Architecture

```
Frontend

↓

HTTP Request

↓

FastAPI Router

↓

Service Layer

↓

LangGraph Workflow

↓

Supabase Database

↓

JSON Response

↓

Frontend
```

---

# Base URL

During development

```
http://localhost:8000
```

Example

```
http://localhost:8000/login
```

---

# API Categories

The Candidate Module APIs are divided into the following categories.

```
Authentication APIs

Candidate Chat APIs

Resume Upload APIs

Application APIs
```

---

# Authentication APIs

Authentication is handled by

```
app/api/auth.py
```

---

# 1 Register User

Endpoint

```
POST /register
```

Purpose

Creates a new candidate account.

Request

```json
{
    "name":"John Doe",
    "email":"john@gmail.com",
    "password":"Password@123"
}
```

Process

```
Validate Data

↓

Hash Password

↓

Save User

↓

Return Success
```

Successful Response

```json
{
    "message":"Registration Successful"
}
```

Possible Errors

```
Email Already Exists

Invalid Email

Missing Fields
```

---

# 2 Login User

Endpoint

```
POST /login
```

Purpose

Authenticates the candidate.

Request

```json
{
    "email":"john@gmail.com",
    "password":"Password@123"
}
```

Backend Process

```
Receive Credentials

↓

Find User

↓

Verify Password

↓

Create Session

↓

Return Success
```

Response

```json
{
    "success":true
}
```

Possible Errors

```
Invalid Password

User Not Found
```

---

# Candidate Chat APIs

Candidate chat is managed inside

```
app/api/candidate.py
```

---

# 3 Candidate Chat

Endpoint

```
POST /candidate/chat
```

Purpose

Allows candidates to ask questions about the selected job.

Example Request

```json
{
    "message":"What skills are required?"
}
```

Workflow

```
Receive Question

↓

LangGraph

↓

Generate SQL

↓

Execute SQL

↓

Generate Answer

↓

Return Response
```

Example Response

```json
{
    "answer":"The required skills include Python, FastAPI, SQL, and Docker."
}
```

Possible Errors

```
Invalid Session

Unsafe SQL

Database Error
```

---

# 4 Resume Upload

Endpoint

```
POST /upload-resume
```

Content Type

```
multipart/form-data
```

Purpose

Uploads the candidate's resume.

Parameters

| Name | Type |
|--------|------|
| file | PDF Resume |

Workflow

```
Upload PDF

↓

Save Resume

↓

Parse Resume

↓

Extract Candidate

↓

Save Candidate Profile
```

Successful Response

```json
{
    "message":"Resume uploaded successfully."
}
```

Possible Errors

```
No File Uploaded

Invalid File Type

Resume Parsing Failed
```

---

# 5 Candidate Application Submission

Purpose

Completes the application process.

Although this functionality is internally managed through the chat workflow, the backend performs several operations automatically.

Workflow

```
Candidate Data

↓

Save Candidate

↓

Save Candidate Profile

↓

Calculate ATS

↓

Save Score

↓

Send Notifications

↓

Application Complete
```

Response

```json
{
    "message":"Application submitted successfully."
}
```

---

# Internal Workflow APIs

The following processes are internal and are triggered automatically.

They are not directly called by the frontend.

---

# Resume Parsing

Input

```
Resume PDF
```

Output

```
Resume Text
```

Responsible Component

```
Parser Service
```

---

# Candidate Information Extraction

Input

```
Resume Text
```

Output

```json
{
    "name":"John Doe",
    "email":"john@gmail.com",
    "skills":["Python","FastAPI"]
}
```

Responsible Component

```
Groq LLM
```

---

# ATS Calculation

Input

```
Candidate Profile

+

Job Description
```

Output

```json
{
    "total_score":84.5
}
```

Responsible Component

```
ATS Service
```

---

# Notification API

Triggered Automatically

Purpose

Sends emails to

```
Candidate

HR
```

Notification Types

```
Application Received

Under Review

Future Status Updates
```

Current Implementation

```
SMTP (Gmail)
```

Future Implementation

```
SendGrid

Amazon SES

Mailgun
```

---

# HTTP Status Codes

| Status Code | Meaning |
|--------------|----------|
| 200 | Success |
| 201 | Resource Created |
| 400 | Invalid Request |
| 401 | Unauthorized |
| 404 | Resource Not Found |
| 500 | Internal Server Error |

---

# Request Validation

The backend validates

- Required Fields
- Email Format
- Password
- Resume File
- Session Information

Invalid requests are rejected before business logic executes.

---

# Error Handling

Authentication

```
Invalid Credentials
```

Resume Upload

```
Missing File

Invalid PDF

Parsing Failure
```

Database

```
Foreign Key Error

Connection Failure
```

AI

```
Groq API Error

Invalid Response

JSON Parsing Error
```

Notification

```
SMTP Authentication Failed

Invalid Recipient

Network Timeout
```

---

# Security

Current security measures include

- Password Hashing
- Session-based Authentication
- SQL Query Validation
- Environment Variables
- Protected Routes

Future enhancements

- JWT Authentication
- OAuth Login
- Rate Limiting
- API Keys
- Email Verification

---

# API Workflow Summary

```
Candidate

↓

Authentication API

↓

Candidate Chat API

↓

Resume Upload API

↓

Resume Parsing

↓

Groq LLM

↓

Candidate Service

↓

ATS Service

↓

Notification Service

↓

Supabase

↓

Response Returned
```

---

# Summary

The Candidate Module exposes a collection of RESTful APIs that manage authentication, AI-powered job conversations, resume uploads, candidate profile creation, ATS score calculation, and notification delivery. FastAPI routes coordinate requests, LangGraph orchestrates AI workflows, service classes implement business logic, and Supabase provides persistent data storage. This modular API design makes the system scalable, maintainable, and easy to extend with future capabilities such as interview scheduling and advanced candidate tracking.