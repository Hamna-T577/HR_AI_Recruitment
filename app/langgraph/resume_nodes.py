from app.services.resume_service import upload_resume_to_storage
from app.services.parser_service import ParserService
from app.services.llm_service import LLMService
from app.services.candidate_service import CandidateService

parser = ParserService()
llm = LLMService()
candidate_service = CandidateService()


async def save_resume_node(state):
    print(state)   # Debug

    session_id = state.get("chat_session_id")
    if not session_id:
        raise ValueError("chat_session_id not found in state")

    result = await upload_resume_to_storage(
        state["file"],
        session_id
    )

    state["resume_path"] = result["path"]
    state["message"] = result["message"]
    return state


def parse_resume_node(state):
    text = parser.extract_text(state["resume_path"])
    
    state["resume_text"] = text
    return state


def extract_candidate_node(state):
    candidate = llm.extract_candidate_data(state["resume_text"])
    
    print("[INFO] Resume parsed successfully")
    candidate["raw_text"] = state["resume_text"]


    state["candidate"] = candidate
    return state

def save_profile_node(state):
    missing = candidate_service.get_missing_fields(state["candidate"])
    state["missing_fields"] = missing

    if not missing:
        state["message"] = (
            "Resume uploaded successfully. All required details were found."
        )
    else:
        first = missing[0].replace("_", " ")
        state["message"] = (
            f"Resume uploaded successfully.\n\n"
            f"Please enter your {first}."
        )

    return state