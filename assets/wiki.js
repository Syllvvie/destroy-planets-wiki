(()=>{const S=["","K","M","B","T","Qa","Qi","Sx","Sp","Oc","No","Dc","Ud","Dd","Td","Qd","Qnd","Sxd","Spd","Ocd","Nvd","Vg","Uvg","Dvg","Tvg","Qvg","Qnv","Sxg","Spg","Ovg","Nvg","Tg","Utg","Dtg","Ttg","Qtg","Qnt","Sxt","Spt","Otg","Ntg","Qag","Uqg","Dqg","Tqg","Qqg","Qnq","Sxq","Spq","Oqg","Nqg"],U={s:1,min:60,h:3600,d:86400},$=(q,r=document)=>r.querySelector(q),$$=(q,r=document)=>[...r.querySelectorAll(q)];
const norm=t=>t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim();
function val(c){const t=c.textContent.trim().replace(/^[~x+]+/i,'').replace(',','.');
 if(/^\d+(\.\d+)?\s*(h|min|s|d)\b/.test(t))return[...t.matchAll(/(\d+(?:\.\d+)?)\s*(min|h|s|d)\b/g)].reduce((a,m)=>a+m[1]*U[m[2]],0);
 const m=t.match(/^(\d+(?:\.\d+)?)\s*([A-Za-z]*)/);if(!m)return NaN;const i=S.indexOf(m[2]);return m[1]*(i>0?1000**i:1)}
// ordenar tabelas pelo título da coluna
$$('.scroll>table:not(.agenda)').forEach(t=>{if(!t.tHead)return;$$('th',t.tHead).forEach(h=>{h.dataset.ord='';h.tabIndex=0;
 const go=e=>{if(e.target.closest('.duvida'))return;const up=h.ariaSort!=='ascending',n=h.cellIndex,b=t.tBodies[0],R=[...b.rows],vazio=r=>['-',''].includes(r.cells[n].textContent.trim())&&!$('img',r.cells[n]),num=R.every(r=>vazio(r)||!isNaN(val(r.cells[n])));
  $$('th',t.tHead).forEach(x=>x.removeAttribute('aria-sort'));h.ariaSort=up?'ascending':'descending';
  R.sort((a,c)=>vazio(a)-vazio(c)||(up?1:-1)*(num?val(a.cells[n])-val(c.cells[n]):a.cells[n].textContent.trim().localeCompare(c.cells[n].textContent.trim(),undefined,{numeric:true})));b.append(...R)};
 h.addEventListener('click',go);h.addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target===h)go(e)})})});
// "?" dos dados não confirmados
const av=$('#aviso');document.addEventListener('click',e=>{const d=e.target.closest('.duvida');if(d){$('p',av).textContent=d.dataset.t;av.showModal()}else if(e.target===av||e.target.closest('#aviso button'))av.close()});
// abrir a ficha de um poder pelo endereço (#poder-godzilla)
function abrir(){const d=location.hash.startsWith('#poder-')&&document.getElementById(location.hash.slice(1));if(!d)return;d.hidden=false;d.open=true;d.scrollIntoView({block:'start'})}
addEventListener('hashchange',abrir);document.addEventListener('click',e=>{const a=e.target.closest('.ir');if(a&&a.hash===location.hash){e.preventDefault();abrir()}});
// filtros da página de poderes
const f=$('.filtros');if(f){const q=$('input',f),B=$$('button',f),L=$$('.tpoder tbody tr'),P=$$('.pw'),c=$('.conta'),pega=o=>[norm(o.textContent),$('.rar',o).textContent.trim()];
 const D=new Map([...L,...P].map(o=>[o,pega(o)]));
 const roda=()=>{const v=norm(q.value),on=B.filter(b=>b.ariaPressed==='true').map(b=>b.dataset.r);let n=0;
  D.forEach(([t,r],o)=>{o.hidden=!(t.includes(v)&&(!on.length||on.includes(r)));if(o.tagName==='TR'&&!o.hidden)n++});c.textContent=n?c.dataset.n.replace('#',n).replace('##',L.length):c.dataset.z};
 q.oninput=roda;B.forEach(b=>b.onclick=()=>{b.ariaPressed=b.ariaPressed!=='true';roda()});q.value=new URLSearchParams(location.search).get('q')||'';roda();abrir()}
// busca em todas as páginas
const bf=$('.busca');if(bf){const o=$('#achados');bf.onsubmit=async e=>{e.preventDefault();await acha()};let I;
 const acha=async()=>{const v=norm($('input',bf).value);if(v.length<2){o.hidden=true;return}I??=window.INDICE;const r=I.filter(x=>norm(x[0]).includes(v)).sort((a,b)=>norm(a[0]).indexOf(v)-norm(b[0]).indexOf(v)).slice(0,12);
  o.hidden=false;o.replaceChildren(...(r.length?r.map(x=>{const l=document.createElement('li'),a=document.createElement('a');a.href=x[2];a.textContent=x[0];a.onclick=()=>{o.hidden=true};l.append(a,' ',Object.assign(document.createElement('small'),{textContent:x[1]}));return l}):[Object.assign(document.createElement('li'),{textContent:o.dataset.z})]))};
 $('input',bf).oninput=acha}
const up=$('#topo');up.onclick=()=>scrollTo({top:0});addEventListener('scroll',()=>up.hidden=scrollY<600,{passive:true});
// contagem dos eventos: todos se repetem a cada 30 min
const ag=$$('.agenda');if(ag.length){const mm=s=>String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0');
 const t=()=>{const now=Math.floor(Date.now()/1000);ag.forEach(T=>{const B=T.tBodies[0],R=[...B.rows].map(r=>{const p=((now-r.dataset.min*60)%1800+1800)%1800,on=p<+r.dataset.dura,f=on?r.dataset.dura-p:1800-p,ini=on?now-p:now+f;
   r.classList.toggle('agora',on);r.cells[1].textContent='';const b=document.createElement('b');b.textContent=(on?T.dataset.agora+' ':'')+mm(f);r.cells[1].append(b);
   r.cells[2].textContent=new Date(ini*1000).toLocaleTimeString(document.documentElement.lang,{hour:'2-digit',minute:'2-digit'});return[on?-1:f,r]}).sort((a,b)=>a[0]-b[0]);
   if(R.some(([,r],i)=>B.rows[i]!==r))B.append(...R.map(x=>x[1]))})};t();setInterval(t,1000)}
// evento com data de fim
$$('.ciclo').forEach(b=>{const t=()=>{const p=((Math.floor(Date.now()/1000)-b.dataset.min*60)%1800+1800)%1800,f=1800-p;b.textContent=p<+b.dataset.dura?b.dataset.z:b.dataset.f+String(Math.floor(f/60)).padStart(2,'0')+':'+String(f%60).padStart(2,'0')};t();setInterval(t,1000)});
$$('.ate').forEach(b=>{const cx=b.closest('.evento'),t=()=>{const f=b.dataset.fim-Math.floor(Date.now()/1000),d=Math.floor(f/86400),h=Math.floor(f%86400/3600),m=Math.floor(f%3600/60);if(cx)cx.hidden=f<=0;b.textContent=f<=0?b.dataset.z:b.dataset.f+(d?d+'d '+h+'h':h+'h '+m+'min')};t();setInterval(t,30000)});
document.addEventListener('click',e=>{const l=e.target.closest('[data-lang]');if(l)try{localStorage.lang=l.dataset.lang}catch{}});
})();
