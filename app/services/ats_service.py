from app.config.database import supabase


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

    def degree_level(self, degree):

        if not degree:
            return 0

        degree = degree.lower()

        if "phd" in degree or "doctor" in degree:
            return 4

        if "master" in degree or "m.tech" in degree or "mtech" in degree or "mba" in degree or "msc" in degree:
            return 3

        if "bachelor" in degree or "b.tech" in degree or "btech" in degree or "b.e" in degree or "be" in degree or "bsc" in degree:
            return 2

        if "diploma" in degree:
            return 1

        return 0
    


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
                "required_degree": ""
            }

        candidate_level = 0
        candidate_degree = ""

        if candidate_education:

            first = candidate_education[0]

            if isinstance(first, dict):

                candidate_degree = first.get("degree", "")

            else:

                candidate_degree = str(first)

            candidate_level = self.degree_level(candidate_degree)

        required_level = self.degree_level(required_degree)

        difference = required_level - candidate_level

        if difference <= 0:

            score = 15

        elif difference == 1:

            score = 10

        elif difference == 2:

            score = 5

        else:

            score = 0

        return {

            "score": score,

            "candidate_degree": candidate_degree,

            "required_degree": required_degree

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
    

    