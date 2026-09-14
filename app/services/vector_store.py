"""向量存储：保存文本与向量，并按相似度检索（待实现）。"""


def add_vectors(chunks: list[str], vectors: list[list[float]]) -> None:
    """保存一一对应的文本块和向量；后续选择存储方案。"""
    raise NotImplementedError("待实现向量保存")


def search_vectors(query_vector: list[float], top_k: int = 3) -> list[str]:
    """按相似度从高到低返回最相关的文本块。"""
    raise NotImplementedError("待实现向量检索")
