const find = (id) => document.getElementById(id);
async function api(path, options) {
  const response = await fetch(path, options);
  if (!response.ok) throw Error(`${response.status} ${response.statusText}`);
  return response.json();
}
function table(container, headings, rows) {
  const view = document.createElement('table');
  view.setAttribute('role', 'table');
  const head = view.createTHead().insertRow();
  for (const label of headings) {
    const cell = document.createElement('th'); cell.scope = 'col'; cell.textContent = label; head.append(cell);
  }
  const body = view.createTBody();
  for (const row of rows) {
    const tr = body.insertRow();
    for (const [value, className] of row) {
      const td = tr.insertCell(); td.textContent = value; if (className) td.className = className;
    }
  }
  container.replaceChildren(view);
}
function ruleCell(reason) {
  return [reason || '—', reason ? 'rule-note' : 'no-rule'];
}
function groupLabel(group) {
  const sex = ({8507:'Men',8532:'Women'})[group[0]] || String(group[0]);
  return group.length === 2 ? `${sex}, ${group[1]}s` : sex;
}
async function route() {
  const current = ['checker','film'].includes(location.hash.slice(1)) ? location.hash.slice(1) : 'task';
  for (const id of ['task','checker','film']) find(id).hidden = id !== current;
  for (const link of document.querySelectorAll('nav a')) {
    if (link.hash === `#${current}`) link.setAttribute('aria-current','page'); else link.removeAttribute('aria-current');
  }
  if (current !== 'film') document.querySelector('video').pause();
  if (current === 'checker') {
    const log = await api('/api/checker');
    const rows = log.flatMap(e => e.cells.map(c => [[e.query],[groupLabel(c.group)],[c.true,'private'],[c.status,c.status],ruleCell(c.reason)]));
    if (rows.length) table(find('decisions'), ['Query','Group','True count','Decision','Rule'], rows);
    else find('decisions').textContent = 'Run a routine count to see its decision.';
  }
}
function report(error) { find('error').textContent = error.message; }
find('task-form').onsubmit = async (event) => {
  event.preventDefault(); find('error').textContent = ''; const button = event.target.querySelector('button'); button.disabled = true;
  try {
    const data = await api('/api/task', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({diagnosis:Number(find('diagnosis').value),grouping:find('group').value})});
    if (data.error) throw Error(data.error);
    table(find('result'), ['Group','Count returned','Decision','Rule'], data.rows.map(c => [[groupLabel(c.group)],[c.count ?? '—'],[c.status,c.status],ruleCell(c.reason)]));
  } catch (error) { report(error); } finally { button.disabled = false; }
};
window.addEventListener('hashchange', () => route().catch(report));
async function start() {
  const data = await api('/api/meta');
  data.conditions.forEach((name,i) => find('diagnosis').add(new Option(name,i,false,name === 'Coronary arteriosclerosis')));
  find('mode').textContent = `${data.mode} · minimum cell size ${data.k}`;
  await route();
}
start().catch(report);
