from app.database.supabase_client import supabase

class ATSService:

    def __init__(self):
        pass


        # ---------------------------------
    # Normalize Skills
    # ---------------------------------

    def normalize_skill(self, skill: str):

        if not skill:
            return ""

        skill = skill.lower().strip()

        aliases = {

            "js": "javascript",
            "node": "nodejs",
            "node.js": "nodejs",
            "react.js": "react",
            "py": "python",
            "ml": "machine learning",
            "ai": "artificial intelligence",
            "postgres": "postgresql",
            "mongo": "mongodb",
            "rest": "rest api",
            "restful api": "rest api",
            "aws cloud": "aws",
            "gcp": "google cloud",
            "html5": "html",
            "css3": "css",
            "git hub": "github",
            "oops": "oop",
            "drf": "django rest framework",
            "docker container": "docker",
            "k8s": "kubernetes",
            "tf": "tensorflow",
            "cv": "computer vision",
            "nlp": "natural language processing"
        }

        return aliases.get(skill, skill)
    

        # ---------------------------------
    # Normalize Skill List
    # ---------------------------------

    def normalize_skill_list(self, skills):

        if not skills:
            return set()

        return {
            self.normalize_skill(skill)
            for skill in skills
            if skill
        }
    
        # ---------------------------------
    # Skills Score (40)
    # ---------------------------------

    def calculate_skills_score(self, candidate_skills, required_skills):

        candidate_set = self.normalize_skill_list(candidate_skills)
        required_set = self.normalize_skill_list(required_skills)

        if len(required_set) == 0:

            return {
                "score": 40,
                "matched_skills": [],
                "missing_skills": []
            }

        matched = candidate_set.intersection(required_set)

        missing = required_set - candidate_set

        score = round((len(matched) / len(required_set)) * 40, 2)

        return {

            "score": score,

            "matched_skills": list(matched),

            "missing_skills": list(missing)

        }
    

        # ---------------------------------
    # Experience Score (25)
    # ---------------------------------

    def calculate_experience_score(
        self,
        candidate_experience,
        required_experience
    ):

        candidate_experience = float(candidate_experience or 0)
        required_experience = float(required_experience or 0)

        # If the job has no experience requirement,
        # give full marks.

        if required_experience <= 0:

            return {
                "score": 25,
                "candidate_experience": candidate_experience,
                "required_experience": required_experience
            }

        ratio = min(
            candidate_experience / required_experience,
            1.0
        )

        score = round(ratio * 25, 2)

        return {

            "score": score,

            "candidate_experience": candidate_experience,

            "required_experience": required_experience

        }
    


        # ---------------------------------
    # Convert Degree to Level
    # ---------------------------------

    # ---------------------------------
# Convert Degree to Level
# ---------------------------------

    def degree_level(self, degree):

        if not degree:
            return 0

        degree = degree.lower().strip()

        mapping = {

            "phd": 4,
            "doctor": 4,

            "master": 3,
            "m.tech": 3,
            "mtech": 3,
            "mba": 3,
            "msc": 3,
            "mca": 3,

            "bachelor": 2,
            "b.tech": 2,
            "btech": 2,
            "b.e": 2,
            "be": 2,
            "bsc": 2,
            "bca": 2,

            "diploma": 1

        }

        for key, value in mapping.items():

            if key in degree:
                return value

        return 0

    # ---------------------------------
# Check Field Relevance
# ---------------------------------

    def field_matches(self, candidate_degree, required_degree):

        if not candidate_degree or not required_degree:
            return False

        candidate = candidate_degree.lower()
        required = required_degree.lower()

        fields = [

            "computer science",
            "information technology",
            "software",
            "artificial intelligence",
            "machine learning",
            "data science",
            "electronics",
            "electrical",
            "mechanical",
            "civil"

        ]

        candidate_field = ""

        required_field = ""

        for field in fields:

            if field in candidate:
                candidate_field = field

            if field in required:
                required_field = field

        return (
            candidate_field != ""
            and candidate_field == required_field
        )
    
        # ---------------------------------
    # Education Score (15)
    # ---------------------------------

    # ---------------------------------
# Education Score (15)
# ---------------------------------

    # ---------------------------------
# Education Score (15)
# ---------------------------------

    def calculate_education_score(
        self,
        candidate_education,
        required_degree
    ):

        # No education requirement
        if not required_degree:

            return {

                "score": 15,

                "candidate_degree": "",

                "required_degree": "",

                "cgpa": None,

                "percentage": None

            }

        if not candidate_education:

            return {

                "score": 0,

                "candidate_degree": "",

                "required_degree": required_degree,

                "cgpa": None,

                "percentage": None

            }

        education = candidate_education[0]

        candidate_degree = education.get("degree", "")
        specialization = education.get("specialization", "")
        cgpa = education.get("cgpa")
        percentage = education.get("percentage")

        candidate_level = self.degree_level(candidate_degree)
        required_level = self.degree_level(required_degree)

        total_score = 0

        # ---------------------------------
        # Degree Level (8 Marks)
        # ---------------------------------

        if candidate_level >= required_level:

            total_score += 8

        elif candidate_level == required_level - 1:

            total_score += 5

        elif candidate_level == required_level - 2:

            total_score += 2

        # ---------------------------------
        # Specialization Match (4 Marks)
        # ---------------------------------

        specialization = specialization.lower()
        required = required_degree.lower()

        if specialization:

            if specialization in required:

                total_score += 4

            elif any(
                word in specialization
                for word in [
                    "computer",
                    "software",
                    "information technology",
                    "it",
                    "artificial intelligence",
                    "data science"
                ]
            ):

                total_score += 2

        # ---------------------------------
        # CGPA / Percentage (2 Marks)
        # ---------------------------------

        if cgpa is not None:

            if cgpa >= 9:

                total_score += 2

            elif cgpa >= 8:

                total_score += 1

        elif percentage is not None:

            if percentage >= 90:

                total_score += 2

            elif percentage >= 80:

                total_score += 1

        # ---------------------------------
        # Higher Qualification Bonus (1 Mark)
        # ---------------------------------

        if candidate_level > required_level:

            total_score += 1

        total_score = min(total_score, 15)

        return {

            "score": total_score,

            "candidate_degree": candidate_degree,

            "required_degree": required_degree,

            "specialization": specialization,

            "cgpa": cgpa,

            "percentage": percentage

        }
            # ---------------------------------
        # Screening Score (20)
        # ---------------------------------

    def calculate_screening_score(self, evaluation_score):

        evaluation_score = float(evaluation_score or 0)

        score = round(
            (evaluation_score / 100) * 20,
            2
        )

        return {

            "score": score,

            "evaluation_score": evaluation_score

        }
    


        # ---------------------------------
    # Calculate Complete ATS Score
    # ---------------------------------

    def calculate_ats_score(
        self,
        candidate,
        job,
        evaluation_score
    ):

        # -----------------------------
        # Skills
        # -----------------------------

        skills = self.calculate_skills_score(
            candidate.get("skills", []),
            job.get("required_skills", [])
        )

        # -----------------------------
        # Experience
        # -----------------------------

        experience = self.calculate_experience_score(
            candidate.get("total_experience_years"),
            job.get("experience_years")
        )

        # -----------------------------
        # Education
        # -----------------------------

        education = self.calculate_education_score(
            candidate.get("education", []),
            job.get("education_requirement")
        )

        # -----------------------------
        # Screening
        # -----------------------------

        screening = self.calculate_screening_score(
            evaluation_score
        )

        total = round(

            skills["score"]

            + experience["score"]

            + education["score"]

            + screening["score"],

            2

        )

        return {

            "skills_score": skills["score"],

            "experience_score": experience["score"],

            "education_score": education["score"],

            "screening_score": screening["score"],

            "total_score": total,

            "breakdown": {

                "skills": skills,

                "experience": experience,

                "education": education,

                "screening": screening

            }

        }
    

    