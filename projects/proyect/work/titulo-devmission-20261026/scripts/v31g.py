#!/usr/bin/env python3
"""v31g (04/12/2026), sobre v31f.
Más trabajo repartido en hilos propios (límite de operaciones con 6 jugadores):
- técnicas: cada paso de cada técnica activa (Ink_Tick, Cop_Tick, Fnx_Tick, Ivn_LanzaTick, Ivn_OcasoTick) y cada paso
  del controlador de cada jugador (RapidPair: caída, dash, movimiento) va en su propio hilo; antes un solo hilo cada
  0,03 s hacía las técnicas de todos los jugadores;
- cartas: cada carta de resultados/premio (PuntG_Uno, Premio_Uno), cada muestra recogida (Mis_Muestra2), cada aviso
  de chat (Chat_Aviso), cada panel de cartas (Cua_Hacer) y el lanzamiento de la wave (Ronda_Lanzar).
Mismo envoltorio que v31f (F__0 original, F__T sin parámetros, F guarda argumentos y hace ExecuteFunc).
Uso: v31g.py ENTRADA_V31F.j SALIDA.j"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v31f:' in src and 'v31g:' not in src and 'Lan_Reg' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')

FUN = re.compile(r'^ *function (\w+) takes (.*?) returns (\w+)\n.*?^ *endfunction\n', re.S | re.M)
todas = {m.group(1): m for m in FUN.finditer(src)}
CALL = re.compile(r'\b([A-Za-z_]\w*)\s*\(')
EVENTO = re.compile(r'\b(GetTrigger\w+|GetEvent\w+|GetSpell\w+|GetEnum\w+|GetFilter\w+|GetExpiredTimer|GetDying\w+|'
                    r'GetKilling\w+|GetAttacker|GetOrder\w+|TriggerSleepAction|PolledWait|GetClickedButton|GetIssued\w+)\b')


def alcanza(f):
    vis = {f}
    pila = [f]
    while pila:
        x = pila.pop()
        for g in CALL.findall(todas[x].group(0).split('\n', 1)[1]):
            if g in todas and g not in vis:
                vis.add(g)
                pila.append(g)
    return vis


def sirve(nom):
    m = todas.get(nom)
    if not m or nom.endswith('__0') or nom.endswith('__T'):
        return False
    if m.group(3) != 'nothing' and not (m.group(3) == 'boolean' and 'Paso' in nom):
        return False
    if m.group(2).strip() != 'nothing':
        for par in m.group(2).split(','):
            if par.split()[0] not in ('integer', 'boolean', 'real', 'player', 'string', 'unit'):
                return False
    for g in alcanza(nom):
        if EVENTO.search(todas[g].group(0).split('\n', 1)[1]):
            return False
    return True


def llamadas(nom):
    return set(CALL.findall(todas[nom].group(0).split('\n', 1)[1]))


NO = {'Cop_Arrancar', 'Ink_Quitar', 'Cop_Quitar', 'Fnx_Quitar', 'Ivn_LanzaQuitar', 'Ivn_Pieza', 'Ivn_WRadio',
      'Fnx_WBoton', 'Fnx_WSoltar', 's__RapidPair_destroy', 'Racha_Romper', 'Ctrl_Vida'}
lista = []
for tic in ('Ink_Tick', 'Cop_Tick', 'Fnx_Tick', 'Ivn_LanzaTick', 'Ivn_OcasoTick', 's__RapidPair_tick'):
    assert tic in todas, tic
    for g in sorted(llamadas(tic)):
        if g in todas and g not in NO and g not in lista and sirve(g):
            lista.append(g)
for g in ('PuntG_Uno', 'Premio_Uno', 'Mis_Muestra2', 'Chat_Aviso', 'Cua_Hacer', 'Ronda_Lanzar'):
    assert sirve(g), g
    lista.append(g)
saltadas = sorted(g for t in ('Ink_Tick', 'Cop_Tick', 'Fnx_Tick', 'Ivn_LanzaTick', 'Ivn_OcasoTick', 's__RapidPair_tick')
                  for g in llamadas(t) if g in todas and g not in NO and g not in lista)
print('envueltas', len(lista), '| sin envolver:', ' '.join(sorted(set(saltadas))))

m = re.search(r'integer HT_N= (\d+)\n', src)
base = int(m.group(1))
DEF = {'integer': '0', 'boolean': 'false', 'real': '0.', 'player': 'null', 'string': 'null', 'unit': 'null'}
glob = ['// v31g: más funciones en hilos propios (siguen en HT_Ini/HT_Fin desde %d).' % base]
noms = ''
for k0, nom in enumerate(lista):
    k = base + k0
    f = todas[nom].group(0)
    assert src.count(f) == 1, nom
    params = [] if todas[nom].group(2).strip() == 'nothing' else [x.strip().split() for x in todas[nom].group(2).split(',')]
    for t, n in params:
        glob.append('%s HT_%s_%s= %s' % (t, nom, n, DEF[t]))
    ret = todas[nom].group(3)
    if ret != 'nothing':
        glob.append('%s HT_%s_r= %s' % (ret, nom, DEF[ret]))
    orig = f.replace('function %s takes' % nom, 'function %s__0 takes' % nom, 1)
    assert not re.search(r'\b%s\s*\(' % re.escape(nom), orig.split('\n', 1)[1]), ('recursiva', nom)
    args = ', '.join('HT_%s_%s' % (nom, n) for _, n in params)
    sets = ''.join('    set HT_%s_%s = %s\n' % (nom, n, n) for _, n in params)
    limpia = ''.join('    set HT_%s_%s = null\n' % (nom, n) for t, n in params if t in ('player', 'unit'))
    if ret == 'nothing':
        llama, prev, fin = 'call %s__0(%s)' % (nom, args), '', ''
    else:
        llama = 'set HT_%s_r = %s__0(%s)' % (nom, nom, args)
        prev = '    set HT_%s_r = %s\n' % (nom, DEF[ret])
        fin = '    return HT_%s_r\n' % nom
    w = orig + '\n' + (
        'function %s__T takes nothing returns nothing\n'
        '    %s\n%s'
        '    set HT_Fin[%d] = HT_Fin[%d] + 1\n'
        'endfunction\n\n'
        '// v31g: cada llamada en su propio hilo (límite de operaciones con muchos jugadores).\n'
        'function %s takes %s returns %s\n%s%s'
        '    set HT_Ini[%d] = HT_Ini[%d] + 1\n'
        '    call ExecuteFunc("%s__T")\n%s'
        'endfunction\n') % (nom, llama, limpia, k, k, nom, todas[nom].group(2), ret, sets, prev, k, k, nom, fin)
    src = src.replace(f, w.encode('utf-8').decode('latin-1'))
    noms += '        set HT_Nom[%d] = "%s"\n' % (k, nom)

# Los globales nuevos tienen que ir antes de cualquier función: tras HT_N.
src = src.replace(m.group(0), 'integer HT_N= %d\n' % (base + len(lista)) + '\n'.join(glob) + '\n', 1)
ult = 'set HT_Nom[%d] = "' % (base - 1)
i = src.index(ult)
j = src.index('\n', i) + 1
src = src[:j] + noms + src[j:]
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v31g listo')
