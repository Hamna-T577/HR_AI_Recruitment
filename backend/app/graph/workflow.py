# app/graph/workflow.py
from langgraph.graph import StateGraph, END

from app.graph.state import JDState
from app.graph.nodes import (
    collect_info,
    search_job_data,
    check_missing_fields,
    generate_jd,
    modify_jd
)


def router(state):

    if state.get("missing_fields"):
        return END

    return "generate_jd"


def entry_router(state):

    if state.get("jd_generated"):
        return "modify_jd"
    return "collect_info"


builder = StateGraph(JDState)

# Add nodes
builder.add_node("collect_info", collect_info)
builder.add_node("search_job_data", search_job_data)
builder.add_node("check_missing_fields", check_missing_fields)
builder.add_node("generate_jd", generate_jd)
builder.add_node("modify_jd", modify_jd)


builder.set_conditional_entry_point(
    entry_router,
    {
        "collect_info": "collect_info",
        "modify_jd": "modify_jd"
    }
)

# Normal flow edges
builder.add_edge(
    "collect_info",
    "search_job_data"
)

builder.add_edge(
    "search_job_data",
    "check_missing_fields"
)

builder.add_conditional_edges(
    "check_missing_fields",
    router,
    {
        "generate_jd": "generate_jd",
        END: END
    }
)

builder.add_edge(
    "generate_jd",
    END
)

# Modification flow ends directly
builder.add_edge(
    "modify_jd",
    END
)

graph = builder.compile()
