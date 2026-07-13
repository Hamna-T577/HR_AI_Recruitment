# 06 — Database Design

# Overview

The Candidate Module uses **Supabase PostgreSQL** as its primary database. It stores candidate information, resumes, parsed profiles, ATS scores, job details, user accounts, and chat sessions.

The database is designed using a relational model where each table has a specific responsibility. Foreign key relationships ensure data consistency and reduce redundancy.

---

# Database Technology

| Component | Technology |
|------------|------------|
| Database | PostgreSQL |
| Backend Client | Supabase Python SDK |
| Storage | Local Resume Storage + Supabase Metadata |
| Authentication | Session-based Authentication |
| ORM | Supabase Client (No ORM) |

---

# Database Architecture

```
                Candidate
                    │
                    │
          Upload Resume & Apply
                    │
                    ▼
             candidates
                    │
      ┌─────────────┴──────────────┐
      │                            │
      ▼                            ▼
candidate_profiles         candidate_resumes
      │
      ▼
candidate_scores

                    ▲
                    │
                  jobs

                    ▲
                    │
                  users
```

---

# Database Tables

The Candidate Module currently uses the following tables.

```
users

jobs

candidates

candidate_profiles

candidate_resumes

candidate_scores

chat_sessions
```

Each table stores a different type of information.

---

# Users Table

Purpose

Stores login credentials of registered users.

Used For

- User Registration
- User Login
- Authentication
- Session Creation

Important Fields

| Column | Description |
|---------|-------------|
| id | Primary Key |
| name | User Name |
| email | User Email |
| password | Hashed Password |
| role | Candidate/Admin |
| created_at | Registration Date |

---

# Jobs Table

Purpose

Stores all available job openings.

Used For

- Candidate Chat
- ATS Comparison
- Job Details

Important Fields

| Column | Description |
|---------|-------------|
| id | Job ID |
| title | Job Title |
| company_name | Company |
| summary | Job Summary |
| responsibilities | Job Responsibilities |
| requirements | Job Requirements |
| required_skills | Required Skills |
| experience_years | Minimum Experience |
| salary_range | Salary |
| employment_type | Full Time / Part Time |
| location | Job Location |

---

# Candidates Table

Purpose

Stores basic candidate information after application submission.

Important Fields

| Column | Description |
|---------|-------------|
| id | Candidate ID |
| job_id | Applied Job |
| name | Candidate Name |
| email | Email Address |
| phone | Phone Number |
| location | Candidate Location |
| total_experience_years | Experience |
| current_company | Current Company |
| notice_period_days | Notice Period |
| expected_salary | Expected Salary |
| ats_score | Final ATS Score |

Relationship

```
One Job

↓

Many Candidates
```

---

# Candidate Profiles Table

Purpose

Stores detailed AI-parsed resume information.

This table is generated automatically after the resume is processed by the Groq LLM.

Important Fields

| Column | Description |
|---------|-------------|
| candidate_id | Foreign Key |
| skills | Extracted Skills |
| experience_json | Work Experience |
| education_json | Education |
| projects_json | Projects |
| certifications | Certifications |
| raw_text | Resume Text |
| parse_status | Parsing Status |

Relationship

```
One Candidate

↓

One Candidate Profile
```

This table is populated by

```
LLM Service

↓

Candidate Service

↓

Supabase
```

---

# Candidate Resumes Table

Purpose

Stores uploaded resume metadata.

The actual PDF is stored locally inside

```
app/uploads
```

while the database stores

- Resume Path
- Candidate ID
- Upload Date

Important Fields

| Column | Description |
|---------|-------------|
| id | Resume ID |
| candidate_id | Foreign Key |
| resume_path | Local File Path |
| uploaded_at | Upload Time |

---

# Candidate Scores Table

Purpose

Stores complete ATS evaluation results.

Unlike the Candidates table, which stores only the final score, this table stores the detailed ATS breakdown.

Example

```
Skills Score

Experience Score

Education Score

AI Evaluation Score

Final Score
```

Important Fields

| Column | Description |
|---------|-------------|
| candidate_id | Foreign Key |
| skills_score | Skills Matching |
| experience_score | Experience Matching |
| education_score | Education Matching |
| evaluation_score | AI Score |
| total_score | Final ATS Score |

---

# Chat Sessions Table

Purpose

Stores active candidate conversations.

Responsibilities

- Session Tracking
- Resume Upload Tracking
- Candidate Workflow State

Important Fields

| Column | Description |
|---------|-------------|
| session_id | Chat Session |
| candidate_id | Candidate |
| current_phase | Current Workflow |
| created_at | Session Time |

---

# Table Relationships

```
jobs
 │
 │ 1
 │
 └───────────────∞ candidates
                     │
          ┌──────────┴──────────┐
          │                     │
          │1                    │1
          ▼                     ▼
candidate_profiles     candidate_resumes
          │
          │1
          ▼
candidate_scores
```

---

# Resume Processing Data Flow

```
Candidate Uploads Resume

↓

Resume Saved

↓

Resume Parsed

↓

LLM Extracts Information

↓

Candidate Profile Created

↓

ATS Score Calculated

↓

Candidate Score Saved
```

---

# Candidate Application Flow

```
Candidate

↓

Select Job

↓

Upload Resume

↓

Resume Stored

↓

Candidate Created

↓

Candidate Profile Saved

↓

ATS Score Saved

↓

Notification Sent
```

---

# SQL Operations Used

The Candidate Module performs the following database operations.

Insert

```
Save Candidate

Save Resume

Save Candidate Profile

Save Candidate Score
```

Update

```
Update Resume Candidate

Update ATS Score

Update Candidate Status
```

Select

```
Retrieve Job Details

Retrieve Candidate

Retrieve Profile
```

Delete

Currently,

no delete operation is performed automatically.

---

# Data Integrity

The database uses several constraints.

Primary Keys

Every table has a unique primary key.

Foreign Keys

Candidate Profile

↓

Candidate

Candidate Score

↓

Candidate

Resume

↓

Candidate

Unique Constraints

One profile per candidate.

One ATS score per candidate.

---

# Advantages of the Database Design

The database design offers several benefits.

- Normalized Structure
- Reduced Data Duplication
- Fast Query Performance
- Strong Foreign Key Relationships
- Easy Maintenance
- Scalable Architecture
- AI-ready Resume Storage
- Independent ATS Evaluation Records

---

# Future Improvements

The current database can be extended by adding

- Interview Scheduling Table
- Candidate Status History
- Email Notification Logs
- Activity Audit Logs
- Recruiter Notes
- Offer Management
- Resume Version History

---

# Summary

The Candidate Module uses a normalized PostgreSQL database hosted on Supabase to manage candidate applications, resumes, AI-parsed profiles, ATS evaluations, and job information. The relational structure ensures data consistency while enabling efficient communication between FastAPI services, AI workflows, and the frontend. This design is scalable, maintainable, and suitable for future enhancements such as interview scheduling, notification tracking, and recruiter collaboration.