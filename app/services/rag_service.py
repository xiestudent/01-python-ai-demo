from app.services.embedding_service import embed_query
from app.services.faiss_vector_store import search_vectors
from app.services.reranker_service import rerank


def retrieve_relevant_chunks(
    question: str,
    retrieve_top_k: int = 10,
    final_top_k: int = 3,
    min_rerank_score: float = 0.1,
) -> list[dict]:
    """FAISS 粗召回 + Reranker 精排。"""

    # 1. 用户问题向量化
    query_vector = embed_query(question)

    # 2. FAISS 粗召回
    candidates = search_vectors(
        query_vector,
        top_k=retrieve_top_k,
    )

    if not candidates:
        return []

    # 3. Reranker 精排
    reranked_results = rerank(
        question,
        candidates,
        top_k=retrieve_top_k,
    )

    # 4. 过滤明显不相关结果
    filtered_results = [
        result
        for result in reranked_results
        if result["rerank_score"] >= min_rerank_score
    ]

    # 5. 最终只给 LLM 少量高质量资料
    return filtered_results[:final_top_k]


def build_rag_context(
    results: list[dict],
) -> str | None:

    if not results:
        return None

    context_parts = []

    for i, result in enumerate(
        results,
        start=1,
    ):
        metadata = result.get(
            "metadata",
            {},
        )

        source = metadata.get(
            "source",
            "未知来源",
        )

        page = metadata.get("page")

        source_text = f"来源：{source}"

        if page is not None:
            source_text += f"，第 {page} 页"

        context_parts.append(f"""[资料 {i}]
{source_text}
内容：
{result["content"]}""")

    context = "\n\n".join(context_parts)

    return f"""以下是从知识库中检索到的相关资料：

{context}

请优先根据这些资料回答用户问题。
如果资料不足以回答，请明确说明资料不足，不要编造知识库中不存在的信息。
"""


def build_sources(
    results: list[dict],
) -> list[dict]:

    sources = []

    for result in results:
        metadata = result.get(
            "metadata",
            {},
        )

        sources.append(
            {
                "source": metadata.get("source"),
                "page": metadata.get("page"),
                "chunk_id": metadata.get("chunk_id"),
            }
        )

    return sources
