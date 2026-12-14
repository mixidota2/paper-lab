'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const {compare,routes}=require('./model');
const close=(a,b,eps=1e-11)=>assert.ok(Math.abs(a-b)<eps, a+' vs '+b);
for (const [ell,q,cost] of [[0,1.367544467966,1.156725957288],[2.5,1.475304923404,1.415116949290],[5,1.6,1.6]]) {
  test('paper condition and independent oracle: ell='+ell,()=>{
    const {opt,ind}=compare(ell);
    close(opt.each,q); close(opt.cost,cost);
    const r=opt.each/2, a=ell/5;
    close(a*r+(1-a)*(1-2*(1-r)**2),.8);
    close(ind.each,1.6);
  });
}
test('cost decomposition, monotonicity and nonnegative savings across every UI value',()=>{
  let prior=0;
  for(let i=0;i<=50;i++){
    const {opt,ind}=compare(i/10);
    assert.ok(opt.each>=prior && opt.each<=1.6);
    prior=opt.each;
    for(const p of [opt,ind]){
      close(p.total,2*p.each); close(p.cost,p.hold+p.backlog+p.ship);
      for(const v of Object.values(p)) assert.ok(v>=0);
    }
    assert.ok(i===50 ? opt.cost===ind.cost : opt.cost<ind.cost);
  }
});
test('invalid inputs are rejected',()=>{
  for(const x of [-.1,5.1,Infinity,NaN,'2.5']) assert.throws(()=>compare(x),RangeError);
});
test('nearest vs minimum with all four constraints met',()=>{
  const valid=[2,5].map((v,i)=>[[0,v],[3,i===0?5:2]]);
  const optimal=Math.min(...valid.map(p=>p.reduce((a,[s,d])=>a+Math.abs(s-d),0)));
  assert.equal(optimal,4);
  assert.equal(routes(false).cost,optimal);
  assert.equal(routes(true).cost,6);
  for(const x of [routes(true),routes(false)]){
    assert.deepEqual(x.lines.map(z=>z.from).sort((a,b)=>a-b),[0,3]);
    assert.deepEqual(x.lines.map(z=>z.to).sort((a,b)=>a-b),[2,5]);
  }
});
test('independent survival-integral oracle, 101 rows × all 6 outputs',()=>{
  const {sweep}=require('./fafe-reference-sweep.json');
  assert.equal(sweep.length,101);
  for(const row of sweep){
    const m=compare(row.transfer_cost).opt;
    const out=[m.each,m.hold,m.backlog,m.ship,m.cost,m.moved];
    out.forEach((v,i)=>close(v,row.expected[i]));
  }
});
