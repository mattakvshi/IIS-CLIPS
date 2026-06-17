from __future__ import annotations

import html
import os
import platform
import subprocess
from pathlib import Path
from typing import Any

try:
    import markdown as markdown_lib
except Exception:  # pragma: no cover - dependency fallback for first launch diagnostics
    markdown_lib = None


def read_text(path: Path) -> str:
    """Read text files from the project with tolerant encoding handling."""
    if not path.exists():
        raise FileNotFoundError(str(path))
    for encoding in ("utf-8", "utf-8-sig", "cp1251", "latin-1"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    return path.read_text(errors="replace")


def markdown_to_html(text: str) -> str:
    """Convert Markdown to HTML; keep a safe fallback if markdown is unavailable."""
    if markdown_lib is not None:
        return markdown_lib.markdown(
            text,
            extensions=["tables", "fenced_code", "toc", "sane_lists"],
            output_format="html5",
        )
    return "<pre>" + html.escape(text) + "</pre>"


def file_meta(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {
            "exists": False,
            "path": str(path),
            "size": None,
            "modified": None,
        }
    stat = path.stat()
    return {
        "exists": True,
        "path": str(path),
        "size": stat.st_size,
        "size_human": human_size(stat.st_size),
        "modified": stat.st_mtime,
    }


def human_size(num: int) -> str:
    value = float(num)
    for unit in ("Б", "КБ", "МБ", "ГБ"):
        if value < 1024 or unit == "ГБ":
            return f"{value:.1f} {unit}" if unit != "Б" else f"{int(value)} {unit}"
        value /= 1024
    return f"{num} Б"


def open_in_os(path: Path) -> dict[str, Any]:
    """Open a file/folder in the host OS. Designed for local desktop use."""
    if not path.exists():
        return {"ok": False, "message": f"Файл не найден: {path}"}
    try:
        system = platform.system().lower()
        if system == "windows":
            os.startfile(str(path))  # type: ignore[attr-defined]
        elif system == "darwin":
            subprocess.Popen(["open", str(path)])
        else:
            subprocess.Popen(["xdg-open", str(path)])
        return {"ok": True, "message": f"Открыто: {path}"}
    except Exception as exc:
        return {"ok": False, "message": str(exc)}
