from __future__ import annotations

import importlib.util
import json
import platform
import sys
from pathlib import Path
from typing import Any

from app.config import ROOT_DIR, RESULTS_DIR, IZ1_DIR, IZ2_DIR, IZ1_REPORT, IZ2_REPORT
from app.services.clips_runner import find_clips
from app.services.file_service import file_meta, read_text

DIAG_DIR = RESULTS_DIR / "diagnostics"
SIMPLE_CMD_LOG = DIAG_DIR / "simple_cmd_launch_log.txt"


def _module_available(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def _read_json(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def latest_bootstrap_log() -> dict[str, Any]:
    """Backward-compatible endpoint name; now returns the latest simple CMD launch log."""
    DIAG_DIR.mkdir(parents=True, exist_ok=True)
    if SIMPLE_CMD_LOG.exists():
        return {"exists": True, "path": str(SIMPLE_CMD_LOG), "text": read_text(SIMPLE_CMD_LOG)[-30000:], "meta": file_meta(SIMPLE_CMD_LOG)}
    logs = sorted(DIAG_DIR.glob("*.log"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not logs:
        return {"exists": False, "text": "Логи запуска ещё не создавались.", "meta": None}
    path = logs[0]
    return {"exists": True, "path": str(path), "text": read_text(path)[-30000:], "meta": file_meta(path)}


def system_diagnostics() -> dict[str, Any]:
    state = None
    deps = [
        {"name": "fastapi", "ok": _module_available("fastapi")},
        {"name": "uvicorn", "ok": _module_available("uvicorn")},
        {"name": "mammoth", "ok": _module_available("mammoth")},
        {"name": "markdown", "ok": _module_available("markdown")},
    ]
    scripts = [
        ROOT_DIR / "Запустить_систему.cmd",
        ROOT_DIR / "Проверить_окружение.cmd",
    ]
    project_files = [
        IZ1_DIR / "mas_architect_expert.clp",
        IZ1_DIR / "scenario_1_warehouse.clp",
        IZ1_DIR / "scenario_2_sensor_monitoring.clp",
        IZ1_DIR / "scenario_3_team_task_distribution.clp",
        IZ1_DIR / "scenario_4_trading_platform.clp",
        IZ1_REPORT,
        IZ2_DIR / "semantic_network_mas.png",
        IZ2_DIR / "frames_model_mas.png",
        IZ2_DIR / "contract_net_scenario.png",
        IZ2_REPORT,
    ]
    clips = find_clips()
    checklist = [
        {"name": "Python runtime", "ok": True, "details": f"{sys.version.split()[0]} · {sys.executable}"},
        {"name": "Виртуальное окружение", "ok": ".venv" in sys.executable.lower(), "details": sys.executable},
        {"name": "Python-библиотеки", "ok": all(item["ok"] for item in deps), "details": ", ".join(f"{d['name']}={'ok' if d['ok'] else 'нет'}" for d in deps)},
        {"name": "CLIPS", "ok": clips["found"], "details": clips.get("path") or "не найден; доступен fallback на контрольные выводы"},
        {"name": "Скрипты запуска", "ok": all(p.exists() for p in scripts), "details": f"{sum(p.exists() for p in scripts)}/{len(scripts)}"},
        {"name": "Артефакты ИЗ1/ИЗ2", "ok": all(p.exists() for p in project_files), "details": f"{sum(p.exists() for p in project_files)}/{len(project_files)}"},
    ]
    return {
        "ok": all(item["ok"] for item in checklist if item["name"] != "CLIPS"),
        "strict_ok": all(item["ok"] for item in checklist),
        "platform": platform.platform(),
        "python": {"version": sys.version.split()[0], "executable": sys.executable},
        "root": str(ROOT_DIR),
        "state": state,
        "clips": clips,
        "dependencies": deps,
        "scripts": [{"name": p.name, **file_meta(p)} for p in scripts],
        "project_files": [{"name": p.name, **file_meta(p)} for p in project_files],
        "checklist": checklist,
        "bootstrap_log": latest_bootstrap_log(),
        "notes": [
            "CLIPS не является Python-библиотекой. Для реального запуска сценариев нужен console clips.exe.",
            "Если CLIPS не найден, положите весь комплект CLIPS вручную в tools/clips/; для запуска используется CLIPSDOS.exe.",
            "DOCX-отчёты остаются исходниками; web-интерфейс каждый раз конвертирует актуальную версию в HTML.",
            "Текущий запуск работает через простой CMD-сценарий; старый PowerShell-bootstrap больше не является основным способом запуска."
        ],
    }
