from app.services.chunk_service import ChunkService

text = """
姚竹娟
"""


chunk_service = ChunkService(
    chunk_size=100,
    chunk_overlap=20,
)

count_tokens = chunk_service.count_tokens(text)
print(f"总 token 数量：{count_tokens}")
