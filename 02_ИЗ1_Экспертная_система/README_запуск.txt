Индивидуальное задание №1 — MASArchitectExpert
================================================

Тема: Многоагентные системы
Исполнитель: Сидоренко М. В.
Дисциплина: Интеллектуальные информационные системы и технологии
Преподаватель: Лапина О. Н.

Состав папки
------------

02_ИЗ1_Экспертная_система/
├── mas_architect_expert.clp
├── scenario_1_warehouse.clp
├── scenario_2_sensor_monitoring.clp
├── scenario_3_team_task_distribution.clp
├── scenario_4_trading_platform.clp
├── run_scenario_1_warehouse.txt
├── run_scenario_2_sensor_monitoring.txt
├── run_scenario_3_team_task_distribution.txt
├── run_scenario_4_trading_platform.txt
├── control_run_scenario_1_warehouse.txt
├── control_run_scenario_2_sensor_monitoring.txt
├── control_run_scenario_3_team_task_distribution.txt
├── control_run_scenario_4_trading_platform.txt
├── rules_catalog.md
├── knowledge_field.md
└── README_запуск.txt

Назначение экспертной системы
-----------------------------

MASArchitectExpert выбирает архитектуру многоагентной системы по характеристикам задачи.
Система анализирует:

- тип среды;
- количество агентов;
- способ координации;
- тип целей;
- интенсивность коммуникации;
- наличие конфликта за ресурсы;
- требования реального времени;
- отказоустойчивость;
- необходимость обучения;
- степень контроля человеком;
- необходимость планирования;
- интенсивность распределения задач.

На выходе формируются:

- рекомендуемая архитектура;
- рекомендуемый тип агентов;
- рекомендуемый механизм координации;
- протокол коммуникации;
- риски;
- рекомендации по снижению рисков;
- пояснения вывода.

Важно про кириллицу
-------------------

CLIPS IDE на Windows иногда некорректно обрабатывает кириллицу в путях и внутри .clp-файлов.
Поэтому программные файлы написаны ASCII-совместимо: имена фактов, правил, функций и строки вывода — на английском.
Русское описание вынесено в README, rules_catalog.md и knowledge_field.md.

Рекомендуемая папка для запуска
-------------------------------

Скопируйте файлы из этой папки в путь без кириллицы и пробелов, например:

C:\CLIPS_IZ1_MAS
Базовый запуск сценария
-----------------------

1. Открыть CLIPS IDE.
2. Выполнить команды для нужного сценария.

Сценарий 1 — роботизированный склад:

(clear)
(load "C:\CLIPS_IZ1_MAS\mas_architect_expert.clp")
(load "C:\CLIPS_IZ1_MAS\scenario_1_warehouse.clp")
(reset)
(run)
(print-report)

Сценарий 2 — мониторинг датчиков:

(clear)
(load "C:\CLIPS_IZ1_MAS\mas_architect_expert.clp")
(load "C:\CLIPS_IZ1_MAS\scenario_2_sensor_monitoring.clp")
(reset)
(run)
(print-report)

Сценарий 3 — распределение задач между программными агентами:

(clear)
(load "C:\CLIPS_IZ1_MAS\mas_architect_expert.clp")
(load "C:\CLIPS_IZ1_MAS\scenario_3_team_task_distribution.clp")
(reset)
(run)
(print-report)

Сценарий 4 — торговая площадка:

(clear)
(load "C:\CLIPS_IZ1_MAS\mas_architect_expert.clp")
(load "C:\CLIPS_IZ1_MAS\scenario_4_trading_platform.clp")
(reset)
(run)
(print-report)

Также в папке есть файлы run_scenario_*.txt. Их можно открыть и скопировать команды в CLIPS.

Контрольные результаты
----------------------

Файлы control_run_scenario_*.txt содержат эталонные ожидаемые выводы экспертной системы для каждого сценария.

Кратко по сценариям
-------------------

1. Роботизированный склад:
   - архитектура: decentralized;
   - тип агентов: hybrid;
   - координация: contract-net;
   - риски: communication-overload, resource-deadlock.

2. Мониторинг датчиков:
   - архитектура: decentralized;
   - тип агентов: reactive;
   - координация: cooperative / blackboard;
   - риск: communication-overload.

3. Распределение задач между программными агентами:
   - архитектура: hybrid;
   - тип агентов: intelligent;
   - координация: contract-net.

4. Торговая площадка:
   - архитектура: decentralized;
   - тип агентов: adaptive;
   - координация: auction;
   - риски: resource-deadlock, conflict-behaviour.

Примечание по первой итерации
-----------------------------

В данной итерации подготовлена исполняемая часть ИЗ1: CLIPS-код, сценарии, команды запуска, каталог правил, поле знаний и контрольные выводы. Отчёт DOCX, диаграммы и материалы защиты будут собираться на следующих итерациях.
