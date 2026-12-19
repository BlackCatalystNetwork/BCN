import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';
const js = readFileSync(new URL('../static/js/theme.js', import.meta.url), 'utf8');
function simulate(initial = {}, system = false, storageBlocked = false) {
  const values = new Map(Object.entries(initial)), docEvents = {}, winEvents = {}, mediaEvents = {};
  const classes = new Set();
  const root = { dataset: {}, classList: { toggle(name, on) { on ? classes.add(name) : classes.delete(name); }, contains(name) { return classes.has(name); } } };
  const controls = Object.fromEntries(['theme','text','contrast','motion'].map(field => [field, {dataset:{displayField:field},type:['contrast','motion'].includes(field)?'checkbox':'select-one',addEventListener(type, fn){this[type]=fn;}}]));
  const fields = {disabled:true}, reset = {addEventListener(type,fn){this[type]=fn;}};
  const toggle = {attrs:{},setAttribute(k,v){this.attrs[k]=v;},addEventListener(type,fn){this[type]=fn;}};
  const media = {matches: system, addEventListener(type,fn){mediaEvents[type]=fn;}};
  const doc = {
    documentElement: root, getElementById(){return null;},
    querySelectorAll(sel){return {'[data-display-field]':Object.values(controls),'[data-display-fields]':[fields],'[data-display-reset]':[reset],'[data-theme-toggle]':[toggle]}[sel] || [];},
    addEventListener(type,fn){docEvents[type]=fn;}
  };
  const win = {matchMedia(){return media;},addEventListener(type,fn){winEvents[type]=fn;},location:{hash:''}};
  const storage={getItem(key){if(storageBlocked)throw Error('blocked');return values.get(key)||null;},setItem(key,value){if(storageBlocked)throw Error('blocked');values.set(key,value);},removeItem(key){if(storageBlocked)throw Error('blocked');values.delete(key);}};
  vm.runInNewContext(js, {document:doc,window:win,localStorage:storage});
  const prePaint = {dark:classes.has('dark'), text:root.dataset.textSize};
  docEvents.DOMContentLoaded();
  return { root, values, controls, fields, reset, toggle, prePaint,
    systemChange(on){media.matches=on;mediaEvents.change({matches:on});},
    change(field,value){const c=controls[field];if(c.type==='checkbox')c.checked=value;else c.value=value;c.change();}};
}
test('system theme is applied before first paint and reacts to changes',()=>{
  const s=simulate({},true);
  assert.equal(s.prePaint.dark,true);assert.equal(s.fields.disabled,false);
  s.systemChange(false);assert.equal(s.root.classList.contains('dark'),false);
});
test('existing app theme choice is migrated, and controls persist',()=>{
  const s=simulate({'bcn-theme':'dark'},false);
  assert.equal(s.prePaint.dark,true); s.change('text','large');s.change('contrast',true);s.change('motion',true);
  assert.deepEqual(JSON.parse(s.values.get('bcn-display-v1')),{theme:'dark',text:'large',contrast:true,motion:true});
  assert.equal(s.values.has('bcn-theme'),false);assert.equal(s.root.dataset.textSize,'large');assert.equal(s.root.dataset.reduceMotion,'true');
  s.systemChange(false);assert.equal(s.root.classList.contains('dark'),true);
  s.reset.click();assert.equal(s.root.classList.contains('dark'),false);assert.equal(s.root.dataset.textSize,'standard');
});
test('invalid values and unavailable storage fail safely',()=>{
  const s=simulate({'bcn-display-v1':'{"theme":"invalid","text":"999","contrast":"true"}'},false);
  assert.equal(s.controls.theme.value,'system');assert.equal(s.controls.contrast.checked,false);
  const blocked=simulate({},false,true);blocked.change('theme','dark');assert.equal(blocked.root.classList.contains('dark'),true);
});
test('the existing quick toggle still updates the preference',()=>{
  const s=simulate({},false);s.toggle.click();assert.equal(s.toggle.attrs['aria-pressed'],'true');assert.equal(s.controls.theme.value,'dark');
});

function ratio(a,b) {
  const lum = hex => {
    const rgb = hex.match(/../g).map(x=>parseInt(x,16)/255)
      .map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4);
    return rgb[0]*.2126+rgb[1]*.7152+rgb[2]*.0722;
  };
  const [hi,lo]=[lum(a),lum(b)].sort((x,y)=>y-x);
  return (hi+.05)/(lo+.05);
}
test('shared display palette text and actions meet AA contrast targets',()=>{
  for(const [fg,bg] of [['032742','ffffff'],['eaf2f8','0b2c4a'],['c3d3df','0b2c4a'],['5cc98a','0b2c4a'],['8dcfff','0b2c4a'],['ffffff','17613a'],['032742','f2af32'],['223544','ffffff'],['14572e','ffffff'],['f0f5fa','0b2c4a'],['9ce9b6','0b2c4a'],['a7dcff','0b2c4a']]) {
    assert.ok(ratio(fg,bg)>=4.5,fg+' on '+bg+' fails 4.5:1');
  }
});
