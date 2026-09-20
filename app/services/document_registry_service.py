from pathlib import Path
import json

UPLOAD_DIR = Path("data/uploads")
DOCUMENT_REGISTRY_PATH = Path("data/vector_store/document_registry.json")


def save_uploaded_file(
    document_id: str,
    suffix: str,
    content: bytes,
) -> str:

    UPLOAD_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    file_path = UPLOAD_DIR / f"{document_id}{suffix}"

    file_path.write_bytes(content)

    return str(file_path)


def load_documents() -> list[dict]:

    if not DOCUMENT_REGISTRY_PATH.exists():
        return []

    return json.loads(DOCUMENT_REGISTRY_PATH.read_text(encoding="utf-8"))


def save_documents(
    documents: list[dict],
) -> None:

    DOCUMENT_REGISTRY_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    DOCUMENT_REGISTRY_PATH.write_text(
        json.dumps(
            documents,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def add_document(document: dict) -> None:

    documents = load_documents()

    documents.append(document)

    save_documents(documents)


def get_document(
    document_id: str,
) -> dict | None:

    documents = load_documents()

    for document in documents:
        if document["document_id"] == document_id:
            return document

    return None


def remove_document(
    document_id: str,
) -> None:

    documents = load_documents()

    remaining_documents = [
        document for document in documents if document["document_id"] != document_id
    ]

    save_documents(remaining_documents)


def delete_uploaded_file(
    storage_path: str,
) -> None:

    path = Path(storage_path)

    if path.exists():
        path.unlink()
