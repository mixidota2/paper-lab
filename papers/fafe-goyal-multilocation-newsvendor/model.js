'use strict';
const limits = Object.freeze({hold:1, backlog:4, upper:5});
function costAt(q, ell) {
  const Q=2*q, lack=(4-Q)**3/24, kept=Q-2+lack;
  const moved=(2-q)**2/2-lack;
  const hold=kept, backlog=4*lack, ship=ell*moved;
  return {each:q,total:Q,hold,backlog,ship,moved,cost:hold+backlog+ship};
}
function compare(ell) {
  if (!Number.isFinite(ell) || ell<0 || ell>limits.upper) throw new RangeError('ell');
  const a=ell/limits.upper;
  // Set u=1-r. Equation 7 is 2(1-alpha)u²+alpha*u-0.2=0.
  const u=.4/(a+Math.sqrt(a*a+1.6*(1-a)));
  return {opt:costAt(2*(1-u),ell), ind:costAt(1.6,ell)};
}
function routes(nearest) {
  const assignments=[[{from:0,to:2},{from:3,to:5}],[{from:3,to:2},{from:0,to:5}]];
  const lines=assignments[nearest?1:0].map(({from,to})=>({from,to,cost:Math.abs(from-to)}));
  return {lines,cost:lines.reduce((a,x)=>a+x.cost,0)};
}
if (typeof module !== 'undefined') module.exports={compare,routes};
