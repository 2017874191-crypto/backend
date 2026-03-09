from typing import Optional, IO

import pdfplumber
import requests
from bs4 import BeautifulSoup


def clean_text(text: str) -> Optional[str]:
    """
    统一换行并去除首尾空白。
    """
    if not text:
        return ""

    cleaned = text.replace("\r\n", "\n").replace("\r", "\n")
    cleaned = cleaned.strip()
    return cleaned


def extract_text_from_pdf(file_obj: IO[bytes]) -> str:
    """
    使用 pdfplumber 从 PDF 提取文本。
    """
    text_parts = []
    with pdfplumber.open(file_obj) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            if page_text:
                text_parts.append(page_text)
    return "\n".join(text_parts)


def extract_text_from_image(_file_obj: IO[bytes]) -> str:
    """
    图片文本识别占位函数，当前始终返回空字符串。
    """
    return ""


def fetch_and_extract_text_from_url(url: str) -> str:
    """
    抓取网页并提取主要文本内容。
    """
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")

    # 去掉脚本和样式
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    text = soup.get_text(separator="\n")
    return text

