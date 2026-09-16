from app.services.embedding_service import embed_query
from app.services.faiss_vector_store import search_vectors


def retrieve_relevant_chunks(
    question: str,
    top_k: int = 3,
    min_similarity: float = 0.6,
) -> list[dict]:
    """根据用户问题检索最相关的 Chunk。"""

    query_vector = embed_query(question)

    results = search_vectors(
        query_vector,
        top_k=top_k,
    )

    filtered_results = [
        result for result in results if result["similarity"] >= min_similarity
    ]

    return filtered_results


def build_rag_context(
    question: str,
    top_k: int = 3,
    min_similarity: float = 0.6,
) -> str | None:
    """把检索结果整理成适合发送给 LLM 的知识库上下文。"""

    results = retrieve_relevant_chunks(
        question,
        top_k=top_k,
        min_similarity=min_similarity,
    )

    if not results:
        return None

    context_parts = []

    for i, result in enumerate(results, start=1):
        context_parts.append(f"""[资料 {i}]
相似度：{result["similarity"]:.4f}
内容：
{result["content"]}""")

    context = "\n\n".join(context_parts)

    return f"""以下是从知识库中检索到的相关资料：

{context}

请优先根据这些资料回答用户问题。
如果资料不足以回答，请明确说明资料不足，不要编造知识库中不存在的信息。
"""
