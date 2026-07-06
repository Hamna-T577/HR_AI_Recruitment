from groq import Groq
import json

from app.config.settings import GROQ_API_KEY


class LLMService:

    def __init__(self):
        self.client = Groq(
            api_key=GROQ_API_KEY
        )

    def extract_candidate_data(self, resume_text):

        
        prompt = """
Extract candidate information from the resume.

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
            "institution":""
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