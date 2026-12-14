'use strict';
const words=JSON.parse(document.getElementById('copy-data').textContent);
const by=id=>document.getElementById(id);
const fixed=(v,n=5)=>v.toFixed(n);
const format=(s,o)=>s.replace(/\{(\w+)\}/g,(_,key)=>o[key]);
const range=by('ell');
function draw(){
  const ell=Number(range.value), {opt,ind}=compare(ell);
  by('chosen').textContent=fixed(ell,1);
  range.setAttribute('aria-valuetext',fixed(ell,1));
  for (const k of ['each','total','hold','backlog','ship','cost']){
    by('opt-'+k).textContent=fixed(opt[k]); by('ind-'+k).textContent=fixed(ind[k]);
  }
  by('summary').textContent=ell===5
    ? words.same : format(words.delta,{value:fixed(ind.cost-opt.cost)});
  by('boundary').textContent=ell===0?words.free:ell===5?words.equal:'';
}
function drawRoutes(nearest){
  const record=routes(nearest);
  by('nearest').setAttribute('aria-pressed',String(nearest));
  by('best').setAttribute('aria-pressed',String(!nearest));
  by('route-list').replaceChildren(...record.lines.map(line=>{
    const li=document.createElement('li');
    li.textContent=format(words.routeText,line);
    return li;
  }));
  by('route-total').textContent=format(words.routeTotal,record);
}
range.addEventListener('input',draw);
for (const b of document.querySelectorAll('button[data-cost]')){
  b.addEventListener('click',()=>{range.value=b.dataset.cost;draw();});
}
by('nearest').addEventListener('click',()=>drawRoutes(true));
by('best').addEventListener('click',()=>drawRoutes(false));
draw(); drawRoutes(true);
