from app.services.chunk_service import ChunkService
from app.services.embedding_service import embed_texts
from app.services.faiss_vector_store import add_vectors
from app.services.faiss_vector_store import (
    get_all_documents,
    replace_vectors,
)

chunk_service = ChunkService()


def index_text(
    text: str,
    source: str,
    document_id: str,
) -> int:
    """把一段完整文本切分、向量化并写入 FAISS。"""

    chunks = chunk_service.split_text(text)

    if not chunks:
        return 0

    contents = [chunk["content"] for chunk in chunks]

    vectors = embed_texts(contents)

    documents = []

    for chunk in chunks:
        documents.append(
            {
                "content": chunk["content"],
                "metadata": {
                    "document_id": document_id,
                    "source": source,
                    "chunk_id": chunk["chunk_id"],
                    "token_count": chunk["token_count"],
                },
            }
        )

    add_vectors(
        documents,
        vectors,
    )

    return len(documents)


def index_pages(
    pages: list[dict],
    source: str,
    document_id: str,
) -> int:
    documents = []

    for page in pages:
        page_number = page["page"]
        text = page["text"]

        chunks = chunk_service.split_text(text)

        for chunk in chunks:
            documents.append(
                {
                    "content": chunk["content"],
                    "metadata": {
                        "document_id": document_id,
                        "source": source,
                        "page": page_number,
                        "chunk_id": chunk["chunk_id"],
                        "token_count": chunk["token_count"],
                    },
                }
            )

    if not documents:
        return 0

    contents = [document["content"] for document in documents]

    vectors = embed_texts(contents)

    add_vectors(
        documents,
        vectors,
    )

    return len(documents)


def rebuild_index_excluding_document(
    document_id: str,
) -> int:

    documents = get_all_documents()

    remaining_documents = [
        document
        for document in documents
        if document.get("metadata", {}).get("document_id") != document_id
    ]

    removed_count = len(documents) - len(remaining_documents)

    if not remaining_documents:
        replace_vectors([], [])
        return removed_count

    contents = [document["content"] for document in remaining_documents]

    vectors = embed_texts(contents)

    replace_vectors(
        remaining_documents,
        vectors,
    )

    return removed_count
