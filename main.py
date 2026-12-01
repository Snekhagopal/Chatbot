
import os
import traceback
from typing import Literal
from fastapi.responses import FileResponse

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from groq import Groq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)

client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

app = FastAPI(
    title="GenAI Chatbot API",
    description="Chatbot powered by Groq Cloud",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    message: str
    history: list[ChatMessage] = Field(default_factory=list)


# @app.get("/")
# def home():
#     return {
#         "message": "GenAI Chatbot Backend is running",
#         "model": GROQ_MODEL
#     }
@app.get("/")
def home():
    return FileResponse("index.html")


@app.post("/chat")
def chat(request: ChatRequest):

    if not GROQ_API_KEY or client is None:
        raise HTTPException(
            status_code=500,
            detail="Groq API key is missing"
        )

    user_message = request.message.strip()

    if not user_message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    try:
        messages = [
            {
                "role": "system",
                "content": "You are a helpful and friendly AI assistant. "
                           "Answer clearly and remember the conversation context."
            }
        ]

        # Add previous conversation
        for message in request.history[-20:]:
            messages.append({
                "role": message.role,
                "content": message.content
            })

        # Add current user message
        messages.append({
            "role": "user",
            "content": user_message
        })

        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages
        )

        ai_response = response.choices[0].message.content

        return {
            "response": ai_response
        }

    except Exception as error:
        print("Groq API Error:", repr(error), flush=True)
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail="Unable to connect to Groq Cloud"
        )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
