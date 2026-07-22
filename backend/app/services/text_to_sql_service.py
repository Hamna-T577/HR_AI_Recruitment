from groq import Groq
from app.database.supabase_client import GROQ_API_KEY
import re

client = Groq(
    api_key=GROQ_API_KEY
)


# ----------------------------------------
# Normalize User Question
# ----------------------------------------
def normalize_question(question: str) -> str:
    question = question.lower()

    replacements = {
        r"\bdev\b": "developer",
        r"\bfullstack\b": "full stack",
        r"\bfrontend\b": "front end",
        r"\bbackend\b": "back end",
        r"\bml\b": "machine learning",
        r"\bai\b": "artificial intelligence",
        r"\bodoo dev\b": "odoo developer",
        r"\bpython dev\b": "python developer",
        r"\breact dev\b": "react developer",
        r"\bnode dev\b": "node developer",
    }

    for pattern, replacement in replacements.items():
        question = re.sub(pattern, replacement, question)

    return question


# ----------------------------------------
# Generate SQL
# ----------------------------------------
  
def generate_sql(question, history):

    # Normalize the user's question
    question = normalize_question(question)
    apply_words = [

    "apply",

    "interested",

    "interest",

    "yes",

    "yes please",

    "continue",

    "ready",

    "go ahead",

    "proceed",

]

    if question.strip() in apply_words:

        return """
SELECT
title,
company_name
FROM jobs
LIMIT 1;
"""

    prompt = f"""
You are an expert PostgreSQL SQL Generator.

Convert the user's question into EXACTLY ONE PostgreSQL SELECT query.


=========================
DATABASE
=========================

Table:
jobs

Columns:

title
company_name
summary
responsibilities
requirements
benefits
location
salary_range
experience_years
employment_type
required_skills
status
published_at

=========================
Conversation History
=========================

{history}

=========================
Current Question
=========================

{question}

=========================
RULES
=========================

1. Return ONLY ONE PostgreSQL SELECT query.

2. Never explain anything.

3. Never use markdown.

4. Never output ```sql.

5. Never output anything except SQL.

6. Never generate INSERT.

7. Never generate UPDATE.

8. Never generate DELETE.

9. Never generate DROP.

10. Never generate ALTER.

11. Never generate CREATE.

12. ONLY use these columns:

title
company_name
summary
responsibilities
requirements
benefits
location
salary_range
experience_years
employment_type
required_skills
status
published_at

13. NEVER invent columns like

job_title
job_name
company
salary
skills
experience

14. Use ILIKE for all text searches.

Example:

title ILIKE '%python developer%'

15. Use conversation history for follow-up questions.

Example

User:
Show Python Developer jobs

User:
salary

Generate

SELECT
title,
salary_range
FROM jobs
WHERE title ILIKE '%python developer%';

16. Valid status values are

draft
published
closed

During development, the jobs table currently contains draft jobs.

Therefore:

- DO NOT automatically filter using the status column.
- Only use the status column if the user explicitly asks about draft jobs, published jobs, or closed jobs.

Examples

User:
Show Python Developer jobs

Generate

SELECT *
FROM jobs
WHERE title ILIKE '%python developer%';

User:
Show published Python Developer jobs

Generate

SELECT *
FROM jobs
WHERE title ILIKE '%python developer%'
AND status='published';

User:
Show draft Python Developer jobs

Generate

SELECT *
FROM jobs
WHERE title ILIKE '%python developer%'
AND status='draft';

17. required_skills is a PostgreSQL TEXT[] array.

Never generate

required_skills ILIKE '%python%'

Instead generate

EXISTS (
    SELECT 1
    FROM unnest(required_skills) skill
    WHERE skill ILIKE '%python%'
)

18. If the user mentions a complete job title such as

Python Developer
Backend Developer
Frontend Developer
Full Stack Developer
Odoo Developer
AI Engineer
Software Engineer
Data Scientist

search the title column.

Example

SELECT *
FROM jobs
WHERE title ILIKE '%python developer%';

Do NOT search required_skills unless the user is explicitly asking about skills or technologies.


19. If BOTH company name and title are mentioned

Example

salary for python developer in zoho

Generate

SELECT
title,
company_name,
salary_range
FROM jobs
WHERE title ILIKE '%python developer%'
AND company_name ILIKE '%zoho%';

20. Search required_skills ONLY if the user's main intention is to search by a skill.

Examples

User:
Jobs requiring Python

Generate

SELECT *
FROM jobs
WHERE EXISTS (
    SELECT 1
    FROM unnest(required_skills) skill
    WHERE skill ILIKE '%python%'
);

User:
Jobs requiring Django

Generate

SELECT *
FROM jobs
WHERE EXISTS (
    SELECT 1
    FROM unnest(required_skills) skill
    WHERE skill ILIKE '%django%'
);

If the user asks

Python Developer

Backend Developer

Odoo Developer

Frontend Developer

Full Stack Developer

always search the title column instead.


21. Keep SQL simple.

Do NOT search multiple unrelated job titles.

Generate the minimum SQL required.

22. End immediately after the SQL query.

Return ONLY SQL.

23. If the question is about a JOB TITLE, such as:

Python Developer
Backend Developer
Frontend Developer
Full Stack Developer
AI Engineer
Software Engineer
Data Scientist
Odoo Developer

ALWAYS search ONLY the title column.

Example:

SELECT *
FROM jobs
WHERE title ILIKE '%python developer%';

Do NOT search required_skills.

24. Only search required_skills when the user explicitly asks for:

Jobs requiring Python
Jobs with Django
Jobs using React
Jobs using FastAPI
Jobs with SQL

Example:

Jobs requiring Python

SELECT *
FROM jobs
WHERE EXISTS (
    SELECT 1
    FROM unnest(required_skills) skill
    WHERE skill ILIKE '%python%'
);

25. If the current question is a follow-up question such as

salary
experience
location
company
benefits
requirements
skills

then use the conversation history to identify the previously discussed job title.

Example

User:
Show Python jobs

User:
salary

Generate

SELECT
title,
salary_range
FROM jobs
WHERE title ILIKE '%python developer%';

Never search required_skills for follow-up questions.

"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content.strip()