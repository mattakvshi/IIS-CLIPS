from __future__ import annotations

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
IZ1_DIR = ROOT_DIR / "02_ИЗ1_Экспертная_система"
IZ2_DIR = ROOT_DIR / "03_ИЗ2_Семантическая_сеть_и_фреймы"
DEFENSE_DIR = ROOT_DIR / "06_Материалы_для_защиты"
RESULTS_DIR = ROOT_DIR / "results"
IZ1_RUNS_DIR = RESULTS_DIR / "iz1_runs"
TOOLS_DIR = ROOT_DIR / "tools"
CLIPS_TOOLS_DIR = TOOLS_DIR / "clips"

IZ1_REPORT = IZ1_DIR / "Отчет_ИЗ1_Сидоренко_Многоагентные_системы.docx"
IZ2_REPORT = IZ2_DIR / "Отчет_ИЗ2_Сидоренко_Многоагентные_системы.docx"

SCENARIOS = [
    {
        "id": 1,
        "slug": "warehouse",
        "title": "Роботизированный склад",
        "subtitle": "Много агентов, динамическая среда, высокая координация и конфликт ресурсов.",
        "scenario_file": "scenario_1_warehouse.clp",
        "run_file": "run_scenario_1_warehouse.txt",
        "control_file": "control_run_scenario_1_warehouse.txt",
        "accent": "mint",
    },
    {
        "id": 2,
        "slug": "sensor_monitoring",
        "title": "Мониторинг датчиков",
        "subtitle": "Распределённое наблюдение, отказоустойчивость, поток сообщений от множества источников.",
        "scenario_file": "scenario_2_sensor_monitoring.clp",
        "run_file": "run_scenario_2_sensor_monitoring.txt",
        "control_file": "control_run_scenario_2_sensor_monitoring.txt",
        "accent": "cyan",
    },
    {
        "id": 3,
        "slug": "task_distribution",
        "title": "Распределение задач",
        "subtitle": "Командная работа программных агентов, планирование и выбор механизма координации.",
        "scenario_file": "scenario_3_team_task_distribution.clp",
        "run_file": "run_scenario_3_team_task_distribution.txt",
        "control_file": "control_run_scenario_3_team_task_distribution.txt",
        "accent": "violet",
    },
    {
        "id": 4,
        "slug": "trading_platform",
        "title": "Торговая площадка",
        "subtitle": "Агенты с индивидуальными целями, переговоры, конкуренция и протоколы обмена.",
        "scenario_file": "scenario_4_trading_platform.clp",
        "run_file": "run_scenario_4_trading_platform.txt",
        "control_file": "control_run_scenario_4_trading_platform.txt",
        "accent": "amber",
    },
]
