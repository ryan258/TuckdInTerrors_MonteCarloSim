'use strict';
const $ = id => document.getElementById(id);
let latestExperiment = null;
let triageOffset=0;
let catalog, selected = null, currentJob = null, baseline = null, changes = [], trace = [], polling = null;
const fmt = n => n == null ? '—' : Number(n).toFixed(1);
const pct = n => n == null ? '—' : `${(n * 100).toFixed(1)}%`;
function node(tag, text, className) { const el = document.createElement(tag); if (text != null) el.textContent = text; if (className) el.className = className; return el; }
function error(message) { $('error').textContent = message; $('error').hidden = false; $('error').focus(); }
async function api(path, body) {
  const response = await fetch(path, body === undefined ? {} : {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  const data = await response.json(); if (!response.ok) throw new Error(data.error || 'Request failed'); return data;
}
function option(select, value, label) { const o = node('option', label); o.value = value; select.append(o); }
function showView(id) {
  for (const el of document.querySelectorAll('.view')) el.hidden = el.id !== id;
  for (const el of document.querySelectorAll('[data-view]')) el.setAttribute('aria-pressed', String(el.dataset.view === id));
}
function objectiveChanged() {
  const o = catalog.objectives.find(x => x.objective_id === $('objective').value);
  $('objectiveDescription').textContent = `${o.primary_win_condition.description} Alternative: ${o.alternative_win_condition.description}`;
  variantTargets();
}
function variantTargets() {
  const kind = $('variantKind').value; const select = $('variantTarget'); select.replaceChildren();
  if (['cost','quantity_in_deck'].includes(kind)) {
    for (const c of catalog.cards) option(select, c.card_id, `${c.name} · current ${c[kind]}`);
  } else if (kind === 'nightfall_turn') option(select, $('objective').value, 'Selected objective · 0 means unlimited');
  else {
    const o = catalog.objectives.find(x => x.objective_id === $('objective').value);
    for (const side of ['primary','alternative']) for (const [key,value] of Object.entries(o[side+'_win_condition'].params))
      if (typeof value === 'number') option(select, `${side}.${key}`, `${side}: ${key.replaceAll('_',' ')} · ${value}`);
  }
}
function renderChanges() {
  $('changes').replaceChildren(...changes.map(c => node('li', `${c.id}: ${c.field.replaceAll('_',' ')} → ${c.value}`)));
}
function renderLibrary() {
  const term = $('cardSearch').value.toLowerCase(); const grid = $('cardGrid'); grid.replaceChildren();
  for (const c of catalog.cards.filter(c => `${c.name} ${c.card_type} ${c.text_rules}`.toLowerCase().includes(term))) {
    const card = node('article', null, 'game-card');
    card.append(node('p', `${c.card_type} · ${c.cost} MANA · ${c.quantity_in_deck} ${c.quantity_in_deck===1?'COPY':'COPIES'}`, 'card-meta'),
                node('h3', c.name), node('p', c.text_rules), node('blockquote', c.text_flavor));
    const details=node('details'); details.append(node('summary', 'Executable definition'), node('pre', JSON.stringify(c.effect_logic_list,null,2))); card.append(details); grid.append(card);
  }
}
async function history() {
  const jobs = await api('/api/experiments'); latestExperiment=jobs[0]?.id || null; $('resumeLatest').hidden=!latestExperiment; const el = $('historyList'); el.replaceChildren();
  if (!jobs.length) el.append(node('p','No experiments yet.','hint'));
  for (const job of jobs) {
    const button=node('button', job.manifest.name || job.manifest.objective, 'job');
    button.append(node('small', `${job.status} · ${job.finished_games}/${job.manifest.games} · seed ${job.manifest.seed}`));
    button.addEventListener('click', () => selectJob(job.id,true)); el.append(button);
  }
}
function metric(label, value, detail) { const el=node('div',null,'metric'); el.append(node('span',label),node('strong',value),node('span',detail)); return el; }
function chart(distribution) {
  const host=$('turnChart'); host.replaceChildren();
  const entries=Object.entries(distribution); if (!entries.length) { host.append(node('p','No valid game lengths yet.','hint')); return; }
  const ns='http://www.w3.org/2000/svg', svg=document.createElementNS(ns,'svg'); svg.setAttribute('viewBox','0 0 360 180');
  const max=Math.max(...entries.map(x=>x[1])), width=320/entries.length;
  for (let i=0;i<entries.length;i++) {
    const [turn,count]=entries[i], h=count/max*125; const rect=document.createElementNS(ns,'rect');
    for (const [key,value] of Object.entries({x:25+i*width,y:140-h,width:Math.max(1,width-3),height:h})) rect.setAttribute(key,value);
    const title=document.createElementNS(ns,'title'); title.textContent=`Turn ${turn}: ${count} games`; rect.append(title); svg.append(rect);
    if (entries.length < 25 || i%Math.ceil(entries.length/15)===0) { const text=document.createElementNS(ns,'text'); text.setAttribute('x',25+i*width); text.setAttribute('y',158); text.textContent=turn; svg.append(text); }
  }
  host.append(svg); host.setAttribute('aria-label',entries.map(([t,n])=>`Turn ${t}: ${n} games`).join('; '));
}
function gameOptions() {
  const prior=$('gameIndex').value, filter=$('gameFilter').value; $('gameIndex').replaceChildren();
  (currentJob?.results || []).forEach((r,i) => {
    const win=r.win_status.endsWith('_WIN');
    if (filter==='win'&&!win || filter==='loss'&&(!r.valid||win) || filter==='diagnostic'&&r.valid) return;
    option($('gameIndex'),i,`Game ${i+1} · seed ${r.seed} · ${r.win_status} · ${r.turns_taken} turns`);
  });
  if ([...$('gameIndex').options].some(o=>o.value===prior)) $('gameIndex').value=prior;
  $('replayButton').disabled=!$('gameIndex').options.length;
}
function renderJob(job) {
  currentJob=job; $('welcome').hidden=true; $('result').hidden=false;
  $('resultTitle').textContent=job.manifest.name || catalog.objectives.find(o=>o.objective_id===job.manifest.objective)?.title || job.manifest.objective;
  $('jobNotes').textContent=job.manifest.notes || '';
  $('jobStatus').textContent=job.status; $('progress').value=job.finished_games/job.manifest.games*100;
  $('progressText').textContent=`${job.finished_games} of ${job.manifest.games} games saved · ${job.manifest.policy} · seed ${job.manifest.seed}`;
  $('pause').hidden=!['queued','running'].includes(job.status); $('resume').hidden=!['paused','error'].includes(job.status);
  $('compare').disabled=job.status!=='completed'; $('export').href=`/api/experiments/${job.id}/export`;
  $('jobError').hidden=!job.error; $('jobError').textContent=job.error || '';
  $('manifest').textContent=JSON.stringify(job.manifest,null,2);
  const s=job.summary; $('metrics').replaceChildren(); $('outcomes').replaceChildren(); $('comparison').replaceChildren();
  if (s) {
    $('metrics').append(metric('Win rate',pct(s.win_rate), s.win_interval_95 ? `95% interval ${pct(s.win_interval_95[0])}–${pct(s.win_interval_95[1])}`:'Insufficient evidence'),
      metric('Valid / diagnostic',`${s.valid_games} / ${s.invalid_games}`,`${s.wins} wins · ${s.losses} losses`),
      metric('Turns to win',fmt(s.avg_turns_wins),`${fmt(s.avg_turns_losses)} turns to lose`),
      metric('Actions per game',fmt(s.avg_actions),'Valid games'),metric('Dead turns',fmt(s.avg_dead_turns),'Turns with no main-phase action'));
    $('interpretation').textContent=s.interpretation;
    for (const [name,count] of Object.entries(s.outcomes)) { const row=node('div',null,'bar-row'); row.append(node('span',name),node('strong',count)); $('outcomes').append(row); }
    chart(s.turn_distribution);
    if (s.comparison) { const c=s.comparison, delta=c.win_rate_change; $('comparison').append(node('h3','Compared with baseline'),node('p',`${delta==null?'—':(delta*100).toFixed(1)} percentage points · ${c.paired_games} valid pairs · ${c.excluded_pairs} excluded pairs`),node('p',c.approximate_interval_95?`Approximate 95% difference interval: ${c.approximate_interval_95.map(v=>(v*100).toFixed(1)).join(' to ')} points`:(c.interval_note || 'Difference interval requires 30 valid pairs.'),'hint'),node('p',c.method,'hint'));for(const [route,count] of Object.entries(c.route_transitions||{}))$('comparison').append(node('p',route+': '+count));for(const [key,label] of [['lost_primary_seeds','Lost primary seeds'],['lost_alternative_seeds','Lost alternative seeds'],['excluded_seeds','Excluded seeds']])if(c[key]?.length)$('comparison').append(node('p',label+': '+c[key].join(', '))); }
  } else { $('interpretation').textContent='Results accumulate as games finish. You can inspect any saved game.'; $('turnChart').replaceChildren(); }
  gameOptions();
}
async function selectJob(id, focus=false) {
  clearTimeout(polling); if(selected!==id){triageOffset=0;$('triagePanel').replaceChildren();} selected=id; $('replayPanel').hidden=true; showView('experiments');
  try { const job=await api(`/api/experiments/${id}`); if (selected!==id) return; renderJob(job);
    if (focus) { $('resultTitle').focus({preventScroll:true}); $('resultTitle').scrollIntoView({block:'start'}); }
    if (['queued','running'].includes(job.status)) polling=setTimeout(()=>selectJob(id),1500); else await history();
  } catch (e) { error(`${e.message}. Use Refresh to reconnect; saved games remain in the notebook.`); }
}
function renderTrace() {
  const filter=$('eventFilter').value; $('trace').replaceChildren();
  const events=trace.filter(e=>filter==='all'||e.kind===filter);
  for (const event of events) { const d=node('details'); d.append(node('summary',`${event.seq} · turn ${event.turn}, night ${event.round} · ${event.kind}${event.card_id?' · '+event.card_id:''}`),node('pre',JSON.stringify(event,null,2))); $('trace').append(d); }
  if (!events.length) $('trace').append(node('p','No matching events.','hint'));
}
function clearBaseline() { baseline=null; $('baselineInfo').hidden=true; $('clearBaseline').hidden=true; }
async function boot() {
  catalog=await api('/api/catalog'); for (const o of catalog.objectives) option($('objective'),o.objective_id,`${o.title} · ${o.difficulty}`);
  try { const saved=JSON.parse(localStorage.getItem('terrors-preset')||'null'); if (saved) for (const key of ['objective','policy','games','seed']) if (saved[key]!=null) $(key).value=saved[key]; } catch (_) {}
  objectiveChanged(); renderLibrary(); await history();
  for (const button of document.querySelectorAll('[data-view]')) button.addEventListener('click',()=>showView(button.dataset.view));
  for (const button of document.querySelectorAll('[data-games]')) button.addEventListener('click',()=>{$('games').value=button.dataset.games;clearBaseline();});
  $('objective').addEventListener('change',()=>{objectiveChanged();clearBaseline();});
  for (const id of ['policy','games','seed']) $(id).addEventListener('change',clearBaseline);
  $('variantKind').addEventListener('change',variantTargets); $('cardSearch').addEventListener('input',renderLibrary);
  $('addChange').addEventListener('click',()=>{
    const field=$('variantKind').value, target=$('variantTarget').value, value=Number($('variantValue').value);
    if (!Number.isInteger(value)||value<0||value>100) return error('Enter a whole number from 0 to 100.');
    changes.push({kind:['cost','quantity_in_deck'].includes(field)?'card':'objective',id:['cost','quantity_in_deck'].includes(field)?target:$('objective').value,field:field==='threshold'?target:field,value}); renderChanges();
  });
  $('clearChanges').addEventListener('click',()=>{changes=[];renderChanges();});
  $('clearBaseline').addEventListener('click',clearBaseline);
  $('experimentForm').addEventListener('submit',async e=>{
    e.preventDefault(); $('error').hidden=true; $('runButton').disabled=true;
    const config={name:$('name').value,objective:$('objective').value,policy:$('policy').value,games:Number($('games').value),seed:Number($('seed').value),notes:$('notes').value,changes,baseline};
    try { const job=await api('/api/experiments',config); try { localStorage.setItem('terrors-preset',JSON.stringify(config)); } catch (_) {} await history(); await selectJob(job.id,true); }
    catch(e){error(e.message);} finally{$('runButton').disabled=false;}
  });
  $('resumeLatest').addEventListener('click',()=>{if(latestExperiment)selectJob(latestExperiment,true);});
  $('refresh').addEventListener('click',()=>history().then(()=>selected&&selectJob(selected)).catch(e=>error(e.message)));
  for (const action of ['pause','resume']) $(action).addEventListener('click',async()=>{try{await api(`/api/experiments/${selected}/${action}`,{}); await selectJob(selected);}catch(e){error(e.message);}});
  $('compare').addEventListener('click',()=>{
    const m=currentJob.manifest; baseline=selected; for (const id of ['objective','policy','games','seed']) $(id).value=m[id];
    changes=structuredClone(m.changes||[]);renderChanges();objectiveChanged(); $('baselineInfo').hidden=false;$('clearBaseline').hidden=false;
    $('baselineInfo').textContent=`Paired with ${m.name||m.objective}. Add a change, then run on the same seeds.`;
    $('name').value=`Variant of ${m.name||m.objective}`; $('variantKind').closest('details').open=true; $('variantKind').focus();
  });
  $('gameFilter').addEventListener('change',gameOptions); $('eventFilter').addEventListener('change',renderTrace);
  $('replayButton').addEventListener('click',async()=>{
    $('replayButton').disabled=true;
    try{const r=await api(`/api/experiments/${selected}/replay?index=${$('gameIndex').value}`);trace=r.trace;$('replayClues').replaceChildren();if(r.inspection){$('replayClues').append(node('p','Investigation clues: '+r.inspection.tags.join(', ')),node('p',r.inspection.classification,'hint'));for(const pattern of r.inspection.repeated_actions)$('replayClues').append(node('p',pattern.kind+' on card #'+pattern.card+' repeated '+pattern.count+' times.'));}if(r.baseline_divergence){const d=node('details');d.append(node('summary','First recorded difference from baseline · event '+r.baseline_divergence.event_index),node('pre',JSON.stringify(r.baseline_divergence,null,2)));$('replayClues').append(d);}$('replayPanel').hidden=false;$('replayTitle').textContent=`Verified replay · seed ${r.seed} · ${r.win_status}`;renderTrace();}
    catch(e){error(e.message);}finally{$('replayButton').disabled=false;}
  });
  $('inspectLosses').addEventListener('click',async()=>{if(!selected)return;const button=$('inspectLosses');button.disabled=true;try{const report=await api(`/api/experiments/${selected}/triage?offset=${triageOffset}`);$('triagePanel').replaceChildren(node('p',report.inspected_games+' inspected of '+report.eligible_games+' losses or diagnostics'),node('p',report.scope,'hint'));for(const [tag,seeds] of Object.entries(report.groups))$('triagePanel').append(node('p',tag+': seeds '+seeds.join(', ')));triageOffset=report.next_offset??0;button.textContent=report.next_offset==null?'Inspect from the beginning':'Inspect next 10 losses or diagnostics';}catch(e){error(e.message);}finally{button.disabled=false;}});
  $('printReport').addEventListener('click',()=>window.print());
}
boot().catch(e=>error(e.message));
