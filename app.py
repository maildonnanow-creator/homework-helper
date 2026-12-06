
import os
from pathlib import Path

import requests
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

# Load private settings from the environment
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="Homework Helper",
    description="An AI-powered study assistant for students."
)

# Serve the website's files when they are added
app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR), check_dir=False),
    name="static"
)


class QuestionRequest(BaseModel):
    question: str = Field(min_length=1, max_length=12000)


@app.get("/")
def home():
    page = STATIC_DIR / "index.html"

    if page.exists():
        return FileResponse(page)

    return HTMLResponse("""
        <h1>Homework Helper</h1>
        <p>Your website is being built.</p>
        <p>Please check back soon.</p>
    """)


@app.get("/api/health")
def health():
    return {
        "status": "running",
        "gemini_configured": bool(os.getenv("GEMINI_API_KEY"))
    }


@app.post("/api/ask")
def ask_homework(request: QuestionRequest):
    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="The AI service has not been configured yet."
        )

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Please enter a question."
        )

    url = (
        f"https://generativelanguage.googleapis.com/"
        f"v1beta/models/{model}:generateContent"
    )

    payload = {
        "systemInstruction": {
            "parts": [{
                "text": (
                    "You are Homework Helper, a friendly and patient "
                    "study assistant. Help students understand their "
                    "schoolwork step by step. Explain concepts clearly, "
                    "show working for maths, and encourage students "
                    "to learn rather than simply copy answers. "
                    "Use age-appropriate language. If a question is "
                    "unclear, ask for clarification."
                )
            }]
        },
        "contents": [{
            "parts": [{"text": question}]
        }],
        "generationConfig": {
            "temperature": 0.5,
            "maxOutputTokens": 2048
        }
    }

    try:
        response = requests.post(
            url,
            params={"key": api_key},
            json=payload,
            timeout=45
        )

        if response.status_code != 200:
            print("Gemini error:", response.status_code, response.text)
            raise HTTPException(
                status_code=502,
                detail="The AI service could not answer just now. Please try again."
            )

        data = response.json()
        answer = (
            data.get("candidates", [{}])[0]
            .get("content", {})
            .get("parts", [{}])[0]
            .get("text")
        )

        if not answer:
            raise HTTPException(
                status_code=502,
                detail="The AI service returned an empty answer. Please try again."
            )

        return {"answer": answer}

    except requests.Timeout:
        raise HTTPException(
            status_code=504,
            detail="The AI service took too long to respond. Please try again."
        )

    except requests.RequestException:
        raise HTTPException(
            status_code=502,
            detail="Could not connect to the AI service. Please try again."
        )
