from fastapi import FastAPI
from app.models.request import ChatRequest
from app.services.ai import ask_deepseek

app = FastAPI()


@app.get("/")
def index():
    return {"message": "AI Service running"}


@app.post("/chat")
def chat(request: ChatRequest):

    answer = ask_deepseek(
        request.conversation_id,
        request.question,
    )

    return {
        "conversation_id": request.conversation_id,
        "answer": answer,
    }
