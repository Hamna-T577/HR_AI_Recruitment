# 10 — Resume Parsing Module

# Overview

The Resume Parsing Module is responsible for converting an uploaded resume into structured candidate information that can be used throughout the recruitment process.

Instead of asking candidates to manually fill lengthy application forms, the system automatically extracts relevant details from the uploaded resume using Artificial Intelligence.

The extracted information is then stored in the database and used for ATS score calculation, candidate evaluation, and HR review.

---

# Purpose

The Resume Parsing Module performs the following tasks automatically.

- Upload Resume
- Store Resume
- Extract Resume Text
- Parse Resume
- Extract Candidate Information
- Detect Missing Fields
- Store Candidate Profile
- Calculate ATS Score
- Trigger Email Notifications

This significantly reduces manual data entry while improving the accuracy of candidate information.

---

# Technologies Used

| Component | Technology |
|------------|------------|
| Backend | FastAPI |
| AI Model | Groq Llama 3.3 70B Versatile |
| Resume Parser | Parser Service |
| Database | Supabase PostgreSQL |
| File Storage | Local Storage |
| Workflow Engine | LangGraph |

---

# Complete Resume Processing Workflow

```
Candidate Uploads Resume

↓

Save Resume

↓

Extract Resume Text

↓

Groq LLM

↓

Structured Candidate Information

↓

Store Candidate

↓

Store Candidate Profile

↓

Find Missing Details

↓

Calculate ATS

↓

Store ATS Score

↓

Send Notifications
```

---

# Resume Upload

The candidate uploads a resume from the chat interface.

Supported Format

```
PDF
```

The upload request is received by

```
POST /upload-resume
```

---

# Save Resume Node

File

```
resume_nodes.py
```

Function

```
save_resume_node()
```

Purpose

The uploaded resume is stored inside

```
app/uploads/
```

Responsibilities

- Validate uploaded file
- Generate unique filename
- Save PDF locally
- Return resume path

Output

```
resume_path
```

Example

```
app/uploads/2fed0edd_resume.pdf
```

---

# Parse Resume Node

Function

```
parse_resume_node()
```

Purpose

Convert the uploaded PDF into plain text.

Workflow

```
Resume PDF

↓

Parser Service

↓

Plain Text
```

Example Output

```
John Doe

Python Developer

Email

john@gmail.com

Skills

Python

FastAPI

Docker

SQL
```

This text becomes the input for the AI model.

---

# Resume Parser Service

The Parser Service is responsible for reading PDF documents.

Responsibilities

- Read PDF pages
- Extract text
- Merge all pages
- Return plain text

Output

```
Resume Text
```

The parser removes the need for candidates to manually enter information already present in their resume.

---

# Candidate Extraction Node

Function

```
extract_candidate_node()
```

Purpose

Convert resume text into structured candidate information.

Workflow

```
Resume Text

↓

Groq LLM

↓

Structured JSON
```

Model Used

```
llama-3.3-70b-versatile
```

---

# AI Extraction

The Groq model identifies important candidate information including

- Name
- Email
- Phone Number
- Skills
- Experience
- Education
- Projects
- Certifications
- Location
- Current Company
- Notice Period
- Expected Salary

Example Output

```json
{
  "name":"John Doe",
  "email":"john@gmail.com",
  "phone":"9876543210",

  "skills":[
      "Python",
      "FastAPI",
      "SQL"
  ],

  "education":[...],

  "experience":[...],

  "projects":[...]
}
```

Unlike traditional resume parsers that rely on fixed templates, the LLM understands resumes written in different formats.

---

# Save Candidate

After extracting the candidate information, the system creates a new record inside the

```
candidates
```

table.

Stored Information

```
Name

Email

Phone

Location

Experience

Expected Salary

Notice Period
```

Each candidate receives a unique Candidate ID.

---

# Save Candidate Profile

The detailed AI-generated information is stored separately inside

```
candidate_profiles
```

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

This allows HR users to view structured candidate profiles instead of reading the entire resume.

---

# Raw Resume Storage

The original resume text is also stored.

Column

```
raw_text
```

Purpose

- Future AI Analysis
- Resume Search
- Resume Summarization
- Candidate Comparison
- Skill Matching

Keeping the raw text enables future AI features without needing to re-parse the uploaded PDF.

---

# Missing Information Detection

Not every resume contains all required application information.

Examples

```
Expected Salary

Notice Period

Current Company
```

The Candidate Service checks for missing values.

Workflow

```
Candidate Profile

↓

Find Missing Fields

↓

Missing ?

↓

Yes

↓

Ask Candidate

↓

Receive Response

↓

Update Candidate Data
```

Example

```
Please enter your expected salary.
```

This ensures that every application contains complete information.

---

# Resume Validation

Before processing begins, several validations are performed.

Validation Checks

- File Uploaded
- PDF Format
- Valid Session
- Resume Successfully Saved
- Resume Successfully Parsed

If validation fails, the workflow stops and an appropriate error message is returned.

---

# ATS Preparation

Once all candidate information is available,

the system prepares data for ATS evaluation.

Inputs

```
Candidate Profile

+

Job Description
```

Outputs

```
Candidate Score
```

This information is passed to the ATS Service.

---

# Notification Trigger

After the ATS score is stored,

the Notification Service is automatically called.

Notifications Sent

```
HR

↓

New Candidate Application

Candidate

↓

Application Under Review
```

This ensures that both HR and the candidate are immediately informed.

---

# Resume Processing Sequence

```
Upload Resume

↓

Store PDF

↓

Extract Text

↓

Groq AI

↓

Candidate JSON

↓

Save Candidate

↓

Save Candidate Profile

↓

Find Missing Fields

↓

ATS Score

↓

Email Notification
```

---

# Error Handling

The Resume Parsing Module handles several possible failures.

Upload Errors

```
No File Uploaded

Unsupported File

Empty File
```

Parsing Errors

```
Corrupted PDF

Unreadable Document

Parser Failure
```

AI Errors

```
Groq API Error

Invalid JSON

Missing Candidate Information
```

Database Errors

```
Insert Failure

Connection Error

Foreign Key Error
```

Notification Errors

```
SMTP Authentication Failed

Invalid Email Address

Network Failure
```

Each error is logged to simplify debugging while preventing unexpected application crashes.

---

# Advantages

The Resume Parsing Module provides several benefits.

- Eliminates Manual Data Entry
- Supports Different Resume Formats
- AI-Based Information Extraction
- Structured Candidate Profiles
- Faster Candidate Screening
- Automatic ATS Evaluation
- Better HR Productivity
- Future AI Feature Support

---

# Future Improvements

The Resume Parsing Module can be enhanced with

- OCR Support for Scanned Resumes
- DOCX Resume Support
- Multi-language Resume Parsing
- Resume Summarization
- Semantic Resume Search
- Duplicate Resume Detection
- Resume Quality Scoring
- AI Skill Gap Analysis

---

# Summary

The Resume Parsing Module automates one of the most time-consuming stages of recruitment by converting uploaded PDF resumes into structured candidate profiles. Through FastAPI, LangGraph, Groq LLM, and Supabase, the system extracts key information, detects missing details, stores candidate data, prepares ATS evaluation, and triggers notifications. This AI-driven workflow improves efficiency, accuracy, and scalability while providing a seamless experience for both candidates and recruiters.