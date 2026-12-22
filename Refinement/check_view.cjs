const fs=require('fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const html=fs.readFileSync(__dirname+'/Review.html','utf8');
const el=()=>({children:[],value:'',style:{setProperty(k,v){this[k]=v}},add(n){this.children.push(n)},append(n){this.children.push(n)},prepend(n){this.children.unshift(n)},setAttribute(k,v){this[k]=v},replaceChildren(...a){this.children=a},scrollIntoView(){}});
const items=Object.fromEntries([...html.matchAll(/ id="(\w+)"/g)].map(m=>[m[1],el()]));
const doc={getElementById:k=>items[k],createElement:el,createDocumentFragment:el};
const test={document:doc,Option:function(k){return {value:k}}};
const run=expr=>vm.runInNewContext(expr,test);
run(html.split('<script>')[1].split('</script>')[0]);
const files=new Set(),read=id=>{const name=items[id].src;files.add(name);return name};
assert.equal(items.list.children.length,25);
assert.equal(items.items.children[0].children.length,8195);
for(const b of items.list.children){
 b.onclick();assert.equal(b['aria-pressed'],'true');
 for(const pos of [0,20,50,80,100]){items.slider.oninput({target:{value:pos}});assert.equal(items.stage.style['--pct'],pos+'%')}
 items.old.onclick();assert.equal(items.full.href,read('parent'));
 items.new.onclick();assert.equal(items.full.href,read('mill'));
 items.split.onclick();assert.equal(items.line.hidden,false);
}
items.next.onclick();assert.equal(items.name.textContent,'Case F04');
let total=0;
for(const entry of items.family.children){
 items.family.value=entry.value;items.family.onchange();assert.ok(items.reason.textContent);
 total+=items.items.children[0].children.length;assert.equal(items.criteria.children.length,4)
}
assert.equal(total,8195);
items.tags.children[0].onclick();assert.equal(items.family.value,'interior');
items.find.value='case f04';items.find.oninput();assert.ok(items.items.children[0].children.length);
items.family.value='';items.find.value='';items.state.value='Retired';items.state.onchange();assert.equal(items.items.children[0].children.length,98);
for(let b of items.options.children){
 b.onclick();for(let i=0;i<=items.time.max;i++){items.time.value=i;items.time.oninput();read('sample')}
}
assert.equal(files.size,78);
console.log('Verified 25 pairs, 20 family filters, 8,195 ledger rows, name and disposition filters, four additional inspections.');
if(process.argv.includes('--complete')){
 for(const path of files){
  const a=fs.readFileSync(__dirname+'/'+path);assert.ok(a.length>13000,path);
  assert.equal(a.readUInt32BE(0),0x89504e47);assert.equal(a.readUInt32BE(a.length-8),0x49454e44);
  assert.equal(a.readUInt32BE(16),/-(before|mill|off).png$/.test(path)?1056:576);
  assert.equal(a.readUInt32BE(20),/-(before|mill|off).png$/.test(path)?660:360);
 }
 console.log('All 78 referenced PNG files present at the expected dimensions.')
}
