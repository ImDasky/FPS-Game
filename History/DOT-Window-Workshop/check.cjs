const fs=require('fs'),vm=require('vm'),assert=require('assert')
const page=fs.readFileSync(__dirname+'/Depot-Part-Review.html','utf8')
class Stub{
 constructor(){this.attrs={};this.style={};this.children=[]}
 setAttribute(k,v){this.attrs[k]=v}
 appendChild(v){this.children.push(v)}
 set textContent(t){this.txt=t;this.children=[]}
 get textContent(){return this.txt}
}
const nodes={};for(let m of page.matchAll(/\bid="([^"]+)"/g)){assert(!nodes[m[1]]);nodes[m[1]]=new Stub()}
nodes.rows.parentElement={parentElement:{}}
const c=vm.createContext({document:{getElementById:k=>nodes[k],createElement:k=>new Stub()}})
vm.runInContext(page.split('<script>')[1].split('</script>')[0],c)
assert.equal(nodes.rows.children.length,1495)
let seen=new Set()
for(const id of ['corner','office','cross','ribbon','clay']){
 c.view(id);assert(nodes.heading.textContent.length>5)
 seen.add(nodes.over.src);seen.add(nodes.base.src)
 for(let i=0;i<=100;i++){c.wipe(i);assert.equal(nodes.over.style.clipPath,'inset(0 '+(100-i)+'% 0 0)');assert.equal(nodes.swipe.value,i)}
}
for(const k of ['forecourt','entry']){c.example(k);seen.add(nodes.reference.src)}
assert.equal(seen.size,12)
for(const p of seen)assert(p.startsWith('data:image/webp;base64,')&&p.length>50000)
for(const [fam,filter,query,count] of [['all','all','',3728],['all','prior','',1977],['ground','same','',442],['lining','mapped','',6],['services','all','Blue zinc',null],['office trim','all','Profile / jamb0',1],['lining','noise','service.L.core',1],['all','all','noSuchPart',0]]){
 c.preset(fam,filter,query);const n=nodes.rows.children.length
 if(count===null)assert(n>0);else assert.equal(n,count)
}
console.log('DOM stub validated 505 wipe states, 12 plates, 8 searches.')
