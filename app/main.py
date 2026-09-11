from fastapi import FastAPI
from app.models.request import ChatRequest
from app.services.ai import ask_deepseek
from fastapi.responses import FileResponse
from fastapi.responses import StreamingResponse
from app.services.ai import stream_deepseek
from app.services.memory import get_history

app = FastAPI()


@app.get("/")
def index():
    return FileResponse("app/static/chat.html")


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


@app.post("/chat/stream")
def chat_stream(request: ChatRequest):

    return StreamingResponse(
        stream_deepseek(
            request.conversation_id,
            request.question,
        ),
        media_type="text/plain",
    )


@app.get("/conversations/{conversation_id}/messages")
def conversation_messages(conversation_id: str):
    return {
        "conversation_id": conversation_id,
        "messages": get_history(conversation_id),
    }
