"""Tracker loopback UI, intake, archives and reversible edits."""
from pathlib import Path
import argparse,base64,hashlib,json,os,secrets,stat,sys,time,webbrowser,re
from http.server import BaseHTTPRequestHandler,HTTPServer
PAGE=r'''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>JOB-PLACEHOLDER · Saved application</title><style>
*{box-sizing:border-box}body{margin:0;font:16px/1.5 system-ui,sans-serif;color:#38271f;background:#f4eadb}main{max-width:1180px;margin:auto;padding:25px 4%}header,.row,footer{display:flex;gap:12px;align-items:center;flex-wrap:wrap}header,.spread{justify-content:space-between}header{border-bottom:1px solid #d6c2aa;padding-bottom:18px}strong{font-size:18px}small,label{font-size:14px;color:#715442}em{font:600 13px system-ui;letter-spacing:1px;text-transform:uppercase;color:#715442}button,a,input{font:inherit;color:inherit}a,button{background:#fffaf1;border:1px solid #c6ae94;border-radius:10px;display:inline-flex;align-items:center;justify-content:center;padding:10px 15px;text-decoration:none;font-weight:600;cursor:pointer;transition:.16s}a:hover,button:hover{background:#efddc8;transform:translateY(-1px)}.dark,header b{background:#593a2a;color:#fff9ef;border-color:#593a2a}.dark:hover{background:#39271e}header b{padding:7px 12px;border-radius:10px;margin-right:8px}button:disabled{opacity:.55;cursor:wait}button:focus-visible,a:focus-visible,input:focus-visible,summary:focus-visible{outline:3px solid #8e583a;outline-offset:3px}
h1{font:44px Georgia;margin:24px 0 18px}h2{font-size:clamp(25px,3vw,34px);line-height:1.16;letter-spacing:-.8px;margin:10px 0 15px}h3{font-size:22px;margin:0}p{margin:6px 0}section{display:grid;grid-template-columns:31% 1fr;background:#e7d6bd;border-radius:22px;overflow-wrap:anywhere}aside,article,dialog{min-width:0;padding:24px;border-radius:20px}article,dialog{background:#fff9ef;border:1px solid #d9c6af;color:inherit}aside{padding:18px}.selected{margin-top:15px;border-radius:13px;padding:17px;background:#d8bd9d;border-left:4px solid #593a2a}.selected p{margin:10px 0 16px;line-height:1.35}.badge{background:#f9efdc;color:#503421;border-radius:18px;padding:6px 12px;font-size:14px;font-weight:650}.saved{background:#593a2a;color:#fff9ef}.links{margin:20px 0}.links a{flex:auto;font-size:15px}.links a:after{content:'↗';padding-left:9px}hr{border:none;border-top:1px solid #ddcab2;margin:19px 0}.box{background:#f3e7d6;border-radius:13px;padding:15px;margin:12px 0}.box{overflow-wrap:anywhere}.box span{min-width:0;max-width:100%}summary{font-weight:600;cursor:pointer;margin:14px 0}footer{justify-content:flex-end;margin-top:18px}dialog{width:min(570px,94vw);max-height:92vh;box-shadow:0 20px 90px #36211344}dialog::backdrop{background:#39271e66}input{display:block;width:100%;padding:10px 12px;margin:4px 0 11px;border:1px solid #bea48b;background:#fffdf8;border-radius:8px}input[type=file]{font-size:14px}label{display:block;font-weight:600}#error{color:#922d14;font-weight:600}#notice{min-height:24px;color:#674328}#helper{margin-top:20px}pre{font:inherit;white-space:pre-wrap}.plain{padding:0;border:none;background:none;text-decoration:underline;text-underline-offset:3px;font-size:14px}
@media(max-width:750px){main{padding:16px}section{display:block}aside,article{padding:16px}.selected{margin-top:7px;padding:12px}.selected p{margin:4px 0 9px}h1{font-size:35px}dialog{padding:16px}}@media(prefers-reduced-motion:reduce){*{transition:none!important}}

[hidden]{display:none!important}input[type=file]{display:none}#err{color:#8b301a}#role{font-size:clamp(24px,3vw,33px)}.wrap{overflow-wrap:anywhere}#details{overflow-wrap:anywhere}#versions button{padding:6px 10px}#company{font-size:23px}dialog{overflow-wrap:anywhere}#findJob{width:100%;margin:0 0 12px;padding:13px;border:1px solid #96785d;background:#fffaf1;border-radius:12px;font-size:16px}#cards{display:grid;gap:10px;max-height:70vh;overflow:auto;padding:3px}.jobCard{display:grid;width:100%;gap:6px;text-align:left;white-space:normal;background:#fff8ec;padding:13px;border:1px solid #cfb89c;border-radius:14px;font-weight:400;line-height:1.32;overflow-wrap:anywhere}.jobCard[aria-current=true]{background:#dabf9f;border-color:#775139;box-shadow:inset 4px 0 #583723}.jobCard strong{font-size:18px}.jobCard small{font-size:13px;color:#513924}.jobCard:hover,.jobCard:focus-visible{background:#efdec5;color:#36251b}.jobCard .badge{padding:4px 9px;font-size:13px}button.jobCard{justify-content:stretch;grid-template-columns:minmax(0,1fr);justify-items:stretch;align-content:start;text-align:left}section{grid-template-columns:34% minmax(0,1fr)}aside{padding:13px}h1{margin:12px 0;font-size:36px}#notice{font-size:14px;margin:8px 0} @media(max-width:750px){#cards{max-height:38vh}}</style>
<main><header><strong><b>J</b> Job tracker</strong><small>JOB-PLACEHOLDER · Local tracker</small></header>
<div class="row spread"><h1>Applications</h1><div class=row><button id=retryMove hidden>Retry routing</button><button id=cleanup>Cleanup</button><button id=trash>Trash</button></div></div>
<dialog id=cleanBox><h3>Cleanup</h3><p>Cancelled drafts only. Restore returns a draft for review. Files are in the Cleanup folder.</p><div id=drafts></div><p id=cleanStatus role=status></p><footer><button id=closeClean>Close</button></footer></dialog>
<dialog id=confirmClean><h3 id=cleanHeading></h3><p id=cleanTarget></p><p id=cleanWarning></p><footer><button id=keepDraft autofocus>Go back</button><button id=doClean class=dark></button></footer></dialog>
<dialog id=records><h3 id=libraryTitle></h3><div id=items></div><p id=libNotice role=status></p><footer><button id=done>Close</button></footer></dialog>
<dialog id=purgeDialog><h3>Permanently delete this job?</h3><strong id=purgeName></strong><p>This permanently removes the local record, full JD, PDF and all edited versions. You cannot undo this. Drive originals stay untouched. Tracker keeps only the job number and a reference to prevent reimport.</p><label><span id=purgeLabel></span><input id=purgeText autocomplete=off></label><footer><button id=abortPurge autofocus>Cancel</button><button id=purgeNow class=dark disabled>Permanently Delete</button></footer></dialog><dialog id=confirmTrash><h3>Move to Trash?</h3><strong id=targetName></strong><p>You can restore this job, its PDF and full job description from local Trash. Drive files stay unchanged.</p><footer><button id=keepJob autofocus>Cancel</button><button id=moveJob class=dark>Move to Trash</button></footer></dialog><p id=notice role=status>Waiting for the sample résumé and job description…</p>
<section><aside><input type=search id=findJob style="font-size:14px" aria-label="Search by job ID, company, role or received date" placeholder="Job ID, company, role or received date"><div id=cards></div><small id=emptyList role=status></small></aside>
<article id=details hidden><div class="row spread"><h3 id=company></h3><div class=row><span class="badge phase">Pending</span><button id=edit>Edit</button><button id=removeJob hidden>Delete</button></div></div>
<h2 id=role></h2><small id=when></small>
<div class="row links"><button class=dark id=post>Open Job Posting ↗</button><button id=portal>Open Careers Portal ↗</button><button id=add>Add Careers Portal</button></div>
<div class="row spread"><strong>Job description</strong><button id=jd>View JD</button></div>
<hr><strong>Résumé</strong><div class="box row spread"><span><b id=name></b><br><small id=subtitle></small></span><button id=download>Download PDF</button><button id=undo>Undo removal</button></div>
<p id=sourceFile></p><footer id=reviewActions hidden><small>Approve saves and moves both files to Approved. Cancel moves them to Cleanup.</small><button id=decline>Cancel</button><button class=dark id=approve>Approve</button></footer><details id=history><summary>Previous versions</summary><div id=versions></div></details>
</article></section>
<div id=helper class="row spread"><small>Local edits only · The approved archive and Drive files stay unchanged.</small><button hidden id=sample class=plain>Download sample replacement PDF</button></div></main>
<dialog id=editor><form id=form novalidate><h3>Edit saved application</h3><p id=summary></p>
<label>Company<input id=ec maxlength=160></label><label>Role<input id=er maxlength=240></label><label>Posting URL (optional)<input type=url id=ep maxlength=8192></label><label>Careers portal URL (optional)<input type=url id=eu maxlength=8192 placeholder="Leave blank to remove"></label>
<small>Use full HTTPS links. No links open during Save.</small>
<div class=box><b id=staged></b><div class=row style="margin:9px 0"><button type=button id=remove>Remove PDF</button><button type=button id=upload>Upload New PDF</button><button type=button id=revert>Undo</button></div><input type=file id=pick accept=".pdf,application/pdf"><small>Use only a marked JOB-PLACEHOLDER sample PDF up to 2 MB. Removing detaches the Tracker copy. Earlier versions remain available.</small></div>
<p id=err role=alert></p><footer><button id=cancel type=button>Cancel</button><button id=save class=dark>Save</button></footer></form></dialog>
<dialog id=reader><button style="float:right" onclick="document.getElementById('reader').close()">Close</button><h3>Job description</h3><pre id=jdtext></pre></dialog>
<script>
const $=id=>document.getElementById(id);
let rec,stage=null,busy=false;
function download(blob,name){const u=URL.createObjectURL(blob),a=document.createElement('a');a.href=u;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),30000)}
function openLink(u){const l=new URL(u);if(l.protocol==='https:'&&!l.username&&!l.password&&l.hostname.includes('.')&&!/^[0-9.]+$/.test(l.hostname))window.open(l.href,'_blank','noopener,noreferrer')}
$('retryMove').onclick=async()=>{try{await api('retrymove');location.reload()}catch(e){$('notice').textContent='Still blocked. Check folder identity, file access and naming conflicts.'}};
async function api(action,params={}){
 const r=await fetch('/'+action,{method:'POST',headers:{'X-Intake':'__TOKEN__'},body:JSON.stringify(params),cache:'no-store'});
 if(!r.ok)throw Error('Request failed. Reload to verify the saved record.');
 const result=await r.json();if(result.error){if(result.error.includes('retry routing'))$('retryMove').hidden=false;throw Error(result.error)}return result
}
function paint(r,message){
 document.title=r.job+' | Local intake';
 const pending=r.state==='Pending';
 document.querySelectorAll('.phase').forEach(x=>{x.textContent=pending?'Pending':'Saved';x.classList.toggle('saved',!pending)});
 $('reviewActions').hidden=!pending;$('edit').hidden=$('sample').hidden=pending;
 $('removeJob').hidden=pending;rec=r;$('details').hidden=false;$('notice').textContent=message;
 $('company').textContent=r.company||'Company not provided';$('role').textContent=r.role||'Role not provided';
 const date=timeText;
 $('when').textContent='Received '+date(r.received)+(pending?'':' · Saved '+date(r.approved))+(r.rev?' · Edited '+date(r.at):'');
 $('sourceFile').hidden=r.active===0;$('sourceFile').textContent='Received file · '+r.receivedName;
 $('post').hidden=!r.posting;$('post').title=r.posting;$('portal').title=r.portal;$('add').hidden=pending||!!r.portal;$('portal').hidden=!r.portal;
 $('name').textContent=r.active===null?'No PDF attached':r.active===0?r.receivedName:r.job+'-Replacement-'+r.active+'.pdf';
 $('subtitle').textContent=r.active===null?'Use Edit to upload later.':r.active===0?(pending?'Ready for your approval':'Original approved copy'):'Local replacement';
 $('download').hidden=pending||r.active===null;$('undo').hidden=r.active!==null;
 $('history').hidden=!r.revisions.length;$('versions').replaceChildren();
 for(const x of [...r.revisions].reverse()){
 const div=document.createElement('div'),label=document.createElement('small'),btn=document.createElement('button');
 div.className='box row spread';label.textContent=(x.rev?'Edit '+x.rev:'Approved')+' · '+(x.active===null?'No PDF':x.active?'PDF '+x.active:'Original PDF')+' · '+new Date(x.at).toLocaleString();div.append(label);
 if(x.active!==null){const dl=document.createElement('button');dl.textContent='Download';dl.onclick=()=>getPdf(x.active);div.append(dl)}
 btn.textContent='Restore version';btn.onclick=()=>{if(confirm('Restore the job details, links and attachment for this version? The current version will be retained.'))commit({action:'restore',target:x.rev})};div.append(btn);$('versions').append(div)
 }
}
async function getPdf(id){try{const d=await scoped(rec,'pdf',{rev:rec.rev,id});download(new Blob([Uint8Array.from(atob(d.pdf),x=>x.charCodeAt(0))],{type:'application/pdf'}),d.name)}catch(e){$('notice').textContent=e.message}}
$('post').onclick=e=>{if(e.isTrusted&&rec.posting)openLink(rec.posting)};
$('portal').onclick=e=>{if(e.isTrusted&&rec.portal)openLink(rec.portal)};
$('jd').onclick=()=>{$('jdtext').textContent=rec.jd;$('reader').showModal()};
$('download').onclick=()=>getPdf(rec.active);
function stageFile(x){stage=x;$('err').textContent='';$('staged').textContent=x===false?'Detach on Save':x?'New PDF · '+x.name:$('name').textContent;
 $('remove').disabled=x===false||(!x&&rec.active===null);$('revert').hidden=x===null}
$('edit').onclick=()=>{if(busy)return;$('form').reset();$('summary').textContent=$('company').textContent+' · '+$('role').textContent;$('ec').value=rec.company;$('er').value=rec.role;$('ep').value=rec.posting;$('eu').value=rec.portal;stageFile(null);$('editor').showModal()};
$('add').onclick=()=>{$('edit').click();$('eu').focus()};
$('upload').onclick=()=>{$('pick').value='';$('pick').click()};
$('pick').onchange=()=>{if($('pick').files.length)stageFile($('pick').files[0])};
$('remove').onclick=()=>stageFile(rec.active===null?null:false);
$('revert').onclick=()=>stageFile(null);
$('cancel').onclick=()=>$('editor').close();$('editor').onclose=()=>{stage=null;$('form').reset()};
$('editor').oncancel=e=>{if(busy)e.preventDefault()};
$('undo').onclick=()=>commit({action:'undo'});
async function commit(payload){
 if(busy)return;busy=true;
 const file=stage;
 for(const el of $('form').elements)el.disabled=true;
 try{
 if(payload.action==='upload'){
 if(!file||!file.name.toLowerCase().endsWith('.pdf')||file.size>2000000||file.size<500||file.type&&file.type!=='application/pdf')throw Error('Choose a JOB-PLACEHOLDER test PDF up to 2 MB.');
 const bytes=new Uint8Array(await file.arrayBuffer());let s='';for(let n=0;n<bytes.length;n+=16384)s+=String.fromCharCode(...bytes.subarray(n,n+16384));payload.pdf=btoa(s)
 }
 const next=await scoped(rec,'save',{rev:rec.rev,...payload});$('editor').close();paint(next,'Changes verified locally. Original archive preserved.');await refreshCards()
 }catch(e){$($('editor').open?'err':'notice').textContent=e.message}
 finally{busy=false;for(const el of $('form').elements)el.disabled=false}
}
$('form').onsubmit=e=>{e.preventDefault();commit({action:stage===false?'detach':stage?'upload':'keep',company:$('ec').value.trim(),role:$('er').value.trim(),posting:$('ep').value.trim(),portal:$('eu').value.trim()})};
let pendingVersion='',checking=false,stop=false;
let purgeTarget=null;
function askPurge(x){
 if(!x.trash)return;
 purgeTarget=x;
 $('purgeName').textContent=jobLabel(x);
 $('purgeLabel').textContent='Type JOB-'+x.n+' to confirm';
 $('purgeText').value='';
 $('purgeNow').disabled=true;
 $('purgeDialog').showModal();
}
$('purgeText').oninput=()=>{$('purgeNow').disabled=!purgeTarget||$('purgeText').value!=='JOB-'+purgeTarget.n};
$('abortPurge').onclick=()=>$('purgeDialog').close();
$('purgeDialog').onclose=()=>{purgeTarget=null};
$('purgeNow').onclick=()=>{
 const x=purgeTarget;
 if(!x||!x.trash||$('purgeText').value!=='JOB-'+x.n)return;
 $('purgeDialog').close();
 return changeJob('purge',x);
};
let chosen=null;
function jobLabel(x){return 'JOB-'+x.n+' · '+(x.company||'Company not provided')+' — '+(x.role||'Role not provided')}
function askDelete(x){
 chosen=x;
 $('targetName').textContent=jobLabel(x);
 $('confirmTrash').showModal();
}
$('keepJob').onclick=()=>$('confirmTrash').close();
$('confirmTrash').onclose=()=>{chosen=null};
async function changeJob(action,x){
 if(busy||!x)return;
 busy=true;
 try{
  const result=await api(action,{n:x.n,stamp:x.stamp,...(action==='purge'?{confirm:'JOB-'+x.n}:{})});
  if(result.state==='Changed'){location.reload();return}
  if($('records').open)await listJobs(true);
  if(action==='trash'){rec=null;$('details').hidden=true}
  await refreshCards();
  $('libNotice').textContent=action==='purge'?'Permanently deleted locally.':action==='restore'?'Restored to applications.':'Moved to Trash. You can restore it anytime.';
 }catch(e){$('libNotice').textContent=$('notice').textContent=e.message}
 finally{busy=false}
}
$('moveJob').onclick=()=>{const x=chosen;$('confirmTrash').close();return changeJob('trash',x)};
async function listJobs(trash){
 $('libraryTitle').textContent='Trash';
 if(!$('records').open)$('records').showModal();
 $('items').replaceChildren();
 $('libNotice').textContent='Checking local records...';
 try{
  const rows=(await api('records')).items.filter(x=>x.trash===trash);
  $('libNotice').textContent=rows.length?'':trash?'Trash is empty.':'No saved jobs.';
  for(const x of rows){
   const div=document.createElement('div'),label=document.createElement('p');
   div.className='selected'; label.textContent=jobLabel(x);div.append(label);
   function button(text,cb){const b=document.createElement('button');b.textContent=text;b.onclick=cb;div.append(b)}
   if(trash){button('Restore',()=>changeJob('restore',x));button('Permanently Delete',()=>askPurge(x))}
   else{
    if(!pendingVersion)button('Open',()=>changeJob('open',x));
    button('Delete',()=>askDelete(x));
   }
   $('items').append(div);
  }
 }catch(e){$('libNotice').textContent=e.message}
}

let cleanChoice=null;
function chooseDraft(x,op){
 const remove=op==='forget';
 cleanChoice={x,op};
 $('cleanTarget').textContent=jobLabel(x);
 $('cleanHeading').textContent=remove?'Delete from Cleanup?':'Restore to Pending?';
 $('cleanWarning').textContent=remove?'This removes the local card permanently. It cannot be restored from Tracker. The original Drive files stay untouched and will not be reimported.':'Tracker will move the verified pair back to the inbox. You still decide whether to approve it.';
 $('doClean').textContent=remove?'Delete from Cleanup':'Restore to Pending';
 $('confirmClean').showModal()
}
$('keepDraft').onclick=()=>{cleanChoice=null;$('confirmClean').close()};
$('doClean').onclick=async()=>{
 if(!cleanChoice||busy)return;
 const {x,op}=cleanChoice;cleanChoice=null;busy=true;
 $('confirmClean').close();
 try{
  const reply=await api(op,{n:x.n,stamp:x.stamp,...(op==='forget'?{confirm:'JOB-'+x.n}:{})});
  if(reply.state==='Changed'){location.reload();return}
  if(reply.state==='Queued'){
   $('cleanBox').close();
   if(!pendingVersion)location.reload();
   else $('notice').textContent='Restored. Review the current job first.';
  }else await showCleanup('Removed from Cleanup. Drive files unchanged.')
 }catch(e){$('cleanStatus').textContent=e.message}
 finally{busy=false}
};
async function showCleanup(note=''){
 if(!$('cleanBox').open)$('cleanBox').showModal();
 $('drafts').replaceChildren();$('cleanStatus').textContent='Checking drafts...';
 try{
  const {items}=await api('cleanup');
  for(const x of items){
   const block=document.createElement('div');block.className='box';
   const title=document.createElement('strong');title.textContent=jobLabel(x);
   const meta=document.createElement('p');meta.textContent='Received '+timeText(x.received);
   const file=document.createElement('p');file.textContent=x.filename;
   const row=document.createElement('div');row.className='row';
   function action(label,fn){const btn=document.createElement('button');btn.textContent=label;btn.onclick=fn;row.append(btn)}
   action('View JD',async()=>{try{
    const data=await api('draftjd',{n:x.n,stamp:x.stamp});
    $('jdtext').textContent=data.jd;$('reader').showModal()
   }catch(e){$('cleanStatus').textContent=e.message}});
   action('Restore',()=>chooseDraft(x,'requeue'));
   action('Delete from Cleanup',()=>chooseDraft(x,'forget'));
   block.append(title,meta,file,row);$('drafts').append(block)
  }
  $('cleanStatus').textContent=note||(items.length?'':'No cancelled drafts.')
 }catch(e){$('cleanStatus').textContent=e.message}
}
$('cleanup').onclick=()=>showCleanup();
$('closeClean').onclick=()=>$('cleanBox').close();
$('trash').onclick=()=>listJobs(true);
$('done').onclick=()=>$('records').close();
$('removeJob').onclick=()=>askDelete(rec);

let incoming=null,loaded=false,allCards=[],watchTimer;
const scoped=(x,op,args={})=>api('card',{n:x.n,stamp:x.stamp,op,args});
function indiaTime(v){
 const fields=new Intl.DateTimeFormat('en-GB',{timeZone:'Asia/Kolkata',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23'}).formatToParts(v);
 const {day,month,year,hour,minute,second}=Object.fromEntries(fields.map(p=>[p.type,p.value]));
 const name='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ')[Number(month)-1];
 const dayText=Number(day)+' '+name+' '+year;
 const clock=(Number(hour)%12||12)+':'+minute;
 const suffix=Number(hour)<12?'AM':'PM';
 const label=dayText+', '+clock+':'+second+' '+suffix+' IST';
 return {label,keys:[label,dayText,day+' '+name+' '+year,[year,month,day].join('-'),[day,month,year].join('/'),[+day,+month,year].join('/'),clock+' '+suffix,hour+':'+minute+':'+second]};
}
function timeText(v){return Number.isFinite(v)?indiaTime(v).label:'Awaiting match'}
function filtered(rows,q){
 const key=q.trim().toLowerCase();
 return rows.filter(x=>{
 const fields=['JOB-'+x.n,x.company,x.role];
 if(Number.isFinite(x.received))fields.push(...indiaTime(x.received).keys);
 return fields.some(t=>(t||'').toLowerCase().includes(key))
})
}
function renderCards(){
 const rows=filtered(allCards,$('findJob').value||'');
 $('cards').replaceChildren();
 $('emptyList').textContent=rows.length?'':allCards.length?'No matches. Try another ID, company, role or received date.':'Waiting for your first job.';
 for(const x of rows){
  const b=document.createElement('button');
  b.className='jobCard';b.setAttribute('aria-current',String(rec?.job==='JOB-'+x.n));
  const part=(tag,t,cls='')=>{const el=document.createElement(tag);el.textContent=t;el.className=cls;b.append(el);return el};
  const top=part('small','JOB-'+x.n,'row spread');
  const badge=document.createElement('span');badge.className='badge'+(x.state==='Saved'?' saved':'');badge.textContent=x.state;top.append(badge);
  part('strong',x.company||'Company not provided');part('span',x.role||'Role not provided');part('small','Received · '+timeText(x.received));
  b.onclick=()=>selectCard(x);$('cards').append(b);
 }
}
$('findJob').oninput=renderCards;
async function selectCard(x){
 if(busy||checking)return;
 busy=true;
 try{
  if(x.state==='Failed'){$('details').hidden=true;rec=x;$('notice').textContent=x.message}
  else if(x.state==='Pending')paint(x,'Review the JD and confirm the source before approval.');
  else paint(await scoped(x,'state'),'Saved locally.');
  renderCards()
 }catch(e){$('notice').textContent=e.message}
 finally{busy=false}
}
async function refreshCards(){
 try{
  const saved=(await api('records')).items.filter(x=>!x.trash).map(x=>({...x,state:'Saved'}));
  allCards=[...saved,...(incoming?[incoming]:[])].sort((a,b)=>b.n-a.n);loaded=true;
  if(!rec&&incoming?.state==='Pending')paint(incoming,'Review the JD and confirm the source before approval.');
  renderCards()
 }catch(e){$('notice').textContent='Unable to verify the job list. Reload to retry.'}
}
async function watchNext(){
  clearTimeout(watchTimer);
  if(busy || checking || document.querySelector('dialog[open]')){
    watchTimer=setTimeout(watchNext,1800);return;
  }
  try{
    const next=await api('next');
    if(next.state==='Changed'){
      clearTimeout(watchTimer);
      if(!busy && !document.querySelector('dialog[open]'))location.reload();
      else $('notice').textContent='New job detected. Reload before making further edits.';
      return;
    }
    if(next.state==='Pinned')return;
    if($('notice').textContent.startsWith('Inbox unavailable'))$('notice').textContent='Watching for new jobs.';
  }catch(e){
    $('notice').textContent='Inbox unavailable. Retrying automatically. Reload if another tab switched jobs.';
  }
  watchTimer=setTimeout(watchNext,2500);
}
async function intake(action='state'){
 if(stop||checking||busy&&action!=='state'||action!=='state'&&rec?.state!=='Pending')return;
 checking=true;
 try{
  const r=await api(action,action==='state'?{}:{version:pendingVersion});
  if(r.state==='Pending'){
   incoming={...r,n:Number(r.job.slice(4))};if(r.version!==pendingVersion)paint(r,'Review the job description before approving. No application will be submitted.');
   pendingVersion=r.version;await refreshCards();
  }else if(r.state==='Saved'){
   stop=true;watchTimer=setTimeout(watchNext,1800);pendingVersion='';incoming=null;paint(r,action==='approve'?'Saved and verified. Pair moved to Approved locally. Drive sync may take time.':'Saved locally. No application submitted.');
  }else{
   incoming=r.state==='Failed'&&/^JOB-[0-9]+$/.test(r.job)?{...r,n:Number(r.job.slice(4))}:null;
   pendingVersion='';if(!rec||rec.state!=='Saved'){rec=null;$('details').hidden=true}$('notice').textContent=r.message;
   if($('reader').open)$('reader').close();
   stop=r.state!=='Watching';if(r.state==='Cancelled'){watchTimer=setTimeout(watchNext,1800);await showCleanup()}
  }
   if(r.state!=='Pending'&&(r.state!=='Watching'||!loaded))await refreshCards()
 }catch(e){stop=true;$('notice').textContent=e.message;$('details').hidden=true}
 finally{checking=false;if(!stop&&!pendingVersion)setTimeout(()=>intake(),1100)}
}
$('approve').onclick=()=>intake('approve');
$('decline').onclick=()=>intake('cancel');
intake();
</script></html>'''
JOB={'job_id':'JOB-PLACEHOLDER','pdf_filename':'JOB-PLACEHOLDER-Resume.pdf'}
PDF=JOB['pdf_filename']
TXT='JOB-PLACEHOLDER-Handoff.txt'
BASE=Path(__file__).resolve().parent
OUT=BASE/'JOB-PLACEHOLDER-Approved'
COPY='JOB-PLACEHOLDER-Approved.pdf'
NOTE='JOB-PLACEHOLDER-JD.txt'
META='JOB-PLACEHOLDER-Record.json'
def check(condition):
    if not condition: raise ValueError('Validation failed')
def sha(data):return hashlib.sha256(data).hexdigest()
def clean(s):
    check(not stat.S_ISLNK(s.st_mode) and not getattr(s,'st_file_attributes',0)&1024)
def directory(path):
    check(path.is_absolute() and '..' not in path.parts and not str(path).startswith(chr(92)*2))
    for part in [*reversed(path.parents),path]:
        s=part.lstat()
        clean(s)
        check(stat.S_ISDIR(s.st_mode))
    return s.st_dev,s.st_ino
def exists(p):
    try:p.lstat();return True
    except FileNotFoundError:return False
def signature(p):
    s=p.lstat()
    clean(s)
    check(stat.S_ISREG(s.st_mode) and s.st_nlink==1)
    return s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns
def read_exact(p,sig):
    check(signature(p)==sig)
    fd=os.open(p,os.O_RDONLY|getattr(os,'O_NOFOLLOW',0)|getattr(os,'O_BINARY',0))
    with os.fdopen(fd,'rb') as f:
        s=os.fstat(f.fileno())
        check(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_size==sig[2])
        if os.name!='nt':check((s.st_dev,s.st_ino)==sig[:2])
        data=f.read(sig[2]+1)
    check(len(data)==sig[2] and signature(p)==sig)
    return data


import ctypes as C
from contextlib import ExitStack,contextmanager
from pathlib import PureWindowsPath
WINROOT=None
DWORD=C.c_uint32
HANDLE=C.c_void_p
class Info(C.Structure):
    _fields_=[(k,DWORD) for k in 'attr c0 c1 a0 a1 w0 w1 vol hi lo links idxhi idxlo'.split()]
if os.name=='nt':
    kernel=C.WinDLL('kernel32',use_last_error=True)
    def api(name,*args,result=C.c_int):
        f=getattr(kernel,name)
        f.argtypes=args
        f.restype=result
        return f
    create=api('CreateFileW',C.c_wchar_p,DWORD,DWORD,HANDLE,DWORD,DWORD,HANDLE,result=HANDLE)
    close=api('CloseHandle',HANDLE)
    info=api('GetFileInformationByHandle',HANDLE,C.POINTER(Info))
    read=api('ReadFile',HANDLE,HANDLE,DWORD,C.POINTER(DWORD),HANDLE)
    seek=api('SetFilePointerEx',HANDLE,C.c_int64,HANDLE,DWORD)
def require(ok):
    if not ok:raise C.WinError(C.get_last_error())
@contextmanager
def pin(p,kind):
    # OPEN_EXISTING, OPEN_REPARSE_POINT. Deny competing renames and file writers.
    directory_handle=kind=='dir'
    access=0x80 if directory_handle else (0x80010000 if kind=='move' else 0x80000000)
    h=create(str(p),access,3 if directory_handle else 1,None,3,0x00200000|(0x02000000 if directory_handle else 0),None)
    require(h!=HANDLE(-1).value)
    try:yield h
    finally:close(h)
def facts(h):
    x=Info()
    require(info(h,C.byref(x)))
    return (x.vol,(x.idxhi<<32)|x.idxlo,(x.hi<<32)|x.lo,x.links,x.attr,(x.w1<<32)|x.w0)
def handle_policy(f,sig,vol):
    check(f[0]==vol and f[1]==sig[1] and f[1]!=0 and f[2]==sig[2] and f[3] in (0,1) and f[4] in (32,128))
    check(sig[4] in (0,1) and (sig[4]==0 or f[3]==1))
def directory_pin(stack,p,vol=None):
    ident=directory(p)
    h=stack.enter_context(pin(p,'dir'))
    f=facts(h)
    check(f[1]!=0 and f[1]==ident[1] and f[4]&16 and not f[4]&1024)
    check(vol is None or f[0]==vol)
    check(directory(p)==ident)
    return f[0]

def observed(p):
    check(p.name in (PDF,TXT))
    if os.name!='nt':return signature(p)
    check(str(p.parent)==str(WINROOT))
    s=p.lstat()
    clean(s)
    check(stat.S_ISREG(s.st_mode) and s.st_ino and s.st_file_attributes in (32,128) and not s.st_reparse_tag and s.st_nlink in (0,1))
    return s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_nlink
def getfile(p,sig):
    check(observed(p)==sig)
    if os.name!='nt':return read_exact(p,sig)
    with ExitStack() as stack:
        vol=directory_pin(stack,p.parent.parent)
        directory_pin(stack,p.parent,vol)
        h=stack.enter_context(pin(p,'read'))
        f=facts(h)
        handle_policy(f,sig,vol)
        buf=C.create_string_buffer(sig[2]+1)
        count=DWORD()
        require(read(h,buf,len(buf),C.byref(count),None))
        check(count.value==sig[2] and facts(h)==f and observed(p)==sig)
        return buf.raw[:count.value]
def unique(pairs):
    check(len(pairs)==len(dict(pairs)))
    return dict(pairs)
def parse(raw):
    m=json.loads(raw.decode('utf-8-sig'),object_pairs_hook=unique)
    from urllib.parse import urlsplit
    check(isinstance(m,dict) and set(m)==set(JOB)|{'pdf_bytes','pdf_sha256','posting_url','jd','company','role'})
    if m['posting_url']!='':url(m['posting_url'])
    check(isinstance(m['jd'],str) and m['jd'].strip() and len(m['jd'].encode('utf-8'))<=128000 and '\0' not in m['jd'])
    check(all(m[k]==v for k,v in JOB.items()))
    for k,limit in [('company',160),('role',240)]:
        value=m[k]
        check(isinstance(value,str) and len(value)<=limit)
        check(not re.search(r'[\x00-\x1f\x7f-\x9f<>\u2028-\u202e\u2066-\u2069]',value))
        check(not value or (value.strip()==value and value in m['jd']))
    check(type(m['pdf_bytes'])==int and 500<=m['pdf_bytes']<=2000000)
    check(re.fullmatch('[0-9a-f]{64}',m['pdf_sha256']))
    return m
def valid(m,data):
    raise RuntimeError('Validator not initialized')
def local(name,limit):
    directory(OUT)
    sig=signature(OUT/name)
    check(0<sig[2]<=limit)
    return read_exact(OUT/name,sig)
def restore():
    rec=json.loads(local(META,2000000),object_pairs_hook=unique)
    check(rec['status']=='Saved' and type(rec['at'])==int and rec['filename']==COPY)
    m=parse(json.dumps(rec['handoff']).encode())
    data=local(COPY,2000000)
    valid(m,data)
    check(local(NOTE,128000)==m['jd'].encode())
    check(type(rec['received'])==int)
    return dict(m,received=rec['received'],at=rec['at'],filename=COPY,status='Saved',pdf=base64.b64encode(data).decode())
def save(m,data,received):
    record=dict(status='Saved',received=received,at=int(time.time()*1000),filename=COPY,handoff=m)
    check(not exists(OUT) and not exists(SIDE) and directory(BASE)==rootid)
    tmp=BASE/('JOB-PLACEHOLDER-Approval-'+secrets.token_hex(16))
    tmp.mkdir()
    directory(tmp)
    for name,content in [(COPY,data),(NOTE,m['jd'].encode()),(META,json.dumps(record,indent=2).encode())]:
        writefile(tmp/name,content)
    check(not exists(SIDE) and directory(BASE)==rootid)
    exclusive(tmp,OUT)
    result=restore()
    check(base64.b64decode(result['pdf'])==data and result['jd']==m['jd'])
    return result
class Intake:
    def __init__(self,root):
        check(root not in OUT.parents and OUT not in root.parents)
        if os.name=='nt':check(str(root)==str(WINROOT) and root!=BASE)
        self.root=root
        self.ident=directory(root)
        self.events=[]
        self.record=None
        self.preview=None
        self.ver=''
        self.inbox='Waiting'
        self.status='Waiting for both files'
        self.last=None
        self.stage='source metadata'
        self.note('Watching','Watching only '+PDF+' and '+TXT+'.')
        if exists(OUT):
            self.inbox='No new scan'
            try:
                self.record=restore()
                self.status='Verified from local archive'
                self.note('Saved','Reopened verified copy. Repeat import blocked.',True)
            except Exception:
                self.note('Blocked','Existing archive incomplete or changed. Nothing overwritten.',True)
    def note(self,state,msg,done=False):
        self.state=state
        self.done=done
        if not self.events or self.events[-1]!=msg:self.events.append(msg)
        if state!='Pending':self.ver=''
    def scan(self):
        check(directory(self.root)==self.ident)
        items={}
        for name,limit in [(PDF,2000000),(TXT,1000000)]:
            path=self.root/name
            if exists(path):
                sig=observed(path)
                check(0<=sig[2]<=limit)
                items[name]=sig
        if len(items)==2:check(items[PDF][1]!=items[TXT][1])
        return items
    def step(self,action,v):
        if action=='cancel' and self.ver and v==self.ver:
            self.note('Cancelled','No PDF read or saved. Restart to review again.',True);return
        self.stage='source metadata'
        files=self.scan()
        self.inbox=' · '.join(files) or 'Waiting for the two filenames'
        if self.last!=files:
            self.last=files
            self.since=time.monotonic()
            self.status='Waiting for a stable pair'
            self.note('Watching','Detected '+str(len(files))+' of 2 files. No PDF bytes read.')
        if len(files)!=2 or time.monotonic()-self.since<2:return
        if self.ver and action=='state':return
        self.stage='handoff fields, JD or PDF size'
        raw=getfile(self.root/TXT,files[TXT])
        m=parse(raw)
        check(m['pdf_bytes']==files[PDF][2] and files==self.scan())
        rev=sha(raw+repr(files).encode())
        if action=='state':
            self.received=int(time.time()*1000)
            self.preview=m
            self.ver=rev
            self.status='ID, filename and size match. Review the supplied JD.'
            self.note('Pending','Metadata matched. Approve to verify the PDF integrity and save locally.')
            return
        check(action=='approve' and v==self.ver==rev)
        self.stage='original PDF integrity, structure or file stability'
        data=getfile(self.root/PDF,files[PDF])
        valid(m,data)
        check(files==self.scan() and getfile(self.root/TXT,files[TXT])==raw)
        self.note('Checking','Original PDF matched the handoff and PDF checks.')
        self.stage='new local archive'
        self.record=save(m,data,self.received)
        self.status='Original PDF and JD verified'
        self.note('Saved','Reopened the separate PDF, JD and record. Exact match. Source unchanged.',True)
    def act(self,action,v):
        if not self.done:
            try:self.step(action,v)
            except Exception as exc:
                self.status='Validation failed'
                self.note('Blocked','Stopped at '+self.stage+' ('+type(exc).__name__+' '+str(getattr(exc,'winerror',''))+'). No verified import. Inspect and restart.',True)
        return dict(folder=str(self.root),inbox=self.inbox,cleanup=self.status,state=self.state,events=self.events,preview=self.preview if self.ver else None,version=self.ver,record=self.record,done=self.done)
def url(u):
    from urllib.parse import urlsplit

    check(isinstance(u,str) and len(u)<=8192 and u[:8].lower()=='https://')
    check(not re.search(r'[\s\x00-\x1f\x7f-\x9f<>"\\\u202a-\u202e\u2066-\u2069]',u) and not re.search(r'%(?![0-9a-fA-F]{2})',u))
    parsed=urlsplit(u)
    check(parsed.scheme=='https' and parsed.hostname and parsed.username is None and parsed.password is None and parsed.port in (None,443) and not parsed.netloc.endswith(':'))
    host=parsed.hostname.encode('idna').decode('ascii')
    labels=host.split('.')
    check(host==parsed.hostname and len(host)<=253 and len(labels)>=2 and all(re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?',part) for part in labels))
    check(re.fullmatch(r'[a-z]{2,63}|xn--[a-z0-9-]{2,59}',labels[-1]))
    check(labels[-1] not in ('local','localhost','intranet','internal','lan','home','invalid','onion','test','example','arpa'))


SIDE=BASE/'JOB-PLACEHOLDER-Local-Edits-v1'
def canonical(o):
    return json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False).encode('ascii')
def readlocal(path,limit):
    directory(path.parent)
    sig=signature(path)
    check(0<sig[2]<=limit)
    return read_exact(path,sig)
def exclusive(src,dst):
    check(not exists(dst))
    if os.name=='nt':os.rename(src,dst)
    elif sys.platform.startswith('linux'):
        import ctypes
        libc=ctypes.CDLL(None,use_errno=True)
        if libc.renameat2(-100,os.fsencode(src),-100,os.fsencode(dst),1):raise OSError('Collision')
    else:raise OSError('Exclusive rename unavailable')
def fields(d):
    if d['posting']!='':url(d['posting'])
    if d['portal']!='':url(d['portal'])
    for k,n in [('company',160),('role',240)]:
        v=d[k]
        check(type(v)==str and len(v)<=n and v==v.strip() and v.isprintable() and not re.search('[<>]',v))
def pdfcheck(data):
    check(500<=len(data)<=2000000)
    valid(dict(pdf_sha256=sha(data),pdf_bytes=len(data)),data)
    check(re.search(rb'startxref\s+\d+\s+%%EOF\s*$',data))
def snapshot():
    check(directory(BASE)==rootid and directory(OUT)==archiveid)
    old=restore()
    anchor=sha(canonical(old))
    check(anchor==original)
    files={0:base64.b64decode(old['pdf'],validate=True)}
    rows=[dict(company=old['company'],role=old['role'],posting=old['posting_url'],portal='',active=0,rev=0,at=old['at'])]
    chain=anchor
    if exists(SIDE):
        ident=directory(SIDE)
        names={p.name for p in SIDE.iterdir()}
        check(0<len(names)<=250 and names=={f'v{i:04d}' for i in range(1,len(names)+1)})
        for n in range(1,len(names)+1):
            folder=SIDE/f'v{n:04d}'
            directory(folder)
            raw=readlocal(folder/'edit.json',160000)
            d=json.loads(raw,object_pairs_hook=unique)
            check(raw==canonical(d) and set(d)=={'company','role','posting','portal','active','rev','at','file','prev','record','digest'})
            digest=d.pop('digest')
            check(sha(canonical(d))==digest and d['prev']==chain and d['record']==anchor)
            chain=digest
            check(type(d['rev'])==int and d['rev']==n and type(d['at'])==int and 0<d['at']<8640000000000000)
            fields(d)
            contents={p.name for p in folder.iterdir()}
            if d['file'] is not None:
                check(contents=={'edit.json','replacement.pdf'} and d['active']==n)
                data=readlocal(folder/'replacement.pdf',2000000)
                check(sha(data)==d['file'])
                pdfcheck(data)
                files[n]=data
            else:check(contents=={'edit.json'})
            check(d['active'] is None or type(d['active'])==int and d['active'] in files)
            rows.append({k:d[k] for k in rows[0]})
        check(directory(SIDE)==ident)
    return rows,files,chain,old['jd']
def writefile(path,data):
    with path.open('xb') as f:
        f.write(data);f.flush();os.fsync(f.fileno())
    check(readlocal(path,len(data))==data)
def publish(row,blob,chain):
    n=row['rev']
    check(n<=250)
    d=dict(row,record=original,prev=chain,file=sha(blob) if blob else None)
    d['digest']=sha(canonical(d))
    # Publish a complete immutable version by one exclusive same-volume rename.
    # First revision publishes the whole sidecar directory.
    temp=BASE/('JOB-PLACEHOLDER-Staging-'+secrets.token_hex(16))
    temp.mkdir()
    directory(temp)
    target=SIDE if n==1 else SIDE/f'v{n:04d}'
    folder=temp
    if n==1:
        folder=temp/'v0001'
        folder.mkdir()
    directory(folder)
    if blob:writefile(folder/'replacement.pdf',blob)
    writefile(folder/'edit.json',canonical(d))
    check(snapshot()[2]==chain)
    directory(target.parent)
    exclusive(temp,target)
    state=snapshot()
    check(state[2]==d['digest'] and state[0][-1]==row)
    return state
class Invalid(Exception):pass
def apply(req,rows,chain):
    current=rows[-1]
    row=current.copy()
    action=req.get('action')
    blob=None
    if action=='restore':
        check(set(req)=={'action','rev','target'} and type(req['target'])==int and 0<=req['target']<len(rows)-1)
        row=rows[req['target']].copy()
    elif action=='undo':
        check(set(req)=={'action','rev'} and row['active'] is None)
        row['active']=next(x['active'] for x in reversed(rows) if x['active'] is not None)
    else:
        check(action in ('keep','upload','detach'))
        keys={'company','role','posting','portal'}
        check(set(req)==keys|{'action','rev'}|({'pdf'} if action=='upload' else set()))
        row.update({k:req[k] for k in keys})
        try:fields(row)
        except Exception:raise Invalid('Check company and role and use public HTTPS URLs. The portal may be blank.')
        if action=='detach':row['active']=None
        if action=='upload':
            try:
                blob=base64.b64decode(req['pdf'],validate=True)
                pdfcheck(blob)
            except Exception:raise Invalid('Use a static PDF with a conventional cross-reference table.')
            row['active']=len(rows)
    row.update(rev=len(rows),at=int(time.time()*1000))
    return publish(row,blob,chain)
def bind():
    global archiveid,original,last,approved,received
    archiveid=directory(OUT)
    rec=restore()
    approved=rec['at']
    received=rec['received']
    original=sha(canonical(rec))
    last=snapshot()[2]
def request(route,req):
    global last
    if last is None:
        check(route in ('/state','/approve','/cancel'))
        if route=='/state':check(req=={})
        else:check(set(req)=={'version'} and type(req['version'])==str and req['version'])
        result=app.act(route[1:],req.get('version',''))
        state=result['state']
        if state=='Pending':
            m=app.preview
            return dict(state=state,version=app.ver,receivedName=PDF,company=m['company'],role=m['role'],posting=m['posting_url'],portal='',jd=m['jd'],active=0,rev=0,revisions=[],received=app.received)
        if state!='Saved':
            message={'Watching':'Waiting for the sample résumé and job description…','Cancelled':'Cancelled. No local copy saved.','Blocked':'The incoming files could not be verified. Check the inputs and local archive.'}[state]
            return dict(state=state,message=message)
        bind()
        route='/state'
        req={}
    if route in ('/approve','/cancel'):
        route='/state'
        req={}
    rows,files,chain,jd=snapshot()
    check(chain==last)
    if route=='/state':check(req=={})
    else:
        if type(req.get('rev'))!=int or req['rev']!=len(rows)-1:raise Invalid('This version is stale. Reload before editing.')
        if route=='/pdf':
            i=req['id']
            check(type(i)==int and i in files and set(req)=={'id','rev'})
            return dict(name=PDF if not i else f'JOB-PLACEHOLDER-Replacement-{i}.pdf',pdf=base64.b64encode(files[i]).decode())
        rows,files,last,jd=apply(req,rows,chain)
    return dict(rows[-1],state="Saved",approved=approved,received=received,receivedName=PDF,jd=jd,revisions=[{k:r[k] for k in ('active','rev','at')} for r in rows[:-1]])
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def send(self,data,kind):
        self.send_response(200)
        for k,v in [('Content-Type',kind),('Cache-Control','no-store'),('X-Frame-Options','DENY'),('Referrer-Policy','no-referrer'),('Content-Security-Policy',"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"),('Content-Length',str(len(data)))]:self.send_header(k,v)
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.path!='/' or self.headers.get('Host')!=host:return self.send_error(404)
        self.send(page,'text/html; charset=utf-8')
    def do_POST(self):
        if self.path not in ['/retrymove','/cleanup','/draftjd','/requeue','/forget','/card','/records','/purge','/trash','/restore','/open','/next','/state','/save','/pdf','/approve','/cancel'] or self.headers.get('Host')!=host or self.headers.get('Origin')!='http://'+host or self.headers.get('X-Intake')!=token:return self.send_error(403)

        try:
            check(not self.headers.get('Transfer-Encoding'))
            n=int(self.headers.get('Content-Length',0))
            check(0<n<=2900000)
            raw=self.rfile.read(n)
            check(len(raw)==n)
            result=request(self.path,json.loads(raw,object_pairs_hook=unique))
        except Invalid as exc:result=dict(error=str(exc))
        except Exception:result=dict(error='Verification or storage check failed. Editing stopped. Check the local files and reload.')
        self.send(json.dumps(result).encode(),'application/json')
