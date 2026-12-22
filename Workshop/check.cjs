const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict')
const html=fs.readFileSync(__dirname+'/Review.html','utf8')
const stub=()=>({children:[],value:'0',style:{setProperty(k,v){this[k]=v}},setAttribute(k,v){this[k]=v},append(n){this.children.push(n)},replaceChildren(){this.children=[]},scrollIntoView(){}})
const items=Object.fromEntries([...html.matchAll(/ id="(\w+)"/g)].map(m=>[m[1],stub()]))
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],{document:{createElement:stub,getElementById:k=>items[k]}})
const files=new Set()
for(const item of items.choices.children){
 item.onclick();assert.equal(item['aria-pressed'],'true')
 for(let i=0;i<=100;i++){
  items.slide.oninput({target:{value:i}});assert.equal(items.stage.style['--pc'],i+'%')
 }
 for(const key of ['before','wipe','after'])items[key].onclick()
 files.add(items.a.src);files.add(items.b.src)
}
items.next.onclick();assert.equal(items.shot.textContent,'East pair')
for(const b of items.maps.children){
 b.onclick();assert.equal(items.parts.children.length,6)
 files.add(items.hero.src)
 for(const k of items.parts.children){k.onclick();assert.equal(k['aria-pressed'],'true');files.add(items.thumb.href)}
}
assert.equal(files.size,106)
for(const path of files)assert(fs.existsSync(__dirname+'/'+path),path)
console.log('18 comparisons, 1,818 slider positions, 10 settings, 60 asset selectors and 106 image references passed.')
