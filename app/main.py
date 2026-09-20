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
from app.services.knowledge_service import (
    index_text,
    index_pages,
    rebuild_index_excluding_document,
)
from pathlib import Path
import json
from app.services.faiss_vector_store import load_vector_store
from uuid import uuid4
from app.services.document_registry_service import (
    save_uploaded_file,
    add_document,
    load_documents,
)
from datetime import datetime, timezone
from app.services.document_registry_service import (
    get_document,
    remove_document,
    delete_uploaded_file,
)


@asynccontextmanager
async def lifespan(app: FastAPI):

    print("正在初始化知识库...")

    load_vector_store()

    print("知识库初始化完成")

    yield

    print("应用正在关闭")


app = FastAPI(
    lifespan=lifespan,
)


def encode_sse(
    event: str,
    data: dict,
) -> str:
    return f"event: {event}\n" f"data: {json.dumps(data, ensure_ascii=False)}\n\n"


@app.get("/")
def index():
    return FileResponse("app/static/chat.html")


@app.post("/chat")
def chat(request: ChatRequest):

    answer, sources = ask_deepseek(
        request.conversation_id,
        request.question,
    )

    return {
        "conversation_id": request.conversation_id,
        "answer": answer,
        "sources": sources,
    }


@app.post("/chat/stream")
def chat_stream(
    request: ChatRequest,
):

    def event_stream():

        for item in stream_deepseek(
            request.conversation_id,
            request.question,
        ):
            yield encode_sse(
                item["event"],
                item["data"],
            )

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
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
    document_id = str(uuid4())

    storage_path = save_uploaded_file(
        document_id=document_id,
        suffix=suffix,
        content=content,
    )

    try:
        if suffix == ".txt":
            text = extract_txt(content)

            chunk_count = index_text(
                text=text,
                source=file.filename,
                document_id=document_id,
            )

        elif suffix == ".pdf":
            pages = extract_pdf_pages(content)

            chunk_count = index_pages(
                pages=pages,
                source=file.filename,
                document_id=document_id,
            )

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

    document = {
        "document_id": document_id,
        "filename": file.filename,
        "file_type": suffix.removeprefix("."),
        "storage_path": storage_path,
        "chunk_count": chunk_count,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "status": "indexed",
    }

    add_document(document)

    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "chunk_count": chunk_count,
    }


@app.get("/knowledge/documents")
def list_knowledge_documents():
    return {"documents": load_documents()}


@app.delete("/knowledge/documents/{document_id}")
def delete_knowledge_document(
    document_id: str,
):
    document = get_document(document_id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document 不存在",
        )

    removed_chunk_count = rebuild_index_excluding_document(document_id)

    delete_uploaded_file(document["storage_path"])

    remove_document(document_id)

    return {
        "document_id": document_id,
        "filename": document["filename"],
        "removed_chunk_count": removed_chunk_count,
        "status": "deleted",
    }
