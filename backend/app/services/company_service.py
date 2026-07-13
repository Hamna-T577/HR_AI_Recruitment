# backend/app/services/company_service.py
"""
Company Service
---------------
Distinct company names for GET /hr/companies (populates the company filter).
"""

from app.database.supabase_client import supabase


def get_companies() -> list[str]:
    """
    Return a sorted list of unique, non-empty company names from jobs.

    Supabase has no DISTINCT helper, so we pull company_name and dedupe
    in Python. Fine at Phase 1 scale; swap for an RPC/view if it grows.
    """
    response = (
        supabase
        .table("jobs")
        .select("company_name")
        .execute()
    )

    companies = {
        row["company_name"].strip()
        for row in response.data or []
        if row.get("company_name") and row["company_name"].strip()
    }

    return sorted(companies)