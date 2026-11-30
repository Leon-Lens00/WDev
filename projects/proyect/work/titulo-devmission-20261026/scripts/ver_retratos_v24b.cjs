// v24b: dibujo por CPU de los retratos fijos (geometría del archivo final, texeles BLP reales), con la abertura
// visible del marco (VX × VY) y la pared (XL × YL). Es una revisión previa; no sustituye al motor.
// Uso: node ver_retratos_v24b.cjs CARPETA_MDX CARPETA_TEXTURAS SALIDA_PNG
const {fs,path,read,dependency}=require('/home/snz/Documentos/ChatGPT/Proyect/ModelEditor/src/model.cjs');
const {BlpImage}=dependency('mdx-m3-viewer/dist/cjs/parsers/blp/image');
const zlib=require('node:zlib');
global.ImageData=class{constructor(w,h){this.width=w;this.height=h;this.data=new Uint8ClampedArray(w*h*4);}};
const [dir,texDir,outPng]=process.argv.slice(2);
const XL=13.5,YL=10.7,VX=12.18,VY=9.477,K=12,PW=Math.round(2*XL*K),PH=Math.round(2*YL*K);
const files=fs.readdirSync(dir).filter(f=>f.endsWith('.mdx')).sort();
const cols=4,rows=Math.ceil(files.length/cols),IW=cols*(PW+8),IH=rows*(PH+8),img=new Uint8Array(IW*IH*3).fill(40);
const texCache=new Map();
function tex(p){if(texCache.has(p))return texCache.get(p);const f=path.join(texDir,p.replace(/\\/g,'_'));let t=null;
 if(fs.existsSync(f)){const b=fs.readFileSync(f),im=new BlpImage();im.load(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength));const m=im.getMipmap(0);t={w:m.width,h:m.height,d:m.data};}
 texCache.set(p,t);return t;}
files.forEach((file,n)=>{const m=read(path.join(dir,file)),ox=(n%cols)*(PW+8)+4,oy=Math.floor(n/cols)*(PH+8)+4;
 const zb=new Float32Array(PW*PH).fill(-1e9),buf=new Float32Array(PW*PH*3).fill(0.12);
 const start=m.sequences[0].interval[0];
 const draws=[];
 m.geosets.forEach((g,gi)=>{const ga=m.geosetAnimations.find(a=>a.geosetId===gi);let alpha=ga?ga.alpha:1;
  if(ga)for(const tr of ga.animations)if(tr.name==='KGAO'){let v=null;for(let i=0;i<tr.frames.length;i++)if(tr.frames[i]<=start)v=tr.values[i][0];if(v!==null)alpha=v;}
  for(const L of m.materials[g.materialId].layers.slice(0,1))draws.push({g,L,alpha,add:L.filterMode>=3});});
 draws.sort((a,b)=>a.add-b.add);
 for(const {g,L,alpha,add} of draws){if(alpha<=0.01)continue;const t=tex(m.textures[L.textureId].path),V=g.vertices,U=g.uvSets[0],F=g.faces;
  const P=i=>[(V[i*3+1]+XL)*K,(YL-V[i*3+2])*K,V[i*3]];
  for(let f=0;f<F.length;f+=3){const a=F[f],b=F[f+1],c=F[f+2],A=P(a),B=P(b),C=P(c);
   const area=(B[0]-A[0])*(C[1]-A[1])-(C[0]-A[0])*(B[1]-A[1]);if(Math.abs(area)<1e-9)continue;
   const x0=Math.max(0,Math.floor(Math.min(A[0],B[0],C[0]))),x1=Math.min(PW-1,Math.ceil(Math.max(A[0],B[0],C[0]))),y0=Math.max(0,Math.floor(Math.min(A[1],B[1],C[1]))),y1=Math.min(PH-1,Math.ceil(Math.max(A[1],B[1],C[1])));
   for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){const px=x+.5,py=y+.5;
    const w0=((B[0]-px)*(C[1]-py)-(C[0]-px)*(B[1]-py))/area,w1=((C[0]-px)*(A[1]-py)-(A[0]-px)*(C[1]-py))/area,w2=1-w0-w1;
    if(w0<0||w1<0||w2<0)continue;const z=w0*A[2]+w1*B[2]+w2*C[2],k=y*PW+x;
    let r=.8,gg=.8,bb=.8,al=1;
    if(t){let u=w0*U[a*2]+w1*U[b*2]+w2*U[c*2],v=w0*U[a*2+1]+w1*U[b*2+1]+w2*U[c*2+1];u-=Math.floor(u);v-=Math.floor(v);
     const ti=(Math.min(t.h-1,Math.floor(v*t.h))*t.w+Math.min(t.w-1,Math.floor(u*t.w)))*4;r=t.d[ti]/255;gg=t.d[ti+1]/255;bb=t.d[ti+2]/255;al=t.d[ti+3]/255;}
    if(add){buf[k*3]+=r*al*alpha;buf[k*3+1]+=gg*al*alpha;buf[k*3+2]+=bb*al*alpha;continue;}
    if(L.filterMode===1&&al<.75)continue;if(z<zb[k])continue;
    const aa=L.filterMode===2?al*alpha:alpha;zb[k]=z;buf[k*3]=buf[k*3]*(1-aa)+r*aa;buf[k*3+1]=buf[k*3+1]*(1-aa)+gg*aa;buf[k*3+2]=buf[k*3+2]*(1-aa)+bb*aa;}}}
 for(let y=0;y<PH;y++)for(let x=0;x<PW;x++){const k=y*PW+x,o=((oy+y)*IW+ox+x)*3,inV=Math.abs(x/K-XL)<VX&&Math.abs(YL-y/K)<VY;
  for(let c=0;c<3;c++)img[o+c]=Math.min(255,Math.round(buf[k*3+c]*255*(inV?1:.35)));}
});
const raw=Buffer.alloc((IW*3+1)*IH);for(let y=0;y<IH;y++){raw[y*(IW*3+1)]=0;Buffer.from(img.buffer,y*IW*3,IW*3).copy(raw,y*(IW*3+1)+1);}
const crc=b=>{let c,t=[];for(let n=0;n<256;n++){c=n;for(let k=0;k<8;k++)c=c&1?0xedb88320^(c>>>1):c>>>1;t[n]=c>>>0;}c=0xffffffff;for(const x of b)c=t[(c^x)&255]^(c>>>8);return (c^0xffffffff)>>>0;};
const chunk=(ty,d)=>{const l=Buffer.alloc(4);l.writeUInt32BE(d.length);const td=Buffer.concat([Buffer.from(ty),d]),c=Buffer.alloc(4);c.writeUInt32BE(crc(td));return Buffer.concat([l,td,c]);};
const ih=Buffer.alloc(13);ih.writeUInt32BE(IW,0);ih.writeUInt32BE(IH,4);ih[8]=8;ih[9]=2;
fs.writeFileSync(outPng,Buffer.concat([Buffer.from([137,80,78,71,13,10,26,10]),chunk('IHDR',ih),chunk('IDAT',zlib.deflateSync(raw)),chunk('IEND',Buffer.alloc(0))]));
console.log(files.join(' '));
