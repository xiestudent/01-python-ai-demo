import fitz
from pathlib import Path


def extract_txt(
    content: bytes,
) -> str:

    try:
        return content.decode("utf-8")

    except UnicodeDecodeError:
        raise ValueError("TXT 文件不是 UTF-8 编码")


def extract_pdf_pages(
    content: bytes,
) -> list[dict]:
    """从 PDF 中按页提取文本。"""

    document = fitz.open(
        stream=content,
        filetype="pdf",
    )

    pages = []

    for page_index, page in enumerate(document):

        text = page.get_text("text").strip()

        if not text:
            continue

        pages.append(
            {
                "page": page_index + 1,
                "text": text,
            }
        )

    document.close()

    return pages
