from sentence_transformers import CrossEncoder

MODEL_NAME = "BAAI/bge-reranker-base"

model = CrossEncoder(MODEL_NAME)


def rerank(
    question: str,
    candidates: list[dict],
    top_k: int = 3,
) -> list[dict]:
    """对 FAISS 召回的候选 Chunk 进行精排。"""

    if not candidates:
        return []

    pairs = [
        (
            question,
            candidate["content"],
        )
        for candidate in candidates
    ]

    scores = model.predict(pairs)

    reranked_results = []

    for candidate, score in zip(
        candidates,
        scores,
    ):
        result = candidate.copy()

        result["rerank_score"] = float(score)

        reranked_results.append(result)

    reranked_results.sort(
        key=lambda item: item["rerank_score"],
        reverse=True,
    )

    return reranked_results[:top_k]
