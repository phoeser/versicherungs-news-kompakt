// Liest den Text eines PDF im Browser (Chrome, Seite der Versicherer-Domain), für die AVB-Erfassung.
// Nutzung: Code einfügen, dann: await __load2(url); __all('Regex', 200, 10); __w(index, 450)
// Verschlüsselte PDFs (Standard-Handler, leeres Benutzerpasswort, RC4 oder AESV2) werden entschlüsselt.
window.__L=x=>{let o='';for(let i=0;i<x.length;i+=8192)o+=String.fromCharCode.apply(null,x.subarray(i,i+8192));return o};
window.__md5=function(bytes){const K=[],S=[7,12,17,22,7,12,17,22,7,12,17,22,7,12,17,22,5,9,14,20,5,9,14,20,5,9,14,20,5,9,14,20,4,11,16,23,4,11,16,23,4,11,16,23,4,11,16,23,6,10,15,21,6,10,15,21,6,10,15,21,6,10,15,21];for(let i=0;i<64;i++)K[i]=Math.floor(Math.abs(Math.sin(i+1))*2**32)>>>0;const l=bytes.length;const nl=((l+8>>6)+1)*64;const m=new Uint8Array(nl);m.set(bytes);m[l]=0x80;const bl=l*8;for(let i=0;i<8;i++)m[nl-8+i]=Math.floor(bl/2**(8*i))&255;let a0=0x67452301,b0=0xefcdab89,c0=0x98badcfe,d0=0x10325476;for(let o=0;o<nl;o+=64){const M=[];for(let i=0;i<16;i++)M[i]=m[o+4*i]|m[o+4*i+1]<<8|m[o+4*i+2]<<16|m[o+4*i+3]<<24;let A=a0,B=b0,C=c0,D=d0;for(let i=0;i<64;i++){let F,g;if(i<16){F=(B&C)|(~B&D);g=i}else if(i<32){F=(D&B)|(~D&C);g=(5*i+1)%16}else if(i<48){F=B^C^D;g=(3*i+5)%16}else{F=C^(B|~D);g=(7*i)%16}F=(F+A+K[i]+M[g])|0;A=D;D=C;C=B;B=(B+((F<<S[i])|(F>>>(32-S[i]))))|0}a0=(a0+A)|0;b0=(b0+B)|0;c0=(c0+C)|0;d0=(d0+D)|0}const out=new Uint8Array(16);[a0,b0,c0,d0].forEach((v,j)=>{for(let i=0;i<4;i++)out[4*j+i]=(v>>>(8*i))&255});return out};
window.__rc4=(key,data)=>{const S=[...Array(256).keys()];let j=0;for(let i=0;i<256;i++){j=(j+S[i]+key[i%key.length])&255;[S[i],S[j]]=[S[j],S[i]]}let i=0;j=0;const o=new Uint8Array(data.length);for(let k=0;k<data.length;k++){i=(i+1)&255;j=(j+S[i])&255;[S[i],S[j]]=[S[j],S[i]];o[k]=data[k]^S[(S[i]+S[j])&255]}return o};
// Schlüssel aus dem /Encrypt-Dictionary (Algorithmus 2 der PDF-Spezifikation, leeres Passwort)
window.__crypt=function(s,O){const m=s.match(/\/Encrypt\s+(\d+)\s+0\s+R/);if(!m||!O[m[1]])return null;const d=O[m[1]].d;
 const lit=k=>{const h=d.match(new RegExp('/'+k+'\\s*<([0-9a-fA-F]+)>'));if(h)return h[1].match(/../g).map(x=>parseInt(x,16));let i=d.search(new RegExp('/'+k+'\\s*\\('));i=d.indexOf('(',i);let dep=0,o=[];i++;while(i<d.length){const c=d[i];if(c==='\\'){const x=d[i+1];if(/[0-7]/.test(x)){let q=1;while(q<3&&/[0-7]/.test(d[i+1+q]))q++;o.push(parseInt(d.substr(i+1,q),8)&255);i+=1+q;continue}if(x==='\r'||x==='\n'){i+=2;if(x==='\r'&&d[i]==='\n')i++;continue}o.push(({n:10,r:13,t:9,b:8,f:12})[x]??x.charCodeAt(0));i+=2;continue}if(c==='(')dep++;else if(c===')'){if(!dep)break;dep--}o.push(c.charCodeAt(0));i++}return o};
 const R=+(d.match(/\/R\s+(\d+)/)||[0,2])[1],P=parseInt(d.match(/\/P\s*(-?\d+)/)[1]),len=R<3?5:Math.max(5,Math.min(16,(Math.max(0,...[...d.matchAll(/\/Length\s+(\d+)/g)].map(x=>+x[1]).filter(x=>x>=40))||(R>=4?128:40))/8)),aes=/AESV2/.test(d);if(R>4)return {r6:true,aes:true,U:lit('U'),UE:lit('UE'),eid:m[1]};
 const id=(s.match(/\/ID\s*\[\s*<([0-9a-fA-F]+)>/)||[0,''])[1].match(/../g)||[];const pad=[0x28,0xBF,0x4E,0x5E,0x4E,0x75,0x8A,0x41,0x64,0x00,0x4E,0x56,0xFF,0xFA,0x01,0x08,0x2E,0x2E,0x00,0xB6,0xD0,0x68,0x3E,0x80,0x2F,0x0C,0xA9,0xFE,0x64,0x53,0x69,0x7A];
 let h=__md5(new Uint8Array([...pad,...lit('O').slice(0,32),P&255,(P>>8)&255,(P>>16)&255,(P>>>24)&255,...id.map(x=>parseInt(x,16)),...(R>=4&&/EncryptMetadata\s*false/.test(d)?[255,255,255,255]:[])]));if(R>=3)for(let i=0;i<50;i++)h=__md5(h.slice(0,len));
 return {key:h.slice(0,len),aes,eid:m[1]}};
// AES-256 (R5/R6): Algorithmus 2.B, leeres Benutzerpasswort, Dateischlüssel aus /UE
window.__aesNoPad=async(key,iv,data,enc)=>{const k=await crypto.subtle.importKey('raw',new Uint8Array(key),'AES-CBC',false,[enc?'encrypt':'decrypt']);
 if(enc)return new Uint8Array(await crypto.subtle.encrypt({name:'AES-CBC',iv:new Uint8Array(iv)},k,new Uint8Array(data))).slice(0,data.length);
 const ek=await crypto.subtle.importKey('raw',new Uint8Array(key),'AES-CBC',false,['encrypt']);const last=data.slice(data.length-16);
 const extra=new Uint8Array(await crypto.subtle.encrypt({name:'AES-CBC',iv:new Uint8Array(last)},ek,new Uint8Array(16).fill(16))).slice(0,16);
 return new Uint8Array(await crypto.subtle.decrypt({name:'AES-CBC',iv:new Uint8Array(iv)},k,new Uint8Array([...data,...extra])))};
window.__r6key=async C=>{const U=C.U,salt=U.slice(40,48);const sha=async(a,x)=>new Uint8Array(await crypto.subtle.digest(a,new Uint8Array(x)));
 let K=await sha('SHA-256',salt);if(C.R6!==false){let i=0;while(true){const K1=[];for(let r=0;r<64;r++)K1.push(...K);const E=await __aesNoPad(K.slice(0,16),K.slice(16,32),K1,true);let m=0;for(let q=0;q<16;q++)m+=E[q];m%=3;K=await sha(['SHA-256','SHA-384','SHA-512'][m],E);i++;if(i>=64&&E[E.length-1]<=i-32)break}K=K.slice(0,32)}
 return await __aesNoPad(K,new Array(16).fill(0),C.UE.slice(0,32),false)};
window.__dek=async(C,num,raw)=>{if(C.r6){const ck=await crypto.subtle.importKey('raw',C.key,'AES-CBC',false,['decrypt']);raw=raw.slice(0,16+Math.floor((raw.length-16)/16)*16);try{return new Uint8Array(await crypto.subtle.decrypt({name:'AES-CBC',iv:raw.slice(0,16)},ck,raw.slice(16)))}catch(e){return new Uint8Array(0)}}const kk=__md5(new Uint8Array([...C.key,num&255,(num>>8)&255,(num>>16)&255,0,0,...(C.aes?[0x73,0x41,0x6C,0x54]:[])])).slice(0,Math.min(C.key.length+5,16));if(!C.aes)return __rc4(kk,raw);raw=raw.slice(0,16+Math.floor((raw.length-16)/16)*16);const ck=await crypto.subtle.importKey('raw',kk,'AES-CBC',false,['decrypt']);try{return new Uint8Array(await crypto.subtle.decrypt({name:'AES-CBC',iv:raw.slice(0,16)},ck,raw.slice(16)))}catch(e){return new Uint8Array(0)}};
window.__inf=async function(u){const ds=new DecompressionStream('deflate');const w=ds.writable.getWriter();w.write(u).catch(()=>{});w.close().catch(()=>{});const rd=ds.readable.getReader();let ch=[],tot=0;try{while(true){const {value,done}=await rd.read();if(done)break;ch.push(value);tot+=value.length}}catch(e){}let o=new Uint8Array(tot),p=0;for(const c of ch){o.set(c,p);p+=c.length}return o};
window.__load2=async function(url){
const L=__L; // echtes Latin-1 (TextDecoder('latin1') ist Windows-1252 und verfälscht Bytes 0x80–0x9F)
const b=new Uint8Array(await (await fetch(url)).arrayBuffer());const s=L(b);
const O={};const re=/(\d+)\s+0\s+obj\b/g;let m;
while((m=re.exec(s))){const st=m.index+m[0].length;const e=s.indexOf('endobj',st);const body=s.slice(st,e);const si=body.search(/stream(\r\n|\r|\n)/);
 if(si>=0){const ds=st+si+body.slice(si).match(/stream(\r\n|\r|\n)/)[0].length;const de=s.indexOf('endstream',ds);const dd=body.slice(0,si);const lm=dd.match(/\/Length\s+(\d+)(?!\s+\d+\s+R)/);O[m[1]]={d:dd,raw:b.slice(ds,lm&&ds+ +lm[1]<=de?ds+ +lm[1]:de),n:+m[1]}}else O[m[1]]={d:body}}
const dec=async o=>{if(o.dec!==undefined)return o.dec;if(!o.raw)return o.dec='';if(CR&&o.n&&!o.dk&&String(o.n)!==CR.eid&&!/\/Type\s*\/XRef/.test(o.d)){o.raw=await __dek(CR,o.n,o.raw);o.dk=1}o.dec=/FlateDecode/.test(o.d)?L(await __inf(o.raw)):L(o.raw);return o.dec};
const CR=__crypt(s,O);if(CR&&CR.err)throw CR.err;if(CR&&CR.r6){CR.R6=!/\/R\s+5\b/.test(O[CR.eid].d);CR.key=await __r6key(CR)}
for(const k of Object.keys(O)){const o=O[k];if(/\/Type\s*\/ObjStm/.test(o.d)){const t=await dec(o);const n=+o.d.match(/\/N\s+(\d+)/)[1],f=+o.d.match(/\/First\s+(\d+)/)[1];const hdr=t.slice(0,f).trim().split(/\s+/).map(Number);for(let i=0;i<n;i++){const num=hdr[2*i],off=hdr[2*i+1],end=i+1<n?hdr[2*i+3]:t.length-f;if(!O[num])O[num]={d:t.slice(f+off,f+end)}}}}
const ref=(d,key)=>{const r=d.match(new RegExp('/'+key+'\\s+(\\d+)\\s+0\\s+R'));return r?r[1]:null};
const dictOf=(d,key)=>{const i=d.search(new RegExp('/'+key+'\\s*<<'));if(i<0){const r=ref(d,key);return r&&O[r]?O[r].d:null}let j=d.indexOf('<<',i),dep=0,k=j;for(;k<d.length;k++){if(d.startsWith('<<',k)){dep++;k++}else if(d.startsWith('>>',k)){dep--;k++;if(!dep)break}}return d.slice(j,k+1)};
const cm={};const cmap=async id=>{if(cm[id])return cm[id];const t=await dec(O[id]);const map={};let len=2;const cs=t.match(/begincodespacerange\s*<([0-9a-fA-F]+)>/);if(cs)len=cs[1].length/2;
 for(const blk of t.match(/beginbfchar[\s\S]*?endbfchar/g)||[])for(const p of blk.matchAll(/<([0-9a-fA-F]+)>\s*<([0-9a-fA-F]+)>/g))map[parseInt(p[1],16)]=hx(p[2]);
 for(const blk of t.match(/beginbfrange[\s\S]*?endbfrange/g)||[])for(const p of blk.matchAll(/<([0-9a-fA-F]+)>\s*<([0-9a-fA-F]+)>\s*(<([0-9a-fA-F]+)>|\[([^\]]*)\])/g)){const a=parseInt(p[1],16),z=parseInt(p[2],16);if(p[4]){const base=parseInt(p[4],16);for(let c=a;c<=z;c++)map[c]=String.fromCodePoint(base+c-a)}else{const arr=[...p[5].matchAll(/<([0-9a-fA-F]+)>/g)];for(let c=a;c<=z;c++)map[c]=arr[c-a]?hx(arr[c-a][1]):''}}
 return cm[id]={map,len}};
function hx(h){let o='';for(let i=0;i+3<h.length+0;i+=4)o+=String.fromCharCode(parseInt(h.substr(i,4),16));return o}
const cat=Object.values(O).find(o=>/\/Type\s*\/Catalog/.test(o.d));const pages=[];const walk=id=>{if(!O[id]||O[id].d==null)return;const d=O[id].d;if(/\/Type\s*\/Pages/.test(d)){const km=d.match(/\/Kids\s*\[([^\]]*)\]/);if(!km)return;for(const x of km[1].matchAll(/(\d+)\s+\d+\s+R/g))walk(x[1])}else pages.push(id)};if(cat&&ref(cat.d,'Pages'))walk(ref(cat.d,'Pages'));if(!pages.length)for(const [id,o] of Object.entries(O))if(o&&typeof o.d==='string'&&/\/Type\s*\/Page[^s]/.test(o.d))pages.push(id);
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
 let cids=[];const cr=pd.match(/\/Contents\s*\[([^\]]*)\]/);if(cr)cids=[...cr[1].matchAll(/(\d+)\s+0\s+R/g)].map(x=>x[1]);else{const c=ref(pd,'Contents');if(c)cids=O[c]&&!O[c].raw&&/^\s*\[/.test(O[c].d)?[...O[c].d.matchAll(/(\d+)\s+0\s+R/g)].map(x=>x[1]):[c]}
 let txt='';for(const c of cids)if(O[c])txt+=await dec(O[c])+'\n';
 out.push(await run(txt,fonts,xobOf(res),0))}
window.__P=out;window.__TT=out.join(' ').replace(/\s+/g,' ');return [b.length,pages.length,window.__TT.length]};
window.__all=(re,n=200,max=20,from=0)=>{const T=window.__TT;const out=[];const r=new RegExp(re,'g');let m;while((m=r.exec(T))&&out.length<max){if(m.index>=from)out.push(m.index+': '+T.slice(Math.max(0,m.index-n/2),m.index+n).replace(/[^A-Za-zÄÖÜäöüß0-9 .,;:()\-%€]/g,' '))}return out};
window.__w=(i,n=450)=>i+': '+window.__TT.slice(i,i+n).replace(/[^A-Za-zÄÖÜäöüß0-9 .,;:()\-%€]/g,' ');
