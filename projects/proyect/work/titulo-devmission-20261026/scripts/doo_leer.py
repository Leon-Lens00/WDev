import struct
def leer(d):
    v,s,n=struct.unpack_from('<III',d,4); p=16; rows=[]
    for _ in range(n):
        st=p; i=d[p:p+4].decode('latin-1'); x,y=struct.unpack_from('<ff',d,p+8)
        sets,=struct.unpack_from('<I',d,p+42); q=p+46
        for _ in range(sets):
            k,=struct.unpack_from('<I',d,q); q+=4+k*8
        q+=4; rows.append((i,x,y,d[st:q])); p=q
    return rows,p
def objs(b,var):
    # w3b (var False) / w3d (var True): devuelve {id_nuevo_o_base: [(campo, valor_bytes)]}
    i=4; out={}
    for t in range(2):
        n,=struct.unpack_from('<I',b,i); i+=4
        for _ in range(n):
            base,new=b[i:i+4],b[i+4:i+8]; i+=8
            m,=struct.unpack_from('<I',b,i); i+=4; mods=[]
            for _ in range(m):
                f=b[i:i+4]; ty,=struct.unpack_from('<I',b,i+4); i+=8
                if var: i+=8
                if ty==3:
                    e=b.index(b'\0',i); val=b[i:e]; i=e+1
                else: val=b[i:i+4]; i+=4
                i+=4; mods.append((f.decode('latin-1'),val))
            k=(new if t==1 else base).decode('latin-1'); out[k]=mods
    return out
