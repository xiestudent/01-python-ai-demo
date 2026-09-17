import faiss
import numpy as np

# FAISS 索引
_index = None

# FAISS 本身只负责向量检索
# 文本内容我们暂时自己保存
_documents: list[dict] = []


def add_vectors(
    documents: list[dict],
    vectors: list[list[float]],
) -> None:
    """保存 Chunk 和对应向量到 FAISS。"""

    global _index

    if len(documents) != len(vectors):
        raise ValueError("documents 和 vectors 数量必须一致")

    if not vectors:
        return

    # Python list → NumPy 二维数组
    vectors_np = np.asarray(
        vectors,
        dtype="float32",
    )

    # 向量维度，例如 BGE-small 是 512
    dimension = vectors_np.shape[1]

    # 第一次添加数据时创建索引
    if _index is None:
        _index = faiss.IndexFlatIP(dimension)

    # 将向量加入 FAISS
    _index.add(vectors_np)

    # 保存对应文本
    _documents.extend(documents)


def search_vectors(
    query_vector: list[float],
    top_k: int = 3,
) -> list[dict]:
    """搜索最相似的 TopK Chunk。"""

    if _index is None or _index.ntotal == 0:
        return []

    # 一条 query 也必须变成二维数组：
    # (512,) → (1, 512)
    query_np = np.asarray(
        [query_vector],
        dtype="float32",
    )

    actual_top_k = min(top_k, _index.ntotal)

    # FAISS 搜索
    scores, indices = _index.search(
        query_np,
        actual_top_k,
    )

    results = []

    # 因为目前只有一个 query，所以取第 0 行
    for score, index in zip(
        scores[0],
        indices[0],
    ):
        if index == -1:
            continue

        document = _documents[index]

        results.append(
            {
                "content": document["content"],
                "metadata": document.get("metadata", {}),
                "similarity": float(score),
            }
        )

    return results


def clear_vectors() -> None:
    """清空 FAISS 测试数据。"""

    global _index

    _index = None
    _documents.clear()
