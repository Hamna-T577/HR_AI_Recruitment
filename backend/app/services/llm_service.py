import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq

load_dotenv()

llm=ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY")
)



from groq import Groq
import json


class LLMService:

    def __init__(self):
        self.client = Groq(
            api_key=os.getenv("GROQ_API_KEY")
        )

    def extract_candidate_data(self, resume_text):

        
        prompt = """
Extract the candidate information from the resume.

Rules:

- Return ONLY valid JSON.
- Do not include markdown.
- If a string value is missing, return "".

-If a numeric value is missing, return null.

-If a list is missing, return [].
- Extract every education entry.
- Extract CGPA if available.
- Extract percentage if available.
- Extract specialization.
- Extract university.
- Extract graduation year.
- Extract projects, certifications, skills and work experience.

Return ONLY JSON.

If a value is missing, return an empty string "".

Return ONLY valid JSON.

{
    "name":"",
    "email":"",
    "phone":"",
    "location":"",
    "total_experience_years":"",
    "current_company":"",
    "notice_period_days":"",
    "expected_salary":"",

    "skills":[],

    "experience":[
        {
            "company":"",
            "role":"",
            "duration":""
        }
    ],

    "education":[
    {
    "degree":"",
    "specialization":"",
    "college":"",
    "university":"",
    "cgpa":null,
    "percentage":null,
    "graduation_year":null
    }
    ],

    "projects":[
        {
            "title":"",
            "description":""
        }
    ],

    "certifications":[
        {
            "name":"",
            "issuer":""
        }
    ]
}

Resume:

""" + resume_text
      

        response = self.client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Return only valid JSON. "
                        "Never include comments, explanations, or markdown."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        result = response.choices[0].message.content

        result = (
            result.replace("```json", "")
            .replace("```", "")
            .strip()
        )

        try:
            return json.loads(result)

        except Exception as e:

            print("JSON Error:", e)
            print(result)

            return {
    "name": "",
    "email": "",
    "phone": "",
    "location": "",
    "total_experience_years": "",
    "current_company": "",
    "notice_period_days": "",
    "expected_salary": "",
    "skills": [],
    "experience": [],
    "education": [],
    "projects": [],
    "certifications": []
}