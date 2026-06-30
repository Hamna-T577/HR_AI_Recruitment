import uuid

from app.database.supabase_client import supabase
from app.database.supabase_client import supabase

def save_questions(job_id, questions):
    """
    Save generated questions.
    """

    rows = []

    for index, q in enumerate(questions, start=1):

        rows.append(
            {
                "id": str(uuid.uuid4()),
                "job_id": job_id,
                "question_order": index,
                "question": q.question,
                "question_type": q.question_type,
                "required": q.required
            }
        )

    response = (
        supabase
        .table("screening_questions")
        .insert(rows)
        .execute()
    )

    return response


def get_questions(job_id):

    response = (
        supabase
        .table("screening_questions")
        .select("*")
        .eq("job_id", job_id)
        .order("question_order")
        .execute()
    )

    return response.data


def update_question(question_id, question):

    response = (
        supabase
        .table("screening_questions")
        .update(
            {
                "question": question
            }
        )
        .eq("id", question_id)
        .execute()
    )

    return response


def delete_question(question_id):

    response = (
        supabase
        .table("screening_questions")
        .delete()
        .eq("id", question_id)
        .execute()
    )

    return response


def add_question(job_id, question, question_type="technical"):

    last = (
        supabase
        .table("screening_questions")
        .select("question_order")
        .eq("job_id", job_id)
        .order("question_order", desc=True)
        .limit(1)
        .execute()
    )

    order = 1

    if last.data:
        order = last.data[0]["question_order"] + 1

    response = (
        supabase
        .table("screening_questions")
        .insert(
            {
                "id": str(uuid.uuid4()),
                "job_id": job_id,
                "question_order": order,
                "question": question,
                "question_type": question_type,
                "required": True
            }
        )
        .execute()
    )

    return response


def reorder_questions(job_id, question_ids):

    for index, qid in enumerate(question_ids, start=1):

        (
            supabase
            .table("screening_questions")
            .update(
                {
                    "question_order": index
                }
            )
            .eq("id", qid)
            .execute()
        )

    return True




def apply_operations(job_id: str, operations):
    """
    Apply AI generated operations to the database.
    """

    for op in operations:

        # -----------------------------
        # UPDATE
        # -----------------------------
        if op.action == "update":

            question = (
                supabase
                .table("screening_questions")
                .select("*")
                .eq("job_id", job_id)
                .eq("question_order", op.question_order)
                .single()
                .execute()
            )

            if question.data:

                (
                    supabase
                    .table("screening_questions")
                    .update(
                        {
                            "question": op.question,
                            "question_type": op.question_type
                        }
                    )
                    .eq("id", question.data["id"])
                    .execute()
                )

        # -----------------------------
        # DELETE
        # -----------------------------
        elif op.action == "delete":

            question = (
                supabase
                .table("screening_questions")
                .select("*")
                .eq("job_id", job_id)
                .eq("question_order", op.question_order)
                .single()
                .execute()
            )

            if question.data:

                (
                    supabase
                    .table("screening_questions")
                    .delete()
                    .eq("id", question.data["id"])
                    .execute()
                )

        # -----------------------------
        # ADD
        # -----------------------------
        elif op.action == "add":

            add_question(
                job_id=job_id,
                question=op.question,
                question_type=op.question_type
            )

    normalize_question_order(job_id)

    return get_questions(job_id)



def normalize_question_order(job_id: str):
    """
    Re-number questions after delete/add.
    """

    response = (
        supabase
        .table("screening_questions")
        .select("*")
        .eq("job_id", job_id)
        .order("question_order")
        .execute()
    )

    questions = response.data

    for index, q in enumerate(questions, start=1):

        (
            supabase
            .table("screening_questions")
            .update(
                {
                    "question_order": index
                }
            )
            .eq("id", q["id"])
            .execute()
        )