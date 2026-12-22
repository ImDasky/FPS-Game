// DOM stand-in for the offline lab's data bindings. Run from the project root.
const fs=require('fs'),vm=require('vm'),assert=require('assert')
const page=fs.readFileSync('Kit-Lab-035.html','utf8'),nodes={}
for(const match of page.matchAll(/\bid="([\w-]+)"/g)){
 assert(!nodes[match[1]]);nodes[match[1]]={attrs:{},style:{},setAttribute(k,v){this.attrs[k]=String(v)}}
}
nodes.pct.value=100
const c=vm.createContext({document:{getElementById:id=>nodes[id]}})
vm.runInContext(page.split('<script>')[1].split('</script>')[0],c)
assert.equal((page.match(/<details>/g)||[]).length,24)
assert.equal((page.match(/<li>/g)||[]).length,144)
assert.equal((page.match(/data:image\/webp;base64,/g)||[]).length,11)
for(const id of ['yard','eye','turn','glass','joint','other']){
 c.show(id);assert(nodes.base.src.startsWith('data:image/webp;base64,'))
 if(!nodes.mode.hidden)for(const mode of ['clay','lit']){c.finish(mode);assert(nodes.base.src.length>10000)}
}
c.show('yard')
for(let i=0;i<=100;i++){c.split(i);assert.equal(nodes.over.style.clipPath,'inset(0 '+(100-i)+'% 0 0)')}
for(let v of ['A','B']){
 c.preset(v);assert(nodes.range.textContent.includes(v==='A'?'9600 to 10800':'1100 to 2500'))
}
for(const m of page.matchAll(/<option value="([DFS]{3})"/g))for(let w=1000;w<=1600;w+=200)for(const d of [220,260,320]){
 nodes.order.value=m[1];nodes.width.value=w;nodes.depth.value=d;nodes.order.onchange()
 assert(nodes.formula.textContent.includes((w+200)+' × 2300'))
 assert.equal((nodes.plan.innerHTML.match(/class="bay"/g)||[]).length,3)
}
for(const fixed of [true,false])for(let n=220;n<=320;n++){
 nodes.locked.checked=fixed;c.wallAt(n)
 assert.equal(nodes.outcome.textContent.startsWith('Clears'),fixed||n<=274)
}
console.log('11 plates, 24 stages, 144 cards, 72 layouts, 202 sightline states, 101 wipe positions')
