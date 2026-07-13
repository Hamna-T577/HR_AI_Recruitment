# 12 — ATS Scoring Module

# Overview

The Applicant Tracking System (ATS) Scoring Module is responsible for evaluating how well a candidate's profile matches the requirements of a selected job. Rather than relying solely on manual review, the system automatically analyzes candidate information, compares it with the job description, and generates an ATS score.

The ATS score helps recruiters quickly identify the most suitable candidates while ensuring a consistent and objective evaluation process.

---

# Purpose

The ATS Scoring Module performs the following tasks.

- Compare candidate skills with required job skills
- Compare work experience with job requirements
- Analyze educational qualifications
- Include AI-based conversation evaluation
- Calculate a final ATS score
- Store the ATS score in the database
- Trigger notification emails after scoring

---

# Technologies Used

| Component | Technology |
|------------|------------|
| Backend | FastAPI |
| ATS Service | Python |
| Database | Supabase PostgreSQL |
| AI Model | Groq Llama 3.3 70B Versatile |
| Workflow | LangGraph |

---

# ATS Workflow

```
Resume Uploaded

↓

Resume Parsed

↓

Candidate Profile Created

↓

Job Description Retrieved

↓

Conversation Evaluation Score

↓

ATS Service

↓

Calculate Final Score

↓

Store ATS Score

↓

Notify HR

↓

Notify Candidate
```

---

# ATS Input

The ATS module receives two primary inputs.

## Candidate Information

The following information is extracted from the candidate's resume.

```
Name

Skills

Education

Experience

Projects

Certifications

Current Company

Notice Period

Expected Salary
```

---

## Job Information

The following information is retrieved from the selected job.

```
Job Title

Required Skills

Minimum Experience

Responsibilities

Requirements

Education

Employment Type
```

---

# Conversation Evaluation

Apart from resume analysis, the candidate's interaction with the AI recruitment assistant also contributes to the overall evaluation.

Examples include

- Quality of responses
- Communication
- Technical understanding
- Confidence
- Relevance of answers

This score is stored as

```
evaluation_score
```

inside the session.

---

# ATS Calculation

The ATS Service combines multiple evaluation factors.

Example

```
Skills Match

+

Experience Match

+

Education Match

+

Conversation Evaluation

↓

Final ATS Score
```

---

# ATS Service

The calculation is performed inside

```
ats_service.py
```

The service receives

```python
ats = ats_service.calculate_ats_score(

    candidate=resume_data,

    job=job,

    evaluation_score=evaluation_score

)
```

The service returns a structured response.

Example

```json
{
    "total_score":84.5,

    "skills_score":90,

    "experience_score":80,

    "education_score":85,

    "evaluation_score":83
}
```

---

# Candidate Data Preparation

Before calculating the score, additional candidate information is merged into the parsed resume data.

Example

```python
resume_data.update({

    "total_experience_years":

    merged["total_experience_years"],

    "current_company":

    merged["current_company"],

    "notice_period_days":

    merged["notice_period_days"],

    "expected_salary":

    merged["expected_salary"]

})
```

This ensures that the ATS service receives complete candidate information.

---

# Score Storage

After calculation, the complete ATS report is stored.

```
Candidate

↓

ATS Service

↓

Candidate Score Table
```

The overall ATS score is also updated inside the

```
candidates
```

table.

Example

```python
candidate_service.update_candidate_ats_score(

    candidate_id,

    ats["total_score"]

)
```

This allows recruiters to quickly filter candidates based on ATS score.

---

# ATS Flow Diagram

```
Resume

↓

Parser

↓

Groq AI

↓

Candidate Profile

↓

Job Details

↓

ATS Service

↓

Total Score

↓

Supabase

↓

HR Dashboard
```

---

# ATS Factors

The final score is influenced by several components.

### Skills

Comparison between candidate skills and required job skills.

Example

```
Python

FastAPI

SQL

Docker
```

---

### Experience

Checks whether the candidate satisfies the minimum experience required.

Example

```
Required

3 Years

↓

Candidate

4 Years

↓

Match
```

---

### Education

Compares educational qualifications with job requirements.

Examples

```
Bachelor's Degree

Master's Degree

Diploma
```

---

### AI Evaluation

The conversation with the AI assistant contributes to the final assessment.

Examples

- Communication
- Confidence
- Clarity
- Technical responses

---

# ATS Output

Example

```json
{

    "total_score":82.5,

    "status":"Eligible"

}
```

The ATS score becomes available to recruiters immediately after the application is completed.

---

# Notification Trigger

Once the ATS score is stored,

the Notification Service automatically sends

```
HR Notification

↓

Candidate Notification
```

The HR email contains

```
Candidate Name

ATS Score

Current Status
```

---

# Error Handling

Possible ATS errors include

```
Missing Candidate Data

Missing Job Data

Calculation Failure

Database Update Failure
```

The system logs these errors to simplify debugging while preventing application crashes.

---

# Benefits

The ATS module provides several advantages.

- Faster candidate evaluation
- Consistent scoring
- Reduced recruiter workload
- Objective comparison
- Better candidate ranking
- AI-assisted assessment
- Immediate HR visibility

---

# Current Limitations

The current implementation evaluates candidates based on available structured information.

Future improvements may include

- Semantic skill matching
- Industry-specific scoring
- Machine Learning based ranking
- Weight customization
- Candidate comparison charts
- Historical performance analysis

---

# Future Scope

The ATS module can be extended to support

- Skill similarity using embeddings
- Resume keyword optimization
- AI-generated interview recommendations
- Automatic shortlist generation
- AI candidate ranking
- Recruiter-defined scoring weights
- Predictive hiring analytics

---

# Summary

The ATS Scoring Module automatically evaluates candidate suitability by comparing structured resume information with job requirements and incorporating AI-based conversation analysis. The calculated score is stored in Supabase, displayed to recruiters, and used to streamline candidate screening. By automating the evaluation process, the module improves recruitment efficiency, ensures consistent assessments, and provides a scalable foundation for future AI-powered hiring features.