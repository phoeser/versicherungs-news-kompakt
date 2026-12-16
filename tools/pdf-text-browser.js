// Liest den Text eines PDF im Browser (Chrome, Seite der Versicherer-Domain), für die AVB-Erfassung.
// Nutzung: Code einfügen, dann: await __load2(url); __all('Regex', 200, 10); __w(index, 450)
window.__inf=async function(u){const ds=new DecompressionStream('deflate');const w=ds.writable.getWriter();w.write(u).catch(()=>{});w.close().catch(()=>{});const rd=ds.readable.getReader();let ch=[],tot=0;try{while(true){const {value,done}=await rd.read();if(done)break;ch.push(value);tot+=value.length}}catch(e){}let o=new Uint8Array(tot),p=0;for(const c of ch){o.set(c,p);p+=c.length}return o};
window.__load2=async function(url){
const L=x=>new TextDecoder('latin1').decode(x);
const b=new Uint8Array(await (await fetch(url)).arrayBuffer());const s=L(b);
const O={};const re=/(\d+)\s+0\s+obj\b/g;let m;
while((m=re.exec(s))){const st=m.index+m[0].length;const e=s.indexOf('endobj',st);const body=s.slice(st,e);const si=body.search(/stream\r?\n/);
 if(si>=0){const ds=st+si+body.slice(si).match(/stream\r?\n/)[0].length;const de=s.indexOf('endstream',ds);O[m[1]]={d:body.slice(0,si),raw:b.slice(ds,de)}}else O[m[1]]={d:body}}
const dec=async o=>{if(o.dec!==undefined)return o.dec;o.dec=/FlateDecode/.test(o.d)?L(await __inf(o.raw)):L(o.raw);return o.dec};
for(const k of Object.keys(O)){const o=O[k];if(/\/Type\s*\/ObjStm/.test(o.d)){const t=await dec(o);const n=+o.d.match(/\/N\s+(\d+)/)[1],f=+o.d.match(/\/First\s+(\d+)/)[1];const hdr=t.slice(0,f).trim().split(/\s+/).map(Number);for(let i=0;i<n;i++){const num=hdr[2*i],off=hdr[2*i+1],end=i+1<n?hdr[2*i+3]:t.length-f;if(!O[num])O[num]={d:t.slice(f+off,f+end)}}}}
const ref=(d,key)=>{const r=d.match(new RegExp('/'+key+'\\s+(\\d+)\\s+0\\s+R'));return r?r[1]:null};
const dictOf=(d,key)=>{const i=d.search(new RegExp('/'+key+'\\s*<<'));if(i<0){const r=ref(d,key);return r&&O[r]?O[r].d:null}let j=d.indexOf('<<',i),dep=0,k=j;for(;k<d.length;k++){if(d.startsWith('<<',k)){dep++;k++}else if(d.startsWith('>>',k)){dep--;k++;if(!dep)break}}return d.slice(j,k+1)};
const cm={};const cmap=async id=>{if(cm[id])return cm[id];const t=await dec(O[id]);const map={};let len=2;const cs=t.match(/begincodespacerange\s*<([0-9a-fA-F]+)>/);if(cs)len=cs[1].length/2;
 for(const blk of t.match(/beginbfchar[\s\S]*?endbfchar/g)||[])for(const p of blk.matchAll(/<([0-9a-fA-F]+)>\s*<([0-9a-fA-F]+)>/g))map[parseInt(p[1],16)]=hx(p[2]);
 for(const blk of t.match(/beginbfrange[\s\S]*?endbfrange/g)||[])for(const p of blk.matchAll(/<([0-9a-fA-F]+)>\s*<([0-9a-fA-F]+)>\s*(<([0-9a-fA-F]+)>|\[([^\]]*)\])/g)){const a=parseInt(p[1],16),z=parseInt(p[2],16);if(p[4]){const base=parseInt(p[4],16);for(let c=a;c<=z;c++)map[c]=String.fromCodePoint(base+c-a)}else{const arr=[...p[5].matchAll(/<([0-9a-fA-F]+)>/g)];for(let c=a;c<=z;c++)map[c]=arr[c-a]?hx(arr[c-a][1]):''}}
 return cm[id]={map,len}};
function hx(h){let o='';for(let i=0;i+3<h.length+0;i+=4)o+=String.fromCharCode(parseInt(h.substr(i,4),16));return o}
const cat=Object.values(O).find(o=>/\/Type\s*\/Catalog/.test(o.d));const pages=[];const walk=id=>{const d=O[id].d;if(/\/Type\s*\/Pages/.test(d)){const k=d.match(/\/Kids\s*\[([^\]]*)\]/)[1];for(const x of k.matchAll(/(\d+)\s+0\s+R/g))walk(x[1])}else pages.push(id)};walk(ref(cat.d,'Pages'));
let out=[];
const fontsOf=async res=>{const fd=res?dictOf(res,'Font'):null;const fonts={};if(fd)for(const f of fd.matchAll(/\/([^\s\/<>]+)\s+(\d+)\s+0\s+R/g)){const fo=O[f[2]];const tu=fo&&ref(fo.d,'ToUnicode');let c=tu&&O[tu]?await cmap(tu):null;if(c&&fo&&!/\/Subtype\s*\/Type0/.test(fo.d))c={map:c.map,len:1};fonts[f[1]]=c}return fonts};
const xobOf=res=>{const xd=res?dictOf(res,'XObject'):null;const x={};if(xd)for(const f of xd.matchAll(/\/([^\s\/<>]+)\s+(\d+)\s+0\s+R/g))x[f[1]]=f[2];return x};
const run=async(txt,fonts,xobs,depth)=>{let cur=null,page='';const st=[];let i=0;const n=txt.length;
 // Lexer: Strings mit verschachtelten Klammern, Hex-Strings, Arrays, Namen, Zahlen, Operatoren
 const lit=()=>{let d=0,o='';i++;while(i<n){const c=txt[i];if(c==='\\'){const x=txt[i+1];if(/[0-7]/.test(x)){let k=1;while(k<3&&/[0-7]/.test(txt[i+1+k]))k++;o+=String.fromCharCode(parseInt(txt.substr(i+1,k),8)&255);i+=1+k;continue}if(x==='\r'||x==='\n'){i+=2;if(x==='\r'&&txt[i]==='\n')i++;continue}o+=({n:'\n',r:'\r',t:'\t',b:'\b',f:'\f'})[x]||x;i+=2;continue}if(c==='('){d++}else if(c===')'){if(!d){i++;break}d--}o+=c;i++}return {s:o}};
 const hexs=()=>{const e=txt.indexOf('>',i);const h=txt.slice(i+1,e).replace(/\s/g,'');i=e+1;let o='';for(let k=0;k<h.length;k+=2)o+=String.fromCharCode(parseInt(h.substr(k,2).padEnd(2,'0'),16));return {s:o}};
 const str=raw=>{const bytes=[...raw].map(c=>c.charCodeAt(0)&255);if(!cur)return String.fromCharCode(...bytes);let o='';for(let k=0;k<bytes.length;k+=cur.len){let c=0;for(let j=0;j<cur.len;j++)c=c*256+(bytes[k+j]||0);o+=cur.map[c]!==undefined?cur.map[c]:(cur.len===1?String.fromCharCode(c):'')}return o};
 let arr=null;const push=v=>{if(arr)arr.push(v);else st.push(v)};
 while(i<n){const c=txt[i];
  if(/\s/.test(c)){i++;continue}
  if(c==='%'){while(i<n&&txt[i]!=='\n'&&txt[i]!=='\r')i++;continue}
  if(c==='('){push(lit());continue}
  if(c==='<'&&txt[i+1]==='<'){let d=0;while(i<n){if(txt.startsWith('<<',i)){d++;i+=2}else if(txt.startsWith('>>',i)){d--;i+=2;if(!d)break}else if(txt[i]==='('){lit()}else i++}push({dict:1});continue}
  if(c==='<'){push(hexs());continue}
  if(c==='['){arr=[];i++;continue}
  if(c===']'){st.push({a:arr||[]});arr=null;i++;continue}
  if(c==='/'){let j=i+1;while(j<n&&!/[\s\/\[\]()<>{}%]/.test(txt[j]))j++;push({name:txt.slice(i+1,j)});i=j;continue}
  let j=i;while(j<n&&!/[\s\/\[\]()<>{}%]/.test(txt[j]))j++;if(j===i){i++;continue}const tok=txt.slice(i,j);i=j;
  if(/^[-+.\d]/.test(tok)){push(parseFloat(tok));continue}
  // Operator
  if(tok==='BI'){const e=txt.indexOf('EI',i);i=e<0?n:e+2;st.length=0;continue}
  if(tok==='Tf'){const nm=st[st.length-2];cur=nm&&nm.name?(fonts[nm.name]||null):null}
  else if(tok==='Tj'||tok==="'"||tok==='"'){const v=st[st.length-1];if(tok!=='Tj')page+='\n';if(v&&v.s!==undefined)page+=str(v.s)}
  else if(tok==='TJ'){const v=st[st.length-1];if(v&&v.a)for(const e of v.a){if(e&&e.s!==undefined)page+=str(e.s);else if(typeof e==='number'&&e<-200)page+=' '}}
  else if(tok==='Do'){const nm=st[st.length-1];const id=nm&&nm.name&&xobs[nm.name];const xo=id&&O[id];if(xo&&depth<4&&/\/Subtype\s*\/Form/.test(xo.d)){const r2=dictOf(xo.d,'Resources');const f2=r2?await fontsOf(r2):fonts;page+=' '+await run(await dec(xo),Object.keys(f2).length?f2:fonts,r2?xobOf(r2):{},depth+1)+' '}}
  else if(tok==='ET'){page+='\n'}
  else if(tok==='T*'||tok==='Td'||tok==='TD'||tok==='Tm'){page+=' '}
  st.length=0}
 return page};
for(const pid of pages){const pd=O[pid].d;let res=dictOf(pd,'Resources');const fonts=await fontsOf(res);
 let cids=[];const cr=pd.match(/\/Contents\s*\[([^\]]*)\]/);if(cr)cids=[...cr[1].matchAll(/(\d+)\s+0\s+R/g)].map(x=>x[1]);else{const c=ref(pd,'Contents');if(c)cids=[c]}
 let txt='';for(const c of cids)if(O[c])txt+=await dec(O[c])+'\n';
 out.push(await run(txt,fonts,xobOf(res),0))}
window.__P=out;window.__TT=out.join(' ').replace(/\s+/g,' ');return [b.length,pages.length,window.__TT.length]};
window.__all=(re,n=200,max=20,from=0)=>{const T=window.__TT;const out=[];const r=new RegExp(re,'g');let m;while((m=r.exec(T))&&out.length<max){if(m.index>=from)out.push(m.index+': '+T.slice(Math.max(0,m.index-n/2),m.index+n).replace(/[^A-Za-zÄÖÜäöüß0-9 .,;:()\-%€]/g,' '))}return out};
window.__w=(i,n=450)=>i+': '+window.__TT.slice(i,i+n).replace(/[^A-Za-zÄÖÜäöüß0-9 .,;:()\-%€]/g,' ');
