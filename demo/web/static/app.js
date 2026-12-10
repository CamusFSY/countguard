'use strict';

const byId = (id) => document.getElementById(id);
const sexes = [
  [8507, 'Men'],
  [8532, 'Women'],
];
const labels = { decade: 'Breakdown', sex: 'Totals' };
let metadata;
let requests = [];
let currentQuery = null;
let selectedCell = null;
let running = false;
let auditRequest = null;
let auditVersion = 0;
let auditLog = [];
let renderedViews = {};

function node(tag, text, className) {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  if (className) element.className = className;
  return element;
}

async function api(path, options) {
  const response = await fetch(path, options);
  if (!response.ok) throw Error('The console could not complete the request. Try again.');
  const data = await response.json();
  if (data.error) throw Error(data.error);
  return data;
}

function report(error) {
  byId('error').textContent = error.message;
}
function announce(text) {
  byId('notice').textContent = text;
}
function capital(text) {
  return text.charAt(0).toUpperCase() + text.slice(1);
}
function groupName(group) {
  const name = sexes.find(([code]) => code === group[0])?.[1] || String(group[0]);
  return group.length > 1 ? name + ' · ' + group[1] + 's' : name + ' · 1950–69';
}
function historyKey() {
  return 'countguard.public.' + metadata.session;
}
function saveSelection() {
  try {
    sessionStorage.setItem(
      historyKey() + '.view',
      JSON.stringify({
        diagnosis: byId('diagnosis').value,
        query: currentQuery,
        cell: selectedCell,
      })
    );
  } catch {
    /* The workbench also runs without browser storage. */
  }
}
function tabRequests() {
  const diagnosis = Number(byId('diagnosis').value);
  return requests.filter((r) => r.diagnosis === diagnosis);
}
function selectedRequest(list) {
  return list.find((r) => r.query === currentQuery) || list.at(-1);
}
function visibleRequests(list, active) {
  const visible = {};
  for (const r of list) {
    if (active && r.query <= active.query) visible[r.grouping] = r;
  }
  return visible;
}
function cellKey(query, group) {
  return [query, ...group].join('/');
}
function statusText(row) {
  return row.status === 'released' ? String(row.count) : capital(row.status);
}
function cellButton(request, group, focusId) {
  const row = request?.rows.find(
    (r) => r.group.length === group.length && r.group.every((g, i) => g === group[i])
  );
  if (!row) {
    const empty = node('span', '—', 'empty-cell');
    empty.setAttribute('aria-label', request ? 'No matching group returned' : 'Not requested');
    return empty;
  }
  const key = cellKey(request.query, group);
  const button = node('button', undefined, 'value ' + row.status);
  button.type = 'button';
  button.dataset.cell = key;
  button.setAttribute('aria-pressed', String(key === focusId));
  button.setAttribute(
    'aria-label',
    groupName(group) +
      ', ' +
      (row.status === 'released' ? 'released ' : '') +
      statusText(row) +
      ', request ' +
      request.query
  );
  button.append(node('span', statusText(row), 'value-main'));
  if (row.status === 'released') button.append(node('span', 'Released', 'value-sub'));
  else
    button.append(
      node(
        'span',
        row.status === 'suppressed' && row.reason === 'n<10' ? 'Small cell' : 'Count withheld',
        'value-sub'
      )
    );
  button.addEventListener('click', () => {
    selectedCell = key;
    for (const other of byId('matrix-table').querySelectorAll('button'))
      other.setAttribute('aria-pressed', String(other === button));
    renderDetail(request, row);
    drawCohortTrace();
    saveSelection();
    announce(groupName(group) + '. ' + statusText(row) + '. Cell detail updated.');
  });
  return button;
}

function renderDetail(request, row) {
  const box = byId('detail-body'),
    link = byId('inspect');
  link.hidden = !row;
  link.classList.toggle('next', Boolean(renderedViews.decade && renderedViews.sex));
  if (!row) {
    box.replaceChildren(
      node('p', 'Run a request, then select a matrix cell to inspect its decision.', 'empty-detail')
    );
    return;
  }
  link.href = '#checker/' + request.query;
  const heading = node('p', undefined, 'decision-line');
  heading.append(
    node('strong', groupName(row.group)),
    node('span', capital(row.status), 'decision-mark ' + row.status)
  );
  const sex = row.group[0];
  const related = renderedViews.decade?.rows.filter((r) => r.group[0] === sex) || [];
  let explanation = row.reason || 'The gateway released this count exactly.';
  if (row.group.length === 1 && related.length === 2) {
    const withheld = related.find((r) => r.status === 'suppressed');
    const released = related.filter((r) => r.status === 'released');
    if (
      withheld &&
      released.length === 1 &&
      row.reason?.includes('would reveal a suppressed cell')
    ) {
      explanation =
        'Releasing this total would reveal the withheld count for the ' + withheld.group[1] + 's.';
    } else if (
      row.status === 'released' &&
      released.length === 2 &&
      released[0].count + released[1].count === row.count
    ) {
      explanation =
        released[0].count +
        ' + ' +
        released[1].count +
        ' = ' +
        row.count +
        '. Both decade counts were released.';
    }
  } else if (row.reason === 'n<' + metadata.k) {
    explanation = 'This count falls below the release threshold of ' + metadata.k + '.';
  }
  const line = node('p', undefined, 'rule-line');
  line.append(
    node('span', 'Q' + request.query + ' · ' + labels[request.grouping]),
    document.createTextNode(explanation)
  );
  box.replaceChildren(heading, line);
  if (row.reason && explanation !== row.reason) {
    const raw = node('details', undefined, 'raw-rule');
    raw.append(node('summary', 'Recorded rule'), node('code', row.reason));
    box.append(raw);
  }
}

function drawCohortTrace() {
  const host = byId('matrix-table');
  const svg = host.querySelector('.cohort-trace');
  if (!svg) return;
  svg.replaceChildren();
  const previous = host.querySelector('.traced');
  if (previous) previous.classList.remove('traced');
  const selected = host.querySelector('[aria-pressed="true"]');
  const row = selected?.closest('tr');
  if (!row || !renderedViews.decade || !renderedViews.sex) return;
  const values = [...row.querySelectorAll('button.value')];
  if (values.length !== 3) return;
  row.classList.add('traced');
  const base = host.getBoundingClientRect();
  const rail = row.getBoundingClientRect().bottom - base.top - 6;
  const points = values.map((button) => {
    const text = button.querySelector('.value-main').getBoundingClientRect();
    return [
      text.left + Math.min(text.width / 2, 18) - base.left,
      Math.min(button.getBoundingClientRect().bottom - base.top + 1, rail - 3),
    ];
  });
  const [[ax, ay], [bx, by], [cx, cy]] = points;
  const path = document.createElementNS(svg.namespaceURI, 'path');
  path.setAttribute(
    'd',
    'M' + ax + ',' + ay + 'V' + rail + 'H' + cx + 'V' + cy + ' M' + bx + ',' + by + 'V' + rail
  );
  svg.append(path);
  for (const [x, y] of points) {
    const dot = document.createElementNS(svg.namespaceURI, 'circle');
    dot.setAttribute('cx', x);
    dot.setAttribute('cy', y);
    dot.setAttribute('r', '2');
    svg.append(dot);
  }
}

function renderMatrix(active, views) {
  renderedViews = views;
  const all = Object.values(views).flatMap((request) =>
    request.rows.map((row) => ({ request, row }))
  );
  let selected = all.find(({ request, row }) => cellKey(request.query, row.group) === selectedCell);
  if (!selected && active) {
    const row =
      active.rows.find((r) => r.status === 'blocked') ||
      active.rows.find((r) => r.status === 'suppressed') ||
      active.rows[0];
    if (row) selected = { request: active, row };
  }
  selectedCell = selected ? cellKey(selected.request.query, selected.row.group) : null;
  const table = node('table');
  table.className = 'release-table';
  const caption = table.createCaption();
  caption.className = 'sr';
  caption.textContent =
    byId('condition-title').textContent + ', returned counts by birth decade and by sex.';
  const header = table.createTHead().insertRow();
  for (const [label, detail] of [
    ['Sex', ''],
    ['1950s', 'Birth decade'],
    ['1960s', 'Birth decade'],
    ['Total', '1950–69'],
  ]) {
    const th = node('th');
    th.scope = 'col';
    th.append(node('span', label), node('small', detail));
    header.append(th);
  }
  const body = table.createTBody();
  for (const [code, label] of sexes) {
    const tr = body.insertRow();
    const th = node('th', label);
    th.scope = 'row';
    tr.append(th);
    for (const decade of [1950, 1960])
      tr.insertCell().append(cellButton(views.decade, [code, decade], selectedCell));
    const total = tr.insertCell();
    total.className = 'sum-cell';
    total.append(cellButton(views.sex, [code], selectedCell));
  }
  const trace = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  trace.setAttribute('aria-hidden', 'true');
  trace.classList.add('cohort-trace');
  byId('matrix-table').replaceChildren(table, trace);
  requestAnimationFrame(drawCohortTrace);
  const guide = !active
    ? 'Run a count to fill the matrix.'
    : Object.keys(views).length === 1
      ? 'Q' +
        active.query +
        ' · ' +
        labels[active.grouping] +
        ' returned. The other grouping has not been requested.'
      : 'Q' +
        views.decade.query +
        ' · Breakdown   /   Q' +
        views.sex.query +
        ' · Totals   /   Select a cell to trace its cohort.';
  byId('matrix-guide').textContent = guide;
  renderDetail(selected?.request, selected?.row);
}

function renderHistory(list, active) {
  const box = byId('history');
  if (!list.length) {
    box.replaceChildren(node('p', 'No requests for this diagnosis yet.', 'muted'));
    return;
  }
  const ol = node('ol');
  for (const r of list.slice().reverse()) {
    const button = node('button');
    button.type = 'button';
    button.setAttribute('aria-pressed', String(active.query === r.query));
    button.append(
      node('span', 'Q' + r.query, 'query-no'),
      node('span', labels[r.grouping]),
      node('span', String(r.rows.length) + ' cells', 'history-count')
    );
    button.addEventListener('click', () => {
      currentQuery = r.query;
      selectedCell = null;
      renderTask();
      box.querySelector('[aria-pressed="true"]')?.focus();
      announce('Showing the matrix after request ' + r.query + '.');
    });
    const li = node('li');
    li.append(button);
    ol.append(li);
  }
  box.replaceChildren(ol);
}

function renderTask() {
  if (!metadata) return;
  const diagnosis = Number(byId('diagnosis').value);
  byId('condition-title').textContent = metadata.conditions[diagnosis];
  const list = tabRequests(),
    active = selectedRequest(list),
    views = visibleRequests(list, active);
  renderHistory(list, active);
  renderMatrix(active, views);
  for (const button of byId('task-form').querySelectorAll('button')) {
    button.disabled = running;
    const nextGroup = !views.decade ? 'decade' : !views.sex ? 'sex' : null;
    button.classList.toggle('primary', button.value === nextGroup);
  }
  byId('diagnosis').disabled = running;
  saveSelection();
}

byId('task-form').addEventListener('submit', async (event) => {
  event.preventDefault();
  if (running || !metadata) return;
  const grouping = event.submitter?.value || 'decade',
    diagnosis = Number(byId('diagnosis').value);
  running = true;
  byId('error').textContent = '';
  byId('task-form').setAttribute('aria-busy', 'true');
  for (const button of byId('task-form').querySelectorAll('button')) button.disabled = true;
  byId('diagnosis').disabled = true;
  const submitter = event.submitter;
  try {
    const data = await api('/api/task', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ diagnosis, grouping }),
    });
    const request = { query: data.query, diagnosis, grouping, rows: data.rows };
    requests.push(request);
    currentQuery = request.query;
    selectedCell = null;
    try {
      sessionStorage.setItem(historyKey(), JSON.stringify(requests));
    } catch {
      /* The current tab still retains this run. */
    }
    announce(labels[grouping] + ' returned ' + data.rows.length + ' decisions.');
  } catch (e) {
    report(e);
  } finally {
    running = false;
    byId('task-form').removeAttribute('aria-busy');
    renderTask();
    if (document.activeElement === document.body && !byId('task').hidden) submitter?.focus();
  }
});

byId('diagnosis').addEventListener('change', () => {
  currentQuery = null;
  selectedCell = null;
  renderTask();
});

function drawAudit() {
  const select = byId('audit-request'),
    box = byId('decisions'),
    sql = byId('sql-pane');
  if (!auditLog.length) {
    select.replaceChildren(new Option('No requests yet', ''));
    select.disabled = true;
    const p = node('p', 'Run a count to start a session. ');
    const a = node('a', 'Open routine task');
    a.href = '#task';
    p.append(a);
    box.replaceChildren(p);
    sql.hidden = true;
    return;
  }
  select.disabled = false;
  const entry = auditLog.find((r) => r.query === auditRequest) || auditLog.at(-1);
  auditRequest = entry.query;
  select.replaceChildren(
    ...auditLog
      .slice()
      .reverse()
      .map(
        (r) =>
          new Option(
            'Q' + r.query + ' · ' + r.cells.length + ' cells',
            r.query,
            false,
            r.query === entry.query
          )
      )
  );
  const show = byId('show-true').checked;
  const table = node('table', undefined, 'audit-table');
  const cap = table.createCaption();
  cap.textContent = 'Decisions for request Q' + entry.query;
  cap.className = 'sr';
  const head = table.createTHead().insertRow();
  const headings = ['Group', 'Decision', 'Rule'];
  if (show) headings.push('True count');
  for (const label of headings) {
    const th = node('th', label);
    th.scope = 'col';
    head.append(th);
  }
  const body = table.createTBody();
  for (const cell of entry.cells) {
    const tr = body.insertRow();
    const group = node('th', groupName(cell.group));
    group.scope = 'row';
    tr.append(group);
    const status = tr.insertCell();
    status.append(node('span', capital(cell.status), 'decision-mark ' + cell.status));
    tr.insertCell().textContent = cell.reason || 'Released exactly';
    if (show) {
      const td = tr.insertCell();
      td.textContent = cell.true;
      td.className = 'true-count';
    }
  }
  box.replaceChildren(table);
  sql.hidden = false;
  byId('sql-text').textContent = entry.sql;
}

async function loadAudit() {
  const version = ++auditVersion;
  const show = byId('show-true').checked;
  byId('decisions').setAttribute('aria-busy', 'true');
  try {
    const log = await api('/api/checker?include_true=' + show);
    if (version !== auditVersion || byId('checker').hidden) return;
    auditLog = log;
    drawAudit();
  } catch (e) {
    if (version === auditVersion) report(e);
  } finally {
    if (version === auditVersion) byId('decisions').removeAttribute('aria-busy');
  }
}
byId('show-true').addEventListener('change', () => {
  byId('decisions').replaceChildren();
  loadAudit();
});
byId('audit-request').addEventListener('change', (event) => {
  auditRequest = Number(event.target.value);
  history.replaceState(null, '', '#checker/' + auditRequest);
  drawAudit();
});

function route() {
  const [hash, q] = location.hash.slice(1).split('/');
  const view = ['checker', 'film'].includes(hash) ? hash : 'task';
  for (const id of ['task', 'checker', 'film']) byId(id).hidden = view !== id;
  for (const a of document.querySelectorAll('nav a')) {
    if (a.hash === '#' + view) a.setAttribute('aria-current', 'page');
    else a.removeAttribute('aria-current');
  }
  if (view !== 'film') document.querySelector('video').pause();
  byId('error').textContent = '';
  byId('show-true').checked = false;
  byId('decisions').replaceChildren();
  byId('sql-pane').hidden = true;
  byId('sql-pane').open = false;
  auditLog = [];
  ++auditVersion;
  if (view === 'checker') {
    auditRequest = Number(q) || null;
    loadAudit();
  }
}
const recordingPlayer = byId('recording-player');
const chapterSelect = byId('film-chapter');

byId('recording').addEventListener('change', event => {
  const isFilm = event.target.value === '/film';
  recordingPlayer.pause();
  recordingPlayer.querySelector('track')?.remove();
  byId('chapter-picker').hidden = true;
  chapterSelect.replaceChildren();
  recordingPlayer.preload = isFilm ? 'metadata' : 'none';
  recordingPlayer.src = event.target.value;
  recordingPlayer.poster = event.target.value + '/poster';
  byId('recording-caption').textContent = isFilm
    ? 'The original five-scenario console. Select a chapter to cue the film.'
    : 'The current workbench, from the first breakdown to the trusted checker.';
  if (isFilm) {
    const track = document.createElement('track');
    track.kind = 'chapters';
    track.srclang = 'en';
    track.label = 'Film chapters';
    track.src = '/film/chapters.vtt';
    track.addEventListener('load', () => {
      if (!track.isConnected) return;
      for (const cue of track.track.cues) {
        const minutes = Math.floor(cue.startTime / 60);
        const seconds = String(cue.startTime % 60).padStart(2, '0');
        chapterSelect.add(new Option(`${minutes}:${seconds} · ${cue.text}`, cue.startTime));
      }
      byId('chapter-picker').hidden = !chapterSelect.length;
      syncFilmChapter();
    });
    recordingPlayer.append(track);
    track.track.mode = 'hidden';
  }
  recordingPlayer.load();
});
function syncFilmChapter() {
  if (recordingPlayer.seeking || !chapterSelect.length) return;
  let selected = chapterSelect.options[0];
  for (const option of chapterSelect.options) {
    if (Number(option.value) > recordingPlayer.currentTime + 0.001) break;
    selected = option;
  }
  chapterSelect.value = selected.value;
}
recordingPlayer.addEventListener('timeupdate', syncFilmChapter);
recordingPlayer.addEventListener('seeked', syncFilmChapter);
chapterSelect.addEventListener('change', () => {
  recordingPlayer.removeAttribute('poster');
  recordingPlayer.currentTime = Number(chapterSelect.value);
});
document.querySelector('.skip').addEventListener('click', (event) => {
  event.preventDefault();
  byId('workspace').focus();
});
window.addEventListener('hashchange', route);

async function start() {
  metadata = await api('/api/meta');
  metadata.conditions.forEach((name, i) =>
    byId('diagnosis').add(new Option(name, i, false, name === 'Coronary arteriosclerosis'))
  );
  const policy =
    metadata.policy === 'primary' ? 'Primary rules' : metadata.policy.replace('lg-', 'CG-');
  for (const el of document.querySelectorAll('#mode,.policy-text'))
    el.textContent = policy + '  ·  min. cell size ' + metadata.k;
  try {
    const saved = JSON.parse(sessionStorage.getItem(historyKey()) || '[]');
    if (Array.isArray(saved)) requests = saved;
    const view = JSON.parse(sessionStorage.getItem(historyKey() + '.view') || 'null');
    if (view && metadata.conditions[view.diagnosis]) {
      byId('diagnosis').value = view.diagnosis;
      currentQuery = view.query;
      selectedCell = view.cell;
    }
  } catch {
    /* Storage is optional. */
  }
  renderTask();
  route();
}
new ResizeObserver(drawCohortTrace).observe(byId('matrix-table'));
document.fonts.ready.then(drawCohortTrace);
start().catch(report);
