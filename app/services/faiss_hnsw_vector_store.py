import faiss
import numpy as np

_index = None
_chunks: list[str] = []


def add_vectors(
    chunks: list[str],
    vectors: list[list[float]],
) -> None:

    global _index

    if len(chunks) != len(vectors):
        raise ValueError("chunks 和 vectors 数量必须一致")

    if not vectors:
        return

    vectors_np = np.asarray(
        vectors,
        dtype="float32",
    )

    dimension = vectors_np.shape[1]

    if _index is None:

        # 每个节点大约维护多少个邻居连接
        M = 16

        _index = faiss.IndexHNSWFlat(
            dimension,
            M,
            faiss.METRIC_INNER_PRODUCT,
        )

        # 建索引时搜索得更充分一些
        _index.hnsw.efConstruction = 40

        # 查询时探索多少候选节点
        _index.hnsw.efSearch = 32

    _index.add(vectors_np)

    _chunks.extend(chunks)


def search_vectors(
    query_vector: list[float],
    top_k: int = 3,
) -> list[dict]:

    if _index is None or _index.ntotal == 0:
        return []

    query_np = np.asarray(
        [query_vector],
        dtype="float32",
    )

    scores, indices = _index.search(
        query_np,
        top_k,
    )

    results = []

    for score, index in zip(
        scores[0],
        indices[0],
    ):

        if index == -1:
            continue

        results.append(
            {
                "content": _chunks[index],
                "similarity": float(score),
            }
        )

    return results


def clear_vectors():

    global _index

    _index = None
    _chunks.clear()
