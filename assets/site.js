const $=id=>document.getElementById(id),esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const link=p=>p.doi?'https://doi.org/'+encodeURIComponent(p.doi):(p.link||'#');
const publication=p=>'<article class="pub"><div class="pub-year">'+esc(p.month>=1&&p.month<=12?new Date(Date.UTC(p.year,p.month-1,1)).toLocaleString("en-US",{month:"short",year:"numeric",timeZone:"UTC"}):p.year)+'</div><div><h3>'+esc(p.title)+'</h3><div class="authors">'+esc((p.authors||[]).join(', '))+'</div><div class="venue">'+esc(p.venue)+'</div>'+(p.abstract?'<details><summary>Overview</summary><p>'+esc(p.abstract)+'</p></details>':'')+'</div><a class="link" target="_blank" rel="noopener" href="'+esc(link(p))+'">Publication ↗</a></article>';
const byDate=(a,b)=>(Number(b.year)-Number(a.year))||((Number(b.month)||0)-(Number(a.month)||0))||((Number(b.day)||0)-(Number(a.day)||0));
async function load(){let d;try{const r=await fetch('./data/site.json',{cache:'no-store'});if(!r.ok)throw Error('Unable to read content');d=await r.json()}catch(e){console.error(e);if($('content-error'))$('content-error').textContent='Content is temporarily unavailable.';return}
const page=document.body.dataset.page;
if(page==='home'){const p=[...(d.publications||[])].sort(byDate);if(p.length){$('latest-list').innerHTML=p.slice(0,3).map(publication).join('')}if($('home-bio'))$('home-bio').textContent=d.bio||''}
if(page==='about'){$('bio').textContent=d.bio||''}
if(page==='research'){$('research-list').innerHTML=(d.research||[]).map(p=>'<article class="panel"><div class="category">'+esc(p.category)+'</div><h3>'+esc(p.title)+'</h3><p>'+esc(p.description)+'</p><div class="keywords">'+(p.keywords||[]).map(k=>'<span>'+esc(k)+'</span>').join('')+'</div></article>').join('')}
if(page==='publications'){const p=[...(d.publications||[])].sort(byDate);$('latest-publications').innerHTML=p.slice(0,3).map(publication).join('');$('archive-publications').innerHTML=p.slice(3).map(publication).join('');$('archive-label').textContent='Earlier publications ('+Math.max(0,p.length-3)+')';}
if(page==='teaching'){$('teaching-list').innerHTML=(d.teaching||[]).map(t=>'<article class="panel"><div class="category">'+esc(t.role)+' · '+esc(t.term)+'</div><h3>'+esc(t.title)+'</h3><p>'+esc(t.description)+'</p><a href="'+esc(t.url)+'" target="_blank" rel="noopener">NTU course page ↗</a></article>').join('')}
if(page==='recognition'){$('recognition-list').innerHTML=(d.recognition||[]).map(x=>'<article class="panel">'+(x.image?'<a href="'+esc(x.image)+'" target="_blank" rel="noopener"><img loading="lazy" src="'+esc(x.image)+'" alt="'+esc(x.title)+' certificate"></a>':'')+'<div class="category">'+esc(x.type||'Recognition')+' · '+esc(x.period||'')+'</div><h3>'+esc(x.title)+'</h3><p>'+esc(x.description)+'</p>'+(x.image?'<a href="'+esc(x.image)+'" target="_blank" rel="noopener">View certificate ↗</a>':'')+'</article>').join('')}
if(page==='simulations'){const c=$('simcanvas'),ctx=c.getContext('2d');function draw(){const wl=+$('wl').value,a=+$('angle').value,v=+$('vis').value,period=wl/1000/(2*Math.sin(a*Math.PI/360));$('wl-out').textContent=wl+' nm';$('angle-out').textContent=a+'°';$('vis-out').textContent=v.toFixed(2);$('spacing').textContent='Calculated fringe spacing: '+period.toFixed(2)+' µm';const w=c.width,h=c.height,im=ctx.createImageData(w,h);for(let x=0;x<w;x++){const f=.5*(1+v*Math.cos(2*Math.PI*x/w*100/period));for(let y=0;y<h;y++){let j=(y*w+x)*4;im.data[j]=12+160*f;im.data[j+1]=24+200*f;im.data[j+2]=33+205*f;im.data[j+3]=255}}ctx.putImageData(im,0,0)}['wl','angle','vis'].forEach(id=>$(id).addEventListener('input',draw));$('save').addEventListener('click',()=>{const a=document.createElement('a');a.download='interference.png';a.href=c.toDataURL('image/png');a.click()});draw()}
}

/* Accessible navigation for touch and narrow viewports; no-JS fallback remains visible. */
function setupResponsiveNavigation(){
  const bar=document.querySelector('header .nav');
  const toggle=bar?.querySelector('.menu-toggle');
  const menu=document.getElementById('site-navigation');
  if(!bar||!toggle||!menu)return;
  document.documentElement.classList.add('has-js');
  const media=window.matchMedia('(max-width: 1024px)');
  function close(){
    bar.classList.remove('nav-open');
    toggle.setAttribute('aria-expanded','false');
    toggle.setAttribute('aria-label','Open navigation');
    toggle.querySelector('.menu-label').textContent='Menu';
    toggle.querySelector('.menu-icon').textContent='☰';
  }
  toggle.addEventListener('click',()=>{
    const open=!bar.classList.contains('nav-open');
    bar.classList.toggle('nav-open',open);
    toggle.setAttribute('aria-expanded',String(open));
    toggle.setAttribute('aria-label',open?'Close navigation':'Open navigation');
    toggle.querySelector('.menu-label').textContent=open?'Close':'Menu';
    toggle.querySelector('.menu-icon').textContent=open?'×':'☰';
  });
  menu.addEventListener('click',event=>{if(event.target.closest('a'))close()});
  document.addEventListener('keydown',event=>{
    if(event.key==='Escape'&&bar.classList.contains('nav-open')){close();toggle.focus()}
  });
  document.addEventListener('click',event=>{
    if(bar.classList.contains('nav-open')&&!bar.contains(event.target))close();
  });
  if(media.addEventListener)media.addEventListener('change',close);
  else if(media.addListener)media.addListener(close);
}

document.addEventListener('DOMContentLoaded',()=>{setupResponsiveNavigation();const year=$('year');if(year)year.textContent=new Date().getFullYear();load()});
