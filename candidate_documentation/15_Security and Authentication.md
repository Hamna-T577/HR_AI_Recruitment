# 15 — Security and Authentication

# Overview

Security is an essential component of the HR AI Recruitment Platform because the application handles sensitive candidate information such as resumes, email addresses, phone numbers, passwords, ATS scores, and job application data.

The platform implements multiple security mechanisms to protect user credentials, restrict unauthorized access, secure API keys, and prevent unsafe database operations.

---

# Security Objectives

The primary objectives of the security layer are:

- Protect user passwords
- Secure confidential API keys
- Prevent unauthorized access
- Protect candidate information
- Prevent SQL injection
- Secure user sessions
- Protect email credentials
- Reduce accidental data exposure

---

# Authentication Flow

The authentication module verifies user identity before allowing access to protected pages.

```
User

↓

Register

↓

Password Hashing

↓

Database

↓

Login

↓

Password Verification

↓

Session Created

↓

Protected Pages
```

Only authenticated users can access the candidate chat page.

---

# Password Hashing

Passwords are never stored in plain text.

During registration:

```
User Password

↓

bcrypt Hash

↓

Database
```

Example

```
Password

↓

$2b$12$L......

↓

Store in Database
```

Even if someone gains database access, the original password cannot be viewed.

---

# Password Verification

During login:

```
User Password

↓

Hash Verification

↓

Database Hash

↓

Match ?

↓

Login Success
```

The application compares the entered password with the stored hash rather than decrypting it.

---

# Session Management

After successful login:

```
User

↓

Session Created

↓

Session Cookie

↓

Browser

↓

Protected Requests
```

FastAPI SessionMiddleware is used to maintain authenticated sessions.

Example

```
request.session["user_email"]
```

The session stores the authenticated user's email.

---

# Protected Routes

Certain pages require authentication.

Example

```
/chat
```

Before rendering the chat page, the application checks:

```
if "user_email" not in request.session
```

If the session is missing,

```
Redirect → Login Page
```

This prevents unauthorized users from accessing the recruitment portal.

---

# Environment Variables

Sensitive credentials are never hardcoded inside the source code.

Instead, they are stored inside

```
.env
```

Example

```
SUPABASE_URL

SUPABASE_KEY

GROQ_API_KEY

SMTP_EMAIL

SMTP_PASSWORD

HR_EMAIL
```

The application loads these values through

```
python-dotenv
```

Benefits

- Protects secrets
- Easier deployment
- Different environments can use different credentials

---

# API Key Security

The Groq API Key is used for

- Resume parsing
- Candidate extraction
- AI responses

Instead of writing

```
api_key="xxxxx"
```

inside the code,

the application uses

```
GROQ_API_KEY
```

from environment variables.

This prevents accidental exposure on GitHub.

---

# Email Credential Protection

Email notifications are sent through SMTP.

Instead of storing the Gmail password,

the application uses

```
SMTP_EMAIL

SMTP_PASSWORD
```

stored inside

```
.env
```

The SMTP password uses a Gmail App Password rather than the actual Gmail account password.

---

# SQL Injection Prevention

The HR chatbot converts natural language into SQL queries.

Before executing any query, a security validation checks whether the generated SQL contains dangerous commands.

Forbidden keywords include

```
INSERT

UPDATE

DELETE

DROP

ALTER

TRUNCATE

CREATE
```

If any forbidden keyword is detected,

the query is rejected immediately.

---

# Safe SQL Execution

Only SELECT statements are allowed.

Example

```
SELECT *

FROM jobs
```

If a generated query is not a SELECT statement,

execution stops immediately.

This prevents accidental database modification.

---

# Resume Security

Uploaded resumes are stored locally instead of exposing them publicly.

Flow

```
Resume

↓

Upload

↓

Local Storage

↓

Path Stored

↓

Database
```

Only the resume metadata is stored in the database.

---

# Candidate Data Protection

Sensitive information stored includes

- Name
- Email
- Phone
- Experience
- ATS Score
- Resume Text

Only authorized backend services interact with these records.

---

# Notification Security

Email notifications use authenticated SMTP communication.

Flow

```
Application

↓

TLS Encryption

↓

SMTP Authentication

↓

Gmail SMTP

↓

Recipient
```

TLS encrypts communication between the application and the email server.

---

# HTTPS Support

When deployed, the application should run behind HTTPS.

Benefits

- Encrypts user requests
- Protects login credentials
- Prevents packet sniffing
- Improves browser trust

---

# Exception Handling

Database operations

AI processing

Resume parsing

Email notifications

all use

```
try

except
```

blocks to prevent application crashes.

Errors are logged while allowing the application to continue running safely.

---

# Input Validation

Before processing,

the application validates

- Missing fields
- Empty values
- Resume upload
- Candidate information

This reduces invalid database entries.

---

# Authentication Workflow

```
User

↓

Register

↓

Password Hash

↓

Database

↓

Login

↓

Verify Hash

↓

Create Session

↓

Access Candidate Portal
```

---

# Security Best Practices Implemented

The project follows several industry best practices.

✓ Password hashing

✓ Session management

✓ Environment variables

✓ API key protection

✓ SMTP authentication

✓ TLS email encryption

✓ SQL validation

✓ Protected routes

✓ Exception handling

✓ Input validation

---

# Current Limitations

Current implementation

- No JWT authentication
- No refresh tokens
- No Multi-Factor Authentication
- No Role-Based Access Control
- No rate limiting
- No CSRF protection
- Basic session handling

---

# Future Improvements

Possible security enhancements include

- JWT Authentication
- OAuth Login (Google, GitHub)
- Multi-Factor Authentication
- Role-Based Authorization
- Password Reset via Email
- Account Lockout after Failed Attempts
- API Rate Limiting
- Audit Logs
- Secure HTTPS Deployment
- Refresh Tokens
- Encrypted Resume Storage

---

# Summary

The HR AI Recruitment Platform implements multiple security measures to protect user credentials, candidate information, AI services, and database operations. Password hashing, session-based authentication, secure environment variables, SQL validation, authenticated email notifications, and exception handling together provide a strong security foundation while leaving room for advanced enterprise security features in future versions.