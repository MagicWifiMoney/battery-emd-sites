(function(){
var D=document,$=function(s,r){return [].slice.call((r||D).querySelectorAll(s));},id=function(i){return D.getElementById(i);};
/* freshness guard: hide every number once the snapshot is over 72h old */
var f=id('fetched');
if(f&&(Date.now()-new Date(f.dataset.ts).getTime())/36e5>72){id('stale').style.display='block';
  $('.pricedata').forEach(function(e){e.style.display='none';});
  $('a[data-alt]').forEach(function(e){e.textContent=e.dataset.alt;});}
/* rows glide to their new place after a sort or filter */
var calm=window.matchMedia&&matchMedia('(prefers-reduced-motion:reduce)').matches;
function glide(root,fn){var H=innerHeight,a=new Map();if(calm||!D.body.animate)return fn();
  $('tbody tr',root).forEach(function(r){var b=r.getBoundingClientRect();if(b.height)a.set(r,b.top);});fn();
  $('tbody tr',root).forEach(function(r){var b=r.getBoundingClientRect(),o=a.get(r);if(!b.height||b.top>H||b.bottom<0)return;
    if(o===undefined)r.animate([{opacity:0},{opacity:1}],220);
    else if(Math.abs(o-b.top)>1)r.animate([{transform:'translateY('+Math.max(-H,Math.min(H,o-b.top))+'px)'},{transform:'none'}],{duration:320,easing:'cubic-bezier(.2,.8,.2,1)'});});}
/* search, brand and quick filters on the ranked table */
var q=id('q'),brand=id('brandf'),chips=$('.fchip'),fc=id('fcount'),tw=id('tw-t'),sa=id('showall-t'),opened=false;
function filt(){var s=(q?q.value:'').toLowerCase(),b=brand?brand.value:'',on={},n=0,rows=$('#t tbody tr'),act=!!(s||b);
  chips.forEach(function(c){if(c.getAttribute('aria-pressed')==='true'){on[c.dataset.g]=c.dataset.f;act=true;}});
  rows.forEach(function(r){var ok=(!s||((r.dataset.s||'')+' '+r.textContent).toLowerCase().indexOf(s)>=0)&&(!b||r.dataset.brand===b);
    for(var g in on)if((r.dataset[g]||'')!==on[g])ok=false;
    r.hidden=!ok;if(ok)n++;});
  if(tw&&sa){if(act||opened)tw.removeAttribute('data-cap');else tw.setAttribute('data-cap','1');sa.parentNode.style.display=(act||opened)?'none':'';}
  if(fc){fc.textContent='';if(clr)clr.hidden=!act;if(!act)return;
    /* say what is filtered, not just how many rows are left */
    var what=chips.filter(function(c){return c.getAttribute('aria-pressed')==='true';}).map(function(c){return c.firstChild.textContent.trim();});
    if(b)what.push(b);if(s)what.push('\u201c'+q.value.trim()+'\u201d');
    if(n){fc.appendChild(D.createTextNode('Showing '));var k=D.createElement('b');k.textContent=n;fc.appendChild(k);
      fc.appendChild(D.createTextNode(' of '+rows.length+': '+what.join(', ')));}
    else fc.textContent='No match for '+what.join(', ')+'. Clear a filter or try another word.';}}
var clr=null;if(fc){clr=D.createElement('button');clr.type='button';clr.className='fclear';clr.textContent='Clear filters';clr.hidden=true;fc.parentNode.insertBefore(clr,fc.nextSibling);
  clr.addEventListener('click',function(){if(q)q.value='';if(brand)brand.value='';chips.forEach(function(c){c.setAttribute('aria-pressed','false');});glide(tw,filt);(q||chips[0]).focus();});}
if(q)q.addEventListener('input',filt);if(brand)brand.addEventListener('change',function(){glide(tw,filt);});
chips.forEach(function(c){c.addEventListener('click',function(){var was=c.getAttribute('aria-pressed')==='true';
  chips.forEach(function(o){if(o.dataset.g===c.dataset.g)o.setAttribute('aria-pressed','false');});
  c.setAttribute('aria-pressed',was?'false':'true');glide(tw,filt);});});
if(sa)sa.addEventListener('click',function(){opened=true;filt();});
/* sortable columns */
$('.sort').forEach(function(b){b.addEventListener('click',function(){var th=b.closest('th'),k=th.cellIndex,num=th.classList.contains('num'),
  up=th.getAttribute('aria-sort')!=='ascending',tb=th.closest('table').tBodies[0],rows=[].slice.call(tb.rows);
  $('[aria-sort]',th.parentNode).forEach(function(o){o.removeAttribute('aria-sort');});
  th.setAttribute('aria-sort',up?'ascending':'descending');
  function v(r){var c=r.cells[k];return c.dataset.v||c.textContent;}
  rows.sort(function(x,y){return (num?v(x)-v(y):v(x).localeCompare(v(y)))*(up?1:-1);});
  glide(th.closest('table'),function(){rows.forEach(function(r){tb.appendChild(r);});});});});
function place(tip,box,x,y){tip.style.display='block';var w=tip.offsetWidth;
  tip.style.left=Math.max(0,Math.min(box.clientWidth-w,x-w/2))+'px';tip.style.top=(y-tip.offsetHeight-14)+'px';}
function text(tip,a,b){tip.textContent='';var t=D.createElement('b');t.textContent=a;tip.appendChild(t);tip.appendChild(D.createTextNode(b));}
function mkTip(box){var t=D.createElement('div');t.className='tip';box.appendChild(t);return t;}
/* spread plot: nearest dot shows its model, click opens it. Text comes from the table. */
$('.dots').forEach(function(box){var ds=$('i',box),tip=mkTip(box),cur=null,rows={};
  $('tr[data-i]').forEach(function(r){rows[r.dataset.i]=r;});
  if(!Object.keys(rows).length)return;
  function off(){if(cur)cur.classList.remove('on');cur=null;tip.style.display='none';box.style.cursor='';}
  box.addEventListener('pointermove',function(e){var R=box.getBoundingClientRect(),best=null,bd=26*26;
    ds.forEach(function(d){var r=d.getBoundingClientRect(),dx=r.left+r.width/2-e.clientX,dy=r.top+r.height/2-e.clientY,m=dx*dx+dy*dy;if(m<bd){bd=m;best=d;}});
    if(best===cur)return;off();if(!best||!rows[best.dataset.i])return;cur=best;cur.classList.add('on');box.style.cursor='pointer';
    var r=rows[best.dataset.i],b=best.getBoundingClientRect();
    text(tip,r.querySelector('a').textContent,r.querySelector('.ppw').textContent+'/Wh, '+r.dataset.p+(r.querySelector('.oos')?', check stock':''));
    place(tip,box,b.left+b.width/2-R.left,b.top-R.top);});
  box.addEventListener('pointerleave',off);
  box.addEventListener('click',function(e){if(cur&&e.pointerType!=='touch')location.href=rows[cur.dataset.i].querySelector('a').href;});});
/* second view of the spread: by price and size */
$('.seg button').forEach(function(b){b.addEventListener('click',function(){$('button',b.parentNode).forEach(function(o){o.setAttribute('aria-pressed',o===b);});
  b.closest('.spread').classList.toggle('sz',b.hasAttribute('data-sz'));});});
/* state-of-charge curve */
$('.vc').forEach(function(f){var p=JSON.parse(f.dataset.p),n=f.querySelector('input'),g=f.querySelector('.plot'),c=f.querySelector('.cur');
  function set(){var o=p[n.value/10];f.querySelector('.xh').style.left=c.style.left=o[0]+'%';c.style.top=o[1]+'%';
    f.querySelector('.can i').style.setProperty('--w',o[0]);f.querySelector('.vv').textContent=o[2]+'V';
    f.querySelector('.vs').textContent=(o[0]===100?'Full and rested':o[0]===0?'Empty':o[0]+'% charged')+', '+o[3]+'V per cell';n.setAttribute('aria-valuetext',o[0]+'%, '+o[2]+' volts');}
  n.addEventListener('input',set);set();
  g.addEventListener('pointermove',function(e){var R=g.getBoundingClientRect(),v=Math.max(0,Math.min(10,Math.round((e.clientX-R.left)/R.width*10)))*10;if(v!=n.value){n.value=v;set();}});});
/* line charts */
$('.lc').forEach(function(fig){var p=JSON.parse(fig.dataset.p),box=fig.querySelector('.plot'),tip=mkTip(box),xh=box.querySelector('.xh'),c=box.querySelector('.cur');
  function hide(){tip.style.display=xh.style.display=c.style.display='none';}
  box.addEventListener('pointermove',function(e){var R=box.getBoundingClientRect(),w=R.width,fx=(e.clientX-R.left)/w*100,m=p[0];
    p.forEach(function(o){if(Math.abs(o[0]-fx)<Math.abs(m[0]-fx))m=o;});
    xh.style.display=c.style.display='block';xh.style.left=c.style.left=m[0]+'%';c.style.top=m[1]+'%';
    text(tip,m[3],m[2]);place(tip,box,m[0]/100*w,m[1]/100*R.height);});
  box.addEventListener('pointerleave',hide);});
/* charts below the first screen draw themselves when they scroll in */
if(!calm&&window.IntersectionObserver){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.remove('pre');io.unobserve(e.target);}});},{rootMargin:'0px 0px -12% 0px'});
  $('.lc,.movers,.vc,.buys,.spread,.tw').forEach(function(f){if(f.getBoundingClientRect().top>innerHeight){f.classList.add('pre');io.observe(f);}});}
/* a product name carries over into its page heading */
D.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href*="/product/"]'),h=D.querySelector('.phead.split h1');if(!a)return;
  if(h)h.style.viewTransitionName='none';$('a[data-vt]').forEach(function(o){o.removeAttribute('data-vt');o.style.viewTransitionName='';});
  a.dataset.vt=1;a.style.viewTransitionName='item';});
/* wide tables and the phone chip row: a fade marks the side that scrolls;
   a table that fits gets a header row that sticks under the site header */
var hd=D.querySelector('header.site'),boxes=$('.tw:not(.rank),.fchips');
function edge(el){var t=el.tBodies?null:el.querySelector('table'),m=el.scrollWidth-el.clientWidth;
  if(t){if(m<=2&&t.tBodies[0]&&t.tBodies[0].rows.length>=8)el.setAttribute('data-fit','');else el.removeAttribute('data-fit');}
  if(m<=2){el.removeAttribute('data-ov');return;}
  el.setAttribute('data-ov',(el.scrollLeft>2?'l ':'')+(el.scrollLeft<m-2?'r':''));}
function sizes(){if(hd)D.documentElement.style.setProperty('--hd',hd.offsetHeight+'px');boxes.forEach(edge);}
boxes.forEach(function(el){el.addEventListener('scroll',function(){edge(el);},{passive:true});});
sizes();var rz;addEventListener('resize',function(){cancelAnimationFrame(rz);rz=requestAnimationFrame(sizes);});
/* long guides: the contents list marks the section on screen; on phones an
   "On this page" link appears once the list has scrolled away */
var toc=id('toc'),tt=D.querySelector('.totoc');
if(toc){var links={},cur=null,tick=false;$('a',toc).forEach(function(a){links[a.hash.slice(1)]=a;});
  var heads=$('.read .body h2[id]').filter(function(h){return links[h.id];});
  function spy(){tick=false;var on=null,y=innerHeight*.3;heads.forEach(function(h){if(h.getBoundingClientRect().top<y)on=h;});
    if(on===cur)return;if(cur)links[cur.id].removeAttribute('aria-current');cur=on;if(on)links[on.id].setAttribute('aria-current','location');}
  addEventListener('scroll',function(){if(!tick){tick=true;requestAnimationFrame(spy);}},{passive:true});spy();
  if(tt&&window.IntersectionObserver){tt.hidden=false;
    new IntersectionObserver(function(e){tt.classList.toggle('on',!e[0].isIntersecting&&e[0].boundingClientRect.top<0);}).observe(toc);
    tt.addEventListener('click',function(){toc.open=true;});}}
/* phone buy bar */
var bb=id('buybar'),an=D.querySelector('.buybox .ctas');
if(bb&&an&&window.IntersectionObserver)new IntersectionObserver(function(e){var s=!e[0].isIntersecting&&e[0].boundingClientRect.top<0;
  bb.classList.toggle('on',s);D.body.classList.toggle('bbon',s);}).observe(an);
})();
