// v29l (01/12/2026): pieza de la R del Shinigami a partir de ChainPrison.mdx ("Hell Bound" de Judash137, corregido en
// fuentes/shinigami). Para escalarla a un área de 1500 (×9 en el juego) sin que las cadenas suban a 4500:
// - Fuera el geoset 0 (disco de sombra a z 500: a ×9 quedaría a 4500 de alto, sobre o delante de la cámara).
// - Alturas ×Z (0,3 por defecto): vértices, normales sin tocar, pivotes y claves de traslación en z. Es una escala
//   afín en z sobre todo el modelo: la pose se conserva salvo esa escala.
// Uso: node prision_v29l.cjs ENTRADA.mdx SALIDA.mdx [Z]
const {read,save,allNodes}=require('/home/snz/Documentos/ChatGPT/Proyect/ModelEditor/src/model.cjs');
const [ent,sal,zs]=process.argv.slice(2);const Z=+(zs||0.3);
const m=read(ent);
const g0=m.geosets[0];let zmin=1e9;for(let i=2;i<g0.vertices.length;i+=3)zmin=Math.min(zmin,g0.vertices[i]);
if(m.geosets.length!==3||zmin<450)throw new Error('geoset 0 no es el disco alto ('+zmin+')');
if(m.geosetAnimations.some(a=>a.geosetId===0))throw new Error('el geoset 0 tiene animación');
m.geosets.splice(0,1);for(const a of m.geosetAnimations)a.geosetId-=1;
for(const g of m.geosets)for(let i=2;i<g.vertices.length;i+=3)g.vertices[i]*=Z;
for(const p of m.pivotPoints)p[2]*=Z;
let k=0;for(const n of allNodes(m))for(const t of n.animations)if(t.name==='KGTR'){for(const v of t.values)v[2]*=Z;if(t.inTans)for(const v of t.inTans)v[2]*=Z;if(t.outTans)for(const v of t.outTans)v[2]*=Z;k++;}
for(const s of m.sequences){s.extent.min[2]*=Z;s.extent.max[2]*=Z;}
save(m,sal);
console.log('prisión: geosets',m.geosets.length,'pistas de traslación',k,'alto ×'+Z);
