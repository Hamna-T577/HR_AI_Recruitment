from app.services.text_to_sql_service import generate_sql
from app.config.database import supabase

from groq import Groq
from app.config.settings import GROQ_API_KEY

client = Groq(
    api_key=GROQ_API_KEY
)

# =====================================================
# Node 1 : Generate SQL
# =====================================================
def generate_sql_node(state):

    message = state["message"]

    history = ""

    if state.get("history"):
        history = "\n".join(state["history"])

    sql = generate_sql(message, history)

    sql = (
        sql.replace("```sql", "")
           .replace("```", "")
           .strip()
    )

    state["sql_query"] = sql

    return state
# =====================================================
# Node 2 : Execute SQL
# =====================================================

def execute_sql_node(state):

    sql = state["sql_query"].strip()

    if sql.endswith(";"):
        sql = sql[:-1]

    state["sql_query"] = sql

    sql_lower = sql.lower()

    forbidden = [

        "insert",

        "update",

        "delete",

        "drop",

        "alter",

        "truncate",

        "create"

    ]

    # Safety Check

    if any(word in sql_lower for word in forbidden):

        state["sql_result"] = []

        state["answer"] = "Unsafe SQL generated."

        return state

    if not sql_lower.startswith("select"):

        state["sql_result"] = []

        state["answer"] = "Only SELECT queries are allowed."

        return state

    try:

        result = supabase.rpc(

            "execute_sql",

            {

                "query": sql

            }

        ).execute()

        state["sql_result"] = result.data

    except Exception as e:

        print(e)

        state["sql_result"] = []

        state["answer"] = "Database Error."

    return state


# =====================================================
# Node 3 : Analyze Conversation
# =====================================================

# =====================================================
# Node 3 : Analyze Conversation
# =====================================================

# def analyze_interest_node(state):

#     # Resume already uploaded
#     if state["resume_uploaded"]:
#         state["show_upload"] = False
#         return state

#     # Waiting for user confirmation already
#     if chat_state.apply_confirmation_pending:
#         state["show_upload"] = False
#         return state

#     # User asked about same job 3 or more times
#     if (
#         chat_state.job_interest_count >= 3
#         and chat_state.last_job != ""
#     ):

#         chat_state.apply_confirmation_pending = True

#         state["answer"] = (
#             f"You seem interested in the "
#             f"{chat_state.last_job.title()} role.\n\n"
#             "Would you like to apply for this job?\n\n"
#             "Please reply with Yes or No."
#         )

#         state["show_upload"] = False

#         return state

#     # Otherwise continue normal chat
#     state["show_upload"] = False

#     return state



# =====================================================
# Node 4 : Generate Final Answer
# =====================================================

def generate_answer_node(state):

    if state["answer"]:
        return state

    prompt = f"""
You are an AI Recruitment Assistant.

The candidate is already inside a specific job application.

User Question:

{state["message"]}

Database Result:

{state["sql_result"]}

Instructions:

1. Answer ONLY using the database result.

2. Never recommend another job.

3. Never search for another job.

4. If no rows are found, say:

"I couldn't find that information in the job description."

5. Keep the answer concise.

6. Never mention SQL.

7. Never mention the database.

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

    state["answer"] = response.choices[0].message.content

    return state
# =====================================================
# Node 5 : Ask Resume
# =====================================================

# def ask_resume_node(state):

#     state["answer"] += """

# 📄 Based on our conversation, uploading your resume will help me:

# • Match suitable jobs

# • Calculate ATS score

# • Find missing skills

# • Recommend better opportunities
# """

#     return state


from groq import Groq
from app.config.settings import GROQ_API_KEY

client = Groq(api_key=GROQ_API_KEY)

def answer_job_question_node(state):
    job = state["job"]

    prompt = f"""
You are an AI Recruitment Assistant. The candidate is already applying for ONE
specific job. You must answer using ONLY the job details below.

Rules:
1. Never mention or recommend any other job.
2. Never say "no matching jobs found" — this job is already selected.
3. If the requested detail is not present below, say:
   "I don't have that information in the job description, but you can ask after applying."
4. Keep the answer concise and friendly.
5. Never mention SQL, databases, or internal systems.

JOB DETAILS
Title: {job.get('title', '')}
Company: {job.get('company_name', '')}
Summary: {job.get('summary', '')}
Responsibilities: {job.get('responsibilities', '')}
Requirements: {job.get('requirements', '')}
Required Skills: {job.get('required_skills', '')}
Minimum Experience: {job.get('experience_years', '')}
Location: {job.get('location', '')}
Salary Range: {job.get('salary_range', '')}
Employment Type: {job.get('employment_type', '')}
Benefits: {job.get('benefits', '')}

Conversation history:
{chr(10).join(state.get('history', []))}

Candidate question:
{state['message']}
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
    )

    state["answer"] = response.choices[0].message.content
    return state