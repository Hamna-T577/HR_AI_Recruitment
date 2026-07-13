from app.services.llm_service import llm

from app.schemas.job_extraction import JobExtraction

structured_llm= llm.with_structured_output(JobExtraction)

def extract_job_info(message:str):
    prompt = f"""
Extract the following information from the HR message.

- Job Title
- Company Name
- Location
- Salary Range
- Experience
- Employment Type
- Required Skills
- Educational Qualification

Educational Qualification examples:

- B.Tech
- B.E
- MCA
- M.Tech
- BCA
- Bachelor's Degree
- Master's Degree

Return an empty list if education is not mentioned.

Message:

{message}
"""
    result= structured_llm.invoke(prompt)
    return result

