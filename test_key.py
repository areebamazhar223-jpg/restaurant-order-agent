import os
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("GROQ_API_KEY")

if key and key.startswith("gsk_"):
    print("Key sahi load ho gayi:", key[:8] + "...")
else:
    print("Key load nahi hui. .env file check karo.")