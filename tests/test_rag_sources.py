from pathlib import Path

from app.services.document_service import extract_pdf_pages
from app.services.knowledge_service import index_pages
from app.services.faiss_vector_store import clear_vectors
from app.services.rag_service import (
    retrieve_relevant_chunks,
    build_rag_context,
    build_sources,
)

clear_vectors()

pdf_path = Path("tests/data/rag_pdf_parser_test.pdf")

content = pdf_path.read_bytes()

pages = extract_pdf_pages(content)

count = index_pages(
    pages=pages,
    source=pdf_path.name,
)

print("入库 Chunk 数量：", count)


results = retrieve_relevant_chunks(
    question="什么是粗召回？",
    retrieve_top_k=10,
    final_top_k=3,
)

context = build_rag_context(results)

sources = build_sources(results)


print("=== Results ===")
print(results)

print("\n=== RAG Context ===")
print(context)

print("\n=== Sources ===")
print(sources)
