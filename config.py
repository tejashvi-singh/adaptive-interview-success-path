import os
from dotenv import load_dotenv
from groq import Groq

# 1. Load environment variables from the .env file FIRST
load_dotenv()

# 2. Safely get the API key
api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError("Missing GROQ_API_KEY. Please check your .env file.")

# 3. Create the Groq client
client = Groq(api_key=api_key)