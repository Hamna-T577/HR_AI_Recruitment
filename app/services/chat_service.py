# from app.services import chat_state
# from app.config.database import supabase

# from app.services.text_to_sql_service import (
#     extract_job_filters
# )

# import json


# def process_message(message):

#     chat_state.question_count += 1

#     try:

#         llm_output = extract_job_filters(message)

#         print("\n========== LLM OUTPUT ==========")
#         print(llm_output)
#         print("================================\n")

#         filters = json.loads(llm_output)
#         # Use previous job if user didn't mention one
       

#         print(filters)

#     except Exception as e:

#         print("ERROR:", e)

#         return {
#             "answer": "Sorry, I couldn't understand your question.",
#             "show_upload": False
#         }

#     query = (
#         supabase
#         .table("jobs")
#         .select("*")
#     )

#     # if not filters.get("title") and hasattr(chat_state, "last_job"):
#     #     filters["title"] = chat_state.last_job

#     if filters.get("title"):

#         query = query.ilike(
#             "title",
#             f"%{filters['title']}%"
#     )

#     if filters.get("location"):

#         query = query.ilike(
#             "location",
#             f"%{filters['location']}%"
#         )

#     if filters.get("experience_years"):

#         query = query.eq(
#             "experience_years",
#             filters["experience_years"]
#         )

#     if filters.get("employment_type"):

#         query = query.eq(
#             "employment_type",
#             filters["employment_type"]
#         )
#     if filters.get("status"):

#         query = query.eq(
#             "status",
#             filters["status"]
#     )
#     if filters.get("company_name"):

#         query = query.ilike(
#             "company_name",
#             f"%{filters['company_name']}%"
#     )

#     jobs = query.execute()
#     # Remember current job
    
#     # if not filters.get("title") and hasattr(chat_state, "last_job"):
#     #     filters["title"] = chat_state.last_job

#     if not jobs.data:

#         return {
#             "answer": "No matching jobs found.",
#             "show_upload": False
#         }

#     intent = filters.get(
#         "intent",
#         "list_jobs"
#     )

#     response = ""

#     # ----------------------------------
#     # Salary
#     # ----------------------------------

#     if intent == "salary":

#         response = "💰 Salary Information\n\n"

#         for job in jobs.data:

#             response += (
#                 f"{job['title']}\n"
#                 f"Salary: {job.get('salary_range','Not Available')}\n\n"
#             )

#     # ----------------------------------
#     # Benefits
#     # ----------------------------------

#     elif intent == "benefits":

#         response = "🎁 Benefits\n\n"

#         for job in jobs.data:

#             response += (
#                 f"{job['title']}\n"
#                 f"{job.get('benefits','Not Available')}\n\n"
#             )

#     # ----------------------------------
#     # Skills
#     # ----------------------------------

#     elif intent == "skills":

#         response = "🛠 Required Skills\n\n"

#         for job in jobs.data:

#             skills = job.get(
#                 "required_skills",
#                 []
#             )

#             response += (
#                 f"{job['title']}\n"
#                 f"{', '.join(skills)}\n\n"
#             )

#     # ----------------------------------
#     # Requirements
#     # ----------------------------------

#     elif intent == "requirements":

#         response = "📋 Requirements\n\n"

#         for job in jobs.data:

#             response += (
#                 f"{job['title']}\n"
#                 f"{job.get('requirements','Not Available')}\n\n"

#             )

#     elif intent == "summary":

#         response = ""

#         for job in jobs.data:

#             response += (
#                 f"{job['title']}\n\n"
#                 f"{job.get('summary','Not Available')}\n\n"
#             )
#     elif intent == "responsibilities":

#         response = ""

#         for job in jobs.data:

#             response += (
#                 f"{job['title']}\n\n"
#                 f"{job.get('responsibilities','Not Available')}\n\n"
#             )

#     elif intent == "company":

#         response = ""

#         for job in jobs.data:

#             response += (
#                 f"{job['title']}\n\n"
#                 f"Company : {job['company_name']}\n\n"

#             )

#     elif intent == "employment_type":

#         response = ""

#         for job in jobs.data:

#             response += (
#                 f"{job['title']}\n\n"
#                 f"{job['employment_type']}\n\n"

#             )

#     elif intent == "location":

#         response = ""

#         for job in jobs.data:

#             response += (
#                 f"{job['title']}\n\n"
#                 f"{job['location']}\n\n"

#             )
#     elif intent == "experience":

#         response = ""

#         for job in jobs.data:

#             response += (
#                 f"{job['title']}\n\n"
#                 f"{job['experience_years']}\n\n"

#             )
#     elif intent == "status":

#         response = ""

#         for job in jobs.data:

#             response += (
#                 f"{job['title']}\n\n"
#                 f"{job['status']}\n\n"

#             )
#     elif intent == "published_date":

#         response = ""

#         for job in jobs.data:

#             response += (
#                 f"{job['title']}\n\n"
#                 f"{job['published_at']}\n\n"

#             )
#     # ----------------------------------
#     # Default Job Listing
#     # ----------------------------------

#     else:

#         response = "🚀 Matching Jobs\n\n"

#         for index, job in enumerate(
#             jobs.data,
#             start=1
#         ):

#             response += (
#                 f"{index}. {job.get('title')}\n"
#                 f"📍 Location: {job.get('location')}\n"
#                 f"💼 Experience: {job.get('experience_years')} years\n"
#                 f"🏢 Company: {job.get('company_name')}\n\n"
#             )

#     return {

#         "answer": response,

#         "show_upload": (
#             not chat_state.resume_uploaded
#             and chat_state.question_count >= 3
#         )

#     }