# 07 — AI Workflow

# Overview

The Candidate Module is powered by Artificial Intelligence to automate several stages of the recruitment process. Instead of manually reviewing resumes, extracting candidate details, answering job-related questions, and evaluating applicants, the system uses Large Language Models (LLMs) and workflow orchestration to perform these tasks automatically.

The AI workflow is responsible for:

- Answering candidate questions about a selected job.
- Generating SQL queries from natural language.
- Parsing uploaded resumes.
- Extracting structured candidate information.
- Identifying missing candidate details.
- Calculating ATS (Applicant Tracking System) scores.
- Sending automated email notifications.

The AI components communicate with FastAPI services through LangGraph workflows.

---

# AI Components Used

| Component | Purpose |
|------------|----------|
| Groq LLM | Resume parsing and candidate question answering |
| LangGraph | Workflow orchestration |
| Llama-3.3-70B-Versatile | Language model used through Groq |
| Resume Parser | Extracts text from uploaded PDF resumes |
| ATS Service | Calculates resume-job matching score |
| Notification Service | Sends application status emails |
| Supabase | Stores AI-generated data |

---

# Complete AI Workflow

```
Candidate Opens Chat

↓

Candidate Asks Question

↓

LangGraph Starts

↓

Generate SQL

↓

Execute SQL

↓

Generate Answer

↓

Candidate Uploads Resume

↓

Resume Parser

↓

Groq LLM

↓

Extract Candidate Information

↓

Candidate Profile Saved

↓

ATS Score Calculation

↓

Database Updated

↓

Notification Service

↓

Candidate & HR Receive Email
```

---

# Workflow 1

## Candidate Chat Workflow

When a candidate opens a job application, the chatbot answers only questions related to that specific job.

Example

Candidate:

```
What is the salary?
```

Instead of searching all jobs,

the AI only uses

```
Selected Job Description
```

to answer.

---

## Chat Flow

```
Candidate

↓

FastAPI

↓

LangGraph

↓

Generate SQL Node

↓

Execute SQL Node

↓

Generate Answer Node

↓

Groq LLM

↓

Final Response
```

---

# Generate SQL Node

File

```
nodes.py
```

Purpose

Convert candidate questions into SQL queries.

Example

Candidate asks

```
What skills are required?
```

Generated SQL

```sql
SELECT required_skills
FROM jobs
WHERE id = ...
```

Advantages

- Natural language support
- Database independent answers
- Dynamic query generation

---

# Execute SQL Node

Purpose

Execute generated SQL safely.

Before execution,

the node checks

```
INSERT

UPDATE

DELETE

DROP

ALTER
```

If any dangerous SQL is detected,

execution is stopped.

Only

```
SELECT
```

queries are allowed.

---

# Generate Answer Node

Purpose

Convert SQL results into human-friendly responses.

Instead of showing

```
Python
FastAPI
Docker
```

the AI generates

```
The company is looking for candidates with experience in Python, FastAPI, and Docker.
```

The candidate never sees SQL or database details.

---

# Workflow 2

# Resume Processing Workflow

After the candidate uploads a resume,

a second LangGraph workflow begins.

```
Upload Resume

↓

Save Resume

↓

Parse Resume

↓

Extract Candidate

↓

Save Candidate Profile

↓

ATS Score

↓

Notification
```

---

# Save Resume Node

Purpose

Store the uploaded resume.

Responsibilities

- Validate file
- Save PDF
- Return file path

The resume is currently stored inside

```
app/uploads/
```

---

# Parse Resume Node

Purpose

Convert PDF into plain text.

Input

```
Resume.pdf
```

Output

```
Resume Text
```

Example

```
John Doe

Python Developer

Skills

Python

FastAPI

SQL

Docker
```

This text becomes the input for the LLM.

---

# Extract Candidate Node

Purpose

Use Groq LLM to extract structured information.

Model

```
llama-3.3-70b-versatile
```

Input

```
Resume Text
```

Output

```json
{
"name":"John Doe",

"email":"john@gmail.com",

"phone":"9999999999",

"skills":[
"Python",
"FastAPI"
],

"education":[...],

"experience":[...]
}
```

The extracted JSON is much easier to save in the database than raw text.

---

# Save Candidate Profile Node

Purpose

Save AI-generated information into Supabase.

Stored Fields

```
Skills

Education

Experience

Projects

Certifications

Raw Resume Text

Parse Status
```

Table

```
candidate_profiles
```

---

# Missing Information Detection

Sometimes resumes do not contain all required information.

Example

Missing

```
Notice Period

Expected Salary

Current Company
```

The Candidate Service automatically checks these fields.

If information is missing,

the chatbot asks the candidate to enter it manually.

Example

```
Please enter your Notice Period.
```

This prevents incomplete applications.

---

# ATS Workflow

After the candidate profile is saved,

the ATS engine begins evaluation.

Workflow

```
Candidate Profile

+

Job Description

↓

ATS Service

↓

Candidate Score
```

---

# ATS Evaluation Parameters

The ATS engine compares

- Skills
- Experience
- Education
- Resume Completeness
- AI Evaluation Score

Each parameter contributes to the final score.

Example

```
Skills

40%

Experience

25%

Education

15%

Resume Completeness

10%

AI Evaluation

10%
```

Final Output

```
84.5%
```

---

# ATS Score Storage

The calculated score is stored in two places.

```
candidate_scores

↓

Detailed Score
```

and

```
candidates

↓

Final ATS Score
```

This allows quick filtering of candidates.

---

# Notification Workflow

After the ATS score is stored,

the Notification Service is called automatically.

Workflow

```
Application Submitted

↓

ATS Score Saved

↓

Notification Service

↓

Email Sent

↓

Candidate

HR
```

---

# Candidate Notification

The candidate receives an email containing

- Name
- Application Status
- Thank You Message

Example

```
Application Status

Under Review
```

---

# HR Notification

The HR receives

- Candidate Name
- ATS Score
- Current Status

This helps HR begin reviewing applications immediately.

---

# AI Decision Flow

```
Resume Uploaded

↓

Extract Resume Text

↓

LLM

↓

Candidate JSON

↓

Candidate Service

↓

ATS Service

↓

Notification Service
```

Each service performs one responsibility,

making the workflow easy to maintain.

---

# Why LangGraph?

Instead of writing one large function,

the application divides AI processing into multiple nodes.

Advantages

- Modular Design
- Easy Debugging
- Reusable Components
- Better Error Handling
- Workflow Visualization
- Scalable Architecture

Each node performs one specific task before passing the result to the next node.

---

# Prompt Engineering

The project uses carefully designed prompts to improve AI accuracy.

Examples

- Resume Parsing Prompt
- Candidate Question Answering Prompt
- SQL Generation Prompt

Each prompt instructs the model to return structured and predictable output.

---

# Error Handling

The AI workflow handles several failure scenarios.

Resume

- Empty Resume
- Unsupported File
- Corrupted PDF

LLM

- Invalid JSON
- Missing Fields
- API Failure

Database

- Save Failure
- Foreign Key Error

Notification

- SMTP Authentication Error
- Invalid Email Address
- Network Failure

Each error is logged for debugging while preventing application crashes.

---

# Future Improvements

The AI workflow can be enhanced with

- Semantic Resume Search
- Resume Ranking using Embeddings
- AI Interview Scheduling
- AI Candidate Recommendation
- Automatic Skill Gap Analysis
- Resume Summarization
- AI Feedback Generation
- Email Delivery using SendGrid
- Queue-based Notification Processing

---

# Summary

The Candidate Module uses Groq LLM, LangGraph, FastAPI, and Supabase to automate the recruitment workflow. Natural language questions are converted into SQL queries, resumes are parsed into structured candidate profiles, ATS scores are generated by comparing resumes against job descriptions, and automated notifications keep both candidates and HR informed. The modular AI workflow provides scalability, maintainability, and a professional recruitment experience while reducing manual effort.