from __future__ import annotations

import csv
import json
import os
import re
import shutil
import subprocess
import time
from datetime import datetime
from pathlib import Path
from typing import Any

from app.config import IZ1_DIR, IZ1_RUNS_DIR, CLIPS_TOOLS_DIR, SCENARIOS
from .file_service import read_text, file_meta

CLIPS_EXE_NAMES = (
    # Console executables. CLIPSDOS.exe is the usual console runner in the Windows CLIPS distribution.
    "CLIPSDOS.exe",
    "clipsdos.exe",
    "clips.exe",
    "CLIPS.exe",
    "clips64.exe",
    "clips",
    "CLIPS",
)

GUI_EXE_HINTS = ("clipswin", "clipside", "clipside.exe", "ide")


def _candidate_record(path: Path, source: str) -> dict[str, Any]:
    resolved = path.expanduser()
    exists = resolved.exists() and resolved.is_file()
    name_lower = resolved.name.lower()
    return {
        "path": str(resolved),
        "source": source,
        "exists": exists,
        "is_gui_like": any(hint in name_lower for hint in GUI_EXE_HINTS),
        "reason": "найден" if exists else "нет файла",
    }


def _dedupe_candidates(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[str] = set()
    result: list[dict[str, Any]] = []
    for item in items:
        key = item["path"].lower()
        if key in seen:
            continue
        seen.add(key)
        result.append(item)
    return result


def _collect_clips_candidates() -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []

    # 1. Самый стабильный вариант для сдачи: portable CLIPS рядом с проектом.
    for name in CLIPS_EXE_NAMES:
        candidates.append(_candidate_record(CLIPS_TOOLS_DIR / name, "project-tools"))

    # 2. Пользователь может явно указать путь через переменную окружения.
    env_path = os.environ.get("CLIPS_PATH") or os.environ.get("CLIPS_EXE")
    if env_path:
        candidates.append(_candidate_record(Path(env_path), "environment-variable"))

    # 3. PATH: если CLIPS установлен глобально.
    for name in CLIPS_EXE_NAMES:
        found = shutil.which(name)
        if found:
            candidates.append(_candidate_record(Path(found), "PATH"))

    # 4. Типовые папки Windows.
    program_roots = [
        os.environ.get("ProgramFiles"),
        os.environ.get("ProgramFiles(x86)"),
        os.environ.get("LOCALAPPDATA"),
    ]
    typical_subpaths = [
        ("CLIPS", "CLIPSDOS.exe"),
        ("CLIPS", "clipsdos.exe"),
        ("CLIPS", "clips.exe"),
        ("CLIPS 6.4", "CLIPSDOS.exe"),
        ("CLIPS 6.4", "clips.exe"),
        ("CLIPS 6.40", "CLIPSDOS.exe"),
        ("CLIPS 6.40", "clips.exe"),
        ("CLIPS 6.31", "CLIPSDOS.exe"),
        ("CLIPS 6.31", "clips.exe"),
        ("CLIPS", "CLIPS.exe"),
        ("CLIPS", "CLIPSWin.exe"),
    ]
    for root in filter(None, program_roots):
        root_path = Path(str(root))
        for parts in typical_subpaths:
            candidates.append(_candidate_record(root_path.joinpath(*parts), "typical-windows-location"))

    return _dedupe_candidates(candidates)


def find_clips() -> dict[str, Any]:
    """Find the most suitable console CLIPS executable.

    Preference order is intentional: project-local portable CLIPS is safer than a
    random system installation because it is independent from PATH and easier to
    demonstrate during defence.
    """
    candidates = _collect_clips_candidates()
    found = [item for item in candidates if item["exists"]]
    console_like = [item for item in found if not item["is_gui_like"]]
    selected = console_like[0] if console_like else (found[0] if found else None)

    return {
        "found": selected is not None,
        "path": selected["path"] if selected else None,
        "source": selected["source"] if selected else None,
        "is_gui_like": selected["is_gui_like"] if selected else False,
        "candidates": candidates,
        "checked": [item["path"] for item in candidates],
        "message": "CLIPS найден." if selected else "CLIPS не найден. Реальный запуск сценариев будет недоступен.",
    }


def get_scenario(scenario_id: int) -> dict[str, Any]:
    for scenario in SCENARIOS:
        if scenario["id"] == scenario_id:
            return scenario
    raise ValueError(f"Неизвестный сценарий: {scenario_id}")


def build_batch_content(scenario: dict[str, Any], trace: bool = False) -> str:
    lines = [
        ";; Auto-generated batch file for MASArchitectExpert web environment.",
        f";; Scenario: {scenario['id']} / {scenario['slug']}",
        "(clear)",
        '(load "mas_architect_expert.clp")',
        f'(load "{scenario["scenario_file"]}")',
        "(reset)",
    ]
    if trace:
        lines.extend(["(watch rules)", "(watch activations)", "(watch facts)"])
    lines.extend(["(run)"])
    if trace:
        lines.extend(["(unwatch rules)", "(unwatch activations)", "(unwatch facts)"])
    lines.extend(["(print-report)", "(exit)", ""])
    return "\n".join(lines)


def build_cmd_content(clips_path: str, batch_path: Path, cwd: Path) -> str:
    return "\r\n".join(
        [
            "@echo off",
            "chcp 65001 > nul",
            f'cd /d "{cwd}"',
            f'"{clips_path}" -f2 "{batch_path}"',
            "exit /b %ERRORLEVEL%",
            "",
        ]
    )



def _run_clips_attempt(
    *,
    name: str,
    command: list[str],
    cwd: Path,
    timeout: float,
    input_text: str | None = None,
) -> dict[str, Any]:
    """Run one CLIPS execution attempt with a hard timeout."""
    started = time.perf_counter()
    try:
        completed = subprocess.run(
            command,
            cwd=str(cwd),
            input=input_text,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        elapsed_ms = round((time.perf_counter() - started) * 1000, 2)
        return {
            "name": name,
            "command": command,
            "cwd": str(cwd),
            "timeout": False,
            "ok": completed.returncode == 0,
            "returncode": completed.returncode,
            "stdout": completed.stdout or "",
            "stderr": completed.stderr or "",
            "elapsed_ms": elapsed_ms,
        }
    except subprocess.TimeoutExpired as exc:
        elapsed_ms = round((time.perf_counter() - started) * 1000, 2)
        stdout = exc.stdout if isinstance(exc.stdout, str) else ""
        stderr = exc.stderr if isinstance(exc.stderr, str) else ""
        return {
            "name": name,
            "command": command,
            "cwd": str(cwd),
            "timeout": True,
            "ok": False,
            "returncode": None,
            "stdout": stdout,
            "stderr": (stderr + "\n" if stderr else "") + f"CLIPS attempt timed out after {timeout} seconds.",
            "elapsed_ms": elapsed_ms,
        }
    except Exception as exc:
        elapsed_ms = round((time.perf_counter() - started) * 1000, 2)
        return {
            "name": name,
            "command": command,
            "cwd": str(cwd),
            "timeout": False,
            "ok": False,
            "returncode": None,
            "stdout": "",
            "stderr": str(exc),
            "elapsed_ms": elapsed_ms,
        }


def execute_clips_batch(
    *,
    clips_path: str,
    batch_path: Path,
    batch_content: str,
    cwd: Path,
    scenario_id: int | None = None,
    timeout: float = 5.0,
) -> dict[str, Any]:
    """Execute a CLIPS batch by trying several safe strategies.

    The function never waits indefinitely. This prevents the browser from
    hanging when CLIPSDOS.exe exists but does not accept a specific launch mode.
    """
    if scenario_id is None:
        local_batch_path = cwd / "_web_probe_batch.clp"
    else:
        local_batch_path = cwd / f"_web_scenario_{scenario_id}_batch.clp"

    try:
        local_batch_path.write_text(batch_content, encoding="utf-8")
    except Exception:
        local_batch_path = None

    strategies: list[dict[str, Any]] = []
    if local_batch_path is not None:
        strategies.append({
            "name": "f2-local-cwd",
            "command": [clips_path, "-f2", local_batch_path.name],
            "cwd": cwd,
            "input_text": None,
        })

    strategies.append({
        "name": "f2-absolute",
        "command": [clips_path, "-f2", str(batch_path)],
        "cwd": cwd,
        "input_text": None,
    })

    strategies.append({
        "name": "stdin",
        "command": [clips_path],
        "cwd": cwd,
        "input_text": batch_content,
    })

    attempts: list[dict[str, Any]] = []
    for strategy in strategies:
        attempt = _run_clips_attempt(
            name=strategy["name"],
            command=strategy["command"],
            cwd=strategy["cwd"],
            input_text=strategy["input_text"],
            timeout=timeout,
        )
        attempts.append(attempt)
        stdout = attempt.get("stdout") or ""
        stderr = attempt.get("stderr") or ""
        produced_output = bool(stdout.strip()) or bool(stderr.strip())
        if attempt["ok"] and produced_output:
            return {
                "ok": True,
                "attempt": attempt,
                "attempts": attempts,
                "stdout": stdout,
                "stderr": stderr,
                "returncode": attempt["returncode"],
                "elapsed_ms": sum(float(item.get("elapsed_ms") or 0) for item in attempts),
                "strategy": attempt["name"],
                "local_batch_file": str(local_batch_path) if local_batch_path else None,
            }

    last = attempts[-1] if attempts else {}
    return {
        "ok": False,
        "attempt": last,
        "attempts": attempts,
        "stdout": last.get("stdout") or "",
        "stderr": "\n".join(f"[{item.get('name')}] {item.get('stderr') or 'no stderr'}" for item in attempts),
        "returncode": last.get("returncode"),
        "elapsed_ms": sum(float(item.get("elapsed_ms") or 0) for item in attempts),
        "strategy": last.get("name"),
        "local_batch_file": str(local_batch_path) if local_batch_path else None,
    }



def probe_clips() -> dict[str, Any]:
    """Try to execute CLIPS with a minimal batch file and collect diagnostics."""
    clips_info = find_clips()
    IZ1_RUNS_DIR.mkdir(parents=True, exist_ok=True)

    if not clips_info["found"]:
        return {
            "ok": False,
            "clips": clips_info,
            "mode": "not-found",
            "message": "CLIPS не найден. Положите clips.exe в tools/clips или добавьте его в PATH.",
            "stdout": "",
            "stderr": "",
            "returncode": None,
            "command": None,
        }

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    probe_path = IZ1_RUNS_DIR / f"clips_probe_{timestamp}.clp"
    probe_content = '(printout t "CLIPS_PROBE_OK" crlf)\n(exit)\n'
    probe_path.write_text(probe_content, encoding="utf-8")

    execution = execute_clips_batch(
        clips_path=str(clips_info["path"]),
        batch_path=probe_path,
        batch_content=probe_content,
        cwd=IZ1_DIR,
        scenario_id=None,
        timeout=4.0,
    )
    stdout = execution["stdout"]
    stderr = execution["stderr"]
    ok = execution["ok"] and "CLIPS_PROBE_OK" in stdout
    return {
        "ok": ok,
        "clips": clips_info,
        "mode": "probe-run" if ok else "probe-error",
        "message": "Пробный запуск CLIPS успешен." if ok else "CLIPS найден, но пробный запуск не дал ожидаемый результат или был остановлен по timeout.",
        "stdout": stdout,
        "stderr": stderr,
        "returncode": execution["returncode"],
        "elapsed_ms": execution["elapsed_ms"],
        "command": execution.get("attempt", {}).get("command"),
        "strategy": execution.get("strategy"),
        "attempts": execution.get("attempts", []),
        "probe_file": str(probe_path),
        "local_batch_file": execution.get("local_batch_file"),
    }


def run_scenario(scenario_id: int, trace: bool = False) -> dict[str, Any]:
    """Run a CLIPS scenario and return a defence-friendly structured result.

    If CLIPS is absent, the method does not fake a real execution. It returns the
    control output and marks the mode as control-output, so the interface remains
    useful but transparent.
    """
    scenario = get_scenario(scenario_id)
    clips_info = find_clips()
    control_path = IZ1_DIR / scenario["control_file"]
    scenario_path = IZ1_DIR / scenario["scenario_file"]
    run_path = IZ1_DIR / scenario["run_file"]
    control_text = read_text(control_path) if control_path.exists() else ""
    scenario_source = read_text(scenario_path) if scenario_path.exists() else ""

    if not clips_info["found"]:
        result = _base_result(
            ok=False,
            mode="control-output",
            scenario=scenario,
            stdout=control_text,
            stderr="",
            returncode=None,
            clips_info=clips_info,
            control_text=control_text,
            scenario_source=scenario_source,
            run_script=read_text(run_path) if run_path.exists() else build_batch_content(scenario, trace=trace),
            message="CLIPS не найден. Показан контрольный вывод из комплекта; реальный запуск не выполнялся.",
            execution=None,
        )
        return result

    IZ1_RUNS_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    suffix = "trace" if trace else "run"
    batch_path = IZ1_RUNS_DIR / f"scenario_{scenario_id}_{suffix}_{timestamp}.clp"
    cmd_path = IZ1_RUNS_DIR / f"scenario_{scenario_id}_{suffix}_{timestamp}.cmd"
    log_path = IZ1_RUNS_DIR / f"scenario_{scenario_id}_{suffix}_{timestamp}.log"
    json_path = IZ1_RUNS_DIR / f"scenario_{scenario_id}_{suffix}_{timestamp}.json"
    batch_content = build_batch_content(scenario, trace=trace)
    batch_path.write_text(batch_content, encoding="utf-8")
    cmd_path.write_text(build_cmd_content(str(clips_info["path"]), batch_path, IZ1_DIR), encoding="utf-8")

    execution_result = execute_clips_batch(
        clips_path=str(clips_info["path"]),
        batch_path=batch_path,
        batch_content=batch_content,
        cwd=IZ1_DIR,
        scenario_id=scenario_id,
        timeout=5.0 if not trace else 8.0,
    )

    execution = {
        "command": execution_result.get("attempt", {}).get("command"),
        "cwd": str(IZ1_DIR),
        "batch_file": str(batch_path),
        "local_batch_file": execution_result.get("local_batch_file"),
        "cmd_file": str(cmd_path),
        "log_file": str(log_path),
        "json_file": str(json_path),
        "elapsed_ms": execution_result.get("elapsed_ms"),
        "trace": trace,
        "strategy": execution_result.get("strategy"),
        "attempts": execution_result.get("attempts", []),
    }

    if execution_result["ok"]:
        result = _base_result(
            ok=True,
            mode="clips-trace-run" if trace else "clips-run",
            scenario=scenario,
            stdout=execution_result["stdout"],
            stderr=execution_result["stderr"],
            returncode=execution_result["returncode"],
            clips_info=clips_info,
            control_text=control_text,
            scenario_source=scenario_source,
            run_script=batch_content,
            message=f"Сценарий выполнен через CLIPS. Стратегия запуска: {execution_result.get('strategy')}.",
            execution=execution,
        )
    else:
        result = _base_result(
            ok=False,
            mode="error-control-output",
            scenario=scenario,
            stdout=control_text,
            stderr=execution_result["stderr"],
            returncode=execution_result["returncode"],
            clips_info=clips_info,
            control_text=control_text,
            scenario_source=scenario_source,
            run_script=batch_content,
            message="CLIPS найден, но реальный запуск не дал результата или был остановлен по timeout. Показан контрольный вывод.",
            execution=execution,
        )

    _write_log(log_path, result)
    json_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


def run_all_scenarios(trace: bool = False) -> dict[str, Any]:
    started = time.perf_counter()
    items = [run_scenario(scenario["id"], trace=trace) for scenario in SCENARIOS]
    elapsed_ms = round((time.perf_counter() - started) * 1000, 2)
    aggregate = build_aggregate_report(items, elapsed_ms=elapsed_ms)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    IZ1_RUNS_DIR.mkdir(parents=True, exist_ok=True)
    json_path = IZ1_RUNS_DIR / f"run_all_{timestamp}.json"
    csv_path = IZ1_RUNS_DIR / f"run_all_{timestamp}.csv"
    md_path = IZ1_RUNS_DIR / f"run_all_{timestamp}.md"
    payload = {"items": items, "aggregate": aggregate, "files": {"json": str(json_path), "csv": str(csv_path), "markdown": str(md_path)}}
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    _write_run_all_csv(csv_path, items)
    _write_run_all_markdown(md_path, items, aggregate)
    payload["files"] = {"json": str(json_path), "csv": str(csv_path), "markdown": str(md_path)}
    return payload


def build_aggregate_report(items: list[dict[str, Any]], elapsed_ms: float) -> dict[str, Any]:
    total = len(items)
    real = sum(1 for item in items if item["mode"].startswith("clips"))
    controls = sum(1 for item in items if item["mode"] == "control-output")
    errors = sum(1 for item in items if item["mode"].startswith("error"))
    matches = sum(1 for item in items if item.get("comparison", {}).get("match"))
    avg_ratio = round(sum(float(item.get("comparison", {}).get("ratio") or 0) for item in items) / max(total, 1), 3)
    return {
        "total": total,
        "real_runs": real,
        "control_outputs": controls,
        "errors": errors,
        "matches": matches,
        "average_match_ratio": avg_ratio,
        "elapsed_ms": elapsed_ms,
        "ok": total > 0 and matches == total and errors == 0,
        "message": f"Выполнено сценариев: {total}. Реальных запусков CLIPS: {real}. Совпадений с эталоном: {matches}/{total}.",
    }


def _write_run_all_csv(path: Path, items: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh, delimiter=";")
        writer.writerow(["id", "scenario", "mode", "ok", "match", "ratio", "architecture", "agent_type", "coordination", "log_file"])
        for item in items:
            summary = item.get("summary") or {}
            comparison = item.get("comparison") or {}
            writer.writerow([
                item["scenario"]["id"],
                item["scenario"]["title"],
                item["mode"],
                item["ok"],
                comparison.get("match"),
                comparison.get("ratio"),
                summary.get("architecture"),
                summary.get("agent_type"),
                summary.get("coordination"),
                (item.get("execution") or {}).get("log_file") or item.get("log_file") or "",
            ])


def _write_run_all_markdown(path: Path, items: list[dict[str, Any]], aggregate: dict[str, Any]) -> None:
    lines = [
        "# Итоговый запуск сценариев ИЗ1",
        "",
        aggregate["message"],
        "",
        "| № | Сценарий | Режим | Совпадение | Архитектура | Тип агентов | Координация |",
        "|---|---|---|---|---|---|---|",
    ]
    for item in items:
        summary = item.get("summary") or {}
        comparison = item.get("comparison") or {}
        lines.append(
            f"| {item['scenario']['id']} | {item['scenario']['title']} | {item['mode']} | "
            f"{comparison.get('message', '—')} | {summary.get('architecture') or '—'} | "
            f"{summary.get('agent_type') or '—'} | {summary.get('coordination') or '—'} |"
        )
    path.write_text("\n".join(lines), encoding="utf-8")


def _base_result(
    *,
    ok: bool,
    mode: str,
    scenario: dict[str, Any],
    stdout: str,
    stderr: str,
    returncode: int | None,
    clips_info: dict[str, Any],
    control_text: str,
    scenario_source: str,
    run_script: str,
    message: str,
    execution: dict[str, Any] | None,
) -> dict[str, Any]:
    comparison = compare_with_control(stdout, control_text)
    summary = parse_summary(stdout)
    sections = parse_report_sections(stdout)
    result = {
        "ok": ok,
        "mode": mode,
        "scenario": scenario,
        "stdout": stdout,
        "stderr": stderr,
        "returncode": returncode,
        "clips": clips_info,
        "log_file": (execution or {}).get("log_file"),
        "comparison": comparison,
        "summary": summary,
        "sections": sections,
        "message": message,
        "scenario_source": scenario_source,
        "run_script": run_script,
        "control_output": control_text,
        "execution": execution,
        "files": {
            "scenario": str(IZ1_DIR / scenario["scenario_file"]),
            "control": str(IZ1_DIR / scenario["control_file"]),
            "run_commands": str(IZ1_DIR / scenario["run_file"]),
        },
    }
    return result


def _write_log(path: Path, result: dict[str, Any]) -> None:
    execution = result.get("execution") or {}
    lines = [
        "MASArchitectExpert web run log",
        "=" * 72,
        f"Scenario: {result['scenario']['id']} / {result['scenario']['title']}",
        f"Mode: {result['mode']}",
        f"OK: {result['ok']}",
        f"Return code: {result['returncode']}",
        f"Elapsed ms: {execution.get('elapsed_ms')}",
        f"Command: {execution.get('command')}",
        f"CWD: {execution.get('cwd')}",
        f"Batch file: {execution.get('batch_file')}",
        f"Comparison: {result['comparison'].get('message')}",
        "",
        "SUMMARY",
        "-" * 72,
        json.dumps(result.get("summary"), ensure_ascii=False, indent=2),
        "",
        "STDOUT",
        "-" * 72,
        result.get("stdout") or "",
        "",
        "STDERR",
        "-" * 72,
        result.get("stderr") or "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def compare_with_control(actual: str, control: str) -> dict[str, Any]:
    actual_norm = normalize_output(actual)
    control_norm = normalize_output(control)
    if not control_norm:
        return {
            "available": False,
            "match": False,
            "ratio": 0.0,
            "message": "Контрольный вывод отсутствует.",
            "missing_lines": [],
            "extra_lines": [],
        }
    if actual_norm == control_norm:
        return {
            "available": True,
            "match": True,
            "ratio": 1.0,
            "message": "Вывод совпадает с контрольным после нормализации служебных строк и пробелов.",
            "missing_lines": [],
            "extra_lines": [],
        }

    actual_lines = actual_norm.splitlines()
    control_lines = control_norm.splitlines()
    actual_set = set(actual_lines)
    control_set = set(control_lines)
    common = len(actual_set & control_set)
    total = max(len(control_set), 1)
    ratio = common / total
    missing = [line for line in control_lines if line not in actual_set][:20]
    extra = [line for line in actual_lines if line not in control_set][:20]
    return {
        "available": True,
        "match": ratio >= 0.85,
        "ratio": round(ratio, 3),
        "message": f"Совпадение строк с контрольным выводом: {round(ratio * 100, 1)}%.",
        "missing_lines": missing,
        "extra_lines": extra,
    }


def normalize_output(text: str) -> str:
    service_prefixes = (
        "CLIPS>",
        "CLIPS ",
        "Copyright",
        "Loading",
        "Defining",
        "TRUE",
        "FALSE",
    )
    lines: list[str] = []
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        cleaned = re.sub(r"\s+", " ", line).strip()
        if not cleaned:
            continue
        if any(cleaned.startswith(prefix) for prefix in service_prefixes):
            continue
        if cleaned in ("*", "**"):
            continue
        lines.append(cleaned)
    return "\n".join(lines)


def parse_report_sections(output: str) -> dict[str, Any]:
    section_titles = {
        "INPUT PROBLEM": "problem",
        "SCORE TABLE": "score_table",
        "FINAL DECISION": "final_decision",
        "RECOMMENDATIONS": "recommendations",
        "RISKS": "risks",
        "EXPLANATIONS": "explanations",
    }
    sections: dict[str, list[str]] = {value: [] for value in section_titles.values()}
    current: str | None = None
    for raw_line in output.splitlines():
        line = raw_line.strip()
        if not line or set(line) == {"-"}:
            continue
        if line in section_titles:
            current = section_titles[line]
            continue
        if current:
            sections[current].append(line)

    return {
        "problem": parse_key_value_lines(sections["problem"]),
        "score_table": parse_score_table(sections["score_table"]),
        "final_decision": parse_key_value_lines(sections["final_decision"]),
        "recommendations": parse_bracket_lines(sections["recommendations"]),
        "risks": parse_bracket_lines(sections["risks"]),
        "explanations": [line[2:] if line.startswith("- ") else line for line in sections["explanations"]],
        "raw": sections,
    }


def parse_key_value_lines(lines: list[str]) -> dict[str, str]:
    result: dict[str, str] = {}
    for line in lines:
        if ":" in line:
            key, value = line.split(":", 1)
            result[key.strip()] = value.strip()
    return result


def parse_score_table(lines: list[str]) -> dict[str, Any]:
    result: dict[str, dict[str, int]] = {}
    current_group: str | None = None
    for line in lines:
        if line.endswith("scores:"):
            current_group = line.replace(" scores:", "").strip().lower().replace(" ", "_")
            result[current_group] = {}
            continue
        if current_group and ":" in line:
            key, value = line.split(":", 1)
            try:
                result[current_group][key.strip()] = int(value.strip())
            except ValueError:
                result[current_group][key.strip()] = 0
    return result


def parse_bracket_lines(lines: list[str]) -> list[dict[str, str]]:
    parsed: list[dict[str, str]] = []
    for line in lines:
        match = re.match(r"^\[(?P<tag>[^\]]+)\]\s*(?P<body>.*)$", line)
        if match:
            body = match.group("body")
            value = body
            reason = ""
            if " - " in body:
                value, reason = body.split(" - ", 1)
            parsed.append({"tag": match.group("tag"), "value": value.strip(), "reason": reason.strip(), "text": line})
        elif line:
            parsed.append({"tag": "", "value": line, "reason": "", "text": line})
    return parsed


def parse_summary(output: str) -> dict[str, Any]:
    """Extract final recommendations and counts from CLIPS report text."""
    sections = parse_report_sections(output)
    final = sections.get("final_decision") or {}
    recommendations = sections.get("recommendations") or []
    risks = sections.get("risks") or []
    explanations = sections.get("explanations") or []
    return {
        "architecture": final.get("Recommended architecture"),
        "agent_type": final.get("Recommended agent type"),
        "coordination": final.get("Recommended coordination"),
        "recommendations": recommendations,
        "risks": risks,
        "explanations": explanations,
        "recommendation_count": len(recommendations),
        "risk_count": len(risks),
        "explanation_count": len(explanations),
    }


def list_run_logs() -> dict[str, Any]:
    IZ1_RUNS_DIR.mkdir(parents=True, exist_ok=True)
    files = []
    for path in sorted(IZ1_RUNS_DIR.glob("*"), key=lambda p: p.stat().st_mtime, reverse=True):
        if path.is_file() and path.suffix.lower() in {".log", ".json", ".csv", ".md", ".clp", ".cmd"}:
            files.append({"name": path.name, "suffix": path.suffix.lower(), **file_meta(path)})
    return {"items": files, "dir": str(IZ1_RUNS_DIR)}


def read_run_log(name: str) -> dict[str, Any]:
    path = (IZ1_RUNS_DIR / name).resolve()
    try:
        path.relative_to(IZ1_RUNS_DIR.resolve())
    except ValueError as exc:
        raise FileNotFoundError("Недопустимый путь") from exc
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(str(path))
    return {"name": path.name, "text": read_text(path), "meta": file_meta(path)}
