const fs=require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync(__dirname+'/Review.html','utf8'), bs=[{},{},{}].map(o=>({click(){this.onclick()},setAttribute(k,v){this[k]=v}})),input={},figure={style:{setProperty(k,v){this[k]=v}}},items={before:{},after:{},caption:{}};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],{document:{querySelectorAll:()=>bs,querySelector:k=>k==='figure'?figure:input,getElementById:k=>items[k]}})
for(let b of bs){b.click();assert(b['aria-pressed']);for(let k of ['before','after'])assert(fs.existsSync(__dirname+'/'+items[k].src));for(let v=0;v<=100;v++){input.value=v;input.oninput();assert.equal(figure.style['--x'],v+'%')}}
console.log('Three comparisons, six images and all 303 slider positions passed')
