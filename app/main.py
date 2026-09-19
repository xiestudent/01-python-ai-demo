from fastapi import FastAPI
from app.models.request import ChatRequest
from app.services.ai import ask_deepseek
from fastapi.responses import FileResponse
from fastapi.responses import StreamingResponse
from app.services.ai import stream_deepseek
from app.services.memory import get_history
from contextlib import asynccontextmanager
from fastapi import UploadFile, File, HTTPException
from app.services.document_service import extract_txt, extract_pdf_pages
from app.services.knowledge_service import index_text, index_pages
from pathlib import Path

# @asynccontextmanager
# async def lifespan(app: FastAPI):

#     print("正在初始化知识库...")

#     init_demo_knowledge()

#     print("知识库初始化完成")

#     yield

#     print("应用正在关闭")


app = FastAPI(
    # lifespan=lifespan,
)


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


@app.post("/knowledge/upload")
async def upload_knowledge(
    file: UploadFile = File(...),
):

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="文件名不能为空",
        )

    suffix = Path(file.filename).suffix.lower()

    if suffix not in {".txt", ".pdf"}:
        raise HTTPException(
            status_code=400,
            detail="当前仅支持 TXT 和 PDF 文件",
        )

    content = await file.read()

    try:
        if suffix == ".txt":
            text = extract_txt(content)

            chunk_count = index_text(
                text=text,
                source=file.filename,
            )

        elif suffix == ".pdf":
            pages = extract_pdf_pages(content)

            chunk_count = index_pages(
                pages=pages,
                source=file.filename,
            )

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "chunk_count": chunk_count,
    }
