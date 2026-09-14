"""RAG 编排：问题向量化 → 检索相关文本 → 构造 Prompt（待实现）。"""


def build_rag_prompt(question: str, top_k: int = 3) -> str:
    """组合问题与检索结果生成提示词，模型回答由 AI 服务负责。"""
    raise NotImplementedError("待接入问题向量化、向量检索和 Prompt 构造")
