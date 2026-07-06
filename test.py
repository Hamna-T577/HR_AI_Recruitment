from app.services.llm_service import LLMService

llm = LLMService()

text = """
Hamna
Email: hamna@gmail.com
Phone: 9876543210

Skills:
Python
FastAPI
SQL

Education:
B.Tech Computer Science
"""

data = llm.extract_candidate_data(text)

print(data)