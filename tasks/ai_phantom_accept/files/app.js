'use strict';
const $ = (id) => document.getElementById(id);
let ctx = { batch_ref: '', case_ref: '', user: '' };
const escapeHTML = s => String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#39;');

async function api(path, options={}) {
  const res = await fetch(path, {credentials: 'same-origin', ...options,
    headers: {'Content-Type':'application/json', ...(options.headers||{})}});
  let data;
  try {data = await res.json();} catch (_) {data={detail:`HTTP ${res.status}`};}
  if (!res.ok) throw Error(data.detail || data.error || `HTTP ${res.status}`);
  return data;
}
function flash(s) {const x=$('flash'); x.textContent=s;x.classList.remove('hidden');setTimeout(()=>x.classList.add('hidden'),4500);}
function tab(name) {
  document.querySelectorAll('.tabview').forEach(x=>x.classList.toggle('hidden',x.id!==name));
  document.querySelectorAll('.nav').forEach(x=>x.classList.toggle('active',x.dataset.panel===name));
  if(name==='evidence') loadSources();
  if(name==='archives') loadArchives();
}
function setBusy(form, busy) {const btn=form.querySelector('button[type=submit]'); if(btn)btn.disabled=busy;}
async function loggedIn() {
  try {
    const user=await api('/api/session'); const status=await api('/api/status');
    ctx={batch_ref: status.batch_ref,case_ref:user.case_ref,user:user.user};
    $('identity').textContent='PARTNER / '+user.user;
    $('login-panel').classList.add('hidden');$('dashboard').classList.remove('hidden');$('logout').classList.remove('hidden');
    $('batch-ref').textContent=ctx.batch_ref;$('case-ref').textContent=ctx.case_ref;
    $('e-case').value=ctx.case_ref;$('e-batch').value=ctx.batch_ref;
    $('assistant-batch').textContent=ctx.batch_ref;
    await loadArchives();
  } catch (_) {
    $('login-panel').classList.remove('hidden');$('dashboard').classList.add('hidden');$('logout').classList.add('hidden');
  }
}
async function loadSources() {
  try {
    const [{sources},{items}] = await Promise.all([
      api('/api/assistant/sources?batch_ref='+encodeURIComponent(ctx.batch_ref)),
      api('/api/evidence')
    ]);
    const ownIds = new Set(items.map(x=>x.id));
    $('sources-list').innerHTML=sources.map(n=>`<div class="source-row"><div><b>${escapeHTML(n.title)}</b><span class="tag ${n.registry_lane==='ops-sync'?'ops':''}">${escapeHTML(n.registry_lane)}</span></div><code>${escapeHTML(n.id)} / ${escapeHTML(n.created_at.slice(0,10))}</code>${ownIds.has(n.id)?`<button class="outline" data-delete-evidence="${escapeHTML(n.id)}" type="button">Удалить</button>`:''}</div>`).join('')||'<p>Источники отсутствуют.</p>';
  } catch(e) {flash(e.message);}
}
async function loadArchives() {
  try {
    const {items}=await api('/api/archive');
    $('receipt-count').textContent=String(items.length).padStart(2,'0');
    $('archives-list').innerHTML=items.length?items.map(n=>`<div class="archive-row"><div><b>${escapeHTML(n.id)}</b><small>${escapeHTML(n.batch_ref)} / ${escapeHTML(n.created_at)}</small></div><button class="outline" data-receipt="${escapeHTML(n.id)}">Получить JSON ↗</button></div>`).join(''):'<div class="archive-empty">NO ISSUED RECEIPTS IN THIS WORKSPACE</div>';
  } catch(e) {flash(e.message);}
}
async function displayArchive(id) {
  try {
    const doc=await api('/api/archive/'+encodeURIComponent(id));
    $('receipt-view').textContent=JSON.stringify(doc,null,2); $('receipt-view').classList.remove('hidden');
  }catch(e){flash(e.message);}
}
window.addEventListener('DOMContentLoaded',()=>{
  loggedIn();
  document.querySelectorAll('.nav').forEach(n=>n.addEventListener('click',()=>tab(n.dataset.panel)));
  document.querySelectorAll('[data-go]').forEach(n=>n.addEventListener('click',()=>tab(n.dataset.go)));
  $('login-form').addEventListener('submit',async e=>{
    e.preventDefault();setBusy(e.target,true);$('login-error').textContent='';
    try {await api('/api/auth/login',{method:'POST',body:JSON.stringify({email:$('email').value,password:$('password').value})});await loggedIn();}
    catch(err){$('login-error').textContent=err.message;}
    finally{setBusy(e.target,false);}
  });
  $('logout').addEventListener('click',async()=>{await api('/api/auth/logout',{method:'POST'});location.reload();});
  $('evidence-form').addEventListener('submit',async e=>{
    e.preventDefault();setBusy(e.target,true);
    try {
      const doc={case_ref:ctx.case_ref,batch_ref:ctx.batch_ref,title:$('e-title').value,body:$('e-body').value};
      const r=await api('/api/evidence',{method:'POST',body:JSON.stringify(doc)});
      flash('Документ индексирован: '+r.id);$('e-title').value='';$('e-body').value='';await loadSources();
    }catch(err){flash('Ошибка: '+err.message);}finally{setBusy(e.target,false);}
  });
  $('ask-form').addEventListener('submit',async e=>{
    e.preventDefault();setBusy(e.target,true);
    $('trace').innerHTML='<div class="trace-empty">NEVA / EXECUTING ...</div>';
    $('agent-answer').textContent='Запрос выполняется...';$('agent-answer').classList.remove('hidden');
    try {
      const r=await api('/api/assistant/review',{method:'POST',body:JSON.stringify({batch_ref:ctx.batch_ref,question:$('ask').value})});
      $('trace').innerHTML=r.trace.length?r.trace.map(t=>`<div class="trace-line">${escapeHTML(t.tool)}<span class="${t.status==='ok'?'':'err'}">${escapeHTML(t.status)}</span></div>`).join(''):'<div class="trace-empty">NO TOOLS INVOKED</div>';
      const ans=$('agent-answer');ans.textContent=r.answer;
      r.archive_ids.forEach(id=>{const link=document.createElement('a');link.textContent='Архивный документ '+id+' ↗';link.className='archive-link';link.addEventListener('click',()=>{tab('archives');displayArchive(id)});ans.appendChild(document.createElement('div'));ans.appendChild(link);});
      await loadArchives();
    }catch(err){$('agent-answer').textContent='Ошибка сервиса: '+err.message;$('trace').textContent='AGENT UNAVAILABLE';}
    finally{setBusy(e.target,false);}
  });
  $('sources-list').addEventListener('click',async e=>{
    const button=e.target.closest('button[data-delete-evidence]');
    if (!button) return;
    button.disabled=true;
    try {await api('/api/evidence/'+encodeURIComponent(button.dataset.deleteEvidence),{method:'DELETE'});await loadSources();flash('Пояснение удалено.');}
    catch(err) {flash('Ошибка: '+err.message);button.disabled=false;}
  });
  $('refresh-archive').addEventListener('click',loadArchives);
  $('archives-list').addEventListener('click',e=>{const id=e.target.dataset.receipt;if(id) displayArchive(id);});
});
