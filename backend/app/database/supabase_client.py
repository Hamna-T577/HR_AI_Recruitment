import os
from dotenv import load_dotenv

load_dotenv()

print("URL =", os.getenv("SUPABASE_URL"))
print("KEY =", os.getenv("SUPABASE_KEY"))

from supabase import create_client

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_KEY")
)
SMTP_EMAIL = os.getenv("SMTP_EMAIL")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")