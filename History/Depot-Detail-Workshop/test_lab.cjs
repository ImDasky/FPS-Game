const fs=require('fs'),vm=require('vm'),assert=require('assert');
const page=fs.readFileSync(__dirname+'/Depot-Detail-Lab.html','utf8'), nodes={};
for(const m of page.matchAll(/\bid="([\w-]+)"/g)){assert(!nodes[m[1]]);nodes[m[1]]={attrs:{},style:{},setAttribute(k,v){this.attrs[k]=String(v)}}}
const ctx=vm.createContext({document:{getElementById:id=>nodes[id]}})
vm.runInContext(page.split('<script>')[1].split('</script>')[0],ctx);
const collected=new Set();
for(const id of ['switch','grip','meter','office','entry','yard']){
 ctx.show(id);assert.equal(nodes[id].attrs['aria-pressed'],'true');assert(nodes.topic.textContent.length>5)
 collected.add(nodes.base.src);collected.add(nodes.over.src)
 assert.equal(nodes.clay.hidden,!['switch','office'].includes(id))
 if(!nodes.clay.hidden){ctx.neutral();collected.add(nodes.base.src);assert.equal(nodes.clay.attrs['aria-pressed'],'true')}
 for(let n=0;n<=100;n++){ctx.split(n);assert.equal(nodes.over.style.clipPath,'inset(0 '+(100-n)+'% 0 0)');assert.equal(nodes.drag.value,n);assert.equal(nodes.range.value,n)}
}
assert.equal(collected.size,14);for(const v of collected)assert(v.startsWith('data:image/webp;base64,')&&v.length>20000)
console.log('All 6 camera bindings, 14 plates and 606 split states passed using a DOM stub.')
