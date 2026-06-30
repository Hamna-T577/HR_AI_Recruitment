from app.services.llm_service import llm

from app.schemas.job_extraction import JobExtraction

structured_llm= llm.with_structured_output(JobExtraction)

def extract_job_info(message:str):
    prompt = f""" Extract Job information from the HR message.
    Message: {message}

    Return only extracted fields.
    """

    result= structured_llm.invoke(prompt)
    return result

