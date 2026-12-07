// v29l (01/12/2026): retrato del Shinigami (Hero_Shinigami.mdx de DevMission v0.96, sin Portrait: su Stand -1) para
// la selección, con el método de retrato ligero. Leon: el retrato del modelo "no muy buena vista": su cámara Portrait
// mira a la cadera desde 375. Aquí la cámara se recoloca antes del ajuste: mismo ángulo, mirando a la cabeza
// (Bone_Head en el primer cuadro de la Stand, +10) desde 160, girada -10° y 7° de alto (elegido entre 12 encuadres
// dibujados: sombrero, capucha y amuleto dentro del marco). El resto como retrato_v29e.cjs.
// Uso: node retrato_v29l.cjs CARPETA_SALIDA RetratoShinigami
// v29e (01/12/2026): retratos de Lob (Lobo.mdx de Dev Us Dimensional, sin Portrait: su Stand - 1) y Yetix (pingüino
// nativo, su secuencia Portrait) para la selección, con el método de retrato ligero. Copia de retrato_soldado_v29b.cjs
// con la LISTA de estos dos (se elige por argumento) y el cambio de ruta de textura de cada uno antes de guardar.
// Uso: node retrato_v29e.cjs CARPETA_SALIDA RetratoLob|RetratoYetix
// Encuadre elegido (01/12): Lob zoom 0,85 desplazado (-1, -1,5); Yetix zoom 1,6 desplazado (0, -3,5).
// v29b (01/12/2026): Leon: "ajustemos el angulo a como lo muestra el juego" (captura del retrato del HUD): la secuencia
// es la Portrait del Marine (6, 176433-177367, la que usa el juego en el HUD), no la Stand (4), que lo mostraba de frente
// con el arma baja. Mismo encuadre; animada (19 claves en el intervalo).
// v29a (01/12/2026): en v28z el retrato no se veía en el juego (Leon: "modelo no se muestra en el cuadro"): pedía
// US_Ranger.BLP en la raíz, que el mapa no trae; la textura del Marine está importada como war3mapImported\SldRanger.blp
// (modelos_v28x.py la renombraba en el retrato fijo). Ahora el cambio de ruta va aquí, antes de guardar.
// v28z (01/12/2026): retrato animado del Soldado (Marine de Toys) con su Stand siempre (Leon: "tener su movimiento de
// stand en el portrait de la seleccion, no tiene talk pero estara siempre con stand"). Copia de retrato_v28o.cjs con:
// - LISTA sólo con el Soldado; habla null = una única secuencia (la Stand del Marine, renombrada Portrait porque el
//   ajuste ignora las secuencias que empiezan por "stand").
// - Tope de horneo: el geoset 0 del Marine tiene 240 vértices y 25 grupos, y el marco corta el torso: hornear cada
//   vértice que toca la pared pasaba de 256 grupos. Se hornean como mucho los que caben (los de más error primero);
//   el resto queda ajustado y la pared lo mete dentro.
// v28o (30/11/2026): Ivan salía entrecortado (pelo y cara se cortaban entre sí, vídeo 15.13.01 de Leon): el aplanado lo
// dejaba en ±0,45 de profundidad, así que capas a 1 unidad quedaban a 0,0085 y el búfer de profundidad del juego no
// las separaba. Noveno campo de LISTA: grosor de la losa (antes 0,45 para todos); Ivan 4. Décimo: error que hornea
// el vértice con su trayectoria exacta (antes 3); Ivan 1 (máx. 2,8 → 1,0 por ~14 KB).
// v28n (30/11/2026): el Fénix conserva su plano de fondo (geoset de team glow, opaco), que en el retrato nativo es el
// resplandor rojo-naranja detrás de la cabeza; queda contra la pared, llenando el marco, con TeamGlow00 (rojo, como
// en el vídeo 15.13.01 de Leon). Octavo campo de LISTA: textura para ese plano (null: se quita, como antes).
// v28n: Portrait Talk del Fénix con cabeceo suave y pequeño (Leon: «mueve la cabeza algo rara»).
// v28m (30/11/2026): encuadre igual al retrato nativo del HUD (vídeos de Leon 14.36.06 y 14.57.04): Ivan y el Fénix
// ~1,4 veces más grandes; ojos de Ivan al 40 % del alto y centrado; ojo del Fénix arriba a la derecha y pico a la
// izquierda. Medido por la distancia entre ojos (Ivan) y ojo-pico (Fénix) frente a la selección de v28l.
// v28l (30/11/2026): retratos animados de Ivan (Kael_portrait) y el Fénix (phoenix_portrait) para el panel de la
// selección, con reposo y habla como Tauren y Cairne. Copia de retrato_cairne.cjs (retrato ligero + horneo parcial,
// referencia wc3-classic-modeling/references/retrato-ligero-classic.md) con estos cambios:
// - LISTA con encuadre [zoom, tx, ty] como los retratos fijos v27g/v27x (zoom y desplazamiento en el plano del marco).
// - Se quitan partículas, cintas, luces, enganches y eventos (la llama del fénix saldría del marco).
// - Se conservan las animaciones de geoset (Kael abre la boca y parpadea con ellas), reindexadas.
// - El fénix sólo trae "Portrait": su "Portrait Talk" se crea copiando la secuencia y añadiendo cabeceos de la cabeza
//   (eje horizontal de la cámara), con el pico hacia arriba.
// Uso: node retrato_v28l.cjs CARPETA_SALIDA [paso_ms]
// Rehace los retratos sobre el esqueleto original: mismas claves de hueso, una cadena
// fija (billboard, aplanado, vista) y vertices de reposo ajustados por minimos cuadrados
// a la trayectoria proyectada de portrait-camera.cjs. No toca los originales.
const fs=require('node:fs'),path=require('node:path');
const base='/home/snz/Documentos/ChatGPT/Proyect',tools=base+'/TerrainDev/dialogue-system/tools';
const {Model,read,allNodes,save,dependency}=require(base+'/ModelEditor/src/model.cjs');
const Generic=dependency('mdx-m3-viewer/dist/cjs/viewer/handlers/mdx/genericobject').default;
const Camera=dependency('mdx-m3-viewer/dist/cjs/viewer/handlers/mdx/camera').default;
const {mat4,vec3,quat,mat3}=dependency('gl-matrix');
const outDir=process.argv[2],step=25;
const _s=0;
const HID=+(process.env.HID||1),CK=+(process.env.CK||4),TTOL=+(process.env.TTOL||.5),STOL=+(process.env.STOL||.07);
const W=24.36,XL=+(process.env.XL||12.9),YL=+(process.env.YL||10.2),VX=12.18,VY=9.477; // VX/VY: abertura visible del marco

function skin(m,si,f){ // matrices de cada grupo de cada geoset, en mundo
 const objs=new Map(allNodes(m).map((n,i)=>[n.objectId,new Generic(m,n,i)])),cache=new Map();
 const world=id=>{if(cache.has(id))return cache.get(id);const n=objs.get(id),t=vec3.create(),s=vec3.create(),q=new Float32Array(4);
  n.getTranslation(t,si,f,0);n.getRotation(q,si,f,0);n.getScale(s,si,f,0);
  const l=mat4.fromRotationTranslationScaleOrigin(mat4.create(),q,t,s,n.pivot);if(n.parentId!==-1)mat4.multiply(l,world(n.parentId),l);cache.set(id,l);return l;};
 const out=m.geosets.map(g=>{let c=0;return Array.from(g.matrixGroups,k=>{const ids=Array.from(g.matrixIndices.slice(c,c+k)),a=new Float64Array(16);c+=k;for(const id of ids)for(let j=0;j<16;j++)a[j]+=world(id)[j]/k;return a;});});
 out.world=world;return out;
}
function solve3(N,b){const m=N.map((r,i)=>[...r,b[i]]);for(let i=0;i<3;i++){let p=i;for(let j=i+1;j<3;j++)if(Math.abs(m[j][i])>Math.abs(m[p][i]))p=j;[m[i],m[p]]=[m[p],m[i]];for(let j=0;j<3;j++)if(j!==i){const k=m[j][i]/m[i][i];for(let c=i;c<4;c++)m[j][c]-=k*m[i][c];}}return m.map((r,i)=>r[3]/r[i]);}
function decimate(ts,vs,tol){ // Ramer-Douglas-Peucker por canal
 const keep=new Set([0,ts.length-1]);const rec=(a,b)=>{let w=-1,e=tol;for(let i=a+1;i<b;i++){const u=(ts[i]-ts[a])/(ts[b]-ts[a]);for(let c=0;c<vs[i].length;c++){const d=Math.abs(vs[i][c]-(vs[a][c]+(vs[b][c]-vs[a][c])*u));if(d>e){e=d;w=i;}}}if(w>=0){keep.add(w);rec(a,w);rec(w,b);}};rec(0,ts.length-1);return [...keep].sort((x,y)=>x-y);}

const report={};
const QUIEN=process.argv[3];
const TEXTURA={RetratoShinigami:null};
const LISTA=[
 // [salida, original, reposo, habla, zoom, tx, ty, fondo, losa, corte]
 ['RetratoShinigami','fuentes/shinigami/Hero_Shinigami.mdx',0,null,+(process.env.ZM||1),+(process.env.TX||0),+(process.env.TY||0),null,+(process.env.DP||4),+(process.env.CO||1)],
].filter(e=>e[0]===QUIEN);
if(LISTA.length!==1)throw new Error('uso: retrato_v29l.cjs SALIDA RetratoShinigami');
const qmul=(a,b)=>quat.multiply(quat.create(),a,b);
function hablaFenix(m,si,sign){ // copia de la secuencia si desplazada, con cabeceos en Bone_Head Portrait
 const [a,b]=m.sequences[si].interval,off=Math.ceil((b+667-a)/100)*100,a2=a+off,b2=b+off;
 const sq=m.sequences[si],ns=Object.assign(Object.create(Object.getPrototypeOf(sq)),sq);ns.name='Portrait Talk';ns.interval=new Uint32Array([a2,b2]);
 ns.extent=sq.extent;m.sequences.push(ns);
 const copia=tr=>{if(tr.globalSequenceId!==-1)return;const ks=[];for(let k=0;k<tr.frames.length;k++)if(tr.frames[k]>=a&&tr.frames[k]<=b)ks.push(k);if(!ks.length)return;
  const F=Array.from(tr.frames),V=tr.values.slice(),I=tr.inTans?tr.inTans.slice():null,O=tr.outTans?tr.outTans.slice():null;
  for(const k of ks){F.push(tr.frames[k]+off);V.push(tr.values[k].slice());if(I){I.push(tr.inTans[k].slice());O.push(tr.outTans[k].slice());}}
  tr.frames=new Uint32Array(F);tr.values=V;if(I){tr.inTans=I;tr.outTans=O;}};
 for(const n of allNodes(m))for(const tr of n.animations)copia(tr);
 for(const ga of m.geosetAnimations)for(const tr of ga.animations)copia(tr);
 const head=allNodes(m).find(n=>n.name==='Bone_Head Portrait'),rot=head.animations.find(t=>t.name==='KGRT');
 const c=new Camera(m,m.cameras[0]),idx=allNodes(m).indexOf(head),G=new Generic(m,head,idx);
 const ts=[],qs=[];
 for(let t=a;t<=b;t+=50){const q=new Float32Array(4);G.getRotation(q,si,t,0);ts.push(t);qs.push(Array.from(q));}
 const T2=[],Q2=[];
 for(let k=0;k<ts.length;k++){const t=ts[k],u=(t-a)/(b-a),env=Math.sin(Math.PI*u);
  // v28n: habla más natural: cabeceo suave de ~7° (antes 26° en tres rebotes con esquina) con ritmo de sílabas y un
  // leve giro lateral; todo vuelve a 0 en los extremos para enlazar con el reposo.
  const th=sign*env*(.06+.05*Math.sin(2*Math.PI*3*u)+.02*Math.sin(2*Math.PI*7*u)),yw=.04*env*Math.sin(2*Math.PI*2*u);
  const A=skin(m,si,t),P=mat3.fromMat4(mat3.create(),A.world(head.parentId)),I=mat3.invert(mat3.create(),P);
  const eye=vec3.clone(c.position),tg=vec3.clone(c.targetPosition),d=vec3.normalize(vec3.create(),vec3.subtract(vec3.create(),eye,tg)),r=vec3.normalize(vec3.create(),vec3.cross(vec3.create(),[0,0,1],d));
  const ax=vec3.normalize(vec3.create(),vec3.transformMat3(vec3.create(),r,I)),uv=vec3.cross(vec3.create(),d,r),ay=vec3.normalize(vec3.create(),vec3.transformMat3(vec3.create(),uv,I)),qn=qmul(quat.setAxisAngle(quat.create(),ay,yw),quat.setAxisAngle(quat.create(),ax,th));
  T2.push(t+off);Q2.push(Array.from(qmul(qn,qs[k])));}
 rot.interpolationType=1;rot.inTans=[];rot.outTans=[];
 rot.frames=new Uint32Array([...ts,...T2]);rot.values=[...qs,...Q2].map(q=>new Float32Array(q));
 return {si2:m.sequences.length-1,head,a,a2,off};
}
for(const [id,orig,idle,talk0,ZM,TX,TY,FONDO,LOSA,CORTE] of LISTA){
 const m=read(base+'/work/titulo-devmission-20261026/'+orig);
 {// v29l: cámara a la cabeza, mismo ángulo que la Portrait del modelo.
  const cam=m.cameras[0],hd=allNodes(m).find(n=>n.name==='Bone_Head'),A=skin(m,idle,m.sequences[idle].interval[0]);
  const h=vec3.transformMat4(vec3.create(),m.pivotPoints[hd.objectId],A.world(hd.objectId));
  const d=vec3.normalize(vec3.create(),vec3.subtract(vec3.create(),cam.position,cam.targetPosition));
  {const a=+(process.env.CA||-10)*Math.PI/180,e=+(process.env.CE||7)*Math.PI/180;d[0]=Math.cos(e)*Math.cos(a);d[1]=Math.cos(e)*Math.sin(a);d[2]=Math.sin(e);}
  const tg=[h[0],h[1],h[2]+(+(process.env.CZ||10))],D=+(process.env.CD||160);
  console.error('cabeza',Array.from(h).map(v=>v.toFixed(1)).join(' '));
  cam.targetPosition=new Float32Array(tg);cam.position=new Float32Array([tg[0]+d[0]*D,tg[1]+d[1]*D,tg[2]+d[2]*D]);}
 for(const k of ['particleEmitters','particleEmitters2','ribbonEmitters','lights','attachments','eventObjects','collisionShapes'])if(m[k])m[k]=[];
 if(talk0==null)m.sequences[idle].name='Portrait';
 let talk=talk0;
 if(talk<0){ // el pico debe subir en pantalla en el primer cabeceo
  const prueba=s=>{const mm=read(base+'/work/titulo-devmission-20261026/'+orig);const h=hablaFenix(mm,idle,s),cam=new Camera(mm,mm.cameras[0]);
   const eye=vec3.clone(cam.position),tg=vec3.clone(cam.targetPosition),d=vec3.normalize(vec3.create(),vec3.subtract(vec3.create(),eye,tg)),r=vec3.normalize(vec3.create(),vec3.cross(vec3.create(),[0,0,1],d)),u=vec3.cross(vec3.create(),d,r);
   const t1=h.a+Math.round((mm.sequences[idle].interval[1]-h.a)/6),A0=skin(mm,idle,t1),A1=skin(mm,h.si2,t1+h.off),hid=h.head.objectId;
   let best=0,dz=0;mm.geosets.forEach((g,gi)=>{let c0=0;const grp=Array.from(g.matrixGroups,k=>{const q=Array.from(g.matrixIndices.slice(c0,c0+k));c0+=k;return q;});
    for(let i=0;i<g.vertices.length/3;i++){if(!grp[g.vertexGroups[i]].includes(hid))continue;const x=g.vertices.slice(i*3,i*3+3),p0=vec3.transformMat4(vec3.create(),x,A0[gi][g.vertexGroups[i]]),p1=vec3.transformMat4(vec3.create(),x,A1[gi][g.vertexGroups[i]]);
     const piv=vec3.transformMat4(vec3.create(),mm.pivotPoints[hid],A0.world(hid)),dist=Math.abs(vec3.dot(r,vec3.subtract(vec3.create(),p0,piv)));if(dist>best){best=dist;dz=vec3.dot(u,p1)-vec3.dot(u,p0);}}});
   return dz;};
  const sign=prueba(1)>0?1:-1;console.error(id,'signo del cabeceo',sign);
  talk=hablaFenix(m,idle,sign).si2;
 }
 const gaMap=new Map();m.geosets.forEach((g,gi)=>gaMap.set(g,gi));
 if(!FONDO)m.geosets=m.geosets.filter(g=>m.materials[g.materialId].layers.some(l=>m.textures[l.textureId]?.replaceableId!==2));
 {const keep=new Map(m.geosets.map((g,i)=>[gaMap.get(g),i]));m.geosetAnimations=m.geosetAnimations.filter(ga=>keep.has(ga.geosetId));for(const ga of m.geosetAnimations)ga.geosetId=keep.get(ga.geosetId);}
 const selected=talk==null?[idle]:[idle,talk];
 const c=new Camera(m,m.cameras[0]),fov=c.fieldOfView,near=c.nearClippingPlane,focal=W/(2*Math.tan(fov/2));
 const camAt=(si,f)=>{const eye=vec3.clone(c.position),tg=vec3.clone(c.targetPosition),a=vec3.create(),b=vec3.create(),ro=new Float32Array(1);c.getTranslation(a,si,f,0);c.getTargetTranslation(b,si,f,0);c.getRotation(ro,si,f,0);vec3.add(eye,eye,a);vec3.add(tg,tg,b);
  const d=vec3.normalize(vec3.create(),vec3.subtract(vec3.create(),eye,tg)),r=vec3.normalize(vec3.create(),vec3.cross(vec3.create(),[0,0,1],d)),u=vec3.cross(vec3.create(),d,r),cs=Math.cos(ro[0]),sn=Math.sin(ro[0]);
  return {eye,tg,d,r:Array.from(r,(v,i)=>v*cs+u[i]*sn),u:Array.from(u,(v,i)=>v*cs-r[i]*sn)};};
 const ref=camAt(idle,m.sequences[idle].interval[0]),distance=vec3.distance(ref.eye,ref.tg);
 const times=selected.map(si=>{const [a,b]=m.sequences[si].interval,t=[];for(let f=a;f<b;f+=step)t.push(f);t.push(b);return t;});
 // datos exactos del metodo anterior
 const frames=[];let maxDev=1;
 selected.forEach((si,j)=>times[j].forEach(f=>{const v=camAt(si,f),A=skin(m,si,f),dd=vec3.dot(v.d,v.eye);
  const pts=m.geosets.map((g,gi)=>Array.from(g.vertexGroups,(gr,i)=>{const a=A[gi][gr],x=g.vertices[i*3],y=g.vertices[i*3+1],z=g.vertices[i*3+2],w=[a[0]*x+a[4]*y+a[8]*z+a[12],a[1]*x+a[5]*y+a[9]*z+a[13],a[2]*x+a[6]*y+a[10]*z+a[14]];const depth=dd-vec3.dot(v.d,w);maxDev=Math.max(maxDev,Math.abs(distance-depth));return {w,depth};}));
  frames.push({si,seq:j,f,v,A,pts});}));
 const ds=LOSA/maxDev;
 // transformacion rigida de vista + escala de perspectiva por instante
 for(const fr of frames){const {v}=fr,all=fr.pts.flat(),Dc=all.reduce((s,p)=>s+Math.max(near,p.depth),0)/all.length;
  fr.s=focal/vec3.distance(v.eye,v.tg);fr.s=focal/Math.max(near,Dc);
  fr.Rm=[v.d[0],v.d[1],v.d[2],v.r[0],v.r[1],v.r[2],v.u[0],v.u[1],v.u[2]]; // filas
  fr.T=[distance-vec3.dot(v.d,v.eye),-vec3.dot(v.r,v.tg),-vec3.dot(v.u,v.tg)];
 fr.s*=ZM;fr.T[1]+=TX/fr.s;fr.T[2]+=TY/fr.s; // v28l: encuadre
 }
 const s0=frames.reduce((s,f)=>s+f.s,0)/frames.length,wx=s0/ds;
 const target=(fr,p)=>{const v=fr.v,w=p.w;return [(distance-p.depth)*ds,Math.max(-XL,Math.min(XL,ZM*(vec3.dot(v.r,w)-vec3.dot(v.r,v.tg))*focal/Math.max(near,p.depth)+TX)),Math.max(-YL,Math.min(YL,ZM*(vec3.dot(v.u,w)-vec3.dot(v.u,v.tg))*focal/Math.max(near,p.depth)+TY))];};
 // minimos cuadrados por vertice; los pivotes se ajustan despues por descenso de coordenadas
 let fitted=m.geosets.map(g=>new Float32Array(g.vertices)),clamped=0;const played=frames.filter(fr=>!/^stand/i.test(m.sequences[fr.si].name));
 const fit=(frs,out)=>{let loss=0;clamped=0;
  m.geosets.forEach((g,gi)=>{for(let i=0;i<g.vertices.length/3;i++){
   const N=[[0,0,0],[0,0,0],[0,0,0]],b=[0,0,0],v0=[g.vertices[i*3],g.vertices[i*3+1],g.vertices[i*3+2]],gr=g.vertexGroups[i];let cl=false,rr=0;
   for(const fr of frs){const a=fr.A[gi][gr],R=fr.Rm,sc=[ds,fr.s,fr.s],wt=[wx,1,1],L=[0,1,2].map(r=>[0,1,2].map(cc=>R[r*3]*a[cc*4]+R[r*3+1]*a[cc*4+1]+R[r*3+2]*a[cc*4+2]));
    const off=[0,1,2].map(r=>R[r*3]*a[12]+R[r*3+1]*a[13]+R[r*3+2]*a[14]+fr.T[r]),t=fr.t[gi][i],vis=Math.abs(t[1])<VX&&Math.abs(t[2])<VY;
    if(Math.abs(t[1])>=XL||Math.abs(t[2])>=YL)cl=true;
    for(let r=0;r<3;r++){const k=vis?1:HID,row=L[r].map(x=>x*sc[r]*wt[r]*k),rhs=k*(t[r]-off[r]*sc[r])*wt[r];rr+=rhs*rhs;for(let p=0;p<3;p++){b[p]+=row[p]*rhs;for(let q=0;q<3;q++)N[p][q]+=row[p]*row[q];}}}
   const b0=b.slice();for(let p=0;p<3;p++){N[p][p]+=1e-6*frs.length;b[p]+=1e-6*frs.length*v0[p];}
   const v=solve3(N,b);if(out)out[gi].set(v,i*3);if(cl)clamped++;loss+=rr-b0[0]*v[0]-b0[1]*v[1]-b0[2]*v[2];
  }});return loss;};
 for(const fr of frames)fr.t=m.geosets.map((g,gi)=>fr.pts[gi].map(p=>target(fr,p)));
 // Correccion por hueso, de padre a hijo: traslacion en el plano de pantalla y escala uniforme
 // se escriben en las pistas KGTR/KGSC del propio hueso, a los tiempos que sobreviven al RDP.
 const pinned=m.geosets.map((g,gi)=>{const P=new Map();for(let i=0;i<g.vertices.length/3;i++){const ts=played.map(fr=>fr.t[gi][i]);if(ts.every(t=>t[1]>=VX)||ts.every(t=>t[1]<=-VX)||ts.every(t=>t[2]>=VY)||ts.every(t=>t[2]<=-VY))P.set(i,[0,1,2].map(a=>ts.reduce((q,t)=>q+t[a],0)/ts.length));}return P;});
 const parents=new Map(allNodes(m).map(n=>[n.objectId,n.parentId])),depthOf=i=>parents.get(i)===-1?0:1+depthOf(parents.get(i));
 const order=[...parents.keys()].sort((a,b)=>depthOf(a)-depthOf(b)),byId=new Map(allNodes(m).map(n=>[n.objectId,n]));
 const members=new Map();m.geosets.forEach((g,gi)=>{let c=0;const grp=Array.from(g.matrixGroups,k=>{const r=Array.from(g.matrixIndices.slice(c,c+k));c+=k;return r;});for(let i=0;i<g.vertices.length/3;i++)if(!pinned[gi].has(i))for(const b of grp[g.vertexGroups[i]]){if(!members.has(b))members.set(b,[]);members.get(b).push([gi,i,1/grp[g.vertexGroups[i]].length]);}});
 const sub=selected.flatMap((si,j)=>{const l=frames.filter(f=>f.seq===j);return l.filter((_,i)=>i%CK===0||i===l.length-1);}),subP=sub.filter(fr=>!/^stand/i.test(m.sequences[fr.si].name));
 const reskin=frs=>{for(const fr of frs)fr.A=skin(m,fr.si,fr.f);};
 const track=(kind,keys,name)=>{const t=new Model();t.loadMdl(`Version {FormatVersion 800,} Model "T" {}Helper "H" {ObjectId 0,${name} ${keys.length} {Linear,${keys.join('')}}}PivotPoints 1 {{0,0,0},}`);return t.helpers[0].animations[0];};
 const pred=(fr,gi,i,fit)=>{const g=m.geosets[gi],a=fr.A[gi][g.vertexGroups[i]],x=fit[gi][i*3],y=fit[gi][i*3+1],z=fit[gi][i*3+2],w=[a[0]*x+a[4]*y+a[8]*z+a[12],a[1]*x+a[5]*y+a[9]*z+a[13],a[2]*x+a[6]*y+a[10]*z+a[14]],R=fr.Rm;return {w,y:(R[3]*w[0]+R[4]*w[1]+R[5]*w[2]+fr.T[1])*fr.s,z:(R[6]*w[0]+R[7]*w[1]+R[8]*w[2]+fr.T[2])*fr.s};};
 const rounds=+(process.env.ROUNDS??2);fit(subP,fitted);
 for(let rd=0;rd<rounds;rd++){
  for(const b of order){const vs=members.get(b);if(!vs)continue;reskin(sub);
   const n=byId.get(b),obj=new Generic(m,n,0),Tk=[],Sk=[];
   for(const fr of sub){const tv=vec3.create(),sv=vec3.create();obj.getTranslation(tv,fr.si,fr.f,0);obj.getScale(sv,fr.si,fr.f,0);let d=[0,0,0];
    if(!/^stand/i.test(m.sequences[fr.si].name)){
     const W=fr.A.world(b),pv=m.pivotPoints[b],cw=vec3.transformMat4(vec3.create(),pv,W),R=fr.Rm,cy=(R[3]*cw[0]+R[4]*cw[1]+R[5]*cw[2]+fr.T[1])*fr.s,cz=(R[6]*cw[0]+R[7]*cw[1]+R[8]*cw[2]+fr.T[2])*fr.s;
     const N=[[0,0,0],[0,0,0],[0,0,0]],r=[0,0,0];
     for(const [gi,i,w] of vs){const t=fr.t[gi][i],vis=Math.abs(t[1])<VX&&Math.abs(t[2])<VY,k=vis?1:HID,o=pred(fr,gi,i,fitted),ey=t[1]-o.y,ez=t[2]-o.z,rows=[[w,0,w*(o.y-cy)],[0,w,w*(o.z-cz)]],es=[ey,ez];
      rows.forEach((row,a)=>{for(let p=0;p<3;p++){r[p]+=k*row[p]*es[a];for(let q=0;q<3;q++)N[p][q]+=k*row[p]*row[q];}});}
     for(let p=0;p<3;p++)N[p][p]+=p===2?.5:.02;
     d=solve3(N,r);d[2]=Math.max(-.3,Math.min(.3,d[2]));
     // de pantalla a espacio local del padre
     const wd=[(R[3]*d[0]+R[6]*d[1])/fr.s,(R[4]*d[0]+R[7]*d[1])/fr.s,(R[5]*d[0]+R[8]*d[1])/fr.s],pid=n.parentId;
     if(pid!==-1){const P=mat3.fromMat4(mat3.create(),fr.A.world(pid)),I=mat3.invert(mat3.create(),P);vec3.transformMat3(tv,vec3.add(vec3.create(),tv,vec3.transformMat3(vec3.create(),wd,I)),mat3.create());}else vec3.add(tv,tv,wd);
    }
    Tk.push([fr.f,fr.seq,Array.from(tv)]);Sk.push([fr.f,fr.seq,Array.from(sv).map(v=>v*(1+d[2]))]);}
   const pack=(L,tol)=>selected.flatMap((_,j)=>{const l=L.filter(k=>k[1]===j);return decimate(l.map(k=>k[0]),l.map(k=>k[2]),tol).map(i=>`${l[i][0]}: {${l[i][2].join(',')}},`);});
   const repl=(tag,name,keys)=>{n.animations=n.animations.filter(a=>a.name!==tag);n.animations.push(track(tag,keys,name));};
   repl('KGTR','Translation',pack(Tk,TTOL/s0));repl('KGSC','Scaling',pack(Sk,STOL));
  }
  reskin(subP);fit(subP,fitted);
  const keyc=allNodes(m).reduce((a,n)=>a+n.animations.reduce((b,t)=>b+t.frames.length,0),0);console.error(id,'ronda',rd,'claves',keyc);
 }
 reskin(frames);
 const wallStats={moved:0,iterations:0,nativeOver:0,nativeVerts:0};
 m.geosets.forEach((g,gi)=>{for(let i=0;i<g.vertices.length/3;i++){let w=0;for(const fr of played){const v=fr.v,p=fr.pts[gi][i],k=focal/Math.max(near,p.depth);w=Math.max(w,Math.abs(ZM*(vec3.dot(v.r,p.w)-vec3.dot(v.r,v.tg))*k+TX)-XL,Math.abs(ZM*(vec3.dot(v.u,p.w)-vec3.dot(v.u,v.tg))*k+TY)-YL);}if(w>.01){wallStats.nativeVerts++;wallStats.nativeOver=Math.max(wallStats.nativeOver,w);}}});
 const predict=(fr,gi,i)=>{if(pinned[gi].has(i))return pinned[gi].get(i);const g=m.geosets[gi],a=fr.A[gi][g.vertexGroups[i]],x=fitted[gi][i*3],y=fitted[gi][i*3+1],z=fitted[gi][i*3+2],w=[a[0]*x+a[4]*y+a[8]*z+a[12],a[1]*x+a[5]*y+a[9]*z+a[13],a[2]*x+a[6]*y+a[10]*z+a[14]],R=fr.Rm,q=[0,1,2].map(r=>R[r*3]*w[0]+R[r*3+1]*w[1]+R[r*3+2]*w[2]+fr.T[r]);return [q[0]*ds,q[1]*fr.s,q[2]*fr.s];};
 // error frente al metodo anterior
 let e2=0,en=0,emax=0,xmax=0,over=0;const perSeq=selected.map(()=>[0,0,0]);
 for(const fr of frames)if(!/^stand/i.test(m.sequences[fr.si].name))m.geosets.forEach((g,gi)=>{for(let i=0;i<g.vertices.length/3;i++){const a=fr.A[gi][g.vertexGroups[i]],x=fitted[gi][i*3],y=fitted[gi][i*3+1],z=fitted[gi][i*3+2],w=[a[0]*x+a[4]*y+a[8]*z+a[12],a[1]*x+a[5]*y+a[9]*z+a[13],a[2]*x+a[6]*y+a[10]*z+a[14]],R=fr.Rm,q=[0,1,2].map(r=>R[r*3]*w[0]+R[r*3+1]*w[1]+R[r*3+2]*w[2]+fr.T[r]),o=[q[0]*ds,q[1]*fr.s,q[2]*fr.s],t=fr.t[gi][i],cut=p=>[Math.max(-VX,Math.min(VX,p[1])),Math.max(-VY,Math.min(VY,p[2]))],A1=cut(o),B1=cut(t),err=Math.hypot(A1[0]-B1[0],A1[1]-B1[1]);over=Math.max(over,Math.abs(o[1])-XL,Math.abs(o[2])-YL);
  e2+=err*err;en++;emax=Math.max(emax,err);xmax=Math.max(xmax,Math.abs(o[0]));const ps=perSeq[fr.seq];ps[0]+=err*err;ps[1]++;ps[2]=Math.max(ps[2],err);}});
 if(process.env.DUMP){const seqs=selected.map((si,j)=>j).filter(j=>!/^stand/i.test(m.sequences[selected[j]].name)),pick=[];
  for(const j of seqs){const fl=frames.filter(f=>f.seq===j);let best=null,be=-1;for(const fr of fl){let e=0;m.geosets.forEach((g,gi)=>{for(let i=0;i<g.vertices.length/3;i++){const o=predict(fr,gi,i),t=fr.t[gi][i];e+=Math.hypot(o[1]-t[1],o[2]-t[2]);}});if(e>be){be=e;best=fr;}}pick.push(best);}
  fs.writeFileSync(`${process.env.DUMP}/${id}.json`,JSON.stringify(pick.map(fr=>({name:m.sequences[fr.si].name,f:fr.f,faces:m.geosets.map(g=>Array.from(g.faces)),pred:m.geosets.map((g,gi)=>Array.from({length:g.vertices.length/3},(_,i)=>predict(fr,gi,i))),exact:fr.t}))));}
 report[id]={ds,s0,focal,distance,vertices:m.geosets.reduce((a,g)=>a+g.vertices.length/3,0),clampedVertices:clamped,pinned:pinned.reduce((a,p)=>a+p.size,0),rms:Math.sqrt(e2/en),max:emax,maxDepth:xmax,overflow:over,perSeq:selected.map((si,j)=>[m.sequences[si].name,+Math.sqrt(perSeq[j][0]/perSeq[j][1]).toFixed(3),+perSeq[j][2].toFixed(3)])};
 // Horneo parcial: el vertice que toca la pared o que el ajuste no alcanza sigue su trayectoria exacta en un hueso propio,
 // colgado de PortraitBillboard. La pared fija recogia los cuernos sobre la cara; asi solo se aplasta el borde tapado por el marco.
 const BAKE=+(process.env.BAKE??CORTE),BTOL=+(process.env.BTOL??.15),cl2=(u,l)=>Math.max(-l,Math.min(l,u));
 const baked=m.geosets.map((g,gi)=>{const B=new Set();for(let i=0;i<g.vertices.length/3;i++){if(pinned[gi].has(i)){const t0=pinned[gi].get(i);if(played.some(fr=>{const t=fr.t[gi][i];return Math.hypot(cl2(t0[1],VX)-cl2(t[1],VX),cl2(t0[2],VY)-cl2(t[2],VY))>BAKE;})){pinned[gi].delete(i);B.add(i);}continue;}
  for(const fr of played){const t=fr.t[gi][i],o=predict(fr,gi,i);
   if(Math.abs(t[1])>=XL||Math.abs(t[2])>=YL||Math.abs(o[1])>XL-.02||Math.abs(o[2])>YL-.02||Math.hypot(cl2(o[1],VX)-cl2(t[1],VX),cl2(o[2],VY)-cl2(t[2],VY))>BAKE){B.add(i);break;}}}return B;});
 // v28z: tope de grupos por geoset (255 menos los que ya tiene y el de los fijados); se quedan los de más error.
 baked.forEach((B,gi)=>{const g=m.geosets[gi],cab=255-g.matrixGroups.length-(pinned[gi].size?1:0);if(B.size<=cab)return;
  const err=i=>played.reduce((e,fr)=>{const t=fr.t[gi][i],o=predict(fr,gi,i);return Math.max(e,Math.hypot(cl2(o[1],VX)-cl2(t[1],VX),cl2(o[2],VY)-cl2(t[2],VY)));},0);
  const orden=[...B].sort((x,y)=>err(y)-err(x));report[id].sinHornear=(report[id].sinHornear||0)+orden.length-cab;baked[gi]=new Set(orden.slice(0,Math.max(0,cab)));});
 const bakedList=baked.flatMap((B,gi)=>[...B].map(i=>({gi,i,keys:selected.flatMap((_,j)=>{const fl=frames.filter(f=>f.seq===j),ts=fl.map(f=>f.f),vs=fl.map(f=>f.t[gi][i]);return decimate(ts,vs,BTOL).map(k=>`${ts[k]}: {${vs[k].join(',')}},`);})})));
 m.geosets.forEach((g,gi)=>{g.vertices=fitted[gi];for(const [i,t] of pinned[gi])g.vertices.set(t,i*3);for(const i of baked[gi])g.vertices.set([0,0,0],i*3);});
 // pistas de vista y escala, por secuencia
 const keysR=[],keysT=[],keysS=[];
 selected.forEach((si,j)=>{const fs_=frames.filter(f=>f.seq===j),ts=fs_.map(f=>f.f);let prev=null;
  const qs=fs_.map(fr=>{const r=fr.Rm,q=quat.normalize(quat.create(),quat.fromMat3(quat.create(),mat3.transpose(mat3.create(),mat3.fromValues(...r))));if(prev&&quat.dot(prev,q)<0)quat.scale(q,q,-1);prev=q;return Array.from(q);});
  const trs=fs_.map(fr=>fr.T),scs=fs_.map(fr=>[ds,fr.s,fr.s]);
  for(const [out,vals,tol] of [[keysR,qs,.0015],[keysT,trs,.05],[keysS,scs,.0004]])for(const i of decimate(ts,vals,tol))out.push(`${ts[i]}: {${vals[i].join(',')}},`);});
 const n=allNodes(m).length,shift=3+bakedList.length;
 const trf=new Model();trf.loadMdl(`Version {FormatVersion 800,} Model "Chain" {}Bone "PortraitBillboard" {ObjectId 0,Billboarded,GeosetId Multiple,GeosetAnimId None,}${bakedList.map((b,k)=>`Bone "PortraitV${k}" {ObjectId ${3+k},Parent 0,GeosetId Multiple,GeosetAnimId None,Translation ${b.keys.length} {Linear,${b.keys.join('')}}}`).join('')}Helper "PortraitFlat" {ObjectId 1,Parent 0,Scaling ${keysS.length} {Linear,${keysS.join('')}}}Helper "PortraitView" {ObjectId 2,Parent 1,Translation ${keysT.length} {Linear,${keysT.join('')}}Rotation ${keysR.length} {Linear,${keysR.join('')}}}PivotPoints ${3+bakedList.length} {${'{0,0,0},'.repeat(3+bakedList.length)}}`);
 // Las banderas de no heredar (NoseRing: 2) sacarian el hueso de la cadena: el aro salia enorme en el juego, y skin() no las ve.
 for(const nd of allNodes(m))nd.flags&=~7;
 for(const nd of allNodes(m)){nd.objectId+=shift;nd.parentId=nd.parentId===-1?2:nd.parentId+shift;if('geosetId'in nd)nd.geosetId=-1;if('geosetAnimationId'in nd)nd.geosetAnimationId=-1;}
 for(const g of m.geosets){g.matrixIndices=new Uint32Array(Array.from(g.matrixIndices,v=>v+shift));g.normals=new Float32Array(g.vertices.length).map((_,i)=>i%3===0?1:0);}
 m.bones=[...trf.bones,...m.bones];m.helpers=[...trf.helpers,...m.helpers];m.pivotPoints=[...trf.pivotPoints,...m.pivotPoints];
 // Los ids siguen el orden de los bloques (huesos y luego ayudantes), como en el original; si se intercalan, el motor deja el modelo en reposo.
 const remap=new Map(allNodes(m).map((nd,i)=>[nd.objectId,i])),piv=m.pivotPoints.slice(),rank={KGTR:0,KGRT:1,KGSC:2};
 m.pivotPoints=allNodes(m).map(nd=>piv[nd.objectId]);
 for(const nd of allNodes(m)){nd.objectId=remap.get(nd.objectId);nd.parentId=nd.parentId===-1?-1:remap.get(nd.parentId);nd.animations.sort((x,y)=>rank[x.name]-rank[y.name]);}
 m.geosets.forEach((g,gi)=>{g.matrixIndices=new Uint32Array(Array.from(g.matrixIndices,v=>remap.get(v)));
  if(pinned[gi].size){const G=g.matrixGroups.length;g.matrixGroups=new Uint32Array([...g.matrixGroups,1]);g.matrixIndices=new Uint32Array([...g.matrixIndices,0]);for(const i of pinned[gi].keys())g.vertexGroups[i]=G;}
  bakedList.forEach((b,k)=>{if(b.gi!==gi)return;const G=g.matrixGroups.length;if(G>255)throw new Error('mas de 256 grupos en el geoset '+gi);g.matrixGroups=new Uint32Array([...g.matrixGroups,1]);g.matrixIndices=new Uint32Array([...g.matrixIndices,remap.get(3+k)]);g.vertexGroups[b.i]=G;});});
 m.sequences=selected.map(si=>m.sequences[si]);m.cameras=[];m.name='Dialogue '+m.name;m.blendTime=200;
 for(const g of m.geosets)g.sequenceExtents=m.sequences.map(()=>g.extent);
 for(const mat of m.materials)for(const l of mat.layers)l.flags|=1|16|32;
 for(const ext of [m.extent,...m.sequences.map(s=>s.extent),...m.geosets.flatMap(g=>[g.extent,...g.sequenceExtents])]){ext.min.set([-40,-40,-40]);ext.max.set([40,40,40]);ext.boundsRadius=70;}
 for(const tex of m.textures){if(tex.replaceableId===2){tex.path=FONDO||'UI\\Dialogue\\PortraitBackground.blp';tex.replaceableId=0;}else if(tex.replaceableId===1){tex.path='UI\\Dialogue\\PortraitTeamColor.blp';tex.replaceableId=0;}}
 // Pared: proyeccion sobre cada semiespacio con la cadena final del archivo. Mueve lo minimo el vertice
 // que cruza, solo en la posicion de reposo, de modo que queda dentro en todos los fotogramas sin anadir claves.
 for(const fr of played)fr.F=skin(m,fr.seq,fr.f);
 m.geosets.forEach((g,gi)=>{for(let i=0;i<g.vertices.length/3;i++){if(pinned[gi].has(i)||baked[gi].has(i))continue;
  const v=[g.vertices[i*3],g.vertices[i*3+1],g.vertices[i*3+2]],gr=g.vertexGroups[i];let moved=false,worst=1;
  for(let pass=0;pass<2000&&worst>.001;pass++){worst=0;
   for(const fr of played){const a=fr.F[gi][gr];for(const [o,lim] of [[1,XL-.02],[2,YL-.02]]){const row=[a[o],a[o+4],a[o+8]],val=row[0]*v[0]+row[1]*v[1]+row[2]*v[2]+a[o+12],e=Math.abs(val)-lim;
    if(e>0){const n=row[0]*row[0]+row[1]*row[1]+row[2]*row[2],st=Math.sign(val)*e/n;for(let c=0;c<3;c++)v[c]-=st*row[c];worst=Math.max(worst,e);moved=true;}}}
   wallStats.iterations++;}
  if(moved){wallStats.moved++;g.vertices.set(v,i*3);}
  wallStats.left=Math.max(wallStats.left||0,worst);
 }});
 let fe=0,fn=0,fm=0;for(const fr of played)m.geosets.forEach((g,gi)=>{for(let i=0;i<g.vertices.length/3;i++){const a=fr.F[gi][g.vertexGroups[i]],x=g.vertices[i*3],y=g.vertices[i*3+1],z=g.vertices[i*3+2],t=fr.t[gi][i],cl=(u,l)=>Math.max(-l,Math.min(l,u)),e=Math.hypot(cl(a[1]*x+a[5]*y+a[9]*z+a[13],VX)-cl(t[1],VX),cl(a[2]*x+a[6]*y+a[10]*z+a[14],VY)-cl(t[2],VY));fe+=e*e;fn++;fm=Math.max(fm,e);}});
 report[id].final={rms:Math.sqrt(fe/fn),max:fm};report[id].baked={vertices:bakedList.length,keys:bakedList.reduce((a,b)=>a+b.keys.length,0)};
 report[id].wall=wallStats;report[id].keys={R:keysR.length,T:keysT.length,S:keysS.length};report[id].nodes=n+shift;
 const TX_=TEXTURA[id];if(TX_){let n=0;for(const tex of m.textures)if(tex.path===TX_[0]){tex.path=TX_[1];n++;}if(n!==1)throw new Error('textura '+TX_[0]+' '+n);}
 const file=path.join(outDir,id+'.mdx');save(m,file);report[id].bytes=fs.statSync(file).size;
}
fs.writeFileSync(path.join(outDir,'ajuste.json'),JSON.stringify(report,null,1));console.log(JSON.stringify(report));
