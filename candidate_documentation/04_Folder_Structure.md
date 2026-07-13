# 04 — Folder Structure

## Overview

The Candidate Module follows a modular architecture where each folder has a specific responsibility. This separation improves maintainability, scalability, and readability while allowing individual components to evolve independently.

The project is built using **FastAPI**, **LangGraph**, **Supabase**, and **Groq LLM**.

---

# Project Structure

```
hr-ai-assistant-candidate-part/

│
├── app/
│
│   ├── api/
│   │      ├── auth.py
│   │      └── candidate.py
│   │
│   ├── config/
│   │      ├── database.py
│   │      └── settings.py
│   │
│   ├── graph/
│   │      ├── graph.py
│   │      ├── nodes.py
│   │      ├── resume_graph.py
│   │      └── resume_nodes.py
│   │
│   ├── services/
│   │      ├── ats_service.py
│   │      ├── candidate_service.py
│   │      ├── llm_service.py
│   │      ├── notification_service.py
│   │      ├── parser_service.py
│   │      ├── resume_service.py
│   │      ├── session_service.py
│   │      └── text_to_sql_service.py
│   │
│   ├── static/
│   │      ├── css/
│   │      ├── js/
│   │      └── images/
│   │
│   ├── templates/
│   │      ├── login.html
│   │      ├── register.html
│   │      └── candidate_chat.html
│   │
│   ├── uploads/
│   │
│   └── utils/
│
├── main.py
├── requirements.txt
├── .env
└── README.md
```

---

# Folder Descriptions

---

## app/

The **app** directory contains the complete backend implementation of the Candidate Module.

It includes

- APIs
- AI workflows
- Services
- Configuration
- Templates
- Static files
- Resume uploads

This is the core directory of the application.

---

## app/api/

This folder contains all FastAPI route handlers.

Files

```
auth.py
candidate.py
```

Responsibilities

- User Registration
- User Login
- Session Validation
- Candidate Chat API
- Resume Upload API
- Application Submission
- Candidate Workflow Management

Every HTTP request first enters this layer.

---

## app/config/

Contains project configuration.

Files

```
database.py
settings.py
```

Responsibilities

### database.py

Creates the Supabase client.

Responsible for

- Database connection
- Database initialization

---

### settings.py

Loads environment variables from

```
.env
```

Examples

```
SUPABASE_URL

SUPABASE_KEY

GROQ_API_KEY

SMTP_EMAIL

SMTP_PASSWORD

HR_EMAIL
```

Keeping configuration separate avoids hardcoding sensitive information.

---

## app/graph/

Contains all LangGraph workflows.

Files

```
graph.py

nodes.py

resume_graph.py

resume_nodes.py
```

Responsibilities

### graph.py

Creates the Candidate Chat workflow.

Responsible for connecting all conversation nodes.

---

### nodes.py

Contains chatbot processing nodes.

Examples

- Generate SQL
- Execute SQL
- Generate AI Response
- Job Question Answering

---

### resume_graph.py

Defines the workflow for resume processing.

It controls the order of resume-related operations.

---

### resume_nodes.py

Contains resume-specific nodes.

Examples

- Save Resume
- Parse Resume
- Extract Candidate Data
- Save Candidate Profile

---

## app/services/

Contains all business logic.

Instead of writing logic inside API routes,

every feature is implemented as a reusable service.

---

### ats_service.py

Responsible for

- ATS Score Calculation
- Resume Evaluation
- Job Matching
- Score Generation

---

### candidate_service.py

Responsible for

- Candidate CRUD
- Candidate Profile
- Resume Linking
- Candidate Scores
- Missing Field Detection
- Job Retrieval

This service communicates directly with Supabase.

---

### llm_service.py

Responsible for

- Resume Information Extraction

Uses

```
Groq

↓

Llama 3.3 70B
```

Converts

Resume Text

↓

Structured Candidate JSON

---

### notification_service.py

Responsible for sending emails.

Current implementation

```
Gmail SMTP
```

Future implementation

```
SendGrid
```

Notifications include

- HR Notification
- Candidate Notification

---

### parser_service.py

Responsible for reading uploaded resumes.

Functions

- Extract PDF Text
- Convert Resume to Plain Text

The extracted text is passed to the LLM.

---

### resume_service.py

Responsible for

- Resume Upload
- Resume Storage
- Resume Path Management

Uploaded resumes are stored inside

```
app/uploads/
```

---

### session_service.py

Maintains candidate conversation state.

Examples

- Current Phase
- Uploaded Resume
- Missing Fields
- Candidate Progress

This enables multi-step conversations.

---

### text_to_sql_service.py

Converts candidate questions into SQL queries.

Workflow

Question

↓

LLM

↓

SQL

↓

Supabase

↓

Result

↓

Candidate Response

This allows natural language interaction with job information.

---

## app/static/

Contains frontend assets.

Subfolders

```
css

js

images
```

Responsibilities

- Styling
- JavaScript Logic
- Images
- Icons

---

## app/templates/

Contains HTML pages rendered by FastAPI.

Files

```
login.html

register.html

candidate_chat.html
```

Responsibilities

### login.html

Candidate Login Interface.

---

### register.html

Candidate Registration Interface.

---

### candidate_chat.html

Main AI Recruitment Chat Interface.

Features

- Chat Window
- Resume Upload
- Conversation History
- Candidate Interaction

---

## app/uploads/

Stores uploaded resumes.

Example

```
uploads/

resume1.pdf

resume2.pdf

resume3.pdf
```

Each uploaded file is linked with a candidate session.

---

## utils/

Contains reusable helper functions.

Examples

- Utility Methods
- Validation Functions
- Common Helpers

Keeping utilities separate reduces duplicate code.

---

# Root Files

---

## main.py

Application entry point.

Responsibilities

- Create FastAPI App
- Register Routes
- Configure Static Files
- Configure Templates
- Session Middleware

Every request starts here.

---

## requirements.txt

Contains all Python dependencies.

Examples

- FastAPI
- Uvicorn
- LangGraph
- Groq
- Supabase
- pdfplumber
- python-dotenv

This file is used during project installation.

---

## .env

Stores sensitive configuration.

Examples

```
SUPABASE_URL

SUPABASE_KEY

GROQ_API_KEY

SMTP_EMAIL

SMTP_PASSWORD

HR_EMAIL
```

Sensitive credentials are never hardcoded inside the source code.

---

## README.md

Provides

- Installation Steps
- Setup Guide
- Running Instructions
- Project Overview

This is the first document developers read before using the project.

---

# Folder Relationship

```
Frontend

↓

API

↓

LangGraph

↓

Services

↓

Supabase

↓

Notifications
```

Each layer has a dedicated responsibility, making the project modular, reusable, and easier to maintain.

---

# Summary

The Candidate Module follows a clean modular architecture where APIs manage requests, LangGraph controls AI workflows, services implement business logic, Supabase stores application data, and supporting folders manage templates, static assets, configuration, and uploaded resumes. This organization improves readability, scalability, and future development.