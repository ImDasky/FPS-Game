const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const html=fs.readFileSync(__dirname+'/Review.html','utf8')
const stub=()=>({children:[],style:{setProperty(k,v){this[k]=v}},setAttribute(k,v){this[k]=v},append(...elements){this.children.push(...elements)},replaceChildren(){this.children=[]}})
const ids=Object.fromEntries([...html.matchAll(/ id="(\w+)"/g)].map(m=>[m[1],stub()]))
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],{document:{createElement:stub,getElementById:key=>ids[key]}})
const urls=new Set(),check=u=>{assert(u&&fs.existsSync(__dirname+'/'+u),u);urls.add(u)}
for(const b of ids.lc.children){b.onclick();check(ids.large.href)}
for(const b of ids.fc.children){b.onclick();check(ids.va.src);check(ids.vb.src)}
for(const m of ids.mc.children)for(const l of ids.lights.children)for(const f of ids.fail.children){
 m.onclick();l.onclick();f.onclick()
 for(const k of [ids.brick,ids.surface,ids.bad,ids.good])check(k.src)
 check(ids.source.href)
}
for(let i=0;i<=100;i++){ids.slide.value=i;ids.slide.oninput();assert.equal(ids.wipe.style['--pc'],i+'%')}
let n=0
for(const op of ids.site.children){
 ids.site.value=op.value
 for(const button of ids.angles.children){
 button.onclick();check(ids.hero.src);assert.equal(ids.kit.children.length,15)
 for(const b of ids.kit.children)check(b.href)
 n++
 }}
assert.equal(n,40)
for(const m of html.matchAll(/href="([^"#]+)"/g))check(m[1])
console.log(n,'setting views, 45 form combinations, 101 slider positions,',urls.size,'files checked')
