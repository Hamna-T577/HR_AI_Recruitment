from langgraph.graph import StateGraph, START, END

from typing import TypedDict

from app.langgraph.resume_nodes import (

    save_resume_node,

    parse_resume_node,

    extract_candidate_node,

    save_profile_node

)


from typing import TypedDict
from fastapi import UploadFile

class ResumeState(TypedDict):
    file: UploadFile
    chat_session_id: str       # <-- Add this
    resume_path: str
    resume_text: str
    candidate: dict
    missing_fields: list
    message: str


builder = StateGraph(ResumeState)


builder.add_node(

    "save_resume",

    save_resume_node

)

builder.add_node(

    "parse_resume",

    parse_resume_node

)

builder.add_node(

    "extract_candidate",

    extract_candidate_node

)

builder.add_node(

    "save_profile",

    save_profile_node

)


builder.add_edge(

    START,

    "save_resume"

)

builder.add_edge(

    "save_resume",

    "parse_resume"

)

builder.add_edge(

    "parse_resume",

    "extract_candidate"

)

builder.add_edge(

    "extract_candidate",

    "save_profile"

)

builder.add_edge(

    "save_profile",

    END

)


resume_graph = builder.compile()