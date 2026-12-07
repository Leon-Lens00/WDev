#!/usr/bin/env python3
"""v32n (06/12/2026): el mapa queda sólo en modo Rush y sin la tienda vieja (Leon: "borremos todo de la tienda vieja, del
codigo tambien, el mapa ahora sera exclusivo de modo rush, ya no tendra mas modos").

1. Rush_Modo pasa a ser la constante true y ArmC_TiendaVieja la constante false en todo el código.
2. Tienda vieja: Shop_Construir ya no crea sus piezas (paneles, filas, categorías, botones, etiquetas, retratos con voz)
   ni las pistas de clic; Shop_Abrir sólo abre las cartas (Cua_Listo se pone al construir, antes de cualquier ESC).
3. Plegado: los if/elseif cuya condición queda en true/false se resuelven; lo que sigue a un return al nivel de la
   función se quita. and/or sólo se simplifican si en su nivel de paréntesis no se mezclan.
4. Fuera las funciones a las que ya no llega nada desde main/config (cuenta cualquier mención: llamada, function X,
   ExecuteFunc("X"), cadenas de HT_Nom) y las globales que ya nadie nombra.
Uso: rush_v32n.py J_ENTRADA J_SALIDA [INFORME]
"""
import re
import sys

src = open(sys.argv[1], 'rb').read().decode('latin-1')
info = []
crlf = '\r\n' in src[:2000]
L = src.replace('\r\n', '\n').split('\n')


def reemplaza(texto, viejo, nuevo, n=1):
    assert texto.count(viejo) == n, (viejo[:80], texto.count(viejo))
    return texto.replace(viejo, nuevo)


# ---- 1. constantes de modo
g_fin = L.index('endglobals')
cuenta = 0
for i, l in enumerate(L):
    if i < g_fin and re.match(r'\s*boolean\s+(Rush_Modo|ArmC_TiendaVieja)\b', l):
        continue
    if l.lstrip().startswith('//'):
        continue
    n = re.sub(r'\bRush_Modo\b', 'true', l)
    n = re.sub(r'\bArmC_TiendaVieja\b', 'false', n)
    if n != l:
        cuenta += 1
        L[i] = n
info.append('líneas con Rush_Modo/ArmC_TiendaVieja hechas constantes: %d' % cuenta)
src = '\n'.join(L)

# ---- 2. tienda vieja
a = src.index('function Shop_Construir takes nothing returns nothing')
b = src.index('endfunction', a)
f = src[a:b]
i0 = f.index("    call Shop_Pic(307, 442, 430, 784, 460, 'DS00')")
i1 = f.index('    set Shop_Hit = CreateTrigger()')
f = f[:i0] + f[i1:]
j0 = f.index('        if GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING and GetPlayerController(Player(p)) == MAP_CONTROL_USER then\n            set i = 0')
j1 = f.index('        call TriggerRegisterPlayerEvent(t, Player(p), EVENT_PLAYER_END_CINEMATIC)')
f = f[:j0] + f[j1:]
src = src[:a] + f + src[b:]
a = src.index('function Shop_Abrir takes integer p returns nothing')
b = src.index('endfunction', a)
f = src[a:b]
k = f.index('        call Cua_Mostrar(p, true)\n        return\n    endif\n') + len('        call Cua_Mostrar(p, true)\n        return\n    endif\n')
f = f[:k]
src = src[:a] + f + src[b:]
# Shop_Hit sigue: lo usan las pistas de las cartas (tipos >= 40). Shop_Clic pierde la parte de la tienda vieja (< 40).
a = src.index('function Shop_Clic takes nothing returns nothing')
b = src.index('endfunction', a)
f = src[a:b]
k = f.index('    if not Shop_Open[p] or Cua_Open[p] then\n')
f = f[:k]
src = src[:a] + f + src[b:]
info.append('tienda vieja: Shop_Construir sin piezas ni pistas viejas; Shop_Abrir sólo cartas; Shop_Clic sólo cartas')
# Tutorial del Tauren fuera por completo: sólo quedaba el enrutado de arranque con nombre Tut_.
a = src.index('function Tut_Begin takes nothing returns nothing')
b = src.index('endfunction', a)
src = src[:a] + """function Inicio_Arranque takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    // v32n: sin tutorial. La primera vez, la intro; al salir del título, la partida.
    if Title_Exited then
        call TimerStart(CreateTimer(), 0., false, function Inicio_Entrar)
    else
        call ExecuteFunc("Intro_Arrancar")
    endif
""" + src[b:]
blq = """    if Tut_TrasTitulo then
        // v17a: primero el tutorial; su final (Tut_Entrar) abre la partida con Title_Partida.
        set Tut_TrasTitulo = false
        call ExecuteFunc("Tut_DesdeTitulo")
        return
    endif
"""
assert src.count(blq) == 1
src = src.replace(blq, '')
src = re.sub(r'\bTut_Begin\b', 'Inicio_Arranque', src)
src = re.sub(r'\bTut_Entrar\b', 'Inicio_Entrar', src)
info.append('tutorial: Tut_Begin/Tut_Entrar pasan a Inicio_Arranque/Inicio_Entrar; sin desvío Tut_TrasTitulo')

# ---- 3. plegado de condiciones
TOK = re.compile(r'\s*(\(|\)|\band\b|\bor\b|\bnot\b|"(?:[^"\\]|\\.)*"|\'[^\']*\'|[^()"\'\s]+(?:\s+(?!and\b|or\b|not\b)[^()"\'\s]+)*)')


def tokens(e):
    out, p = [], 0
    e = e.strip()
    while p < len(e):
        m = TOK.match(e, p)
        if not m or m.end() == p:
            return None
        out.append(m.group(1).strip())
        p = m.end()
    return out


def parse(ts):
    """Árbol: ('lit',bool) | ('atom',txt) | ('not',x) | ('seq',[x, op, x, op, ...]) | ('par',x)."""
    pos = [0]

    def unario():
        t = ts[pos[0]]
        if t == 'not':
            pos[0] += 1
            return ('not', unario())
        if t == '(':
            pos[0] += 1
            x = secuencia()
            assert ts[pos[0]] == ')'
            pos[0] += 1
            return ('par', x)
        pos[0] += 1
        # un átomo puede seguir con '(' si es llamada: lo junta hasta el ')' que lo cierra
        txt = t
        if pos[0] < len(ts) and ts[pos[0]] == '(' and re.match(r'^[A-Za-z_]\w*$', t):
            dep = 0
            while True:
                s = ts[pos[0]]
                txt += (' ' if s not in ('(', ')') and not txt.endswith('(') else '') + s
                pos[0] += 1
                dep += (s == '(') - (s == ')')
                if dep == 0:
                    break
        if txt == 'true':
            return ('lit', True)
        if txt == 'false':
            return ('lit', False)
        return ('atom', txt)

    def secuencia():
        xs = [unario()]
        while pos[0] < len(ts) and ts[pos[0]] in ('and', 'or'):
            xs.append(ts[pos[0]])
            pos[0] += 1
            xs.append(unario())
        return xs[0] if len(xs) == 1 else ('seq', xs)

    x = secuencia()
    assert pos[0] == len(ts)
    return x


def puro(x):
    return x[0] == 'lit' or (x[0] == 'atom' and '(' not in x[1]) or (x[0] in ('not', 'par') and puro(x[1]))


def simp(x):
    k = x[0]
    if k == 'not':
        y = simp(x[1])
        return ('lit', not y[1]) if y[0] == 'lit' else ('not', y)
    if k == 'par':
        y = simp(x[1])
        return y if y[0] in ('lit', 'atom', 'par', 'not') else ('par', y)
    if k != 'seq':
        return x
    xs = [simp(e) if i % 2 == 0 else e for i, e in enumerate(x[1])]
    ops = set(xs[1::2])
    if len(ops) > 1:
        return ('seq', xs)          # and/or mezclados en el mismo nivel: no se toca
    op = ops.pop()
    ys = xs[0::2]
    out = []
    for i, y in enumerate(ys):
        if y[0] == 'lit':
            if (op == 'and' and y[1]) or (op == 'or' and not y[1]):
                continue            # neutro
            # absorbente: vale si lo de antes no tiene efectos (lo de después no se evalúa en JASS)
            if all(puro(z) for z in out):
                return ('lit', y[1])
            out.append(y)
            continue
        out.append(y)
    if not out:
        return ('lit', op == 'and')
    if len(out) == 1:
        return out[0]
    s = [out[0]]
    for y in out[1:]:
        s += [op, y]
    return ('seq', s)


def texto(x):
    k = x[0]
    if k == 'lit':
        return 'true' if x[1] else 'false'
    if k == 'atom':
        return x[1]
    if k == 'not':
        return 'not ' + texto(x[1])
    if k == 'par':
        return '( ' + texto(x[1]) + ' )'
    return ' '.join(e if isinstance(e, str) else texto(e) for e in x[1])


def cond(e):
    """Devuelve (True/False/None, texto)."""
    if not re.search(r'\b(true|false)\b', e):
        return None, e
    ts = tokens(e)
    if ts is None:
        return None, e
    try:
        x = simp(parse(ts))
    except (AssertionError, IndexError):
        return None, e
    if x[0] == 'lit':
        return x[1], e
    return None, texto(x)


IF = re.compile(r'^(\s*)(if|elseif)\s+(.*)\s+then\s*(//.*)?$')


def plegar(lineas):
    """lineas de un cuerpo; devuelve las nuevas (recursivo por bloques if)."""
    out, i, n = [], 0, len(lineas)
    while i < n:
        l = lineas[i]
        m = IF.match(l)
        if not (m and m.group(2) == 'if'):
            out.append(l)
            i += 1
            continue
        # recoger la cadena if/elseif/else/endif de este nivel
        ramas, dep, cab, cuerpo = [], 0, l, []
        i += 1
        while True:
            x = lineas[i]
            s = x.strip()
            if dep == 0 and (s.startswith('elseif ') or s == 'else' or s.startswith('else ') and not s.startswith('elseif') or s.startswith('endif')):
                ramas.append((cab, cuerpo))
                if s.startswith('endif'):
                    fin = x
                    i += 1
                    break
                cab, cuerpo = x, []
                i += 1
                continue
            if re.match(r'^if\s', s):
                dep += 1
            elif s.startswith('endif'):
                dep -= 1
            cuerpo.append(x)
            i += 1
        # evaluar
        nuevas = []
        for cab, cuerpo in ramas:
            mm = IF.match(cab)
            ind = re.match(r'^(\s*)', cab).group(1)
            if mm:
                v, t = cond(mm.group(3))
                if v is False:
                    continue
                nuevas.append(('cond' if v is None else 'si', ind, t, plegar(cuerpo)))
                if v is True:
                    break
            else:
                nuevas.append(('else', ind, None, plegar(cuerpo)))
        if not nuevas:
            continue
        if nuevas[0][0] != 'cond':
            out += nuevas[0][3]
            continue
        for n_, (k, ind, t, cuerpo) in enumerate(nuevas):
            if k == 'cond':
                out.append('%s%s %s then' % (ind, 'if' if n_ == 0 else 'elseif', t))
            else:
                out.append(ind + 'else')
            out += cuerpo
        out.append(fin)
    return out


FUNC = re.compile(r'^\s*(?:constant\s+)?function\s+(\w+)\s+takes')
plegadas = 0
L = src.split('\n')
out, i = [], 0
while i < len(L):
    if FUNC.match(L[i]):
        j = i + 1
        while not re.match(r'^\s*endfunction', L[j]):
            j += 1
        cuerpo = L[i + 1:j]
        nuevo = plegar(cuerpo)
        # quitar lo que sigue a un return al nivel de la función (no dentro de if/loop)
        dep, corte = 0, None
        for k, x in enumerate(nuevo):
            s = x.strip()
            if re.match(r'^(if|loop)\b', s):
                dep += 1
            elif re.match(r'^(endif|endloop)\b', s):
                dep -= 1
            elif dep == 0 and re.match(r'^return\b', s):
                corte = k + 1
                break
        if corte is not None and any(x.strip() and not x.strip().startswith('//') for x in nuevo[corte:]):
            nuevo = nuevo[:corte]
        if nuevo != cuerpo:
            plegadas += 1
        out += [L[i]] + nuevo + [L[j]]
        i = j + 1
    else:
        out.append(L[i])
        i += 1
L = out
info.append('funciones con condiciones plegadas: %d' % plegadas)

# ---- 4. funciones y globales sin uso
src = '\n'.join(L)
funcs, orden = {}, []
for m in re.finditer(r'^\s*(?:constant\s+)?function (\w+) takes.*?^\s*endfunction[^\n]*\n?', src, re.M | re.S):
    funcs[m.group(1)] = (m.start(), m.end())
    orden.append(m.group(1))
tok = re.compile(r'\b\w+\b')
g_txt = src[:src.index('\nendglobals')]
raices = {'main', 'config'} | {t for t in tok.findall(g_txt) if t in funcs}
aristas = {f: {t for t in tok.findall(src[a:b]) if t in funcs and t != f} for f, (a, b) in funcs.items()}
vivo, pend = set(), list(raices)
while pend:
    f = pend.pop()
    if f in vivo:
        continue
    vivo.add(f)
    pend += aristas[f]
muertas = [f for f in orden if f not in vivo]
partes, p = [], 0
for f in orden:
    a, b = funcs[f]
    if f in muertas:
        partes.append(src[p:a])
        p = b
partes.append(src[p:])
src = ''.join(partes)
info.append('funciones quitadas: %d de %d' % (len(muertas), len(orden)))

# globales que ya no nombra nadie (fuera del propio bloque globals)
for _ in range(3):
    ini = 0 if src.startswith('globals') else src.index('\nglobals') + 1
    fin = src.index('\nendglobals')
    cuerpo = src[fin:]
    usados = set(tok.findall(cuerpo))
    lin = src[ini:fin].split('\n')
    g_usos = set(tok.findall(src[ini:fin]))
    nuevas, quit = [], 0
    for l in lin:
        m = re.match(r'^\s*(?:constant\s+)?\w+\s+(?:array\s+)?(\w+)\s*(=|$)', l)
        if m and m.group(1) not in usados and l.strip() not in ('globals',):
            nom = m.group(1)
            # si otra global lo usa en su inicialización, se queda
            otras = '\n'.join(x for x in lin if x is not l)
            if not re.search(r'\b%s\b' % nom, otras):
                quit += 1
                continue
        nuevas.append(l)
    src = src[:ini] + '\n'.join(nuevas) + src[fin:]
    info.append('globales quitadas: %d' % quit)
    if not quit:
        break

open(sys.argv[2], 'wb').write((src.replace('\n', '\r\n') if crlf else src).encode('latin-1'))
if len(sys.argv) > 3:
    open(sys.argv[3], 'w').write('\n'.join(info) + '\n\nfunciones quitadas:\n' + '\n'.join(muertas) + '\n')
print('\n'.join(info))
