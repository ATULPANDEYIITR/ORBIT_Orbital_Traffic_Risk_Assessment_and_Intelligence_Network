'use strict';

const $ = (selector) => document.querySelector(selector);
const state = { events: [], visible: [] };
const number = (value, digits = 1) => Number(value).toLocaleString(undefined, { maximumFractionDigits: digits });
const utc = (value) => new Date(value).toISOString().replace('T', ' ').slice(0, 16) + ' UTC';
const esc = (value) => String(value).replace(/[&<>"']/g, (char) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
const riskClass = (level) => 'risk-' + String(level).toLowerCase();
const colors = { CRITICAL:'var(--red)', HIGH:'var(--amber)', MODERATE:'var(--blue)', LOW:'var(--green)' };

async function api(path, options = {}) {
  const response = await fetch(path, { headers: { Accept: 'application/json', ...(options.headers || {}) }, ...options });
  if (!response.ok) {
    const payload = await response.json().catch(() => ({}));
    throw new Error(payload.detail || 'Request failed (' + response.status + ')');
  }
  return response.json();
}

function renderKpis(summary) {
  $('#kpi-events').textContent = summary.events_total;
  $('#kpi-alerts').textContent = summary.high_or_critical;
  $('#kpi-objects').textContent = summary.objects_monitored;
  $('#kpi-average').textContent = number(summary.average_risk_score);
}

function renderEvents(events) {
  state.visible = events;
  $('#record-count').textContent = events.length + ' EVENTS';
  $('#table-summary').textContent = 'Showing ' + events.length + ' of ' + state.events.length + ' synthetic events';
  $('#event-rows').innerHTML = events.map((event) => `
    <tr class="event-row" data-event-id="${esc(event.event_id)}" tabindex="0" aria-label="View ${esc(event.event_id)}">
      <td><span class="event-id">${esc(event.event_id)}</span></td>
      <td><span class="object-pair">${esc(event.primary_object_id)} / ${esc(event.secondary_object_id)}</span></td>
      <td><span class="mono">${number(event.miss_distance_km, 2)} km</span></td>
      <td><span class="pc-value">${Number(event.probability_of_collision).toExponential(2)}</span></td>
      <td><span class="mono">${number(event.time_to_tca_hours)} h</span></td>
      <td><span class="risk-number">${number(event.risk.score)}</span><div class="risk-bar"><span style="width:${event.risk.score}%;background:${colors[event.risk.level]}"></span></div></td>
      <td><span class="risk-pill ${riskClass(event.risk.level)}">${esc(event.risk.level)}</span></td>
    </tr>`).join('') || '<tr><td colspan="7" class="empty-state">No events match these filters.</td></tr>';
}

function renderNextEvent(event) {
  if (!event) { $('#next-event').textContent = 'No scheduled events.'; return; }
  $('#next-event').innerHTML = `<div><strong>${esc(event.event_id)}</strong><p>${esc(event.primary_object_id)} ↔ ${esc(event.secondary_object_id)}</p><span class="next-time">${number(event.time_to_tca_hours)} HOURS TO TCA</span></div><div style="margin-left:auto;text-align:right"><span class="risk-pill ${riskClass(event.risk.level)}">${esc(event.risk.level)}</span><p>${utc(event.tca_utc)}</p></div>`;
}

function renderDistribution(analytics) {
  const levels = ['CRITICAL','HIGH','MODERATE','LOW'];
  const counts = analytics.risk_distribution || {};
  const total = Number(analytics.events_total || 0);
  $('#risk-distribution').innerHTML = levels.map((level) => {
    const count = Number(counts[level] || 0);
    const width = total ? count / total * 100 : 0;
    return `<div class="distribution-row"><span>${level}</span><div class="distribution-track"><span style="width:${width}%;background:${colors[level]}"></span></div><strong>${count}</strong></div>`;
  }).join('');
}

function applyFilters() {
  const query = $('#event-search').value.trim().toLowerCase();
  const level = $('#risk-filter').value;
  renderEvents(state.events.filter((event) => {
    const text = [event.event_id,event.primary_object_id,event.secondary_object_id].join(' ').toLowerCase();
    return (!query || text.includes(query)) && (!level || event.risk.level === level);
  }));
}

function renderAssessment(result) {
  const color = colors[result.level];
  const parts = [['Collision probability',result.probability_component,60],['Miss-distance geometry',result.geometry_component,25],['Time-to-TCA urgency',result.urgency_component,15]];
  $('#result-indicator').style.background = color;
  $('#risk-result').innerHTML = `
    <div class="score-summary"><div class="score-ring" style="--score:${result.score};--score-color:${color}"><span>${number(result.score)}</span></div><div class="score-copy"><small>HEURISTIC RISK INDEX / 100</small><strong style="color:${color}">${esc(result.level)}</strong><p>Model ${esc(result.model_version)}</p></div></div>
    <div class="breakdown">${parts.map(([label,value,max])=>`<div class="breakdown-row"><span>${label}</span><strong>${number(value)} / ${max}</strong><div class="breakdown-track"><span style="width:${value/max*100}%;background:${color}"></span></div></div>`).join('')}</div>
    <div class="explanation">${result.explanation.map((line)=>'<div>• '+esc(line)+'</div>').join('')}<p>${esc(result.advisory)}</p></div>`;
}

function exportCsv() {
  const columns = ['event_id','primary_object_id','secondary_object_id','tca_utc','probability_of_collision','miss_distance_km','relative_velocity_km_s','time_to_tca_hours','risk_score','risk_level','data_quality'];
  const rows = [columns.join(',')];
  state.visible.forEach((event) => {
    const values = [event.event_id,event.primary_object_id,event.secondary_object_id,event.tca_utc,event.probability_of_collision,event.miss_distance_km,event.relative_velocity_km_s,event.time_to_tca_hours,event.risk.score,event.risk.level,event.data_quality];
    rows.push(values.map((value)=>'"'+String(value).replaceAll('"','""')+'"').join(','));
  });
  const blob = new Blob([rows.join('\r\n')],{type:'text/csv;charset=utf-8'});
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url; link.download = 'orbit-conjunction-watchlist.csv'; link.click();
  URL.revokeObjectURL(url);
}

async function calculateScenario(event) {
  event.preventDefault();
  $('#form-error').textContent = '';
  const data = Object.fromEntries([...new FormData(event.currentTarget)].map(([key,value])=>[key,Number(value)]));
  if (Object.values(data).some((value)=>!Number.isFinite(value))) {
    $('#form-error').textContent = 'Enter valid numeric values for every parameter.'; return;
  }
  try { renderAssessment(await api('/api/v1/risk/score',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)})); }
  catch (error) { $('#form-error').textContent = error.message; }
}

async function openEventDetail(id) {
  try {
    const event = await api('/api/v1/conjunctions/' + encodeURIComponent(id));
    const [primary, secondary] = await Promise.all([
      api('/api/v1/objects/' + encodeURIComponent(event.primary_object_id)),
      api('/api/v1/objects/' + encodeURIComponent(event.secondary_object_id))
    ]);
    const details = [
      ['EVENT IDENTIFIER',event.event_id],['HEURISTIC RISK',number(event.risk.score)+' / 100 · '+event.risk.level],
      ['PRIMARY OBJECT',primary.object.name+' · '+primary.object.object_type],
      ['PRIMARY ORBIT PERIOD (ESTIMATE)',number(primary.orbital_metrics.orbital_period_minutes,2)+' min'],
      ['SECONDARY OBJECT',secondary.object.name+' · '+secondary.object.object_type],
      ['SECONDARY ORBIT PERIOD (ESTIMATE)',number(secondary.orbital_metrics.orbital_period_minutes,2)+' min'],
      ['MISS DISTANCE',number(event.miss_distance_km,2)+' km'],['RELATIVE VELOCITY',number(event.relative_velocity_km_s,2)+' km/s'],
      ['COLLISION PROBABILITY (SYNTHETIC)',Number(event.probability_of_collision).toExponential(2)],
      ['TIME TO TCA',number(event.time_to_tca_hours)+' hours'],['TCA (UTC)',utc(event.tca_utc)],
      ['DATA QUALITY / SOURCE',event.data_quality+' / '+event.source]
    ];
    $('#event-detail').innerHTML = '<div class="detail-grid">'+details.map(([label,value])=>'<div class="detail-cell"><small>'+esc(label)+'</small><strong>'+esc(value)+'</strong></div>').join('')+'</div><div class="detail-explanation">'+event.risk.explanation.map((line)=>'<div>• '+esc(line)+'</div>').join('')+'<p>'+esc(event.risk.advisory)+'</p><p>Orbital periods above are circular two-body estimates, not propagated ephemerides.</p></div>';
    $('#event-dialog').showModal();
  } catch (error) { $('#table-summary').textContent = 'Unable to load event detail: '+error.message; }
}

async function initialize() {
  try {
    const [health,summary,items,analytics] = await Promise.all([
      api('/api/v1/health'),
      api('/api/v1/summary'),
      api('/api/v1/conjunctions?page_size=100'),
      api('/api/v1/analytics')
    ]);
    state.events = items.items;
    renderKpis(summary); renderEvents(state.events); renderDistribution(analytics);
    renderNextEvent([...state.events].sort((a,b)=>new Date(a.tca_utc)-new Date(b.tca_utc))[0]);
    $('#system-status').textContent = 'Operational';
    $('#footer-version').textContent = 'v'+health.version;
  } catch (error) {
    $('#system-status').textContent = 'Offline';
    $('#event-rows').innerHTML = '<tr><td colspan="7" class="empty-state">Unable to load catalog: '+esc(error.message)+'</td></tr>';
    $('#table-summary').textContent = 'API unavailable';
  }
}

$('#event-search').addEventListener('input',applyFilters);
$('#risk-filter').addEventListener('change',applyFilters);
$('#export-csv').addEventListener('click',exportCsv);
$('#risk-form').addEventListener('submit',calculateScenario);
$('#dismiss-notice').addEventListener('click',()=>$('.notice').remove());
$('#close-event-dialog').addEventListener('click',()=>$('#event-dialog').close());
$('#event-dialog').addEventListener('click',(event)=>{if(event.target===$('#event-dialog'))$('#event-dialog').close();});
$('#event-rows').addEventListener('click',(event)=>{const row=event.target.closest('[data-event-id]');if(row)openEventDetail(row.dataset.eventId);});
$('#event-rows').addEventListener('keydown',(event)=>{if(event.key==='Enter'||event.key===' '){const row=event.target.closest('[data-event-id]');if(row){event.preventDefault();openEventDetail(row.dataset.eventId);}}});
document.querySelectorAll('.nav-link').forEach((link)=>link.addEventListener('click',()=>{document.querySelectorAll('.nav-link').forEach((item)=>item.classList.remove('active'));link.classList.add('active');$('#current-section').textContent=link.textContent.trim().toUpperCase();}));
function updateClock(){ $('#utc-clock').textContent=new Date().toISOString().slice(11,19)+' UTC'; }
updateClock(); window.setInterval(updateClock,1000);
initialize();
