"""文档解析：将 PDF / Word 文档转换为文本（待实现）。"""

from pathlib import Path


def extract_text(file_path: str | Path) -> str:
    """读取文档并提取正文；后续选择解析库并明确支持的文件格式。"""
    raise NotImplementedError("待实现 PDF / Word 文本提取")
