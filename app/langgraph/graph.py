from langgraph.graph import StateGraph, START, END

from app.langgraph.state import ChatState
from app.langgraph.nodes import answer_job_question_node

builder = StateGraph(ChatState)

builder.add_node("answer_job_question", answer_job_question_node)

builder.add_edge(START, "answer_job_question")
builder.add_edge("answer_job_question", END)

graph = builder.compile()