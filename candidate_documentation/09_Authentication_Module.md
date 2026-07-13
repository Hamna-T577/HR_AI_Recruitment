# 09 — Authentication Module

# Overview

The Authentication Module is responsible for securely managing candidate accounts within the HR AI Recruitment Platform. It ensures that only registered users can access protected features such as the AI recruitment chat, resume upload, application submission, and candidate dashboard.

The authentication system is implemented using **FastAPI**, **Supabase**, **bcrypt password hashing**, and **session-based authentication**.

---

# Purpose

The authentication module provides the following functionality:

- Candidate Registration
- Candidate Login
- Password Hashing
- Password Verification
- Session Management
- Protected Routes
- Logout

Without authentication, users cannot access candidate-specific functionality or submit job applications.

---

# Authentication Workflow

```
Candidate

↓

Register

↓

Password Validation

↓

Password Hashing

↓

Save User

↓

Login

↓

Verify Password

↓

Create Session

↓

Access Protected Pages

↓

Logout

↓

Session Removed
```

---

# Technologies Used

| Component | Technology |
|------------|------------|
| Backend | FastAPI |
| Database | Supabase PostgreSQL |
| Password Hashing | bcrypt |
| Session Management | Starlette SessionMiddleware |
| Environment Variables | python-dotenv |

---

# Authentication Architecture

```
Frontend

↓

Register/Login Form

↓

FastAPI

↓

Authentication Service

↓

Supabase Database

↓

Session Created

↓

Protected Candidate Pages
```

---

# Candidate Registration

## Purpose

Creates a new candidate account in the system.

---

## Endpoint

```
POST /register
```

---

## Registration Process

```
Receive Registration Form

↓

Validate Input

↓

Check Email Exists

↓

Hash Password

↓

Store Candidate

↓

Return Success
```

---

## Registration Request

```json
{
    "name":"John Doe",
    "email":"john@gmail.com",
    "password":"Password@123"
}
```

---

## Database Record

```
Name

Email

Hashed Password

Created Time
```

The plain password is **never stored** inside the database.

---

# Password Hashing

Passwords are encrypted before being stored.

The project uses

```
bcrypt
```

Example

```
Password

↓

bcrypt

↓

$2b$12$Kjhf7.....

↓

Database
```

Even if the database is compromised, attackers cannot read the original passwords.

---

# Login

## Purpose

Authenticates an existing candidate.

---

## Endpoint

```
POST /login
```

---

## Login Workflow

```
Receive Email

↓

Search User

↓

Verify Password

↓

Create Session

↓

Redirect Chat Page
```

---

## Login Request

```json
{
    "email":"john@gmail.com",
    "password":"Password@123"
}
```

---

## Password Verification

The entered password is compared with the stored bcrypt hash.

```
User Password

↓

bcrypt Verify

↓

Stored Hash

↓

Match ?

↓

Login Success
```

---

# Session Management

The application uses

```
SessionMiddleware
```

provided by Starlette.

Example

```python
app.add_middleware(

    SessionMiddleware,

    secret_key="my_secret_key"

)
```

---

# Session Storage

After successful login

```
Session

↓

user_email

↓

Browser Cookie

↓

Authenticated User
```

The session identifies the currently logged-in candidate.

---

# Protected Routes

Some pages require authentication.

Example

```
/chat
```

Workflow

```
Request Chat Page

↓

Check Session

↓

Authenticated ?

↓

Yes

↓

Open Chat

↓

No

↓

Redirect Login
```

Example

```python
if "user_email" not in request.session:

    return RedirectResponse("/login")
```

---

# Logout

Logout removes the active session.

Workflow

```
Candidate

↓

Logout

↓

Session Cleared

↓

Redirect Login
```

After logout, protected pages become inaccessible until the user logs in again.

---

# Database Structure

The authentication module stores information inside the Users table.

Fields include

```
ID

Name

Email

Password Hash

Created Time
```

Passwords are never stored in plain text.

---

# Security Features

The authentication module currently provides

- Password Hashing
- Secure Password Verification
- Session Authentication
- Environment Variables
- Protected Routes

These measures prevent unauthorized users from accessing candidate information.

---

# Error Handling

## Registration Errors

Possible validation errors include

```
Email Already Exists

Invalid Email Format

Missing Fields
```

---

## Login Errors

Possible authentication failures include

```
Invalid Password

User Not Found

Incorrect Credentials
```

---

## Session Errors

If the session expires

```
Redirect Login
```

The candidate must authenticate again.

---

# Environment Variables

Sensitive values are stored inside

```
.env
```

Example

```
SUPABASE_URL=...

SUPABASE_KEY=...

SECRET_KEY=...
```

No secrets are hardcoded inside the application.

---

# Authentication Sequence Diagram

```
Candidate

↓

Register

↓

Validate Input

↓

Hash Password

↓

Save User

↓

Login

↓

Verify Password

↓

Create Session

↓

Protected Chat

↓

Logout

↓

Session Destroyed
```

---

# Advantages

The implemented authentication system provides

- Secure password storage
- Session-based authentication
- Protected candidate resources
- Easy integration with FastAPI
- Scalable architecture

---

# Future Improvements

The current implementation uses session-based authentication.

Future enhancements may include

- JWT Authentication
- Refresh Tokens
- OAuth Login (Google, GitHub)
- Email Verification
- Password Reset via Email
- Multi-Factor Authentication (MFA)
- Account Lockout After Multiple Failed Attempts

---

# Summary

The Authentication Module ensures that only verified candidates can access the HR AI Recruitment Platform. Passwords are securely hashed using bcrypt before storage, login requests are validated against encrypted credentials, and authenticated users are tracked using server-side sessions. This design protects candidate data while providing a simple and secure user experience.