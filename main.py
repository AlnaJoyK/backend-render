from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from groq import Groq
import os
import json
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(title="Mira AI Campus Assistant")

# CORS (Allow frontend access)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change later to your domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Groq
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# --------- LOAD ALL JSON FILES AUTOMATICALLY ---------
def load_college_data():
    data_folder = Path("data")
    combined_data = {}

    if not data_folder.exists():
        print("Data folder not found. Running without JSON context.")
        return combined_data

    for file in data_folder.glob("*.json"):
        with open(file, "r", encoding="utf-8") as f:
            combined_data[file.stem] = json.load(f)

    return combined_data


college_data = load_college_data()

# -----------------------------------------------------

@app.get("/")
def home():
    return {"message": "Mira AI Backend Running"}

@app.post("/ask")
async def ask(payload: dict):
    question = payload.get("question")

    if not question:
        return {"answer": "Please provide a question."}

    prompt = f"""
You are Mira, the official AI assistant of our college.

Answer clearly and briefly (2–4 lines maximum).
Use ONLY the college data provided below.

If information is not available, say:
"I do not have that information yet."

College Data:
{json.dumps(college_data, indent=2)}

Question:
{question}
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=250,
    )

    answer = response.choices[0].message.content.strip()

    return {"answer": answer}