const state = {
  status: null,
  diagnostics: null,
  scenarios: [],
  iz2: null,
  reports: {},
  activeScenarioId: null,
  lastRunAll: null,
};

const $ = (s, root=document) => root.querySelector(s);
const $$ = (s, root=document) => [...root.querySelectorAll(s)];

function escapeHtml(value='') {
  return String(value)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

async function api(url, options={}) {
  const init = {headers: {'Content-Type': 'application/json'}, ...options};
  if (init.body && typeof init.body !== 'string') init.body = JSON.stringify(init.body);
  const response = await fetch(url, init);
  const contentType = response.headers.get('content-type') || '';
  const data = contentType.includes('application/json') ? await response.json() : await response.text();
  if (!response.ok) {
    const detail = typeof data === 'string' ? data : (data.detail || JSON.stringify(data));
    throw new Error(detail);
  }
  return data;
}

function setText(id, value) { const el = $(id.startsWith('#') ? id : '#'+id); if (el) el.textContent = value; }
function statusWord(ok, trueText='готово', falseText='ошибка') { return ok ? trueText : falseText; }

function bindMainTabs() {
  $$('[data-main-view]').forEach(btn => btn.addEventListener('click', () => activateMainView(btn.dataset.mainView)));
}
function activateMainView(view) {
  $$('[data-main-view]').forEach(btn => btn.classList.toggle('active', btn.dataset.mainView === view));
  $$('.view').forEach(panel => panel.classList.toggle('active', panel.id === `view-${view}`));
}

function activateSubtab(group, tab) {
  $$(`[data-subtab-group="${group}"]`).forEach(btn => btn.classList.toggle('active', btn.dataset.subtab === tab));
  $$(`[data-subview-group="${group}"]`).forEach(panel => panel.classList.toggle('active', panel.dataset.subview === tab));
}

function bindSubtabs() {
  document.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-subtab-group][data-subtab]');
    if (!btn) return;
    const group = btn.dataset.subtabGroup;
    const tab = btn.dataset.subtab;
    activateSubtab(group, tab);
  });
}

function bindSidebarToggle() {
  const saved = localStorage.getItem('iis-sidebar-collapsed');
  if (saved === '1') document.body.classList.add('sidebar-collapsed');
  $('#sidebarToggleBtn').addEventListener('click', () => {
    document.body.classList.toggle('sidebar-collapsed');
    localStorage.setItem('iis-sidebar-collapsed', document.body.classList.contains('sidebar-collapsed') ? '1' : '0');
  });
}

function bindCommonActions() {
  $('#refreshStatusBtn')?.addEventListener('click', bootstrapData);
  $('#systemDiagBtn')?.addEventListener('click', showDiagnosticsModal);
  $('#launchLogBtn')?.addEventListener('click', showLaunchLog);
  $('#clipsDiagBtn')?.addEventListener('click', probeClips);
  $('#overviewClipsProbeBtn')?.addEventListener('click', probeClips);
  $('#runAllBtn')?.addEventListener('click', runAllScenarios);
  $('#refreshLogsBtn')?.addEventListener('click', loadLogs);
  $$('[data-refresh-report]').forEach(btn => btn.addEventListener('click', () => loadReport(btn.dataset.refreshReport, true)));
  document.addEventListener('click', async (e) => {
    const folderBtn = e.target.closest('[data-open-folder]');
    if (folderBtn) {
      await openTarget('folder', folderBtn.dataset.openFolder);
      return;
    }
    const reportBtn = e.target.closest('[data-open-report]');
    if (reportBtn) {
      await openTarget('report', reportBtn.dataset.openReport);
      return;
    }
    const imageBtn = e.target.closest('[data-open-image]');
    if (imageBtn) {
      openImageModal(imageBtn.dataset.title || 'Схема', imageBtn.dataset.openImage);
      return;
    }
    const closeBtn = e.target.closest('[data-close-modal]');
    if (closeBtn) closeModal();
  });
}

async function openTarget(scope, target) {
  try {
    const result = await api(`/api/open/${scope}/${target}`, {method:'POST'});
    if (!result.ok) alert(result.message || 'Не удалось открыть объект.');
  } catch (err) {
    alert(err.message);
  }
}

function renderStatus(status) {
  state.status = status;
  setText('sidePython', status.python.version);
  setText('headerPython', status.python.version);
  const clipsText = status.clips.found ? 'найден' : 'не найден';
  setText('sideClips', clipsText); setText('headerClips', clipsText);
  setText('sideIz1', status.iz1.scenario_files_ok ? 'готово' : 'ошибка');
  setText('sideIz2', status.iz2.required_files_ok ? 'готово' : 'ошибка');
  setText('overviewClipsState', clipsText);
  setText('overviewIz1State', status.iz1.scenario_files_ok ? 'готово' : 'неполно');
  setText('iz2CheckSummary', status.iz2.required_files_ok ? 'готово' : 'проверить');
  setText('iz2ReportState', status.iz2.report?.exists ? 'есть' : 'нет');
}

function renderDiagnostics(diag) {
  state.diagnostics = diag;
}

async function showDiagnosticsModal() {
  if (!state.diagnostics) state.diagnostics = await api('/api/system/diagnostics');
  const checklist = (state.diagnostics.checklist || []).map(item => `<li><b>${escapeHtml(item.name)}:</b> ${item.ok ? 'готово' : 'проблема'}<br><span class="helper-note">${escapeHtml(item.details || '')}</span></li>`).join('');
  const notes = (state.diagnostics.notes || []).map(n => `<li>${escapeHtml(n)}</li>`).join('');
  openModal('Диагностика запуска', `<div class="viewer rich-view"><h3>Проверки</h3><ul>${checklist}</ul><h3>Подсказки</h3><ul>${notes}</ul></div>`);
}

async function showLaunchLog() {
  const data = await api('/api/system/bootstrap-log');
  openModal('Последний лог запуска', `<pre class="viewer code-view">${escapeHtml(data.text || 'Лог отсутствует.')}</pre>`);
}

async function probeClips() {
  const data = await api('/api/clips/diagnostics');
  const checked = (data.clips?.checked || []).slice(0, 12).map(p => `<li>${escapeHtml(p)}</li>`).join('');
  $('#clipsDiagnosticPanel').innerHTML = `
    <div><b>${escapeHtml(data.message || '')}</b></div>
    <div class="helper-note">Найденный путь: ${escapeHtml(data.clips?.path || 'не найден')}</div>
    <div class="helper-note">Пробный запуск: ${data.ok ? 'успешно' : 'неуспешно'}</div>
    ${data.stdout ? `<pre class="code-view viewer">${escapeHtml(data.stdout)}</pre>` : ''}
    ${checked ? `<details><summary>Проверенные пути</summary><ul>${checked}</ul></details>` : ''}
  `;
  if (data.clips?.found) setText('overviewClipsState', 'найден');
}

function scenarioCardHtml(item) {
  return `
    <div class="scenario-item" data-scenario-id="${item.id}">
      <h4>${item.id}. ${escapeHtml(item.title)}</h4>
      <p>${escapeHtml(item.subtitle)}</p>
      <div class="scenario-actions">
        <button class="primary-btn" data-action="run" data-id="${item.id}">Запустить</button>
        <button class="ghost-btn mini-btn" data-action="trace" data-id="${item.id}">Trace</button>
        <button class="ghost-btn mini-btn" data-action="scenario" data-id="${item.id}">Факты</button>
        <button class="ghost-btn mini-btn" data-action="control" data-id="${item.id}">Эталон</button>
        <button class="ghost-btn mini-btn" data-action="runfile" data-id="${item.id}">Команды</button>
      </div>
    </div>`;
}

async function loadScenarios() {
  const data = await api('/api/iz1/scenarios');
  state.scenarios = data.items || [];
  $('#scenarioList').innerHTML = state.scenarios.map(scenarioCardHtml).join('');
  setText('scenarioCount', `${state.scenarios.length} сценария`);
  setText('overviewScenarioCount', String(state.scenarios.length));
  document.getElementById('scenarioList').onclick = onScenarioAction;
}

async function onScenarioAction(e) {
  const btn = e.target.closest('[data-action]');
  if (!btn) return;
  const id = Number(btn.dataset.id);
  const action = btn.dataset.action;
  if (action === 'run') return runScenario(id, false);
  if (action === 'trace') return runScenario(id, true);
  if (action === 'scenario') return openScenarioText('scenario', id, 'Файл сценария');
  if (action === 'control') return openScenarioText('control', id, 'Контрольный вывод');
  if (action === 'runfile') return openScenarioText('run', id, 'Команды запуска');
}

async function openScenarioText(kind, id, title) {
  const res = await fetch(`/api/iz1/text/${kind}/${id}`);
  const text = await res.text();
  openModal(title, `<pre class="viewer code-view">${escapeHtml(text)}</pre>`);
}

function fillSummary(summary={}, comparison={}) {
  setText('summaryArchitecture', summary.architecture || '—');
  setText('summaryAgentType', summary.agent_type || '—');
  setText('summaryCoordination', summary.coordination || '—');
  setText('summaryCompare', comparison.message || '—');
}

function renderDecision(result) {
  const summary = result.summary || {};
  const recs = (summary.recommendations || []).map(r => `<li><b>${escapeHtml(r.tag || '')}</b> ${escapeHtml(r.value || '')}${r.reason ? ` — ${escapeHtml(r.reason)}` : ''}</li>`).join('');
  const risks = (summary.risks || []).map(r => `<li><b>${escapeHtml(r.tag || '')}</b> ${escapeHtml(r.value || '')}${r.reason ? ` — ${escapeHtml(r.reason)}` : ''}</li>`).join('');
  const expl = (summary.explanations || []).map(r => `<li>${escapeHtml(r)}</li>`).join('');
  $('#structuredOutput').innerHTML = `
    <h3>Итоговое решение</h3>
    <p><b>Архитектура:</b> ${escapeHtml(summary.architecture || '—')}</p>
    <p><b>Тип агентов:</b> ${escapeHtml(summary.agent_type || '—')}</p>
    <p><b>Координация:</b> ${escapeHtml(summary.coordination || '—')}</p>
    <h3>Рекомендации</h3>
    <ul>${recs || '<li>Нет данных</li>'}</ul>
    <h3>Риски</h3>
    <ul>${risks || '<li>Нет данных</li>'}</ul>
    <h3>Пояснения</h3>
    <ul>${expl || '<li>Нет данных</li>'}</ul>`;
}

function renderComparison(result) {
  const comp = result.comparison || {};
  const missing = (comp.missing_lines || []).map(x => `<li>${escapeHtml(x)}</li>`).join('');
  const extra = (comp.extra_lines || []).map(x => `<li>${escapeHtml(x)}</li>`).join('');
  $('#comparisonOutput').innerHTML = `
    <p><b>Сообщение:</b> ${escapeHtml(comp.message || '—')}</p>
    <p><b>Совпадение:</b> ${comp.match ? 'да' : 'нет'}</p>
    <p><b>Коэффициент:</b> ${escapeHtml(String(comp.ratio ?? '—'))}</p>
    <h3>Строки, отсутствующие в фактическом выводе</h3>
    <ul>${missing || '<li>Нет</li>'}</ul>
    <h3>Лишние строки</h3>
    <ul>${extra || '<li>Нет</li>'}</ul>`;
}

function renderFiles(result) {
  const execution = result.execution || {};
  const pairs = [
    ['Рабочая папка', execution.cwd],
    ['Batch .clp', execution.batch_file],
    ['Fallback .cmd', execution.cmd_file],
    ['Лог .log', execution.log_file],
    ['JSON-результат', execution.json_file],
    ['Исходный сценарий', result.files?.scenario],
    ['Контрольный вывод', result.files?.control],
    ['Run-команды', result.files?.run_commands],
  ].filter(([,v]) => v);
  $('#artifactsOutput').innerHTML = `
    <div class="inline-list">
      ${pairs.map(([k,v]) => `<div><b>${escapeHtml(k)}:</b><br>${escapeHtml(v)}</div>`).join('')}
    </div>
    <h3>Сгенерированный batch-файл CLIPS</h3>
    <pre class="viewer code-view">${escapeHtml(result.run_script || '')}</pre>`;
}


function renderRunResult(result) {
  const scenario = result.scenario || {};
  setText('resultTitle', scenario.title ? `Результат: ${scenario.title}` : 'Результат запуска');
  fillSummary(result.summary, result.comparison);
  setText('resultMode', result.mode || '—');
  const serviceInfo = [
    result.message ? `[message] ${result.message}` : '',
    result.execution?.strategy ? `[strategy] ${result.execution.strategy}` : '',
    result.execution?.elapsed_ms ? `[time] ${result.execution.elapsed_ms} ms` : '',
  ].filter(Boolean).join('\n');
  const body = (result.stdout || '') + ((result.stderr) ? `\n\n[stderr]\n${result.stderr}` : '');
  setText('runOutput', `${serviceInfo}${serviceInfo && body ? '\n\n' : ''}${body || 'Вывод отсутствует.'}`);
  renderDecision(result);
  renderComparison(result);
  renderFiles(result);
}

function renderRunAllDetails(payload) {
  const items = payload.items || [];
  const aggr = payload.aggregate || {};
  const rows = items.map((item, idx) => {
    const summary = item.summary || {};
    const comp = item.comparison || {};
    return `
      <tr>
        <td>${idx + 1}</td>
        <td>${escapeHtml(item.scenario?.title || '—')}</td>
        <td>${escapeHtml(item.mode || '—')}</td>
        <td>${escapeHtml(item.execution?.strategy || 'fallback')}</td>
        <td>${escapeHtml(comp.message || '—')}</td>
        <td><button class="mini-btn" data-run-all-result="${idx}">Показать</button></td>
      </tr>`;
  }).join('');

  $('#runAllSummary').innerHTML = `
    <p><b>${escapeHtml(aggr.message || '')}</b></p>
    <p>Среднее совпадение: ${escapeHtml(String(aggr.average_match_ratio ?? '—'))}</p>
    <p>Общее время: ${escapeHtml(String(aggr.elapsed_ms ?? '—'))} мс</p>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>№</th>
            <th>Сценарий</th>
            <th>Режим</th>
            <th>Стратегия</th>
            <th>Сравнение</th>
            <th>Вывод</th>
          </tr>
        </thead>
        <tbody>${rows || '<tr><td colspan="6">Нет данных</td></tr>'}</tbody>
      </table>
    </div>
    <p class="helper-note">Сохранённые файлы: ${escapeHtml(payload.files?.json || '')}; ${escapeHtml(payload.files?.csv || '')}; ${escapeHtml(payload.files?.markdown || '')}</p>`;

  $('#runAllSummary').onclick = (e) => {
    const btn = e.target.closest('[data-run-all-result]');
    if (!btn) return;
    const item = items[Number(btn.dataset.runAllResult)];
    if (!item) return;
    activateSubtab('iz1-run', 'scenarios');
    activateSubtab('iz1-result', 'log');
    renderRunResult(item);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };
}

async function runScenario(id, trace=false) {
  activateMainView('iz1-run');
  activateSubtab('iz1-run', 'scenarios');
  activateSubtab('iz1-result', 'log');
  const scenario = state.scenarios.find(x => x.id === id);
  setText('resultTitle', scenario ? `Результат: ${scenario.title}` : 'Результат запуска');
  setText('resultMode', trace ? 'trace...' : 'запуск...');
  setText('runOutput', 'Выполняется запуск сценария. Если CLIPSDOS.exe зависнет на одном способе запуска, backend автоматически остановит попытку и попробует следующий режим...');
  const result = await api(`/api/iz1/run/${id}`, {method:'POST', body:{trace}});
  state.activeScenarioId = id;
  renderRunResult(result);
  await loadLogs();
}

async function runAllScenarios() {
  const trace = Boolean($('#traceMode').checked);
  activateMainView('iz1-run');
  activateSubtab('iz1-run', 'overview');
  setText('overviewRunAllState', 'выполняется');
  $('#runAllSummary').innerHTML = '<p><b>Выполняю пакетный запуск...</b></p><p class="helper-note">Каждая CLIPS-попытка имеет timeout, поэтому интерфейс больше не должен зависать бесконечно.</p>';

  const payload = await api('/api/iz1/run-all', {method:'POST', body:{trace}});
  state.lastRunAll = payload;
  const aggr = payload.aggregate || {};
  renderRunAllDetails(payload);
  setText('overviewRunAllState', `${aggr.matches || 0}/${aggr.total || 0}`);

  if ((payload.items || []).length) {
    activateSubtab('iz1-run', 'scenarios');
    activateSubtab('iz1-result', 'log');
    renderRunResult(payload.items[0]);
  }

  await loadLogs();
}

async function loadKnowledge() {
  const rules = await api('/api/iz1/knowledge/rules');
  const field = await api('/api/iz1/knowledge/field');
  const readme = await api('/api/iz1/knowledge/readme');
  $('#knowledgeRules').innerHTML = rules.html || `<pre>${escapeHtml(rules.text)}</pre>`;
  $('#knowledgeField').innerHTML = field.html || `<pre>${escapeHtml(field.text)}</pre>`;
  $('#knowledgeReadme').innerHTML = readme.html || `<pre>${escapeHtml(readme.text)}</pre>`;
}

async function loadLogs() {
  const data = await api('/api/iz1/logs');
  const items = data.items || [];
  $('#runHistoryList').innerHTML = items.length ? items.map(item => `
    <div class="log-item" data-log-name="${escapeHtml(item.name)}">
      <b>${escapeHtml(item.name)}</b><br><span class="helper-note">${escapeHtml(item.size_human || '')}</span>
    </div>`).join('') : 'Логи пока не созданы.';
  $('#runHistoryList').onclick = async (e) => {
    const el = e.target.closest('[data-log-name]');
    if (!el) return;
    const name = el.dataset.logName;
    const log = await api(`/api/iz1/logs/${encodeURIComponent(name)}`);
    setText('historyTitle', `Просмотр: ${name}`);
    setText('historyViewer', log.text || 'Файл пуст.');
  };
}

async function loadReport(id, force=false) {
  if (!force && state.reports[id]) return renderReport(id, state.reports[id]);
  const data = await api(`/api/report/${id}`);
  state.reports[id] = data;
  renderReport(id, data);
}
function renderReport(id, data) {
  const htmlEl = id === 'iz1' ? $('#reportIz1Html') : $('#reportIz2Html');
  const metaEl = id === 'iz1' ? $('#reportIz1Meta') : $('#reportIz2Meta');
  htmlEl.innerHTML = data.html || '<div class="card">Не удалось прочитать DOCX.</div>';
  const meta = data.meta || {};
  metaEl.innerHTML = `<p><b>Файл:</b> ${escapeHtml((meta.path || '').split(/[/\\]/).pop() || '—')}</p><p><b>Размер:</b> ${escapeHtml(meta.size_human || '—')}</p><p><b>Путь:</b> ${escapeHtml(meta.path || '—')}</p><p><b>Изменён:</b> ${meta.modified ? new Date(meta.modified * 1000).toLocaleString() : '—'}</p>`;
}

async function loadIz2() {
  const data = await api('/api/iz2/model');
  state.iz2 = data;
  $('#iz2SemanticPanel').innerHTML = data.semantic?.html || '<p>Нет данных.</p>';
  $('#iz2FramesPanel').innerHTML = data.frames?.html || '<p>Нет данных.</p>';
  const check = data.check || {};
  setText('iz2CheckSummary', check.ok ? 'готово' : `${(check.items || []).filter(x => x.exists).length}/${(check.items || []).length}`);
}

function openModal(title, innerHtml) {
  $('#modalTitle').textContent = title;
  $('#modalBody').innerHTML = innerHtml;
  $('#modal').classList.remove('hidden');
}
function openImageModal(title, src) {
  openModal(title, `<img src="${src}" alt="${escapeHtml(title)}">`);
}
function closeModal() { $('#modal').classList.add('hidden'); }

async function bootstrapData() {
  try {
    const [status, diagnostics] = await Promise.all([
      api('/api/status'),
      api('/api/system/diagnostics'),
    ]);
    renderStatus(status);
    renderDiagnostics(diagnostics);
    await Promise.all([loadScenarios(), loadKnowledge(), loadLogs(), loadReport('iz1'), loadReport('iz2'), loadIz2()]);
  } catch (err) {
    alert(`Ошибка загрузки данных: ${err.message}`);
  }
}

function init() {
  bindMainTabs();
  bindSubtabs();
  bindSidebarToggle();
  bindCommonActions();
  bootstrapData();
}

document.addEventListener('DOMContentLoaded', init);
