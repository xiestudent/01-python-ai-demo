import re

import tiktoken

CHUNK_SIZE = 500
CHUNK_OVERLAP = 80


class ChunkService:

    def __init__(
        self,
        chunk_size: int = CHUNK_SIZE,
        chunk_overlap: int = CHUNK_OVERLAP,
    ):
        if chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap 必须小于 chunk_size")

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        # 暂时使用通用 tokenizer
        self.encoding = tiktoken.get_encoding("cl100k_base")

    def count_tokens(self, text: str) -> int:
        """计算文本 token 数量。"""
        return len(self.encoding.encode(text))

    def _take_last_tokens(self, text: str, token_count: int) -> str:
        """取文本最后 N 个 token。"""
        if token_count <= 0:
            return ""

        tokens = self.encoding.encode(text)

        if len(tokens) <= token_count:
            return text

        return self.encoding.decode(tokens[-token_count:])

    def _split_long_paragraph(self, paragraph: str) -> list[str]:
        """
        如果单个段落本身超过 chunk_size，
        则退化为按 token 窗口切分。
        """
        tokens = self.encoding.encode(paragraph)

        chunks = []

        start = 0

        while start < len(tokens):
            end = min(
                start + self.chunk_size,
                len(tokens),
            )

            chunk_tokens = tokens[start:end]

            chunks.append(self.encoding.decode(chunk_tokens))

            if end >= len(tokens):
                break

            start = end - self.chunk_overlap

        return chunks

    def split_text(self, text: str) -> list[dict]:
        """
        按段落优先切分文本。

        策略：
        1. 先按空行切段落
        2. 尽量将完整段落组合到一个 chunk
        3. 最大 500 token
        4. chunk 之间保留约 80 token overlap
        5. 超长单段落再按 token 强制切分
        """

        text = text.strip()

        if not text:
            return []

        # 一个或多个空行作为段落边界
        paragraphs = re.split(
            r"\n\s*\n+",
            text,
        )

        paragraphs = [
            paragraph.strip() for paragraph in paragraphs if paragraph.strip()
        ]

        chunks: list[str] = []

        current_chunk = ""

        for paragraph in paragraphs:

            paragraph_tokens = self.count_tokens(paragraph)

            # 单个段落就超过最大限制
            if paragraph_tokens > self.chunk_size:

                # 先保存之前积累的 chunk
                if current_chunk:
                    chunks.append(current_chunk.strip())
                    current_chunk = ""

                long_chunks = self._split_long_paragraph(paragraph)

                chunks.extend(long_chunks)

                continue

            # 当前 chunk 为空
            if not current_chunk:
                current_chunk = paragraph
                continue

            candidate = current_chunk + "\n\n" + paragraph

            # 加上新段落仍未超过限制
            if self.count_tokens(candidate) <= self.chunk_size:
                current_chunk = candidate

            else:
                # 当前 chunk 完成
                chunks.append(current_chunk.strip())

                # 从上一块拿最后 80 token 作为 overlap
                overlap_text = self._take_last_tokens(
                    current_chunk,
                    self.chunk_overlap,
                )

                if overlap_text:
                    current_chunk = overlap_text + "\n\n" + paragraph
                else:
                    current_chunk = paragraph

                # 极端情况下 overlap + paragraph 又超过限制
                if self.count_tokens(current_chunk) > self.chunk_size:

                    temp_chunks = self._split_long_paragraph(current_chunk)

                    chunks.extend(temp_chunks[:-1])

                    current_chunk = temp_chunks[-1]

        if current_chunk:
            chunks.append(current_chunk.strip())

        # 最终转换成带 metadata 的结构
        result = []

        for index, chunk in enumerate(chunks):
            result.append(
                {
                    "chunk_id": index,
                    "content": chunk,
                    "token_count": self.count_tokens(chunk),
                }
            )

        return result
