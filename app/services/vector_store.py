import numpy as np

# 暂时存在 Python 内存里
_vector_store = []


def add_vectors(
    chunks: list[str],
    vectors: list[list[float]],
) -> None:
    """保存文本块和对应向量。"""

    if len(chunks) != len(vectors):
        raise ValueError("chunks 和 vectors 数量必须一致")

    for chunk, vector in zip(chunks, vectors):
        _vector_store.append(
            {
                "content": chunk,
                "vector": vector,
            }
        )


def search_vectors(
    query_vector: list[float],
    top_k: int = 3,
) -> list[dict]:
    """按照余弦相似度查找最相关文本。"""

    results = []

    for item in _vector_store:

        similarity = np.dot(
            query_vector,
            item["vector"],
        )

        results.append(
            {
                "content": item["content"],
                "similarity": float(similarity),
            }
        )

    results.sort(
        key=lambda x: x["similarity"],
        reverse=True,
    )

    return results[:top_k]


def clear_vectors():
    """清空测试数据。"""
    _vector_store.clear()
