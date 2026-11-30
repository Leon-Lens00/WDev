// v24b: zona de clic de los iconos de habilidad (media casilla: 21 × 38 px a profundidad 402), sacada de
// HeroHitCell.mdx (96 × 96 px, cuadrado de ±12,48 a z 1248). El eje Y del modelo es la X de pantalla.
// Uso: node zona_habilidad_v24b.cjs HeroHitCell.mdx SALIDA.mdx
const {read,save}=require('/home/snz/Documentos/ChatGPT/Proyect/ModelEditor/src/model.cjs');
const [src,out]=process.argv.slice(2),m=read(src),u=12.48/48;
const g=m.geosets[0],v=g.vertices;
if(v.length!==12)throw new Error('se esperaba un cuadrado');
for(let i=0;i<4;i++){if(Math.abs(Math.abs(v[i*3])-12.48)>.01||Math.abs(Math.abs(v[i*3+1])-12.48)>.01)throw new Error('cuadrado distinto');
 v[i*3]=Math.sign(v[i*3])*19*u;v[i*3+1]=Math.sign(v[i*3+1])*10.5*u;}
for(const e of [m.extent,...m.sequences.map(s=>s.extent),g.extent,...g.sequenceExtents]){e.min.set([-19*u,-10.5*u,1248]);e.max.set([19*u,10.5*u,1248]);e.boundsRadius=Math.fround(Math.hypot(19*u,10.5*u,1248));}
save(m,out);console.log('zona',(19*u).toFixed(3),(10.5*u).toFixed(3));
