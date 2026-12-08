// Answer cards for the catalog pipeline (kinds/aircraft.py). Ported in spirit from
// MICA Radar's cmpLine / cardTitle / compareBox / rangeBars / limitChange / itemPanel:
// every verdict here was computed server side from the numbers; this file only draws it.
// Relies on esc(), md() and inl() from index.html.

const KINDS = {
  attention: ['Needs attention', '#2C6E8F', 'MICA cannot place these. Nothing in the model changes until you decide.'],
  update:    ['Update', '#C97C1C', 'Evidence reaches past what the model holds. Accepting widens a band, replaces a value or moves a status forward; the old value is kept.'],
  new:       ['New', '#6A3D8F', 'What the model does not hold. Accepting adds the element (or the link) and flags it as structural.'],
  validate:  ['Validate', '#2F7D5F', 'Evidence that agrees with the model. Accepting records the corroboration; no value changes.'],
};
const KORDER = ['attention', 'update', 'new', 'validate'];
const VERDICT = {
  within: ['within limits', 'g'], matches: ['matches', 'g'], holds: ['already listed', 'g'], same: ['same', 'g'],
  expands: ['reaches past', 'a'], outside: ['just outside', 'a'], differs: ['differs', 'a'], adds: ['adds', 'a'],
  advances: ['moves forward', 'a'], far: ['far outside', 'r'], regresses: ['goes backwards', 'r'],
  no_model: ['not in model', 'v'], unknown: ['not read', 'n'],
};
const STATUS_ORDER = {
  integration_status: ['Planned', 'Testing', 'Integrated', 'Operational'],
  status: ['In service', 'Upgrade planned', 'Replacement scheduled', 'Superseded'],
};

function nf(v){
  if(v === null || v === undefined || v === '') return '';
  const n = Number(v);
  if(!isFinite(n)) return String(v);
  if(n !== 0 && Math.abs(n) < 0.01) return String(+n.toPrecision(3));
  if(Math.abs(n) >= 1000) return n.toLocaleString('en-US', {maximumFractionDigits: 1});
  return String(+n.toFixed(3));
}
function mtext(m, signed){
  if(!m) return '—';
  if(m.items) return m.items.join(', ') || '—';
  if(m.text && (m.lower === undefined || m.lower === null)) return m.text;
  const u = m.uom ? ' ' + m.uom : '';
  const s = v => (signed && Number(v) > 0 ? '+' : '') + nf(v);
  const has = x => x !== null && x !== undefined && x !== '';
  if(has(m.lower) && has(m.upper)){
    if(Number(m.lower) === Number(m.upper)) return s(m.lower) + u;
    return s(m.lower) + ' to ' + s(m.upper) + u + (has(m.value) && !signed ? ' · nom ' + nf(m.value) : '');
  }
  if(has(m.value)) return s(m.value) + u;
  return '—';
}
function span(m){
  if(!m) return null;
  const lo = (m.lower !== undefined && m.lower !== null && m.lower !== '') ? Number(m.lower) : Number(m.value);
  const hi = (m.upper !== undefined && m.upper !== null && m.upper !== '') ? Number(m.upper) : Number(m.value);
  return (isFinite(lo) && isFinite(hi)) ? [Math.min(lo, hi), Math.max(lo, hi)] : null;
}

// --------------------------------------------------------------- graphics
// Model limits and evidence on one scale; the part of the evidence past the model in amber.
function rangeBars(r, after){
  const m = span(r.model), e = span(r.evidence);
  if(!m || !e) return '';
  const a = after ? span(after) : null;
  let lo = Math.min(m[0], e[0]), hi = Math.max(m[1], e[1]);
  const pad = (hi - lo || Math.abs(hi) || 1) * 0.12; lo -= pad; hi += pad;
  const W = 600, L = 64, R = 14, x = v => L + (v - lo) / (hi - lo) * (W - L - R);
  const bar = (y, s, fill, op) => `<rect x="${x(s[0]).toFixed(1)}" y="${y}" width="${Math.max(2, x(s[1]) - x(s[0])).toFixed(1)}" height="11" rx="2" fill="${fill}" fill-opacity="${op}"/>`;
  let g = '';
  const rows = [['model', m, '#2E4451', 0.28, 6], ['evidence', e, '#6A3D8F', 0.45, 24]];
  if(a) rows.push(['after', a, '#2F7D5F', 0.35, 42]);
  rows.forEach(([lab, s, c, op, y]) => {
    g += `<text x="0" y="${y + 9}" font-size="10.5" fill="#64767F">${lab}</text>` + bar(y, s, c, op);
  });
  // overhang: evidence outside the model, drawn over the evidence bar
  if(e[0] < m[0]) g += bar(24, [e[0], Math.min(e[1], m[0])], '#C97C1C', 0.9);
  if(e[1] > m[1]) g += bar(24, [Math.max(e[0], m[1]), e[1]], '#C97C1C', 0.9);
  const nom = Number((r.model || {}).value);
  if(isFinite(nom) && r.model && r.model.value !== null && r.model.value !== undefined)
    g += `<line x1="${x(nom)}" x2="${x(nom)}" y1="3" y2="20" stroke="#1C2A33" stroke-width="1.5"/>`;
  const H = a ? 66 : 48, ty = H - 2;
  g += `<line x1="${x(m[0])}" x2="${x(m[0])}" y1="2" y2="${H - 12}" stroke="#2E4451" stroke-dasharray="2 2" stroke-opacity=".5"/>`;
  g += `<line x1="${x(m[1])}" x2="${x(m[1])}" y1="2" y2="${H - 12}" stroke="#2E4451" stroke-dasharray="2 2" stroke-opacity=".5"/>`;
  g += `<text x="${x(m[0])}" y="${ty}" font-size="10" fill="#64767F" text-anchor="middle">${esc(nf(m[0]))}</text>`;
  g += `<text x="${x(m[1])}" y="${ty}" font-size="10" fill="#64767F" text-anchor="middle">${esc(nf(m[1]))}</text>`;
  return `<svg class="rb" viewBox="0 0 ${W} ${H}" role="img" aria-label="model limits against evidence">${g}</svg>`;
}
function pointBars(r){
  const mv = Number((r.model || {}).value), e = span(r.evidence);
  if(!isFinite(mv) || !e) return '';
  const ev = (e[0] + e[1]) / 2;
  let lo = Math.min(mv, ev), hi = Math.max(mv, ev);
  const pad = (hi - lo || Math.abs(hi) || 1) * 0.25; lo -= pad; hi += pad;
  const W = 600, L = 64, R = 14, x = v => L + (v - lo) / (hi - lo) * (W - L - R);
  return `<svg class="rb" viewBox="0 0 ${W} 34"><line x1="${L}" x2="${W - R}" y1="15" y2="15" stroke="#DCE3E7"/>
    <line x1="${x(Math.min(mv, ev))}" x2="${x(Math.max(mv, ev))}" y1="15" y2="15" stroke="#C97C1C" stroke-width="3"/>
    <circle cx="${x(mv)}" cy="15" r="6" fill="#2E4451"/><text x="${x(mv)}" y="32" font-size="10" text-anchor="middle" fill="#2E4451">model ${esc(nf(mv))}</text>
    <circle cx="${x(ev)}" cy="15" r="6" fill="#6A3D8F"/><text x="${x(ev)}" y="7" font-size="10" text-anchor="middle" fill="#6A3D8F">evidence ${esc(nf(ev))}</text></svg>`;
}
function statusSteps(r){
  const order = STATUS_ORDER[r.attribute];
  const mm = ((r.model || {}).text || '').toLowerCase(), ee = ((r.evidence || {}).text || '').toLowerCase();
  if(!order) return '';
  return '<div class="steps">' + order.map(s => {
    const c = (s.toLowerCase() === mm ? ' m' : '') + (s.toLowerCase() === ee ? ' e' : '');
    return `<span class="${c.trim()}" title="${c.includes('m') ? 'model' : ''}${c.includes('e') ? ' evidence' : ''}">${esc(s)}</span>`;
  }).join('<i>›</i>') + '</div>';
}
function setChips(r){
  const held = ((r.model || {}).items || []), have = held.map(x => x.toLowerCase());
  const got = ((r.evidence || {}).items || []);
  return '<div class="chips2">' + held.map(x => `<span class="held">${esc(x)}</span>`).join('') +
    got.filter(x => !have.includes(x.toLowerCase())).map(x => `<span class="add" title="the evidence adds this">+ ${esc(x)}</span>`).join('') + '</div>';
}
function afterOf(r){
  const m = r.model || {}, e = span(r.evidence), s = span(m);
  if((m.shape === 'band' || m.shape === 'range') && e && s) return Object.assign({}, m, {lower: Math.min(s[0], e[0]), upper: Math.max(s[1], e[1])});
  return null;
}
function rowViz(r, kind){
  const shape = (r.model || {}).shape;
  if(shape === 'band' || shape === 'range') return rangeBars(r, kind === 'update' ? afterOf(r) : null);
  if(shape === 'point') return pointBars(r);
  if(shape === 'status') return statusSteps(r);
  if(shape === 'set') return setChips(r);
  return '';
}

// --------------------------------------------------------------- card parts
function cmpLine(c){
  const plats = (c.platforms || []).slice(0, 3).map(p => `<span class="pl">${esc(p)}</span>`).join('');
  const docs = (c.evidence || []);
  const d0 = docs[0] ? `<span class="pd" title="${esc(docs.join('\n'))}">${esc(docTitle(docs[0]))}${docs.length > 1 ? ' +' + (docs.length - 1) : ''}</span>` : '';
  const k = KINDS[c.op] || ['', '#8A9AA3'];
  return `<div class="pills">${plats}${plats && d0 ? '<span class="x">×</span>' : ''}${d0}<span class="kind">${esc(k[0])}</span></div>`;
}
function docTitle(f){
  const t = (window._docTitles || {})[f];
  return t ? (t.length > 52 ? t.slice(0, 50) + '…' : t) : f;
}
function compareBox(c){
  const rows = c.rows || [];
  if(!rows.length) return '';
  let h = `<table class="cmp"><tr><th>Parameter</th><th>Model</th><th>Evidence</th><th></th></tr>`;
  const many = new Set(rows.map(r => r.element)).size > 1;
  rows.forEach(r => {
    const v = VERDICT[r.verdict] || VERDICT.unknown;
    const signed = r.attribute === 'acceptance_tolerance_pct';
    const docs = (r.documents && r.documents.length > 1) ? ` <span class="note" title="${esc(r.documents.join('\n'))}">(${r.documents.length} documents)</span>` : '';
    h += `<tr><td class="p">${esc(r.parameter || r.label || '')}${many && r.element ? `<div class="note" style="margin:0">${esc(r.element)}</div>` : ''}${docs}</td><td class="m">${esc(mtext(r.model, signed))}</td>
      <td class="e">${esc(mtext(r.evidence, signed))}${r.converted_from ? ` <span class="note" title="converted by MICA">(from ${esc(r.converted_from)})</span>` : ''}</td>
      <td><span class="vchip v-${v[1]}">${esc(v[0])}</span></td></tr>`;
    const viz = rowViz(r, c.op);
    if(viz) h += `<tr class="viz"><td colspan="4">${viz}</td></tr>`;
  });
  return h + '</table>';
}
function newBox(c){
  const n = c.new;
  if(!n) return '';
  const attrs = Object.entries(n.attributes || {}).map(([a, v]) => `${esc(a.replace(/_/g, ' '))} ${esc(mtext(v, a === 'acceptance_tolerance_pct'))}`).join('; ');
  const edge = Object.entries(n.edge || {}).filter(([k, v]) => v !== null && v !== '').map(([k, v]) => `${esc(k.replace(/_/g, ' '))} ${esc(v)}`).join('; ');
  const near = (n.nearest || []).map(x => `${esc(x.name)}${Object.keys(x.measures || {}).length ? ' (' + Object.entries(x.measures).map(([a, t]) => esc(a.replace(/_/g, ' ') + ' ' + t)).join('; ') + ')' : ''}`).join(' · ');
  return `<div class="newbox"><span class="t">${n.link_only ? 'Link' : '+ ' + esc(n.entity_type)}</span>
    <b>${esc(n.name)}</b> under ${esc(n.parent_label || '')}${n.type_detail ? ' · ' + esc(n.type_detail) : ''}
    ${attrs ? `<div>${attrs}</div>` : ''}${edge ? `<div>${edge}</div>` : ''}
    ${near ? `<div class="near">Closest the model holds on this platform: ${near}</div>` : ''}</div>`;
}
function fixes(c){
  let h = '';
  if(c.converted_from) h += `<div class="fix"><b>MICA corrected the kind.</b> The agent proposed ${esc(c.converted_from)}. ${esc(c.check || '')}</div>`;
  else if(c.check) h += `<div class="fix">${esc(c.check)}</div>`;
  if(c.reattributed) h += `<div class="fix"><b>Source corrected.</b> ${esc(c.reattributed)}</div>`;
  return h;
}

function renderCard(c, i, ctx){
  ctx = ctx || 'ask';
  const k = KINDS[c.op] || ['', '#8A9AA3'];
  const conf = (c.confidence || 'medium').toLowerCase();
  const its = c.items || [];
  const st = c._st || {};
  const itemsHtml = its.map(it => {
    const s = st[it.i];
    return `<div class="item ${s === 'accepted' ? 'acc' : s === 'rejected' ? 'rej' : ''}" id="it-${ctx}-${i}-${it.i}">
      <span class="w">${esc(it.writes)}</span>
      <span class="st">${s === 'accepted' ? 'Accepted' : s === 'rejected' ? 'Rejected' : ''}</span>
      ${ctx === 'ask' ? (s === 'accepted'
          ? `<button class="btn-sm undo" onclick="undoItem(${i},${it.i})">Undo</button>`
          : s === 'rejected' ? '' :
            `<button class="btn-sm accept" onclick="acceptItem(${i},${it.i})">${c.op === 'attention' ? 'Flag' : 'Accept'}</button>
             <button class="btn-sm deny" onclick="rejectItem(${i},${it.i})">Reject</button>`) : ''}
    </div>`;
  }).join('');
  const srcBtns = (c.evidence || []).slice(0, 3).map((f, j) =>
    `<button class="linkbtn" onclick="showSource('src-${ctx}-${i}-${j}', ${JSON.stringify(f).replace(/"/g, '&quot;')}, this)">Source${(c.evidence || []).length > 1 ? ' ' + (j + 1) : ''}</button>`).join('');
  const srcDivs = (c.evidence || []).slice(0, 3).map((f, j) => `<div id="src-${ctx}-${i}-${j}"></div>`).join('');
  return `<div class="card2" id="card-${ctx}-${i}" style="--kc:${k[1]}">
    ${cmpLine(c)}
    <h4>${esc(c.title || c.op)}</h4>
    ${c.value_text ? `<div class="vt">${inl(String(c.value_text))}</div>` : ''}
    ${c.question ? `<div class="q">${esc(c.question)}</div>` : ''}
    ${compareBox(c)}${newBox(c)}${fixes(c)}
    ${c.rationale ? `<div class="vt" style="margin-top:6px">${inl(String(c.rationale))}</div>` : ''}
    <div class="cardacts"><span class="conf c-${esc(conf)}">${esc(conf)} confidence</span>
      <button class="linkbtn" onclick="viewChange('${ctx}',${i})">View exact change</button>${srcBtns}
      ${ctx === 'ask' && its.length > 1 ? `<button class="linkbtn" onclick="acceptAll(${i})">Accept all ${its.length}</button>` : ''}</div>
    <div id="diff-${ctx}-${i}"></div>${srcDivs}
    ${itemsHtml ? `<div class="items">${itemsHtml}</div>` : ''}
    <div id="landed-${ctx}-${i}"></div>
  </div>`;
}

function renderAnswerCards(r){
  const props = r.proposals || [];
  window._props = props;
  const by = {}; KORDER.forEach(k => by[k] = []);
  props.forEach((p, i) => (by[p.op] || (by[p.op] = [])).push([p, i]));
  const first = KORDER.find(k => by[k].length) || 'official';
  // the agent's summary was written before MICA's checks ran; say what the checks changed
  const fixedN = props.filter(p => p.converted_from || p.reattributed || p.reslotted).length;
  const droppedN = (r.dropped || []).length;
  let tabs = (fixedN || droppedN) ? `<div class="note" style="margin:8px 0 0">MICA's checks ${fixedN ? `corrected ${fixedN} of the agent's proposals` : ''}${fixedN && droppedN ? ' and ' : ''}${droppedN ? `set ${droppedN} aside` : ''}. The tabs show the checked result.</div>` : '';
  tabs += '<div class="ktabs">';
  KORDER.forEach(k => {
    tabs += `<button style="--kc:${KINDS[k][1]}" class="${k === first ? 'on' : ''}" onclick="ktab(this,'${k}')">${esc(KINDS[k][0])}<span class="n">${by[k].length}</span></button>`;
  });
  tabs += `<button class="${first === 'official' ? 'on' : ''}" onclick="ktab(this,'official')">In the model<span class="n">${(r.official || []).length}</span></button></div>`;
  let panes = '';
  KORDER.forEach(k => {
    panes += `<div class="kpane ${k === first ? 'on' : ''}" data-k="${k}"><div class="kintro">${esc(KINDS[k][2])}</div>` +
      (by[k].length ? by[k].map(([p, i]) => renderCard(p, i, 'ask')).join('') : '<div class="note">Nothing of this kind.</div>') + '</div>';
  });
  panes += `<div class="kpane ${first === 'official' ? 'on' : ''}" data-k="official"><ul class="sec">${(r.official || []).map(x => `<li>${inl(String(x))}</li>`).join('') || '<li>Nothing recorded.</li>'}</ul></div>`;
  let extra = '';
  if((r.conflicts || []).length) extra += `<div class="sec" style="margin-top:12px"><h3><span class="pill" style="background:#A8453B"></span>Conflicts between documents</h3><ul>${r.conflicts.map(x => `<li>${inl(String(x))}</li>`).join('')}</ul></div>`;
  const om = r.outside_model || {};
  if(om.count) extra += `<div class="note">Outside the model: ${om.count} fact(s) the model has no place for${(om.examples || []).length ? ', such as ' + om.examples.slice(0, 3).map(x => esc(x)).join('; ') : ''}.</div>`;
  if((r.dropped || []).length) extra += `<div class="dropped">Set aside by MICA: ${r.dropped.map(d => esc((d.title || d.op || 'a card') + ': ' + d.reason)).join('; ')}.</div>`;
  return tabs + panes + extra;
}
function ktab(btn, k){
  const box = btn.closest('.answer');
  box.querySelectorAll('.ktabs button').forEach(b => b.classList.toggle('on', b === btn));
  box.querySelectorAll('.kpane').forEach(p => p.classList.toggle('on', p.dataset.k === k));
}

// --------------------------------------------------------------- actions
function _card(ctx, i){ return ctx === 'queue' ? (window._queue || [])[i] : window._props[i]; }
function _redraw(i){
  const c = window._props[i], el = document.getElementById('card-ask-' + i);
  if(el) el.outerHTML = renderCard(c, i, 'ask');
}
async function viewChange(ctx, i){
  const el = document.getElementById('diff-' + ctx + '-' + i);
  if(el.innerHTML){ el.innerHTML = ''; return; }
  el.innerHTML = '<div class="note">Reading the model…</div>';
  try{
    const r = await fetch('/api/proposal/diff', {method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({proposal: _card(ctx, i)})});
    const d = await r.json();
    if(!r.ok) throw new Error(d.detail || 'failed');
    el.innerHTML = d.items.map(it => `<label style="margin-top:8px">${esc(it.label)}</label>
      <table class="diff"><tr><th>Element</th><th>Field</th><th>Now</th><th>After</th></tr>${it.rows.map(x =>
        `<tr><td>${esc(x.element)}</td><td>${esc(x.field)}</td><td>${esc(x.before)}</td><td class="${x.changed ? 'ch' : ''}">${esc(x.after)}</td></tr>`).join('')}</table>`).join('');
  }catch(e){ el.innerHTML = `<div class="err">${esc(e.message)}</div>`; }
}
async function acceptItem(i, item){
  const c = window._props[i];
  const row = document.getElementById('it-ask-' + i + '-' + item);
  if(row) row.querySelector('.st').textContent = 'Applying…';
  try{
    const r = await fetch('/api/proposal/accept', {method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({proposal: c, item: item})});
    const b = await r.json();
    if(!r.ok) throw new Error(b.detail || 'failed');
    (c._st = c._st || {})[item] = 'accepted';
    _redraw(i);
    if(Object.values(c._st).filter(s => s === 'accepted').length === 1)
      showLanded('landed-ask-' + i, {proposal: c});
  }catch(e){ if(row) row.querySelector('.st').textContent = 'Failed: ' + e.message; }
}
async function acceptAll(i){
  const c = window._props[i];
  for(const it of (c.items || [])){ if(!(c._st || {})[it.i]) await acceptItem(i, it.i); }
}
function rejectItem(i, item){
  const c = window._props[i];
  (c._st = c._st || {})[item] = 'rejected';
  _redraw(i);
}
async function undoItem(i, item){
  const c = window._props[i];
  try{
    const r = await fetch('/api/proposal/undo', {method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({proposal_id: c.id, item: item})});
    if(!r.ok) throw new Error((await r.json()).detail || 'failed');
    delete c._st[item];
    _redraw(i);
  }catch(e){ alert('Undo failed: ' + e.message); }
}

// --------------------------------------------------------------- agent traces
function rowsGrid(rows){
  if(!rows || !rows.length) return '<div class="note">No rows returned. The model holds nothing for this request.</div>';
  const cols = [];
  rows.slice(0, 40).forEach(r => Object.keys(r || {}).forEach(k => { if(!cols.includes(k)) cols.push(k); }));
  if(cols.length > 9) return `<pre>${esc(JSON.stringify(rows, null, 1))}</pre>`;
  const cell = v => (v !== null && typeof v === 'object') ? esc(JSON.stringify(v)) : esc(v === null || v === undefined ? '' : nf(v));
  return `<div style="overflow-x:auto"><table><tr>${cols.map(c => `<th>${esc(c)}</th>`).join('')}</tr>${rows.slice(0, 40).map(r =>
    `<tr>${cols.map(c => `<td>${cell((r || {})[c])}</td>`).join('')}</tr>`).join('')}</table></div>`;
}
function perDocTable(u){
  const pd = u.per_document || [];
  if(!pd.length) return '';
  return `<label style="margin-top:12px">Read one document at a time · ${u.documents_read || 0} of ${u.documents_total || pd.length}${u.seconds ? ' · ' + u.seconds + ' s' : ''}</label>
    <table class="perdoc"><tr><th>Document</th><th>Values found</th><th>Chars</th><th>Time</th><th></th></tr>${pd.map(d => {
      const cov = Math.round((d.coverage || 0) * 100);
      return `<tr><td title="${esc(d.filename)}">${esc(d.title || d.filename)}</td>
        <td><span class="cov" style="width:${Math.max(2, cov * 0.6)}px;background:${cov >= 80 ? '#2F7D5F' : cov >= 50 ? '#C97C1C' : '#A8453B'}"></span> ${cov}%</td>
        <td>${d.chars || ''}</td><td>${d.cached ? 'cached' : (d.seconds ? d.seconds + ' s' : '')}</td>
        <td>${d.error ? `<span class="note">${esc(d.error)}</span>` : (d.trimmed ? `<span class="note">${d.trimmed} borrowed sentence(s) trimmed</span>` : '')}</td></tr>`;
    }).join('')}</table>`;
}
