// v32n (06/12/2026): esfera de localizador como efecto pegado al icono (Leon: "la esfera va como efecto en el icono
// indicador, ese efecto se altera con el tamanio del icono").
// El efecto hereda la escala del icono: la escala relativa esfera/icono va dentro del modelo (FACTOR), y el color
// que antes daba SetUnitVertexColor va en los colores de geoset (R G B de 0 a 255, multiplican igual).
// Además: sólo Birth/Stand/Death (fuera Medium/Large), vértices sin uso fuera y un pequeño retroceso en Z (DZ, en
// unidades del modelo ya escalado) para que el icono quede delante, como cuando la esfera iba 1 unidad detrás.
// Uso: node esfera_fx_v32n.cjs ORIGEN.mdx DESTINO.mdx FACTOR R G B DZ
const fs=require('fs');const wm=require('/home/snz/Documentos/Slendytubbies-WC3-recuperado-2026-10-09/Personajes-WC3-127b/migracion-linux/runtime/node_modules/war3-model');
const [src,dst,fa,r,g,b,dza]=process.argv.slice(2);const k=Number(fa),tint=[r,g,b].map(Number),dz=Number(dza||0);
if(!(k>0)||tint.some(x=>!(x>=0&&x<=255)))throw new Error('argumentos');
const m=wm.parseMDX(new Uint8Array(fs.readFileSync(src)).buffer);
const FIN=10000;
m.Sequences=m.Sequences.filter(s=>s.Interval[1]<=FIN);
if(m.Sequences.map(s=>s.Name).join()!=='Birth,Stand,Death')throw new Error('secuencias '+m.Sequences.map(s=>s.Name));
const visto=new Set();
const recorta=(o)=>{if(!o||typeof o!=='object'||visto.has(o)||ArrayBuffer.isView(o))return;visto.add(o);
  if(Array.isArray(o.Keys)&&o.Keys.length&&o.Keys[0].Frame!==undefined&&o.GlobalSeqId==null){const f=o.Keys.filter(q=>q.Frame<=FIN);if(f.length)o.Keys=f;}
  for(const v of Object.values(o))recorta(v);};
recorta(m.Nodes);recorta(m.Materials);recorta(m.TextureAnims);recorta(m.GeosetAnims);
// Vértices sin uso fuera.
for(const G of m.Geosets){const n=G.Vertices.length/3,usa=new Int32Array(n).fill(-1);let c=0;
  for(const i of G.Faces)if(usa[i]<0)usa[i]=c++;
  const sel=(a,w,T)=>{const o=new T(c*w);for(let i=0;i<n;i++)if(usa[i]>=0)for(let j=0;j<w;j++)o[usa[i]*w+j]=a[i*w+j];return o;};
  G.Vertices=sel(G.Vertices,3,Float32Array);G.Normals=sel(G.Normals,3,Float32Array);
  G.TVertices=G.TVertices.map(t=>sel(t,2,Float32Array));G.VertexGroup=sel(G.VertexGroup,1,Uint8Array);
  G.Faces=Uint16Array.from(G.Faces,i=>usa[i]);}
// Escala (como escalar_mdx.cjs) y retroceso.
const mul=(a)=>{for(let i=0;i<a.length;i++)a[i]*=k;};
const ext=(o)=>{if(!o)return;if(o.Min)mul(o.Min);if(o.Max)mul(o.Max);if(o.BoundsRadius!=null)o.BoundsRadius*=k;};
const vT=new Set();const pista=(t)=>{if(!t||vT.has(t))return;vT.add(t);if(Array.isArray(t.Keys))for(const q of t.Keys){if(q.Vector)mul(q.Vector);if(q.InTan)mul(q.InTan);if(q.OutTan)mul(q.OutTan);}else if(ArrayBuffer.isView(t)||Array.isArray(t))mul(t);};
ext(m.Info);for(const s of m.Sequences)ext(s);
for(const G of m.Geosets){mul(G.Vertices);for(let i=2;i<G.Vertices.length;i+=3)G.Vertices[i]+=dz;ext(G);for(const a of G.Anims||[])ext(a);}
for(const p of m.PivotPoints){mul(p);p[2]+=dz;}
for(const n of m.Nodes){if(!n)continue;pista(n.Translation);}
if(m.ParticleEmitters2.length||(m.RibbonEmitters||[]).length)throw new Error('emisores');
// Color.
for(const a of m.GeosetAnims){const c=a.Color;const f=(v)=>{for(let i=0;i<3;i++)v[i]*=tint[2-i]/255;};
  if(c&&Array.isArray(c.Keys))c.Keys.forEach(q=>f(q.Vector));else if(c)f(c);}
fs.writeFileSync(dst,Buffer.from(wm.generateMDX(m)));
const r2=wm.parseMDX(new Uint8Array(fs.readFileSync(dst)).buffer);
console.log(dst.split('/').pop(),'x'+k,'verts',r2.Geosets.map(G=>G.Vertices.length/3).join('/'),r2.Sequences.map(s=>s.Name).join(','),fs.statSync(dst).size,'B');
