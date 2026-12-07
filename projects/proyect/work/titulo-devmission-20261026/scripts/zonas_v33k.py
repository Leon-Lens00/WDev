"""Diagnóstico v33k-zonas (07/12/2026), sobre v33k-tienda: Leon no puede pulsar «Entendido» en «Tus mejoras» (Esc sí).
Las zonas de clic de los botones (trackables 40-53, CuaHitBtn.mdx) se ven en rojo (CuaHitVer.mdx: la misma placa con
TeamColor00) y, al pasar el ratón por encima de cualquier zona, sale «Encima de zona k» (sólo cuando cambia).
El aviso «Clic en zona k» de v33j sigue.
Uso: zonas_v33k.py J_ENTRADA J_SALIDA | --modelo MDX_ENTRADA MDX_SALIDA"""
import sys
from pathlib import Path

if sys.argv[1] == '--modelo':
    b = Path(sys.argv[2]).read_bytes()
    a = b'war3mapImported\\TitleHit.blp'
    n = b'ReplaceableTextures\\TeamColor\\TeamColor00.blp'
    i = b.index(b'TEXS') + 12
    assert b.count(a) == 1 and b[i:i + len(a)] == a
    o = b[:i] + n + b'\0' * (260 - len(n)) + b[i + 260:]
    assert len(o) == len(b) and b[i + len(a):i + 260] == b'\0' * (260 - len(a))
    Path(sys.argv[3]).write_bytes(o)
    print('CuaHitVer.mdx: placa roja')
    sys.exit()

src = Path(sys.argv[1]).read_text(encoding='latin-1')


def cambia(v, n):
    global src
    assert src.count(v) == 1, v[:80]
    src = src.replace(v, n)


cambia('\nendglobals', '\n// zonas_v33k\ntrigger Zon_Enc = null\ninteger array Zon_Ult\nendglobals')
cambia('''function Shop_Pista takes integer p, string model, real px, real py, integer kind returns nothing
''', '''function Zon_Encima takes nothing returns nothing
    local integer h = GetHandleId(GetTriggeringTrackable())
    local integer p = LoadInteger(Shop_HT, h, 0)
    local integer k = LoadInteger(Shop_HT, h, 1)
    if Zon_Ult[p] != k + 1 then
        set Zon_Ult[p] = k + 1
        call DisplayTimedTextToPlayer(Player(p), 0., 0., 4., "|cffffcc00Encima de zona " + I2S(k) + "|r")
    endif
endfunction

function Shop_Pista takes integer p, string model, real px, real py, integer kind returns nothing
''')
cambia('''    local trackable t
    if GetLocalPlayer() == Player(p) then
        set path = model
    endif
    set t = CreateTrackable(path, Title_WX(Shop_PY(py), depth), Title_WY(px, depth), 0)
    call SaveInteger(Shop_HT, GetHandleId(t), 0, p)
    call SaveInteger(Shop_HT, GetHandleId(t), 1, kind)
    call TriggerRegisterTrackableHitEvent(Shop_Hit, t)
''', '''    local trackable t
    // zonas_v33k: botones en rojo y aviso al pasar por encima.
    if kind >= 40 and kind <= 53 then
        set model = "war3mapImported\\\\CuaHitVer.mdx"
    endif
    if Zon_Enc == null then
        set Zon_Enc = CreateTrigger()
        call TriggerAddAction(Zon_Enc, function Zon_Encima)
    endif
    if GetLocalPlayer() == Player(p) then
        set path = model
    endif
    set t = CreateTrackable(path, Title_WX(Shop_PY(py), depth), Title_WY(px, depth), 0)
    call SaveInteger(Shop_HT, GetHandleId(t), 0, p)
    call SaveInteger(Shop_HT, GetHandleId(t), 1, kind)
    call TriggerRegisterTrackableHitEvent(Shop_Hit, t)
    call TriggerRegisterTrackableTrackEvent(Zon_Enc, t)
''')
Path(sys.argv[2]).write_text(src, encoding='latin-1')
print('zonas ok')
