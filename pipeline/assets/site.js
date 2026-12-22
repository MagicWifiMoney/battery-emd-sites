(function(){
var D=document,$=function(s,r){return [].slice.call((r||D).querySelectorAll(s));},id=function(i){return D.getElementById(i);};
/* freshness guard: hide every number once the snapshot is over 72h old */
var f=id('fetched');
if(f&&(Date.now()-new Date(f.dataset.ts).getTime())/36e5>72){id('stale').style.display='block';
  $('.pricedata').forEach(function(e){e.style.display='none';});
  $('a[data-alt]').forEach(function(e){e.textContent=e.dataset.alt;});}
/* search, brand and quick filters on the ranked table */
var q=id('q'),brand=id('brandf'),chips=$('.fchip'),fc=id('fcount'),tw=id('tw-t'),sa=id('showall-t'),opened=false;
function filt(){var s=(q?q.value:'').toLowerCase(),b=brand?brand.value:'',on={},n=0,rows=$('#t tbody tr'),act=!!(s||b);
  chips.forEach(function(c){if(c.getAttribute('aria-pressed')==='true'){on[c.dataset.g]=c.dataset.f;act=true;}});
  rows.forEach(function(r){var ok=(!s||((r.dataset.s||'')+' '+r.textContent).toLowerCase().indexOf(s)>=0)&&(!b||r.dataset.brand===b);
    for(var g in on)if((r.dataset[g]||'')!==on[g])ok=false;
    r.style.display=ok?'':'none';if(ok)n++;});
  if(tw&&sa){if(act||opened)tw.removeAttribute('data-cap');else tw.setAttribute('data-cap','1');sa.parentNode.style.display=(act||opened)?'none':'';}
  if(fc)fc.textContent=act?(n?'Showing '+n+' of '+rows.length:'No match. Clear a filter or try another word.'):'';}
if(q)q.addEventListener('input',filt);if(brand)brand.addEventListener('change',filt);
chips.forEach(function(c){c.addEventListener('click',function(){var was=c.getAttribute('aria-pressed')==='true';
  chips.forEach(function(o){if(o.dataset.g===c.dataset.g)o.setAttribute('aria-pressed','false');});
  c.setAttribute('aria-pressed',was?'false':'true');filt();});});
if(sa)sa.addEventListener('click',function(){opened=true;filt();});
/* sortable columns */
$('.sort').forEach(function(b){b.addEventListener('click',function(){var th=b.closest('th'),k=th.cellIndex,num=th.classList.contains('num'),
  up=th.getAttribute('aria-sort')!=='ascending',tb=th.closest('table').tBodies[0],rows=[].slice.call(tb.rows);
  $('[aria-sort]',th.parentNode).forEach(function(o){o.removeAttribute('aria-sort');});
  th.setAttribute('aria-sort',up?'ascending':'descending');
  function v(r){var c=r.cells[k];return c.dataset.v||c.textContent;}
  rows.sort(function(x,y){return (num?v(x)-v(y):v(x).localeCompare(v(y)))*(up?1:-1);});
  rows.forEach(function(r){tb.appendChild(r);});});});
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
/* line charts */
$('.lc').forEach(function(fig){var p=JSON.parse(fig.dataset.p),box=fig.querySelector('.plot'),tip=mkTip(box),xh=box.querySelector('.xh'),c=box.querySelector('.cur');
  function hide(){tip.style.display=xh.style.display=c.style.display='none';}
  box.addEventListener('pointermove',function(e){var R=box.getBoundingClientRect(),w=R.width,fx=(e.clientX-R.left)/w*100,m=p[0];
    p.forEach(function(o){if(Math.abs(o[0]-fx)<Math.abs(m[0]-fx))m=o;});
    xh.style.display=c.style.display='block';xh.style.left=c.style.left=m[0]+'%';c.style.top=m[1]+'%';
    text(tip,m[3],m[2]);place(tip,box,m[0]/100*w,m[1]/100*R.height);});
  box.addEventListener('pointerleave',hide);});
/* phone buy bar */
var bb=id('buybar'),an=D.querySelector('.buybox .ctas');
if(bb&&an&&window.IntersectionObserver)new IntersectionObserver(function(e){var s=!e[0].isIntersecting&&e[0].boundingClientRect.top<0;
  bb.classList.toggle('on',s);D.body.classList.toggle('bbon',s);}).observe(an);
})();
