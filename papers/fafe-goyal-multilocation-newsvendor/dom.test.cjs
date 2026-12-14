'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const html=fs.readFileSync(require('node:path').join(__dirname,'interactive.html'),'utf8');
class Element{
  constructor(){this.value='';this.dataset={};this.textContent='';this.attrs={};this.listeners={};this.children=[];}
  setAttribute(k,v){this.attrs[k]=v;}
  addEventListener(k,v){this.listeners[k]=v;}
  replaceChildren(...xs){this.children=xs;}
  trigger(k){this.listeners[k]();}
}
test('generated single HTML scripts update costs, ties and both routes in a DOM fixture',()=>{
  const scripts=[...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map(x=>x[1]);
  assert.equal(scripts.length,3);
  const nodes=Object.fromEntries([...html.matchAll(/ id="([^"]+)"/g)].map(x=>[x[1],new Element()]));
  nodes['copy-data'].textContent=scripts[0];
  nodes.ell.value='2.5';
  const button=[...html.matchAll(/data-cost="([^"]+)"/g)].map(x=>Object.assign(new Element(),{dataset:{cost:x[1]}}));
  const document={getElementById:k=>nodes[k],querySelectorAll:()=>button,createElement:()=>new Element()};
  const c=vm.createContext({document});
  vm.runInContext(scripts[1],c);
  vm.runInContext(scripts[2],c);
  assert.equal(nodes['opt-cost'].textContent,'1.41512');
  button[0].trigger('click');
  assert.match(nodes.boundary.textContent,/同じ量/);
  assert.equal(nodes['opt-cost'].textContent,'1.15673');
  button[2].trigger('click');
  assert.equal(nodes['opt-cost'].textContent,'1.60000');
  assert.match(nodes.summary.textContent,/同じ/);
  assert.match(nodes.boundary.textContent,/合計費用は同じ/);
  nodes.ell.value='4.9'; nodes.ell.trigger('input');
  assert.match(nodes.summary.textContent,/0\.00006/);
  assert.equal(nodes.ell.attrs['aria-valuetext'],'4.9');
  button[1].trigger('click');
  assert.equal(nodes.chosen.textContent,'2.5');
  assert.match(nodes['route-total'].textContent,/合計 6/);
  nodes.best.trigger('click');
  assert.match(nodes['route-total'].textContent,/合計 4/);
  assert.equal(nodes['route-list'].children.length,2);
  assert.equal(nodes.best.attrs['aria-pressed'],'true');
  nodes.nearest.trigger('click');
  assert.match(nodes['route-total'].textContent,/合計 6/);
  assert.equal(nodes.nearest.attrs['aria-pressed'],'true');
  assert.equal([...html.matchAll(/href="https:\/\/arxiv\.org\/html\/2611\.28596v1#/g)].length,4);
  assert.doesNotMatch(html,/<script\s+src=/i);
});
