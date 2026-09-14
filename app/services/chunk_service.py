"""文本分块：将长文本切分为适合向量化的 Chunk（待实现）。"""


def split_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """按字符数分块，overlap 表示相邻块重叠的字符数。"""
    raise NotImplementedError("待实现文本分块")
