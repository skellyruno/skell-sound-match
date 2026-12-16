const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
class E{constructor(){this.children=[];this.value='';this.disabled=false;}add(o){this.children.push(o);if(this.children.length===1)this.value=String(o.value);}get length(){return this.children.length;}replaceChildren(...nodes){this.children=[...nodes];this.value='';}append(n){this.children.push(n);}setAttribute(){}click(){}}
const ids={};for(const id of ['group','note','tracks','coverage','search','family','stage','category','vote','notes','status','pause','reset','match','pos','time','export'])ids[id]=new E();
const heading=new E();let saved;
ids.payload=new E();ids.payload.textContent=fs.readFileSync(process.argv[2]+'.json','utf8');
const context={document:{getElementById:id=>ids[id],querySelector:()=>heading,createElement:()=>new E()},Option:class{constructor(text,value){this.text=text;this.value=String(value)}},localStorage:{getItem(){return null},setItem(){}},setInterval(){},setTimeout(){},URL:{createObjectURL(blob){saved=JSON.parse(blob.parts[0]);return 'blob:test'},revokeObjectURL(){}},Blob:class{constructor(parts){this.parts=parts}},console};
vm.createContext(context);vm.runInContext(fs.readFileSync(process.argv[2],'utf8'),context);
assert(ids.coverage.textContent.includes('2/2'));assert(ids.coverage.textContent.includes('Free'));assert(ids.vote.disabled);
ids.family.value='other';ids.family.onchange();assert.equal(ids.group.children.length,1);assert.equal(ids.group.children[0].value,'1');assert(!ids.vote.disabled);assert.equal(ids.vote.value,'');
ids.search.value='not-present';ids.search.oninput();assert.equal(ids.group.children.length,0);assert(ids.vote.disabled);
ids.search.value='';ids.family.value='';ids.family.onchange();ids.export.onclick();assert.equal(saved.results.length,2);assert(saved.results.every(r=>r.preferred===''));console.log('PASS: filters, protected reference, coverage and complete blank-vote export');
