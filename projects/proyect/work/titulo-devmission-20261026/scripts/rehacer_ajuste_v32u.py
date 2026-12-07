# Reconstruye terreno (w3e), caminos (wpm) y decorado (doo) de cada arena de v32s en su nueva posición del guardado de Leon.
import sys,struct,json,numpy as np
from collections import deque
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import doo_leer as doo
A_dir,B_dir,out=sys.argv[1:4]; R=12; RD=20  # radio de terreno y de decorado (casillas desde lo transitable)
OFF={'Gold Port':(13,10),'Overcraft':(240,241),'Zona militar':(14,77),'Swamped':(182,-36),'Altar':(-19,-177),'Costa':(21,35),'Grom':(246,-23),'VP':(22,-31),'Ciudad':(-34,-342)}
def w3e(f):
    b=open(f,'rb').read(); n=struct.unpack_from('<I',b,13)[0]; p=17+4*n; c=struct.unpack_from('<I',b,p)[0]; p+=4+4*c
    w,h=struct.unpack_from('<II',b,p); return b,p,w,h,np.frombuffer(b,np.uint8,w*h*7,p+16).reshape(h,w,7).copy()
bA,pA,VW,VH,A=w3e(A_dir+'/war3map.w3e'); bB,pB,VW2,VH2,B=w3e(B_dir+'/war3map.w3e')
assert (VW,VH)==(VW2,VH2) and bA[pA:pA+16]==bB[pB:pB+16], 'malla u origen distintos'
def wpm(f):
    b=open(f,'rb').read(); w,h=struct.unpack_from('<II',b,8); return b[:16],w,h,np.frombuffer(b,np.uint8,w*h,16).reshape(h,w).copy()
hA,WW,WH,PA=wpm(A_dir+'/war3map.wpm'); hB,_,_,PB=wpm(B_dir+'/war3map.wpm')
TW,TH=VW-1,VH-1
pas=((PA&2)==0).reshape(TH,4,TW,4).any(axis=(1,3))
def key(X): return X[...,0:2].copy().view('<i2')[...,0].astype(np.int64)*1000+(X[...,4]&15)*16+(X[...,6]&15)
KA,KB=key(A)[:TH,:TW],key(B)[:TH,:TW]
def dil(m):
    t=m.copy();t[1:]|=m[:-1];t[:-1]|=m[1:];t[:,1:]|=m[:,:-1];t[:,:-1]|=m[:,1:];return t
def dist(m,maxd):
    d=np.full(m.shape,999,np.int32); cur=m.copy(); d[cur]=0
    for k in range(1,maxd+1):
        nx=dil(cur); nx|=np.roll(np.roll(cur,1,0),1,1)  # aprox. chebyshev
        d[nx&(d==999)]=k; cur=nx
    return d
semA={};distB=[];names=list(OFF)
for k in names:
    dx,dy=OFF[k]; ys,xs=np.mgrid[0:TH,0:TW]; ny,nx=ys+dy,xs+dx; ok=(ny>=0)&(ny<TH)&(nx>=0)&(nx<TW)
    m=np.zeros((TH,TW),bool); m[ok]=(KA[ok]==KB[ny[ok],nx[ok]]); m&=pas
    # componentes >=150 casillas
    md=dil(dil(m)); seen=np.zeros_like(md); keep=np.zeros_like(m)
    for y,x in zip(*np.nonzero(m)):
        if seen[y,x]: continue
        q=deque([(y,x)]);seen[y,x]=1;cells=[]
        while q:
            cy,cx=q.popleft();cells.append((cy,cx))
            for a,c in((1,0),(-1,0),(0,1),(0,-1)):
                yy,xx=cy+a,cx+c
                if 0<=yy<TH and 0<=xx<TW and md[yy,xx] and not seen[yy,xx]: seen[yy,xx]=1;q.append((yy,xx))
        cs=[c for c in cells if m[c]]
        if len(cs)>=150:
            for c in cs: keep[c]=True
    semA[k]=keep
    mb=np.zeros((TH,TW),bool); ys,xs=np.nonzero(keep); mb[ys+dy,xs+dx]=True
    distB.append(dist(mb,RD)); print(f'{k:13s} semilla {int(keep.sum())} casillas con paso')
D=np.stack(distB); near=D.argmin(0); dmin=D.min(0); asg=near.copy(); asg[dmin>R]=-1; asgD=near.copy(); asgD[dmin>RD]=-1
# Menús (título, selección, tienda en Y 8700, X 0..4800): misma posición que en v32s, sin desplazar
ox0,oy0=struct.unpack_from('<ff',bA,pA+8)
MC0,MC1=int((-3072-ox0)//128),int((8192-ox0)//128); MR0,MR1=int((6144-oy0)//128),int((11264-oy0)//128)
assert (asgD[MR0:MR1,MC0:MC1]==-1).all(), 'una arena pisa la zona de menús'
print('menús casillas',MC0,MC1,MR0,MR1)
# terreno: vértice (r,c) usa la casilla (r,c) para asignar (el último vértice repite la penúltima)
asgV=np.pad(asg,((0,1),(0,1)),mode='edge')
N=B.copy(); P=PB.copy(); cuenta={}
for i,k in enumerate(names):
    dx,dy=OFF[k]; ys,xs=np.nonzero(asgV==i); sy,sx=ys-dy,xs-dx; ok=(sy>=0)&(sy<VH)&(sx>=0)&(sx<VW)
    N[ys[ok],xs[ok]]=A[sy[ok],sx[ok]]
    ty,tx=np.nonzero(asg==i); sy,sx=ty-dy,tx-dx; ok=(sy>=0)&(sy<TH)&(sx>=0)&(sx<TW)
    for a in range(4):
        for c in range(4): P[ty[ok]*4+a,tx[ok]*4+c]=PA[sy[ok]*4+a,sx[ok]*4+c]
    cuenta[k]=int(ok.sum())
N[MR0:MR1+1,MC0:MC1+1]=A[MR0:MR1+1,MC0:MC1+1]; P[MR0*4:MR1*4,MC0*4:MC1*4]=PA[MR0*4:MR1*4,MC0*4:MC1*4]
cambia=(N!=B).any(2); print('vértices cambiados frente al guardado de Leon',int(cambia.sum()),'de',VW*VH)
# w3e: cabecera y listas de v32s (16 tiles, 2 cliffs), malla nueva
open(out+'/war3map.w3e','wb').write(bA[:pA+16]+N.tobytes()+bA[pA+16+VW*VH*7:])
open(out+'/war3map.wpm','wb').write(hA+P.tobytes())
# decorado
dA=open(A_dir+'/war3map.doo','rb').read(); rows,p=doo.leer(dA)
ox,oy=struct.unpack_from('<ff',bA,pA+8)
def arena_de(x,y):
    c=int((x-ox)//128); r=int((y-oy)//128)
    if not(0<=r<TH and 0<=c<TW): return -1
    best=(-1,999)
    for i,k in enumerate(names):
        dx,dy=OFF[k]; r2,c2=r+dy,c+dx
        if 0<=r2<TH and 0<=c2<TW and asgD[r2,c2]==i and D[i,r2,c2]<best[1]: best=(i,D[i,r2,c2])
    if best[0]<0 and MR0<=r<MR1 and MC0<=c<MC1: return 'menu'
    return best[0]
nuevas=[];sinl=[];fuera=0;grom_lt=[0];por={k:0 for k in names}
for i,x,y,raw in rows:
    a=arena_de(x,y)
    if a=='menu': nuevas.append(raw); por['Menús']=por.get('Menús',0)+1; continue
    if a<0: fuera+=1; sinl.append((i,x,y)); continue
    dx,dy=OFF[names[a]]; e=bytearray(raw); struct.pack_into('<ff',e,8,x+128*dx,y+128*dy)
    # Grom: la mitad de los árboles de ruinas ZTtw pasan a árbol de Lordaeron LTlt, como en Swamped (elección fija por
    # el número de editor; escala x1,15 porque LTlt va de 0,8 a 1,2 y ZTtw de 0,65 a 1,05; ambos con 10 variaciones).
    if names[a]=='Grom' and i=='ZTtw' and (struct.unpack_from('<i',raw,len(raw)-4)[0]*2654435761>>7)&1:
        e[0:4]=b'LTlt'; sx,sy,sz=struct.unpack_from('<3f',e,24); struct.pack_into('<3f',e,24,sx*1.15,sy*1.15,sz*1.15); grom_lt[0]+=1
    nuevas.append(bytes(e)); por[names[a]]+=1
tail=dA[p:]; v,n2=struct.unpack_from('<II',tail,0); esp=[]
for k in range(n2):
    idb=tail[8+16*k:12+16*k]; z,cx,cy=struct.unpack_from('<3i',tail,12+16*k)
    a=arena_de(ox+128*cx+64,oy+128*cy+64)
    if a=='menu' or a<0: print('especial sin arena',idb,cx,cy); continue
    dx,dy=OFF[names[a]]; esp.append(idb+struct.pack('<3i',z,cx+dx,cy+dy)); print('especial',idb.decode(),names[a],(cx,cy),'->',(cx+dx,cy+dy))
open(out+'/war3map.doo','wb').write(dA[:12]+struct.pack('<I',len(nuevas))+b''.join(nuevas)+struct.pack('<II',v,len(esp))+b''.join(esp))
print('Grom: ZTtw a LTlt',grom_lt[0]); print('decorado por arena',por,'sin arena',fuera,'de',len(rows))
print('casillas pegadas por arena',cuenta)
import collections
cl=collections.Counter((int(x//2048)*2048,int(y//2048)*2048) for i,x,y in sinl)
for (cx,cy),n in sorted(cl.items(),key=lambda t:-t[1])[:8]: print('  sin arena: zona X',cx,'Y',cy,n,collections.Counter(i for i,x,y in sinl if int(x//2048)*2048==cx and int(y//2048)*2048==cy).most_common(3))
