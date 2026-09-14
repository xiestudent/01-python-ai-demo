from sentence_transformers import SentenceTransformer

MODEL_NAME = "BAAI/bge-small-zh-v1.5"

model = SentenceTransformer(MODEL_NAME)


def embed_texts(texts: list[str]) -> list[list[float]]:
    """批量把文本转换为向量。"""

    vectors = model.encode(
        texts,
        normalize_embeddings=True,
    )

    return vectors.tolist()


def embed_query(text: str) -> list[float]:
    """把用户问题转换成一个向量。"""

    return embed_texts([text])[0]
