from pathlib import Path

from app.services.document_service import extract_pdf_pages
from app.services.knowledge_service import index_pages
from app.services.faiss_vector_store import clear_vectors
from app.services.rag_service import retrieve_relevant_chunks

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
    question="Strict RAG 在没有可靠资料时会怎样？",
    retrieve_top_k=10,
    final_top_k=3,
)

for result in results:
    print("\n====================")
    print("内容：")
    print(result["content"])

    print("Embedding Score:")
    print(result["similarity"])

    print("Rerank Score:")
    print(result["rerank_score"])

    print("Metadata:")
    print(result["metadata"])
