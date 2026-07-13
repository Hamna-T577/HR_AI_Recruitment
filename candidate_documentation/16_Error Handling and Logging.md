# 16 — Error Handling and Logging

# Overview

A production-ready recruitment platform must continue operating even when unexpected errors occur. The HR AI Recruitment Platform implements structured error handling throughout the application to prevent crashes, improve debugging, and provide meaningful feedback to users.

Errors may occur during authentication, resume upload, resume parsing, AI processing, database operations, ATS scoring, or email notification. Instead of terminating the application, these errors are captured, logged, and handled appropriately.

---

# Objectives

The error handling system is designed to:

- Prevent application crashes
- Detect runtime exceptions
- Provide meaningful error messages
- Simplify debugging
- Improve application stability
- Log unexpected failures
- Continue processing whenever possible

---

# Error Handling Architecture

```
User Request

        │

        ▼

Application Module

        │

        ▼

Try Block

        │

 ┌──────┴─────────┐
 │                │
 │ Success        │ Exception
 │                │
 ▼                ▼

Return Result   Catch Error

                 │

                 ▼

            Log Error

                 │

                 ▼

      Return Friendly Message
```

---

# Python Exception Handling

Most modules use Python's

```
try

except
```

mechanism.

Example

```python
try:

    result = service.execute()

except Exception as e:

    print(e)
```

This prevents the application from stopping unexpectedly.

---

# Resume Upload Errors

Possible Errors

- Unsupported file format
- Missing file
- Invalid PDF
- File permission issues
- Storage failure

Flow

```
Candidate

↓

Upload Resume

↓

Validation

↓

Save File

↓

Success / Error
```

If upload fails,

the candidate receives an appropriate message instead of a server crash.

---

# Resume Parsing Errors

Possible Errors

- Corrupted PDF
- Empty document
- OCR failure
- Parser exception

Flow

```
Resume

↓

Parser

↓

Extract Text

↓

Success

or

↓

Parsing Error
```

When parsing fails,

the application logs the exception for debugging.

---

# AI Processing Errors

The application communicates with Groq for

- Resume parsing
- Candidate extraction
- SQL generation
- Answer generation

Possible Errors

- API unavailable
- Invalid API Key
- Rate limit exceeded
- Timeout
- Invalid AI response

Example

```
Candidate Question

↓

Groq API

↓

Response

or

↓

API Exception
```

Errors are logged while preventing application termination.

---

# SQL Generation Errors

Natural language questions are converted into SQL queries.

Possible Errors

- Invalid SQL
- Unsupported SQL
- Unsafe SQL
- Empty SQL

Before execution,

every SQL statement is validated.

Only

```
SELECT
```

queries are allowed.

Forbidden statements include

```
INSERT

UPDATE

DELETE

DROP

ALTER

TRUNCATE

CREATE
```

If validation fails,

execution stops immediately.

---

# Database Errors

Possible Database Failures

- Lost connection
- Invalid query
- Foreign key violation
- Duplicate entry
- Missing candidate
- Missing job

Example

```python
try:

    result = supabase.table(...).execute()

except Exception as e:

    print(e)
```

Database exceptions are logged for troubleshooting.

---

# ATS Calculation Errors

Possible Issues

- Missing candidate data
- Missing job details
- Invalid experience
- Missing skills
- Calculation exception

Workflow

```
Candidate

↓

ATS Service

↓

Score

or

↓

Calculation Error
```

The application prevents incomplete ATS data from corrupting candidate records.

---

# Notification Errors

Possible Failures

- Invalid SMTP credentials
- Internet unavailable
- Authentication failure
- Recipient email invalid
- SMTP timeout

Example

```python
try:

    server.send_message(message)

except Exception as e:

    print(e)
```

If email delivery fails,

candidate information is still stored successfully.

Email notification failure does not interrupt the recruitment workflow.

---

# Authentication Errors

Possible Errors

- Invalid email
- Incorrect password
- Session expired
- Unauthorized access

Example

```
User

↓

Login

↓

Password Verification

↓

Success

or

↓

Invalid Credentials
```

Unauthorized users are redirected to the login page.

---

# Session Errors

Protected routes verify whether a session exists.

Example

```python
if "user_email" not in request.session:
```

If the session has expired,

the user is redirected to

```
/login
```

---

# Validation Errors

Before storing information,

the application validates required fields.

Examples

```
Missing Email

Missing Name

Missing Resume

Missing Job

Missing Experience
```

The candidate is prompted to complete missing information.

---

# Logging

The project currently uses console logging for debugging.

Examples

```python
print("Resume parsed successfully")

print("Updating ATS Score")

print(candidate_id)

print(ats["total_score"])
```

These logs help developers understand the execution flow.

---

# Example Console Output

```
Resume uploaded successfully

↓

Resume parsed successfully

↓

Candidate extracted

↓

ATS Score Calculated

↓

Updating Candidate Score

↓

Sending HR Notification

↓

Sending Candidate Notification

↓

Application Completed
```

---

# Benefits of Logging

Logging provides several advantages

- Easier debugging
- Faster issue identification
- Better monitoring
- Improved maintenance
- Development visibility
- Production diagnostics

---

# Current Limitations

Current implementation

- Console logging only
- No log files
- No centralized logging
- No log levels
- No monitoring dashboard

---

# Future Improvements

The error handling system can be enhanced by introducing

- Python logging module
- Rotating log files
- Error IDs
- Structured JSON logs
- Sentry integration
- ELK Stack
- CloudWatch
- Application monitoring
- Alert notifications
- Automatic retry mechanism

---

# Recommended Logging Levels

Future versions can classify logs as

```
INFO

WARNING

ERROR

CRITICAL

DEBUG
```

instead of using simple print statements.

---

# Error Handling Workflow

```
Application

↓

Module Execution

↓

Try Block

↓

Success

↓

Continue

──────────────

Exception

↓

Catch Error

↓

Log Error

↓

Return Friendly Response

↓

Continue Application
```

---

# Summary

The HR AI Recruitment Platform implements structured exception handling across authentication, resume upload, AI processing, database operations, ATS scoring, and email notifications. Errors are captured using Python's exception handling mechanism, logged for debugging, and communicated to users through meaningful responses. This approach improves system reliability, simplifies maintenance, and provides a strong foundation for future production-grade monitoring and logging solutions.