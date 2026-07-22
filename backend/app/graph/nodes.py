from app.services.llm_service import llm
from app.agents.job_extraction import extract_job_info
from app.agents.research_agent import research_job
from app.schemas.jd_schema import JDOutput
import time
from app.core.logger import logger
REQUIRED_FIELDS = [
    "company_name",
    "experience_years",
    "employment_type"
]


def collect_info(state):
    
    extracted = extract_job_info(
        state["current_message"]
    )
    if extracted.title:
        state["title"] = extracted.title
    

    start_time = time.time()

    logger.info("=" * 80)
    logger.info("LANGGRAPH NODE: collect_info")
    logger.info("Extracting job information from user message...")
    logger.info("User Message: %s", state["current_message"])

    for field in extracted.model_dump():

        value = getattr(extracted, field)

        if not value:
            continue

      
        if (
            field == "title"
            and state.get("title")
        ):
            continue

        state[field] = value
    logger.info("Extracted Fields:")

    for key, value in extracted.model_dump().items():
        if value:
            logger.info("%s = %s", key, value)
    print("STATE AFTER EXTRACTION:")
    print(state)

    return state


def search_job_data(state):

    if state.get("research_data"):
        return state

    if not state.get("title"):
        return state

    logger.info("=" * 80)
    logger.info("LANGGRAPH NODE: search_job_data")
    logger.info("Running market research...")
    logger.info("Job Title: %s", state["title"])

    result = research_job(
        state["title"]
    )

    state["research_data"] = result

    snippets = []

    for item in result.get("results", []):

        snippets.append(
            item.get("content", "")
        )
    logger.info("Calling Research Agent...")
    research_text = "\n".join(snippets)
    logger.info("Research completed.")                                                                                                                                                                           
    prompt = f"""
You are an HR research assistant.

Based on the following market research:

{research_text}

Provide:

1. Common required skills
2. Typical salary range in India
3. Key responsibilities
4. Typical requirements

Return in this format:

SKILLS:
skill1, skill2, skill3

SALARY:
salary range

RESPONSIBILITIES:
text

REQUIREMENTS:
text
"""

    response = llm.invoke(prompt)

    state["research_summary"] = response.content

  
    try:

        text = response.content

        if "SKILLS:" in text:

            skills_part = (
                text.split("SKILLS:")[1]
                .split("SALARY:")[0]
                .strip()
            )

            state["suggested_skills"] = [
                skill.strip()
                for skill in skills_part.split(",")
                if skill.strip()
            ]

        if "SALARY:" in text:

            salary_part = (
                text.split("SALARY:")[1]
                .split("RESPONSIBILITIES:")[0]
                .strip()
            )

            state["suggested_salary"] = salary_part

    except Exception as e:

        print("Research parsing error:", e)

    return state  


def generate_jd(state):

    prompt = f"""
You are a professional HR recruitment assistant.

Generate a complete, ATS-friendly Job Description.

Title:
{state.get("title","")}

Company:
{state.get("company_name","")}

Location:
{state.get("location","")}

Experience:
{state.get("experience_years","")}

Employment Type:
{state.get("employment_type","")}

Skills:
{", ".join(state.get("required_skills", []))}

Market Research:
{state.get("research_summary", "")}

Generate:
- A professional job summary
- Responsibilities
- Technical requirements (DO NOT include education here)
- Benefits

Also identify the minimum educational qualification required for this role.

Examples of education:
- B.Tech
- B.E
- BCA
- MCA
- M.Tech
- Bachelor's Degree
- Master's Degree
- Diploma

Rules:
1. Return education ONLY in the education_requirement field.
2. Do NOT include educational qualifications inside the requirements field.
3. If multiple qualifications are acceptable, return all of them.
4. If the research doesn't explicitly mention education, infer the most common qualification for the role.
5. Return education as a JSON array.

Return ONLY valid JSON:

{{
    "summary": "",
    "responsibilities": "",
    "requirements": "",
    "benefits": "",
    "education_requirement": []
}}
"""

    structured_llm = llm.with_structured_output(JDOutput)

    jd = structured_llm.invoke(prompt)
    print("JD education:", jd.education_requirement)
    # Store parsed JD components in state
    state["jd_summary"] = jd.summary
    state["jd_responsibilities"] = jd.responsibilities
    state["jd_requirements"] = jd.requirements
    state["jd_benefits"] = jd.benefits
    state["education_requirement"] = jd.education_requirement
    print("STATE education:", state["education_requirement"])
    state["generated_jd"] = f"""
# Job Summary

{jd.summary}

# Responsibilities

{jd.responsibilities}

# Requirements

{jd.requirements}

# Education

{", ".join(jd.education_requirement)}

# Benefits

{jd.benefits}
"""

    state["reply"] = state["generated_jd"] + """

---

**Would you like to modify anything before saving?**

Examples:
• Increase experience to 3 years
• Add AWS as required skill
• Make it Remote
• Increase salary
• Remove Docker
• Change education to MCA

If everything looks good, click **Submit Job**.
"""

    state["jd_generated"] = True

    return state

def check_missing_fields(state):

    if (
        not state.get("salary_range")
        and state.get("suggested_salary")
    ):
        state["salary_range"] = state["suggested_salary"]

    if (
        not state.get("required_skills")
        and state.get("suggested_skills")
    ):
        state["required_skills"] = state["suggested_skills"]

    missing = []

    for field in REQUIRED_FIELDS:

        value = state.get(field)

        if value is None:
            missing.append(field)

        elif isinstance(value, str) and value.strip() == "":
            missing.append(field)

        elif isinstance(value, list) and len(value) == 0:
            missing.append(field)

    print("MISSING FIELDS:", missing)

    state["missing_fields"] = missing

  
    if not missing:
        return state

    reply = ""

    if state.get("suggested_skills"):

        skills = ", ".join(
            state["suggested_skills"][:8]
        )

        reply += f"""
I researched this role and found common skills:

{skills}

"""

    if state.get("suggested_salary"):

        reply += f"""
Suggested Salary Range:

{state["suggested_salary"]}

"""
  
    reply += """
To generate a professional Job Description, I still need:

"""  

    field_names = {
        "title": "Job Title",
        "company_name": "Company Name",
        "location": "Location",
        "salary_range": "Salary Range",
        "experience_years": "Experience Required",
        "employment_type": "Employment Type",
        "required_skills": "Required Skills"
    }

    for field in missing:

        reply += f"\n• {field_names[field]}"

    reply += "\n\nYou can provide multiple details in one message."

    state["reply"] = reply

    return state


def modify_jd(state):
    """
    Modify existing JD based on user instructions.
    This node is used when JD has already been generated.
    """
    
    prompt = f"""
You are an HR assistant helping to modify a job description.

Current Job Description:

{state['generated_jd']}

Current Details:
- Title: {state.get('title', '')}
- Company: {state.get('company_name', '')}
- Location: {state.get('location', '')}
- Experience: {state.get('experience_years', '')}
- Employment Type: {state.get('employment_type', '')}
- Salary Range: {state.get('salary_range', '')}
- Required Skills: {', '.join(state.get('required_skills', []))}

HR Request:
{state['current_message']}

First, identify what changes are requested.
Then provide the complete updated job description.

Also extract any updated field values in this format at the end:

UPDATED_FIELDS:
title: <value or UNCHANGED>
company_name: <value or UNCHANGED>
location: <value or UNCHANGED>
experience_years: <value or UNCHANGED>
employment_type: <value or UNCHANGED>
salary_range: <value or UNCHANGED>
required_skills: <comma separated list or UNCHANGED>

Then provide the complete JD in this format:

JOB_DESCRIPTION:
# Job Summary
...

# Responsibilities
...

# Requirements
...

# Benefits
...
"""

    response = llm.invoke(prompt)
    content = response.content

    # Parse updated fields
    try:
        if "UPDATED_FIELDS:" in content:
            fields_section = content.split("UPDATED_FIELDS:")[1]
            if "JOB_DESCRIPTION:" in fields_section:
                fields_section = fields_section.split("JOB_DESCRIPTION:")[0]
            
            for line in fields_section.strip().split("\n"):
                if ":" in line:
                    key, value = line.split(":", 1)
                    key = key.strip()
                    value = value.strip()
                    
                    if value and value != "UNCHANGED":
                        if key == "required_skills":
                            state["required_skills"] = [
                                s.strip() for s in value.split(",")
                                if s.strip()
                            ]
                        elif key in state:
                            state[key] = value

        # Extract updated JD
        if "JOB_DESCRIPTION:" in content:
            jd_content = content.split("JOB_DESCRIPTION:")[1].strip()
            state["generated_jd"] = jd_content
        else:
            # Fallback: use the whole response as JD
            state["generated_jd"] = content

    except Exception as e:
        print("Modification parsing error:", e)
        state["generated_jd"] = content

    state["reply"] = state["generated_jd"] + """

---

**Would you like to modify anything else?**

If everything looks good, click **Submit Job**.
"""

    return state




from app.services.text_to_sql_service import generate_sql
from app.database.supabase_client import supabase ,GROQ_API_KEY

from groq import Groq
client = Groq(api_key=GROQ_API_KEY)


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