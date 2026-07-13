# 14 — Database Operations

# Overview

The HR AI Recruitment Platform uses Supabase (PostgreSQL) as its primary database for storing candidate information, resume details, ATS scores, authentication data, chat sessions, and job information.

The database layer acts as the central storage system that connects all application modules, including resume parsing, AI processing, ATS scoring, authentication, and notification services.

All database interactions are performed through the Supabase Python client inside dedicated service classes.

---

# Database Technology

| Component | Technology |
|------------|------------|
| Database | PostgreSQL |
| Backend Service | Supabase |
| Client Library | supabase-py |
| Language | Python |
| Framework | FastAPI |

---

# Database Architecture

```
                Candidate

                    │

                    ▼

             FastAPI Backend

                    │

                    ▼

          Candidate Service Layer

                    │

                    ▼

            Supabase Client API

                    │

                    ▼

             PostgreSQL Database
```

---

# Database Tables

The Candidate Module primarily interacts with the following tables.

```
candidates

candidate_profiles

candidate_resumes

candidate_scores

jobs

users
```

Each table stores a specific type of information to maintain proper database normalization and improve scalability.

---

# Candidate Table

Purpose

Stores the basic information of every candidate applying for a job.

Example Fields

```
Candidate ID

Name

Email

Phone

Location

Experience

Current Company

Expected Salary

Notice Period

ATS Score

Created At
```

Primary Key

```
id
```

---

# Candidate Profiles Table

Purpose

Stores structured resume information extracted by the AI parser.

Example Fields

```
Skills

Education

Experience

Projects

Certifications

Resume Text

Parse Status
```

Relationship

```
candidate_profiles

↓

candidate_id

↓

candidates.id
```

One candidate can have one profile.

---

# Candidate Resumes Table

Purpose

Stores uploaded resume information.

Example

```
Resume Path

Candidate ID

Original Filename

Upload Time
```

Instead of storing PDF files inside the database, the application stores the resume file locally while saving its metadata in the database.

---

# Candidate Scores Table

Purpose

Stores the detailed ATS evaluation results.

Example

```
Skill Score

Experience Score

Education Score

Evaluation Score

Total Score
```

This enables future analysis without recalculating ATS scores.

---

# Jobs Table

Purpose

Stores published job descriptions.

Example

```
Job Title

Company

Responsibilities

Required Skills

Experience

Benefits

Salary

Status
```

Candidates are linked to jobs using

```
job_id
```

---

# Users Table

Purpose

Stores user authentication information.

Example

```
Name

Email

Password Hash

Role

Created At
```

Passwords are stored as hashed values rather than plain text.

---

# Candidate Registration Flow

```
Candidate

↓

Register

↓

Hash Password

↓

Users Table

↓

Login Enabled
```

---

# Resume Upload Flow

```
Resume

↓

Local Storage

↓

Resume Metadata

↓

candidate_resumes
```

---

# Resume Parsing Flow

```
Resume

↓

Parser

↓

Groq AI

↓

Candidate JSON

↓

candidate_profiles
```

---

# ATS Flow

```
Candidate

↓

Job Details

↓

ATS Service

↓

candidate_scores

↓

Update candidates.ats_score
```

---

# Notification Flow

```
Candidate Saved

↓

ATS Calculated

↓

Notification Service

↓

Email Sent
```

No notification information is stored in the database during the current implementation.

---

# CandidateService

All database operations are centralized inside

```
candidate_service.py
```

This service separates database logic from API logic.

Benefits

- Cleaner code
- Better maintainability
- Easier debugging
- Reusable database functions

---

# Main Database Functions

The CandidateService provides several helper methods.

Examples

```
save_candidate()

save_candidate_profile()

save_candidate_score()

update_resume_candidate()

update_candidate_ats_score()

get_job_details()

get_missing_fields()
```

Each function performs one specific database operation.

---

# Insert Operations

Example

```
Candidate

↓

save_candidate()

↓

Insert

↓

candidates table
```

The service returns the newly created candidate record.

---

# Update Operations

Example

```
ATS Service

↓

update_candidate_ats_score()

↓

Update

↓

candidates table
```

Only the ATS score field is updated.

---

# Read Operations

Example

```
Job ID

↓

get_job_details()

↓

jobs table

↓

Job Object
```

This data is later used for ATS scoring.

---

# Relationships

The database follows relational design.

```
Jobs

│

├───────────────┐

▼               ▼

Candidates      Candidate Profiles

        │

        ▼

Candidate Scores

        │

        ▼

Candidate Resumes
```

Foreign keys ensure data integrity between tables.

---

# Error Handling

Every database operation is wrapped with exception handling.

Possible errors include

```
Connection Failure

Duplicate Email

Invalid Foreign Key

Missing Candidate

Missing Job

Database Timeout
```

Errors are logged for debugging while preventing application crashes.

---

# Advantages

The database architecture provides

- Structured data storage
- Data consistency
- Foreign key relationships
- Fast querying
- Easy maintenance
- Scalable design
- Secure authentication
- AI integration support

---

# Current Limitations

Current implementation

- Local resume storage
- No resume versioning
- No soft delete
- Limited audit logging
- Basic notification history

---

# Future Improvements

Possible enhancements include

- Resume version management
- Notification history table
- Candidate activity logs
- AI recommendation storage
- Advanced analytics tables
- Interview scheduling tables
- Email delivery tracking
- Candidate ranking history

---

# Summary

The database layer forms the backbone of the HR AI Recruitment Platform by securely storing candidate information, parsed resume data, ATS scores, authentication details, and job descriptions. Through the CandidateService abstraction, all database operations remain modular, reusable, and maintainable while enabling seamless integration between FastAPI, Groq AI, resume parsing, ATS scoring, and the notification system.