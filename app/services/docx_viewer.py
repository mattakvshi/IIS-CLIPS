from __future__ import annotations

import base64
import html
import re
import zipfile
from pathlib import Path
from typing import Any

try:
    import mammoth
except Exception:  # pragma: no cover - dependency fallback for pre-install checks
    mammoth = None

from .file_service import file_meta


def _image_to_base64(image: Any) -> dict[str, str]:
    """Mammoth image converter: embeds DOCX images directly into returned HTML."""
    with image.open() as image_bytes:
        encoded = base64.b64encode(image_bytes.read()).decode("ascii")
    return {"src": f"data:{image.content_type};base64,{encoded}"}


def convert_docx_to_html(path: Path) -> dict[str, Any]:
    """Convert a live DOCX file to browser-friendly HTML.

    DOCX remains the source of truth: user edits the Word file, refreshes the tab,
    and the application converts the current version again.
    """
    meta = file_meta(path)
    if not path.exists():
        return {
            "ok": False,
            "html": "<p>Файл отчёта не найден.</p>",
            "messages": [f"Файл не найден: {path}"],
            "meta": meta,
        }

    if mammoth is not None:
        try:
            with path.open("rb") as docx_file:
                result = mammoth.convert_to_html(
                    docx_file,
                    convert_image=mammoth.images.img_element(_image_to_base64),
                )
            return {
                "ok": True,
                "html": _strip_title_page(result.value),
                "messages": [str(m) for m in result.messages],
                "meta": meta,
            }
        except Exception as exc:
            return {
                "ok": False,
                "html": _strip_title_page(_fallback_docx_text(path)),
                "messages": [f"Mammoth не смог сконвертировать DOCX: {exc}"],
                "meta": meta,
            }

    return {
        "ok": False,
        "html": _strip_title_page(_fallback_docx_text(path)),
        "messages": ["Библиотека mammoth не установлена. Использован упрощённый текстовый просмотр."],
        "meta": meta,
    }



def _strip_title_page(document_html: str) -> str:
    """Remove the formal title page from report preview.

    The DOCX file remains unchanged. Only the browser preview is trimmed so the
    report opens from the first meaningful content section instead of the title
    page.
    """
    if not document_html:
        return document_html

    city_year = re.search(
        r"Краснодар\s*(?:</[^>]+>\s*)?(?:20\d{2})",
        document_html,
        flags=re.IGNORECASE,
    )
    if city_year:
        tail = document_html[city_year.end():]
        block_end = re.search(r"</(?:p|h1|h2|h3|div|li)>", tail, flags=re.IGNORECASE)
        if block_end:
            stripped = tail[block_end.end():].strip()
            if stripped:
                return stripped

    section_markers = [
        "Экспертная система",
        "Семантическая сеть",
        "Фреймовая модель",
        "Описание предметной области",
        "Представление знаний",
        "Индивидуальное задание",
    ]
    lower_html = document_html.lower()
    candidates: list[int] = []
    for marker in section_markers:
        pos = lower_html.find(marker.lower())
        if pos > 500:
            candidates.append(pos)

    if candidates:
        pos = min(candidates)
        block_start = document_html.rfind("<", 0, pos)
        if block_start >= 0:
            return document_html[block_start:].strip()
        return document_html[pos:].strip()

    return document_html


def _fallback_docx_text(path: Path) -> str:
    """Very small fallback: extracts raw text from word/document.xml."""
    try:
        import xml.etree.ElementTree as ET

        with zipfile.ZipFile(path) as archive:
            xml_data = archive.read("word/document.xml")
        root = ET.fromstring(xml_data)
        namespace = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        paragraphs: list[str] = []
        for paragraph in root.findall(".//w:p", namespace):
            texts = [node.text or "" for node in paragraph.findall(".//w:t", namespace)]
            joined = "".join(texts).strip()
            if joined:
                paragraphs.append(f"<p>{html.escape(joined)}</p>")
        return "\n".join(paragraphs) or "<p>Не удалось извлечь текст из DOCX.</p>"
    except Exception as exc:
        return f"<p>Не удалось прочитать DOCX: {html.escape(str(exc))}</p>"
