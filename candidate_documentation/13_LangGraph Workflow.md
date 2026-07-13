# 13 — LangGraph Workflow

# Overview

The Candidate AI Assistant is powered by LangGraph, which manages the conversation flow between the candidate, AI services, database, resume parser, and ATS scoring system.

Instead of placing all business logic inside one large function, the application divides the recruitment workflow into multiple independent nodes. Each node performs a single responsibility and passes the updated state to the next node.

This modular architecture makes the workflow easier to understand, maintain, debug, and extend.

---

# Why LangGraph?

Traditional chatbot applications often use long if-else conditions that become difficult to manage as the application grows.

LangGraph solves this problem by representing the application as a directed graph, where each node performs one task and passes the updated state to the next node.

Benefits include:

- Modular architecture
- Easy debugging
- Better scalability
- Clear workflow visualization
- Reusable nodes
- Easier maintenance

---

# Technologies Used

| Component | Technology |
|------------|------------|
| Workflow Engine | LangGraph |
| AI Model | Groq Llama 3.3 70B |
| Database | Supabase |
| Backend | FastAPI |
| Session Management | Python |

---

# High-Level Workflow

```
Candidate

↓

Chat Message

↓

LangGraph

↓

Generate SQL

↓

Execute SQL

↓

Generate Answer

↓

Candidate Response
```

---

# Resume Processing Workflow

```
Upload Resume

↓

Save Resume

↓

Parse Resume

↓

Extract Candidate Information

↓

Save Candidate Profile

↓

Find Missing Details

↓

Ask Candidate

↓

Complete Profile

↓

ATS Score

↓

Email Notification
```

---

# Chat Workflow

```
Candidate Message

↓

Current Session

↓

Conversation History

↓

Generate SQL

↓

Execute Query

↓

Database Result

↓

LLM

↓

Final Answer

↓

Candidate
```

---

# Graph State

LangGraph stores information inside a shared state object.

The state is continuously updated as the workflow progresses.

Example

```
State

↓

Message

History

SQL Query

SQL Result

Resume Text

Candidate Data

ATS Score

Answer
```

Each node receives the current state and returns an updated version.

---

# SQL Generation Node

File

```
nodes.py
```

Function

```
generate_sql_node()
```

Purpose

Converts the candidate's natural language question into a SQL query.

Workflow

```
Candidate Question

↓

Groq LLM

↓

SQL Query

↓

State Updated
```

Example

Candidate

```
What is the salary?
```

Generated SQL

```sql
SELECT salary_range
FROM jobs
WHERE id = ...
```

---

# SQL Execution Node

Function

```
execute_sql_node()
```

Purpose

Safely executes the generated SQL query.

Before execution, the system checks whether the SQL contains dangerous operations.

Blocked Statements

```
INSERT

UPDATE

DELETE

DROP

ALTER

TRUNCATE

CREATE
```

Only SELECT statements are allowed.

Workflow

```
SQL Query

↓

Validation

↓

Supabase

↓

Result
```

---

# Answer Generation Node

Function

```
generate_answer_node()
```

Purpose

Converts raw database results into a human-friendly response.

Workflow

```
Database Result

↓

Groq

↓

Natural Language

↓

Candidate
```

Example

Database

```
Salary

₹8–12 LPA
```

Response

```
The salary range for this position is ₹8–12 LPA.
```

---

# Job Question Node

Function

```
answer_job_question_node()
```

Purpose

Answers questions related to the selected job description.

Instead of generating SQL, the AI directly answers using the already loaded job details.

Workflow

```
Job Details

+

Candidate Question

↓

Groq

↓

Answer
```

Examples

Candidate

```
Where is this job located?
```

Response

```
This position is located in Bangalore.
```

---

# Resume Upload Workflow

File

```
resume_nodes.py
```

The resume workflow consists of four nodes.

```
save_resume_node()

↓

parse_resume_node()

↓

extract_candidate_node()

↓

save_profile_node()
```

---

# Save Resume Node

Responsibilities

- Receive uploaded PDF
- Save file
- Generate file path
- Update state

Output

```
resume_path
```

---

# Parse Resume Node

Responsibilities

- Read PDF
- Extract text
- Store resume text

Output

```
resume_text
```

---

# Extract Candidate Node

Responsibilities

- Send resume text to Groq
- Extract structured information
- Store candidate data

Output

```
Candidate JSON
```

Example

```
Name

Email

Phone

Skills

Projects

Education
```

---

# Save Profile Node

Responsibilities

- Find missing fields
- Save profile
- Ask candidate for missing information

Example

```
Resume uploaded successfully.

Please enter your notice period.
```

---

# ATS Workflow

After all candidate information becomes available,

the graph automatically performs

```
Candidate Data

↓

ATS Service

↓

ATS Score

↓

Database

↓

Notification Service
```

No manual intervention is required.

---

# Notification Workflow

After ATS calculation,

the workflow automatically sends emails.

```
ATS Score

↓

Notification Service

↓

HR Email

↓

Candidate Email
```

---

# State Transitions

```
Initial State

↓

Message Received

↓

SQL Generated

↓

SQL Executed

↓

Answer Generated

↓

Resume Uploaded

↓

Candidate Extracted

↓

ATS Calculated

↓

Application Completed
```

---

# Error Handling

Each node independently handles errors.

Examples

```
Invalid SQL

↓

Database Error

↓

Resume Parsing Error

↓

Groq API Error

↓

SMTP Error
```

The graph stops only the failing node while preserving the remaining workflow state whenever possible.

---

# Advantages

The LangGraph workflow provides

- Modular architecture
- Independent processing nodes
- Better readability
- Easier debugging
- Reusable business logic
- Scalable workflow
- AI integration
- Clear state management

---

# Future Improvements

The workflow can be extended to support

- Interview Scheduling Nodes
- Candidate Ranking Nodes
- AI Feedback Nodes
- Skill Gap Analysis
- Automatic Rejection Workflow
- Interview Reminder Notifications
- Offer Letter Generation

---

# Summary

LangGraph serves as the orchestration engine of the HR AI Recruitment Platform. It coordinates SQL generation, database access, resume parsing, candidate profile creation, ATS scoring, and notification services through independent workflow nodes. This modular design improves maintainability, simplifies debugging, and enables future expansion without changing the overall system architecture.