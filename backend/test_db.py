from app.database.supabase_client import supabase

result = (
    supabase
    .table("users")
    .select("*")
    .execute()
)

print(result)