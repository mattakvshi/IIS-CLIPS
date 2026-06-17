from __future__ import annotations

import platform
import sys
from pathlib import Path
from typing import Any
from urllib.parse import unquote

from fastapi import Body, FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles

from app.config import (
    ROOT_DIR,
    IZ1_DIR,
    IZ2_DIR,
    DEFENSE_DIR,
    IZ1_REPORT,
    IZ2_REPORT,
    SCENARIOS,
)
from app.services.clips_runner import find_clips, list_run_logs, probe_clips, read_run_log, run_all_scenarios, run_scenario
from app.services.docx_viewer import convert_docx_to_html
from app.services.file_service import file_meta, markdown_to_html, open_in_os, read_text
from app.services.environment import system_diagnostics, latest_bootstrap_log

app = FastAPI(title="ИИС · ИЗ1/ИЗ2 Web-среда", version="1.2.0-iteration-3")

STATIC_DIR = ROOT_DIR / "app" / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", response_class=HTMLResponse)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/status")
def status() -> dict[str, Any]:
    clips = find_clips()
    iz1_files = [IZ1_DIR / scenario["scenario_file"] for scenario in SCENARIOS]
    iz2_required = [
        IZ2_DIR / "semantic_network_mas.png",
        IZ2_DIR / "frames_model_mas.png",
        IZ2_DIR / "contract_net_scenario.png",
        IZ2_DIR / "semantic_network_edges.md",
        IZ2_DIR / "frames_catalog.md",
        IZ2_DIR / "Отчет_ИЗ2_Сидоренко_Многоагентные_системы.docx",
    ]
    return {
        "project_root": str(ROOT_DIR),
        "python": {
            "version": sys.version.split()[0],
            "executable": sys.executable,
            "platform": platform.platform(),
        },
        "clips": clips,
        "iz1": {
            "dir": str(IZ1_DIR),
            "exists": IZ1_DIR.exists(),
            "scenarios": len(SCENARIOS),
            "scenario_files_ok": all(path.exists() for path in iz1_files),
            "report": file_meta(IZ1_REPORT),
        },
        "iz2": {
            "dir": str(IZ2_DIR),
            "exists": IZ2_DIR.exists(),
            "required_files_ok": all(path.exists() for path in iz2_required),
            "report": file_meta(IZ2_REPORT),
        },
        "defense": {
            "dir": str(DEFENSE_DIR),
            "exists": DEFENSE_DIR.exists(),
        },
    }


@app.get("/api/iz1/scenarios")
def iz1_scenarios() -> dict[str, Any]:
    enriched = []
    for scenario in SCENARIOS:
        item = dict(scenario)
        item["scenario_exists"] = (IZ1_DIR / scenario["scenario_file"]).exists()
        item["control_exists"] = (IZ1_DIR / scenario["control_file"]).exists()
        item["run_exists"] = (IZ1_DIR / scenario["run_file"]).exists()
        enriched.append(item)
    return {"items": enriched}


@app.post("/api/iz1/run/{scenario_id}")
def iz1_run(scenario_id: int, payload: dict[str, Any] | None = Body(default=None)) -> dict[str, Any]:
    try:
        trace = bool((payload or {}).get("trace", False))
        return run_scenario(scenario_id, trace=trace)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/iz1/run-all")
def iz1_run_all(payload: dict[str, Any] | None = Body(default=None)) -> dict[str, Any]:
    trace = bool((payload or {}).get("trace", False))
    return run_all_scenarios(trace=trace)


@app.get("/api/clips/diagnostics")
def clips_diagnostics() -> dict[str, Any]:
    return probe_clips()


@app.get("/api/iz1/logs")
def iz1_logs() -> dict[str, Any]:
    return list_run_logs()


@app.get("/api/iz1/logs/{name}")
def iz1_log(name: str) -> dict[str, Any]:
    try:
        return read_run_log(name)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/iz1/text/{kind}/{scenario_id}")
def iz1_text(kind: str, scenario_id: int) -> PlainTextResponse:
    scenario = next((item for item in SCENARIOS if item["id"] == scenario_id), None)
    if scenario is None:
        raise HTTPException(status_code=404, detail="Сценарий не найден")
    if kind == "scenario":
        path = IZ1_DIR / scenario["scenario_file"]
    elif kind == "control":
        path = IZ1_DIR / scenario["control_file"]
    elif kind == "run":
        path = IZ1_DIR / scenario["run_file"]
    else:
        raise HTTPException(status_code=400, detail="Неизвестный тип текста")
    return PlainTextResponse(read_text(path))


@app.get("/api/iz1/knowledge/{name}")
def iz1_knowledge(name: str) -> dict[str, Any]:
    allowed = {
        "rules": IZ1_DIR / "rules_catalog.md",
        "field": IZ1_DIR / "knowledge_field.md",
        "readme": IZ1_DIR / "README_запуск.txt",
    }
    path = allowed.get(name)
    if path is None:
        raise HTTPException(status_code=404, detail="Материал не найден")
    text = read_text(path)
    html = markdown_to_html(text) if path.suffix.lower() == ".md" else f"<pre>{text}</pre>"
    return {"name": name, "path": str(path), "text": text, "html": html, "meta": file_meta(path)}


@app.get("/api/report/{report_id}")
def report(report_id: str) -> dict[str, Any]:
    if report_id == "iz1":
        path = IZ1_REPORT
        title = "Отчёт по ИЗ1"
    elif report_id == "iz2":
        path = IZ2_REPORT
        title = "Отчёт по ИЗ2"
    else:
        raise HTTPException(status_code=404, detail="Отчёт не найден")
    data = convert_docx_to_html(path)
    data["title"] = title
    return data


@app.get("/api/download/report/{report_id}")
def download_report(report_id: str) -> FileResponse:
    if report_id == "iz1":
        path = IZ1_REPORT
    elif report_id == "iz2":
        path = IZ2_REPORT
    else:
        raise HTTPException(status_code=404, detail="Отчёт не найден")
    if not path.exists():
        raise HTTPException(status_code=404, detail="Файл отчёта не найден")
    return FileResponse(path, filename=path.name)


@app.get("/api/asset/{scope}/{filename:path}")
def asset(scope: str, filename: str) -> FileResponse:
    safe_name = unquote(filename)
    base_map = {
        "iz1": IZ1_DIR,
        "iz2": IZ2_DIR,
        "defense": DEFENSE_DIR,
    }
    base = base_map.get(scope)
    if base is None:
        raise HTTPException(status_code=404, detail="Неизвестная область файлов")
    path = (base / safe_name).resolve()
    try:
        path.relative_to(base.resolve())
    except ValueError as exc:
        raise HTTPException(status_code=403, detail="Недопустимый путь") from exc
    if not path.exists() or not path.is_file():
        raise HTTPException(status_code=404, detail="Файл не найден")
    return FileResponse(path)


@app.get("/api/iz2/model")
def iz2_model() -> dict[str, Any]:
    semantic = IZ2_DIR / "semantic_network_edges.md"
    frames = IZ2_DIR / "frames_catalog.md"
    readme = IZ2_DIR / "README_ИЗ2.txt"
    images = [
        {
            "id": "semantic",
            "title": "Семантическая сеть",
            "description": "Понятия предметной области и отношения между ними.",
            "file": "semantic_network_mas.png",
            "exists": (IZ2_DIR / "semantic_network_mas.png").exists(),
        },
        {
            "id": "frames",
            "title": "Фреймовая модель",
            "description": "Прототипы, экземпляры, ситуации и сценарии в виде фреймов.",
            "file": "frames_model_mas.png",
            "exists": (IZ2_DIR / "frames_model_mas.png").exists(),
        },
        {
            "id": "contract",
            "title": "Сценарий Contract Net",
            "description": "Последовательность взаимодействия агентов при распределении задачи.",
            "file": "contract_net_scenario.png",
            "exists": (IZ2_DIR / "contract_net_scenario.png").exists(),
        },
    ]
    semantic_text = read_text(semantic) if semantic.exists() else ""
    frames_text = read_text(frames) if frames.exists() else ""
    readme_text = read_text(readme) if readme.exists() else ""
    return {
        "images": images,
        "semantic": {
            "text": semantic_text,
            "html": markdown_to_html(semantic_text),
            "meta": file_meta(semantic),
        },
        "frames": {
            "text": frames_text,
            "html": markdown_to_html(frames_text),
            "meta": file_meta(frames),
        },
        "readme": {
            "text": readme_text,
            "html": f"<pre>{readme_text}</pre>",
            "meta": file_meta(readme),
        },
        "check": check_iz2_files(),
    }


@app.get("/api/iz2/check")
def check_iz2_files() -> dict[str, Any]:
    required = [
        "semantic_network_mas.png",
        "frames_model_mas.png",
        "contract_net_scenario.png",
        "semantic_network_edges.md",
        "frames_catalog.md",
        "Отчет_ИЗ2_Сидоренко_Многоагентные_системы.docx",
    ]
    items = []
    for name in required:
        path = IZ2_DIR / name
        items.append({"name": name, **file_meta(path)})
    return {
        "ok": all(item["exists"] for item in items),
        "items": items,
    }


@app.get("/api/system/diagnostics")
def system_diagnostics_endpoint() -> dict[str, Any]:
    return system_diagnostics()


@app.get("/api/system/bootstrap-log")
def system_bootstrap_log() -> dict[str, Any]:
    return latest_bootstrap_log()


@app.post("/api/open/{scope}/{target}")
def open_target(scope: str, target: str) -> JSONResponse:
    if scope == "report" and target == "iz1":
        path = IZ1_REPORT
    elif scope == "report" and target == "iz2":
        path = IZ2_REPORT
    elif scope == "folder" and target == "iz1":
        path = IZ1_DIR
    elif scope == "folder" and target == "iz2":
        path = IZ2_DIR
    elif scope == "folder" and target == "root":
        path = ROOT_DIR
    else:
        raise HTTPException(status_code=404, detail="Цель открытия не найдена")
    return JSONResponse(open_in_os(path))
