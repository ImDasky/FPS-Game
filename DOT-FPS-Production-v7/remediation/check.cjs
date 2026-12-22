/* Unit tests for the offline viewer using a tiny DOM stand-in, without browser dependencies. */
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const source=fs.readFileSync(__dirname+'/Depot-Remediation.html','utf8');
const page=source.slice(0,source.indexOf('<script>'));
class Element{
 constructor(){this.attrs={};this.style={setProperty(k,v){this[k]=v}};this.rows=[];this.cells=[];this.children=[];this.events={}}
 setAttribute(k,v){this.attrs[k]=v}
 addEventListener(k,v){this.events[k]=v}
 querySelector(){return this.edge=new Element()}
 replaceChildren(){this.rows=[];this.children=[]}
 append(e){this.children.push(e)}
 insertRow(){const r=new Element();this.rows.push(r);return r}
 insertCell(){const c=new Element();this.cells.push(c);return c}
 click(){this.clicked=true}
}
const elements={};
for(const m of page.matchAll(/\bid="([^"]+)"/g)){assert(!elements[m[1]],m[1]);elements[m[1]]=new Element()}
const e=elements;
e.width.value='680';e.delta.value=e.fam.value='all';e.q.value='';
const document={getElementById:k=>elements[k],addEventListener(){},createElement:()=>new Element()};
let csv;
const env=vm.createContext({document,window:{scrollTo(){}},URL:{createObjectURL:b=>{csv=b.content;return 'blob:sample'}},Blob:class{constructor(rows){this.content=rows[0]}},setTimeout(){}});
const run=s=>vm.runInContext(s,env);
run(source.split('<script>')[1].split('</script>')[0]);
assert.equal(e.heading.textContent,'Service door');
const seen=new Set();
for(let i=0;i<16;i++){
  run('view('+i+')');assert.equal(e['n'+i].attrs['aria-pressed'],'true');
  for(const item of [e.before,e.after]){
    assert.ok(item.src.startsWith('data:image/webp;base64,')&&item.src.length>10000);seen.add(item.src);
  }
  for(let n=0;n<=100;n++){
    run('wipe('+n+')');
    assert.equal(e.pin.style.left,n+'%');assert.equal(e.clip.style.clipPath,'inset(0 '+(100-n)+'% 0 0)');
  }
}
assert.equal(seen.size,32);
run('view(16);zoom(3);pan(220,-80)');
assert.equal(e.heading.textContent,'Forecourt');assert.equal(e.frame.style['--ox'],'100%');assert.equal(e.frame.style['--oy'],'0%');
run("mode(1);gate('service')");
assert.match(e.plan1.innerHTML,/21.25 mm/);assert.match(e.plan0.innerHTML,/Too wide/);
run('alignBand(false)');assert.match(e.plan1.innerHTML,/intersects/);
e.width.value=800;run('alignBand(true)');assert.match(e.plan1.innerHTML,/77.5 mm/);
run("gate('freight')");assert.match(e.plan1.innerHTML,/1,083.5 mm/);
for(const [family,delta,q,n] of [['all','all','',8024],['all','current','',7529],['all','same','',2705],['all','revised','placement',30],['all','added','',4296],['all','removed','',495],['ground','added','Basin film',19],['interior','current','End board',72],['all','all','no-match-4444',0],['lining','revised','service profiles',6]]){
  run('preset('+[family,delta,q].map(s=>JSON.stringify(s)).join(',')+')');
  assert.equal(run('selected.length'),n);assert.equal(e.rows.rows.length,Math.min(n,70));assert.equal(e.blank.hidden,!!n);
}
run('downloadCSV()');const lines=csv.trim().split(/\r?\n/);assert.equal(lines.length,7);assert.ok(lines.slice(1).every(r=>r.includes('HOLD')));
run("preset('all','all','');page(1)");assert.match(e.count.textContent,/71–140/);
run('page(999)');assert.equal(e.rows.rows.length,44);assert.equal(e.next.disabled,true);
console.log('Viewer logic OK · 32 plates, 1616 wipe positions, pan limits, width controls, 10 searches, pagination, CSV. No browser layout test.');
