// write.cjs NM in.mdx geo.json|- out.mdx tolRot tolPos : geosets nuevos + claves lineales simplificadas
const fs=require('fs'); const w=require(process.argv[2]+'/war3-model');
const b=fs.readFileSync(process.argv[3]); const m=w.parseMDX(b.buffer.slice(b.byteOffset,b.byteOffset+b.length));
const tolR=+process.argv[6]||0, tolP=+process.argv[7]||0; let antes=0, despues=0;
if (process.argv[4]!=='-') {
  const geo=JSON.parse(fs.readFileSync(process.argv[4]));
  const keep=[];
  geo.forEach((d,i)=>{ if(d===null) return; const g=m.Geosets[i];
    g.Vertices=new Float32Array(d.V); g.Normals=new Float32Array(d.N); g.TVertices=[new Float32Array(d.UV)];
    g.VertexGroup=new Uint8Array(d.G); g.Faces=new Uint16Array(d.F); g.Groups=d.Groups;
    let mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9]; for(let k=0;k<d.V.length;k++){mn[k%3]=Math.min(mn[k%3],d.V[k]);mx[k%3]=Math.max(mx[k%3],d.V[k]);}
    g.MinimumExtent=new Float32Array(mn); g.MaximumExtent=new Float32Array(mx);
    keep.push(i);});
  if (keep.length!==m.Geosets.length) { // geosets duplicados quitados: renumerar GeosetAnims
    const map=new Map(keep.map((o,n)=>[o,n])); m.Geosets=keep.map(i=>m.Geosets[i]);
    m.GeosetAnims=(m.GeosetAnims||[]).filter(a=>map.has(a.GeosetId)).map(a=>(a.GeosetId=map.get(a.GeosetId),a));
  }
}
// claves: quitar las que la interpolación lineal entre vecinas reproduce (dentro de cada secuencia)
const seqs=m.Sequences.map(s=>s.Interval);
function inSeq(f){return seqs.findIndex(([a,c])=>f>=a&&f<=c);}
function slerpErr(a,b,c,t){ // cuaternión: error angular de nlerp(a,c,t) contra b
  let d=a[0]*c[0]+a[1]*c[1]+a[2]*c[2]+a[3]*c[3]; const s=d<0?-1:1;
  const q=[0,1,2,3].map(i=>a[i]*(1-t)+s*c[i]*t); const n=Math.hypot(...q), nb=Math.hypot(...b)||1; const dd=Math.abs(q.reduce((x,v,i)=>x+v/n*b[i]/nb,0));  // v32u: b normalizado (modelos _opt traen cuaterniones de largo 0,996-0,999)
  return 2*Math.acos(Math.min(1,dd));}
function simplify(tr,rot,tol){
  if(!tr||!tr.Keys||tr.Keys.length<3||tol<=0||tr.GlobalSeqId!=null&&tr.GlobalSeqId>=0) return;
  if(tr.LineType>=2){tr.LineType=1; for(const k of tr.Keys){delete k.InTan; delete k.OutTan;}}  // Hermite/Bezier muestreado denso -> lineal
  antes+=tr.Keys.length; let K=tr.Keys; let changed=true;
  while(changed){changed=false; const out=[K[0]];
    for(let i=1;i<K.length-1;i++){const a=out[out.length-1],bk=K[i],c=K[i+1];
      const sa=inSeq(a.Frame),sb=inSeq(bk.Frame),sc=inSeq(c.Frame);
      if(sa!==sb||sb!==sc||sa<0){out.push(bk);continue;}
      const t=(bk.Frame-a.Frame)/(c.Frame-a.Frame);
      const err=rot?slerpErr([...a.Vector],[...bk.Vector],[...c.Vector],t):Math.max(...[0,1,2].map(j=>Math.abs(a.Vector[j]*(1-t)+c.Vector[j]*t-bk.Vector[j])));
      if(err<=tol){changed=true;} else out.push(bk);}
    out.push(K[K.length-1]); K=out;}
  tr.Keys=K; despues+=K.length;}
for(const n of [...m.Bones,...m.Helpers]){simplify(n.Translation,false,tolP);simplify(n.Rotation,true,tolR);simplify(n.Scaling,false,tolP/100);}
const out=Buffer.from(w.generateMDX(m)); fs.writeFileSync(process.argv[5],out);
const tipos=[...m.Bones,...m.Helpers].map(n=>['Translation','Rotation','Scaling'].map(k=>n[k]?n[k].LineType:'-').join('')).join(' ');
console.log(process.argv[5].split('/').pop(),'bytes',b.length,'->',out.length,'claves',antes,'->',despues, tolR>0?'linetypes '+[...new Set(tipos.split(' '))].join(','):'');
