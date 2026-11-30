#!/usr/bin/env python3
"""v23n (25/11/2026): voces de los peruchos al azar, siempre en la última muerte de la oleada, con su texto encima.

Leon tras v23m: "ese sonido debe ser en aleatorio, no siempre al matar, pero si siempre sonar al matar al ultimo
enemigos para entrar al descanso, y que la unidad que active el sonido suelte un textag sobre el con el dialogo que
habla el sonido" (texttag que sube y desaparece, como el "llamando refuerzos" del jefe, DevJefe_Llamar).

- Cada muerte de oleada (no retirada): voz con probabilidad Peru_PROB % si no suena otra (antes, siempre).
- Fin de oleada (Ronda_AlTerminar, un tick después de la última muerte): voz siempre; si sonaba otra, se corta y se
  borra su texto.
- Texto de la voz (fuentes/peruchos/textos-v23n.txt, renglones de ~38 caracteres) sobre el punto donde murió la
  unidad: sube y se desvanece al acabar la voz; un solo texttag a la vez (vida = duración + 0,6 s; sólo se destruye a
  mano mientras la voz suena, cuando sigue vivo seguro: el reloj libera a duración + 0,3 s).
- Prueba: el registro de voces dice si fue al azar o la final.
Uso: v23n.py ENTRADA.j SALIDA.j [prueba]
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
prueba = len(sys.argv) > 3 and sys.argv[3] == 'prueba'
crlf = '\r\n' in src
src = src.replace('\r\n', '\n')
U = lambda s: s.encode('utf-8').decode('latin-1')
PROB = 20
ANCHO = 38
TEXTOS = Path(__file__).resolve().parent.parent / 'fuentes/peruchos/textos-v23n.txt'


def cambia(viejo, nuevo, veces=1):
    global src
    viejo, nuevo = U(viejo), U(nuevo)
    assert src.count(viejo) == veces, (src.count(viejo), viejo[:120])
    src = src.replace(viejo, nuevo)


def renglones(t):
    out, r = [], ''
    for p in t.split():
        if r and len(r) + 1 + len(p) > ANCHO:
            out.append(r)
            r = p
        else:
            r = f'{r} {p}' if r else p
    out.append(r)
    return '|n'.join(out)


textos = {}
for linea in TEXTOS.read_text(encoding='utf-8').splitlines():
    if linea and not linea.startswith('#'):
        n, t = linea.split('\t')
        assert '"' not in t and '\\' not in t, n
        textos[int(n)] = renglones(t.strip())
assert sorted(textos) == list(range(1, 46))
asign = ''.join(f'    set Peru_Txt[{n - 1}] = "{textos[n]}"\n' for n in range(1, 46))
assert max(len(U(x)) for x in textos.values()) < 900

cambia('timer Peru_Reloj= null\n', f'''timer Peru_Reloj= null
// v23n: texto de cada voz, su texttag y dónde murió la última unidad de oleada.
string array Peru_Txt
texttag Peru_Tag= null
real Peru_X= 0.
real Peru_Y= 0.
integer Peru_PROB= {PROB}
string Peru_Motivo= ""
''')
cambia('    set Peru_N = 45\n', '    set Peru_N = 45\n    // v23n: textos (fuentes/peruchos/textos-v23n.txt).\n' + asign)

viejo = re.search(r'// Al morir de verdad una unidad de oleada:.*?\nendfunction\n', src, re.S).group(0)
assert ('ExecuteFunc("Peru_Anotar")' in viejo) == prueba
anotar = '    call ExecuteFunc("Peru_Anotar")\n' if prueba else ''
src = src.replace(viejo, U(f'''// v23n: una voz al azar (nunca la misma dos veces seguidas); si sonaba otra, la corta. Su texto sube desde donde murió
// la última unidad de oleada (Peru_X, Peru_Y) y se desvanece al acabar la voz.
function Peru_Sonar takes nothing returns nothing
    local integer i
    if Peru_N == 0 then
        return
    endif
    if Peru_Suena then
        call StopSound(Peru_H[Peru_Ult], false, false)
        // Vivo seguro: dura la voz + 0,6 s y Peru_Libre llega a la voz + 0,3 s.
        call DestroyTextTag(Peru_Tag)
    endif
    if Peru_Ult < 0 then
        set i = GetRandomInt(0, Peru_N - 1)
    else
        set i = GetRandomInt(0, Peru_N - 2)
        if i >= Peru_Ult then
            set i = i + 1
        endif
    endif
    set Peru_Ult = i
    set Peru_Suena = true
    call StopSound(Peru_H[i], false, false)
    call SetSoundVolume(Peru_H[i], 127)
    call StartSound(Peru_H[i])
    call TimerStart(Peru_Reloj, Peru_Dur[i] + 0.3, false, function Peru_Libre)
    set Peru_Tag = CreateTextTag()
    call SetTextTagText(Peru_Tag, Peru_Txt[i], 0.020)
    call SetTextTagPos(Peru_Tag, Peru_X, Peru_Y, 110.)
    call SetTextTagColor(Peru_Tag, 255, 225, 130, 255)
    call SetTextTagVelocity(Peru_Tag, 0., RMinBJ(0.0125, 0.0375 / Peru_Dur[i]))
    call SetTextTagPermanent(Peru_Tag, false)
    call SetTextTagLifespan(Peru_Tag, Peru_Dur[i] + 0.6)
    call SetTextTagFadepoint(Peru_Tag, Peru_Dur[i])
{anotar}endfunction

// Al morir de verdad una unidad de oleada: guarda dónde y, si no suena ninguna, una voz con Peru_PROB % (v23n; antes
// siempre).
function Peru_Muere takes nothing returns nothing
    if WaveEventIsRetired or WaveEventUnit == null then
        return
    endif
    set Peru_X = GetUnitX(WaveEventUnit)
    set Peru_Y = GetUnitY(WaveEventUnit)
    if Peru_Suena or GetRandomInt(1, 100) > Peru_PROB then
        return
    endif
    set Peru_Motivo = "azar"
    call Peru_Sonar()
endfunction

// v23n: fin de la oleada (la última muerte): voz siempre, sobre la última unidad que murió.
function Peru_Final takes nothing returns nothing
    set Peru_Motivo = "final"
    call Peru_Sonar()
endfunction
'''))
cambia('''        set Ronda_Descanso = true
        set Shop_Pausa = 0
''', '''        set Ronda_Descanso = true
        // v23n: la última muerte de la oleada siempre suelta una voz.
        call Peru_Final()
        set Shop_Pausa = 0
''')

if prueba:
    n = src.count('lat\\\\v23m-')
    assert n > 0
    cambia('lat\\\\v23m-', 'lat\\\\v23n-', n)
    if 'v23m-don.txt' in src:
        cambia('v23m-don.txt', 'v23n-don.txt', src.count('v23m-don.txt'))
    cambia('''    call Bolsa_Anotar("voz " + I2S(Peru_Ult + 1) + " " + R2SW(Peru_Dur[Peru_Ult], 1, 2) + " s ronda " + I2S(Ronda_Numero))
''', '''    call Bolsa_Anotar("voz " + I2S(Peru_Ult + 1) + " " + Peru_Motivo + " " + R2SW(Peru_Dur[Peru_Ult], 1, 2) + " s ronda " + I2S(Ronda_Numero) + " en " + I2S(R2I(Peru_X)) + " " + I2S(R2I(Peru_Y)))
''')

if crlf:
    src = src.replace('\n', '\r\n')
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v23n', 'prueba' if prueba else 'normal')
