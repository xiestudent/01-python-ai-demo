"""文档解析：将 PDF / Word 文档转换为文本（待实现）。"""

from pathlib import Path


def extract_txt(
    content: bytes,
) -> str:

    try:
        return content.decode("utf-8")

    except UnicodeDecodeError:
        raise ValueError("TXT 文件不是 UTF-8 编码")
