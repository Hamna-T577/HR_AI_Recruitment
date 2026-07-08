# HR AI Assistant - Candidate Application Module

## Overview

The Candidate Application Module is an AI-powered recruitment workflow that allows candidates to apply for jobs through a conversational interface. Instead of filling lengthy forms, candidates interact with an AI assistant that guides them through the complete hiring process.

The system supports:

- Job-specific application links
- Candidate authentication
- AI-powered job Q&A
- Screening questions
- AI-based screening evaluation
- Resume upload and parsing
- Resume validation
- Duplicate application detection
- Candidate profile creation
- Application submission

---

# Workflow

```
Candidate Clicks Apply Link
            │
            ▼
User Login / Register
            │
            ▼
Greeting & Job Information
            │
            ▼
Candidate asks questions about the job
            │
            ▼
Candidate types "Apply"
            │
            ▼
Screening Questions
            │
            ▼
AI Evaluation
            │
      ┌──────────────┐
      │              │
 Qualified      Not Qualified
      │              │
      ▼              ▼
Resume Upload      Application Ends
      │
      ▼
Resume Parsing
      │
      ▼
Resume Validation
      │
      ▼
Duplicate Application Check
      │
      ▼
Candidate Saved
      │
      ▼
Application Completed
```

---

# Features Implemented

## 1. Candidate Authentication

Implemented user authentication using session-based login.

### Features

- User Registration
- User Login
- User Logout
- Session Management
- Protected Application Routes

---

## 2. Job Apply Link

Each job has a unique application token.

Example:

```
/apply/{job_token}
```

The system

- validates the token
- stores it in the session
- redirects the user to login if required
- redirects authenticated users directly to the chat page

---

## 3. AI Greeting

After login, the AI greets the candidate and provides information about the selected job.

The candidate can ask questions such as:

- Salary
- Skills required
- Responsibilities
- Experience required
- Hiring process
- Company details

The AI answers using the job description stored in the database.

---

## 4. Screening Process

When the candidate types:

```
Apply
```

The system starts the screening process.

Features:

- Fetch screening questions from database
- Ask one question at a time
- Save every candidate answer
- Maintain question order
- Track progress using session state

---

## 5. AI Screening Evaluation

After all screening questions are answered,

the system evaluates the candidate using Groq Llama 3.3 70B.

Evaluation considers:

- Technical knowledge
- Experience
- Communication
- Completeness
- Relevance

The AI returns:

```
{
    "score": 82,
    "reason": "...",
    "passed": true
}
```

Current passing score:

```
70/100
```

Candidates below the threshold are rejected.

---

## 6. Resume Upload

Qualified candidates are asked to upload their resume.

Supported functionality:

- Resume Upload
- Resume Parsing
- Resume Information Extraction

Extracted information includes:

- Name
- Email
- Phone
- Skills
- Experience
- Education
- Current Company
- Notice Period
- Expected Salary
- Resume Text

---

## 7. Resume Validation

After parsing,

the system checks whether important information is missing.

Example:

Missing fields:

- Phone
- Email
- Notice Period

The chatbot asks only for missing fields instead of requesting the entire resume again.

---

## 8. Duplicate Application Detection

The system checks whether the candidate has already applied for the same job using their email address.

If duplicate:

- Application is not created again
- Existing application status is displayed

Example:

```
Applied

Interview Scheduled

Rejected

Selected
```

---

## 9. Candidate Profile Creation

Once all information is available,

the system stores:

Candidate Details

- Name
- Email
- Phone
- Location
- Experience
- Current Company
- Salary
- Notice Period

Resume Details

- Skills
- Projects
- Experience
- Education
- Resume Text

The uploaded resume is linked to the candidate profile.

---

## 10. Session Management

Application progress is maintained using chat sessions.

Session stores:

- Current phase
- Chat history
- Candidate details
- Screening answers
- Resume data
- Evaluation score

Supported phases:

```
WAITING_TO_START

SCREENING

SCORING

RESUME_UPLOAD

RESUME_VALIDATION

APPLICATION_COMPLETE

REJECTED

STATUS_ENQUIRY
```

---

# AI Models Used

## Job Question Answering

Model:

```
Groq Llama 3.3 70B Versatile
```

Purpose:

- Answer candidate questions
- Explain job description
- Guide candidate

---

## Screening Evaluation

Model:

```
Groq Llama 3.3 70B Versatile
```

Purpose:

- Evaluate candidate answers
- Generate screening score
- Decide pass/fail

---

# Database

Main tables used:

```
jobs

screening_questions

screening_answers

candidate

candidate_profile

uploaded_resume

chat_session
```

---

# Technologies Used

Backend

- Python
- FastAPI

Database

- Supabase (PostgreSQL)

AI

- Groq API
- Llama 3.3 70B

Workflow

- LangGraph

Authentication

- Session Middleware

Storage

- Supabase Storage

---

# Current Workflow

```
Apply Link
      │
      ▼
Login
      │
      ▼
Greeting
      │
      ▼
Job Questions
      │
      ▼
Apply
      │
      ▼
Screening Questions
      │
      ▼
AI Evaluation
      │
 ┌────────────┐
 │            │
Pass        Reject
 │
 ▼
Resume Upload
 │
 ▼
Resume Parsing
 │
 ▼
Resume Validation
 │
 ▼
Duplicate Check
 │
 ▼
Save Candidate
 │
 ▼
Application Completed
```

---

# Future Enhancements

Planned features:

- ATS Score Calculation
- Resume vs Job Description Matching
- Semantic Similarity Scoring
- Candidate Ranking
- AI Feedback on Resume
- Recruiter Dashboard
- Interview Scheduling
- Email Notifications
- Analytics Dashboard
- Resume Improvement Suggestions

---

# Author

**Hamna**

Python Developer Intern

HR AI Assistant Project