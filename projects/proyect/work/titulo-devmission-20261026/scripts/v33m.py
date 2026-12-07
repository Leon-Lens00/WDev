#!/usr/bin/env python3
"""v33m (07/12/2026), sobre v33l: historia del viaje de 13 (dialogo_v33m/guion_v33m.py).

- Llegada: los tres juegos de páginas se regeneran con story.mjs desde los guiones nuevos, en orden de viaje:
  juego 1 = Swamped, Ciudad, Gold Port, VP, ESD (70); juego 2 = Costa, Grom, Pandaren, Overcraft, Altar (70);
  juego 3 = Zona militar, campo de Yetix, Torre AAA y epílogo en 42-55 (56). Inserción como v30g.py (plano, corrige,
  textos y funciones de v26m.py; nombres, colores, retratos y voz por página con Dlg_Cel1..3).
- Esc_DlgEsc pasa a ser la posición de viaje (Esc_Pos); el Templo (8), fuera del viaje, sin diálogo (- 1). Dlg_Abrir y
  la precarga de Etapa_Montar eligen el juego por posición (0-4, 5-9, 10-12).
- Charlas: 92 (46 waves: 12 escenarios × 3 y la Torre × 10; dos por wave: al aparecer el primer jefe y al morir los
  dos). g = G * 2 + t (t 1 aparece, 0 mueren); Chr_Guion reparte en Chr_G0..Chr_G9 (10 ramas cada una, lejos del
  límite de elseif de 1.27b). Chr_Aparece sale de DevJefe_Aparece una vez por wave (con Luz_JefeEmpieza).
Uso: v33m.py ENTRADA_V33L.j SALIDA.j DIR_GENERADO DIALOGUEDATA_V25X.j V26M.py
  (DIR_GENERADO: DialogueData-{1,2,3}.j, v33m-paginas.json y v33m-charlas.json)
"""
import json
import re
import subprocess
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v33l' in src and 'Chr_Aparece' not in src
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
DLG = Path(sys.argv[3])
gen = {k: (DLG / f'DialogueData-{k}.j').read_text('utf-8') for k in (1, 2, 3)}
meta = json.loads((DLG / 'v33m-paginas.json').read_text('utf-8'))
charlas = json.loads((DLG / 'v33m-charlas.json').read_text('utf-8'))
genA = Path(sys.argv[4]).read_text('utf-8')
U = lambda s: s.encode('utf-8').decode('latin-1')

v26m = Path(sys.argv[5]).read_text('utf-8')
trozo = v26m[v26m.index('def sub1(t, a, b):'):v26m.index('globA, funcsA = plano(genA, 70)')]
trozo += v26m[v26m.index("a0 = genA.index('globals\\n')"):v26m.index('tK, t2, t3 = textos(genK, 56)')]
ns = {'genA': genA, 'U': U, 're': re}
exec(trozo, ns)
plano, corrige, textos, funciones = ns['plano'], ns['corrige'], ns['textos'], ns['funciones']


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:160])
    src = src.replace(viejo, nuevo)


def entre(ini, fin_desde, nuevo):
    """Sustituye desde la línea que empieza con ini hasta el endfunction de la función fin_desde (incluido)."""
    global src
    a = src.index(U(ini))
    b = src.index(U(fin_desde), a)
    b = src.index('endfunction\n', b) + len('endfunction\n')
    src = src[:a] + U(nuevo) + src[b:]


COLOR = [(231, 134, 145), (129, 200, 226), (240, 200, 110), (255, 160, 70), (200, 150, 255), (160, 215, 120),
         (255, 120, 120), (180, 240, 255), (205, 205, 220)]


def personajes(funcs, k):
    m = meta[str(k)]

    def nom(x):
        pg = int(x.group(1))
        return f'set DialogueSpeaker[{pg}] = "{m[pg]["nombre"]}"'

    funcs, n = re.subn(r'set DialogueSpeaker\[(\d+)\] = "(?:TAUREN|CAIRNE)"', nom, funcs)
    assert n == len(m), (n, len(m))
    for i, ch in enumerate('RGB'):
        def col(x):
            pg = int(x.group(1))
            return f'set Dialogue{ch}[{pg}] = {COLOR[m[pg]["celda"]][i]}'
        funcs, n = re.subn(r'set Dialogue' + ch + r'\[(\d+)\] = \d+', col, funcs)
        assert n == len(m), (ch, n)
    return funcs


def celdas(k):
    m = meta[str(k)]
    t = f'// v33m: retratos y voz por página del juego {k} (guion_v33m.py).\nfunction Dlg_Cel{k} takes nothing returns nothing\n'
    for pg, d in enumerate(m):
        voz = d['voz'].replace('\\', '\\\\')
        t += f'    set Dlg_PI[{pg}] = {d["izq"]}\n    set Dlg_PD[{pg}] = {d["der"]}\n    set Dlg_VozF[{pg}] = "{voz}"\n'
    return t + 'endfunction\n'


# ---------- 1. Primer juego: sólo cargas e Init (la cabecera DialogueText/Dlg_Pausa/DialogueX/Y se queda) ----------
glob1, funcs1 = plano(gen[1], 70)
globA, _ = plano(genA, 70)
assert glob1 == globA
funcs1 = U(personajes(corrige(funcs1.encode('latin-1').decode('utf-8')), 1))
funcs1 = funcs1.replace(' call ExecuteFunc("DialogueData___Load0")\n',
                        ' call ExecuteFunc("Dlg_Cel1")\n call ExecuteFunc("DialogueData___Load0")\n', 1)
cargas1 = funcs1[funcs1.index('function DialogueData___Load0 takes nothing returns nothing\n'):]

# ---------- 2. Segundo y tercer juego (Dlg_Cel1..3 vuelven antes de DialogueData3___Init) ----------
def bloque(pre, nuevo):
    global src
    a = src.index(f'function {pre}Load0 takes nothing returns nothing\n')
    b = src.index(f'function {pre}Init takes nothing returns nothing\n')
    b = src.index('endfunction\n', b) + len('endfunction\n')
    src = src[:a] + nuevo + src[b:]


assert src.count('function Dlg_Cel') == 3
t2, t3 = textos(gen[2], 70), textos(gen[3], 56)
dos = personajes(funciones(t2, 'v33m', 'Costa, Grom, Pandaren, Overcraft y Altar'), 2)
tres = personajes(funciones(t3, 'v33m', 'zona militar, campo de Yetix, Torre AAA y epílogo', 'DialogueData3___', 'tercer'), 3)
dos = dos.replace('function DialogueData2___Init takes nothing returns nothing\n',
                  'function DialogueData2___Init takes nothing returns nothing\n call ExecuteFunc("Dlg_Cel2")\n')
tres = tres.replace('function DialogueData3___Init takes nothing returns nothing\n',
                    'function DialogueData3___Init takes nothing returns nothing\n call ExecuteFunc("Dlg_Cel3")\n')
# v32n: renglones completos sin tildes (Dlg_Lin/Dlg_Off/Dlg_PausaTxt): se convierten las cargas con dialogo_v32n.py
# sobre un j mínimo con los tres juegos en el formato de story.mjs.
SEP2, SEP3 = '// v33m-juego-2\n', '// v33m-juego-3\n'
falso = ('globals\nstring array DialogueBody0\ninteger array DialoguePause\nendglobals\n'
         'function DialogueText takes integer slot, integer cursor returns string\nendfunction\n'
         '// I2R(DialoguePause[ConversationUI___Cursor])\n' + cargas1 + SEP2 + U(dos) + SEP3 + U(tres))
tmp = Path(sys.argv[2]).parent
fa, fb = tmp / '.v33m-falso-a.j', tmp / '.v33m-falso-b.j'
fa.write_bytes(falso.encode('latin-1'))
r = subprocess.run([sys.executable, '-I', str(Path(__file__).parent / 'dialogo_v32n.py'), str(fa), str(fb)],
                   capture_output=True, text=True)
assert r.returncode == 0, r.stderr
print(r.stdout.strip())
conv = fb.read_bytes().decode('latin-1')
fa.unlink()
fb.unlink()
conv = conv[conv.index('function DialogueData___Load0 takes nothing returns nothing\n'):]
cargas1, resto = conv.split(SEP2)
dos, tres = resto.split(SEP3)
assert 'DialogueBody' not in conv and 'DialoguePause' not in conv
a = src.index('function DialogueData___Load0 takes nothing returns nothing\n')
b = src.index('function DialogueData___Init takes nothing returns nothing\n')
b = src.index('endfunction\n', b) + len('endfunction\n')
assert src[:a].rstrip().endswith('endfunction') and 'function DialogueY takes' in src[a - 4000:a]
src = src[:a] + cargas1 + src[b:]
bloque('DialogueData2___', dos)
bloque('DialogueData3___', tres)
assert src.count('function Dlg_Cel') == 0
src = src.replace(U('function DialogueData3___Init takes nothing returns nothing\n'),
                  U(celdas(1) + celdas(2) + celdas(3) + 'function DialogueData3___Init takes nothing returns nothing\n'), 1)

# ---------- 3. Diálogo por posición de viaje ----------
entre('// v32u: escenario cuyo diálogo y charla usa e.', 'function Esc_DlgEsc takes', '''// v33m: diálogo y charla por posición en el viaje (Esc_Pos, 0..12); el Templo (8) no está en el viaje (- 1).
function Esc_DlgEsc takes integer e returns integer
    if e == 8 or e < 0 or e > 13 then
        return - 1
    endif
    return Esc_Pos(e)
endfunction
''')
cambia('''    // v26m: la selva (7), el templo (8) y el epílogo, que ahora va tras el templo, en el tercer juego.
    if Dlg_Epi or Esc_DlgEsc(Esc_Elegido) >= 7 then
        call Dlg_DatosTres()
        set Dlg_Desde = 28
        if not Dlg_Epi then
            set Dlg_Desde = (Esc_DlgEsc(Esc_Elegido) - 7) * 14
        endif
        set Dlg_Hasta = Dlg_Desde + 14
        call ConversationOpen()
        if not ConversationUI___Active then
            call Dlg_Fin()
        endif
        return
    endif
    // v24j: el del escenario elegido. v26a: la zona militar (4 y 5) y el epílogo, en el segundo juego.
    if Dlg_Epi or Esc_DlgEsc(Esc_Elegido) >= 4 then
        call Dlg_Datos(true)
        set Dlg_Desde = 28
        if not Dlg_Epi then
            set Dlg_Desde = IMinBJ(1, Esc_DlgEsc(Esc_Elegido) - 4) * 14
            // v26g: la Costa del Caribe, páginas 42-55 del segundo juego.
            if Esc_DlgEsc(Esc_Elegido) == 6 then
                set Dlg_Desde = 42
            endif
        endif
    else
        call Dlg_Datos(false)
        set Dlg_Desde = IMinBJ(3, IMaxBJ(0, Esc_DlgEsc(Esc_Elegido))) * 14
    endif
''', '''    // v33m: por posición en el viaje: 0-4 primer juego, 5-9 segundo, 10-12 tercero; el epílogo, páginas 42-55 del tercero.
    if Dlg_Epi or Esc_DlgEsc(Esc_Elegido) >= 10 then
        call Dlg_DatosTres()
        set Dlg_Desde = 42
        if not Dlg_Epi then
            set Dlg_Desde = IMinBJ(2, Esc_DlgEsc(Esc_Elegido) - 10) * 14
        endif
    elseif Esc_DlgEsc(Esc_Elegido) >= 5 then
        call Dlg_Datos(true)
        set Dlg_Desde = (Esc_DlgEsc(Esc_Elegido) - 5) * 14
    else
        call Dlg_Datos(false)
        set Dlg_Desde = IMaxBJ(0, Esc_DlgEsc(Esc_Elegido)) * 14
    endif
''')
cambia('''    // v32u: los escenarios nuevos sin diálogo propio pasan directos a READY.
''', '''    // v32u: sin diálogo propio, directos a READY (v33m: sólo el Templo, fuera del viaje).
''')
cambia('''    if Esc_DlgEsc(e) >= 7 then
        call Dlg_DatosTres()
    elseif Esc_DlgEsc(e) >= 4 then
        call Dlg_Datos(true)
    endif
''', '''    // v33m: precarga del juego de diálogo por posición en el viaje (10-12 tercero, 5-9 segundo).
    if Esc_DlgEsc(e) >= 10 then
        call Dlg_DatosTres()
    elseif Esc_DlgEsc(e) >= 5 then
        call Dlg_Datos(true)
    endif
''')
cambia('''// v26m: carga el tercer juego de diálogo (selva 0-13, templo 14-27, epílogo final 28-41).
''', '''// v26m: carga el tercer juego de diálogo (v33m: zona militar 0-13, Yetix 14-27, Torre 28-41, epílogo 42-55).
''')


# ---------- 4. Charlas ----------
def renglon(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'


def mascara(s):
    b = s.encode('utf-8')
    if len(b) == len(s):
        return ''
    return ''.join('x' if 0x80 <= c < 0xC0 else '.' for c in b)


olas = [par for esc in charlas for par in esc]
assert len(olas) == 46
guiones = []
for G, par in enumerate(olas):
    for t in (0, 1):
        frases = par[1] if t == 0 else par[0]
        cuerpo = ''
        for i, (c, filas) in enumerate(frases):
            assert len(filas) == 4 and all(len(f) <= 40 for f in filas)
            cuerpo += f'        set Chr_C[{i}] = {c}\n'
            for k, f in enumerate(filas):
                cuerpo += f'        set Chr_F[{i * 4 + k}] = {renglon(f)}\n        set Chr_M[{i * 4 + k}] = "{mascara(f)}"\n'
        guiones.append(cuerpo)
assert len(guiones) == 92
nuevo = ('// v33m: las 92 charlas (dialogo_v33m/guion_v33m.py): g = G * 2 + t, G la wave del viaje (posición * 3 + wave - 1;\n'
         '// la Torre 36 + wave - 1), t 1 al aparecer el primer jefe y 0 al morir los dos. 10 por función.\n')
for f in range(10):
    nuevo += f'function Chr_G{f} takes integer g returns nothing\n'
    for j, g in enumerate(range(f * 10, min(92, f * 10 + 10))):
        nuevo += f'    {"if" if j == 0 else "elseif"} g == {g} then\n' + guiones[g]
    nuevo += '    endif\nendfunction\n\n'
nuevo += 'function Chr_Guion takes integer g returns nothing\n'
for f in range(10):
    nuevo += f'    {"if" if f == 0 else "elseif"} g < {f * 10 + 10} then\n        call Chr_G{f}(g)\n'
nuevo += '    endif\nendfunction\n'
a = src.index(U('// v30d: las 27 charlas (escenario * 3 + wave - 1)'))
b = src.index('function Chr_Guion takes integer g returns nothing\n', a)
b = src.index('\nendfunction\n', b) + len('\nendfunction\n')
src = src[:a] + U(nuevo) + src[b:]

entre('// Desde DevJefe_Muere (por nombre), muertos los dos jefes de la wave.', 'function Chr_Empezar takes', '''// v33m: wave del viaje para las charlas (posición * 3 + wave - 1; la Torre 36 + wave - 1); - 1 sin charla.
function Chr_Ola takes nothing returns integer
    local integer d = Esc_DlgEsc(Esc_Elegido)
    if d < 0 then
        return - 1
    elseif d >= 12 then
        return 36 + IMinBJ(9, IMaxBJ(0, Ola_W() - 1))
    endif
    return d * 3 + IMinBJ(2, IMaxBJ(0, Ola_W() - 1))
endfunction

// v33m: empieza la charla g (la que hubiera, se corta).
function Chr_Lanzar takes integer g returns nothing
    call Chr_Parar()
    if g < 0 or g > 91 then
        return
    endif
    call Chr_Guion(g)
    set Chr_Fase = 1
    set Chr_T = 0.
    set Chr_X = 620.
    set Chr_I = 0
    set Chr_Cel = Chr_C[0]
    set Chr_Cur = 0.
    call Dlg_Sonidos()
    call SetSoundVolume(Dlg_SndAbrir, 110)
    call StartSound(Dlg_SndAbrir)
    if Chr_Reloj == null then
        set Chr_Reloj = CreateTimer()
    endif
    call TimerStart(Chr_Reloj, 0.02, true, function Chr_Tic)
endfunction

// Desde DevJefe_Muere (por nombre), muertos los dos jefes de la wave.
function Chr_Empezar takes nothing returns nothing
    local integer g = Chr_Ola()
    if g < 0 then
        call Chr_Parar()
        return
    endif
    call Chr_Lanzar(g * 2)
endfunction

// v33m: desde DevJefe_Aparece (por nombre), al salir el primer jefe de la wave.
function Chr_Aparece takes nothing returns nothing
    local integer g = Chr_Ola()
    if g < 0 then
        return
    endif
    call Chr_Lanzar(g * 2 + 1)
endfunction
''')
cambia('''    if not Luz_Jefe then
        call Luz_JefeEmpieza()
    endif
    // v25m: sin munición al salir el jefe (sólo al morir).
''', '''    if not Luz_Jefe then
        call Luz_JefeEmpieza()
        // v33m: charla al aparecer los jefes de la wave.
        call ExecuteFunc("Chr_Aparece")
    endif
    // v25m: sin munición al salir el jefe (sólo al morir).
''')

assert len(re.findall(r'^function Dlg_Cel\d takes', src, re.M)) == 3
assert len(re.findall(r'^function Chr_G\d takes', src, re.M)) == 10
out = src.replace('\n', '\r\n') if crlf else src
Path(sys.argv[2]).write_bytes(out.encode('latin-1'))
print('v33m listo:', Path(sys.argv[2]).name)
