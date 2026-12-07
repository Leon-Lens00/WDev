"""Laboratorio de cámara tumbada (07/12/2026), sobre v33l-tienda. Leon: interfaz de selección con la cámara casi a ras de
suelo, mirando en horizontal (X/Z en vez de X/Y); ¿responden los trackables? Placas visibles para verlo.
Tras el diálogo del mapa 1, en vez de la wave: cámara en (-21760, -23808) (suelo llano a 0, sin agua), mirando al +Y
con ángulo 352 (8° hacia abajo), distancia 1650, ZOFFSET 260. Delante, placas de clic verticales (plano XZ) de 220 × 110:
4 alturas de centro (70, 200, 330, 460) × 5 columnas, rojas, con etiqueta F#C#; detrás (Y + 500), una azul por altura
que tapa a medias la columna central. Avisos «Encima: ...» y «Clic: ...». Chat: -aoa N, -z N, -dist N, -fov N.
Uso: laboratorio_camara.py J_ENTRADA J_SALIDA | --modelos MDL_PLANTILLA DIR_SALIDA"""
import re
import subprocess
import sys
from pathlib import Path

ALT = (70, 200, 330, 460)
if sys.argv[1] == '--modelos':
    tpl = Path(sys.argv[2]).read_text(encoding='latin-1')
    out = Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    w, h = 110., 55.
    for color, tex in (('R', 'TeamColor00'), ('B', 'TeamColor01')):
        for i, a in enumerate(ALT):
            s = tpl.replace('war3mapImported\\TitleHit.blp', 'ReplaceableTextures\\TeamColor\\%s.blp' % tex)
            mn = '{ %.1f, -1, %.1f }' % (-w, a - h)
            mx = '{ %.1f, 1, %.1f }' % (w, a + h)
            s = re.sub(r'MinimumExtent \{[^}]*\}', 'MinimumExtent ' + mn, s)
            s = re.sub(r'MaximumExtent \{[^}]*\}', 'MaximumExtent ' + mx, s)
            s = re.sub(r'BoundsRadius [\d.]+', 'BoundsRadius %.1f' % ((w * w + (a + h) ** 2) ** 0.5), s)
            vs = ('{ %.1f, 0, %.1f },' % (-w, a + h), '{ %.1f, 0, %.1f },' % (-w, a - h),
                  '{ %.1f, 0, %.1f },' % (w, a + h), '{ %.1f, 0, %.1f },' % (w, a - h))
            s = re.sub(r'Vertices 4 \{[^}]*\}[^}]*\}[^}]*\}[^}]*\},\s*\}',
                       'Vertices 4 {\n        ' + '\n        '.join(vs) + '\n    }', s, count=1)
            s = re.sub(r'Normals 4 \{[^}]*\}[^}]*\}[^}]*\}[^}]*\},\s*\}',
                       'Normals 4 {\n' + '        { 0, -1, 0 },\n' * 4 + '    }', s, count=1)
            assert s.count('0, -1, 0') == 4 and str(a + h) in s
            mdl = out / ('LabPlaca%s%d.mdl' % (color, i))
            mdl.write_text(s, encoding='latin-1')
            subprocess.run(['node', str(Path(__file__).resolve().parent / 'mdl_a_mdx.cjs'), str(mdl),
                            str(out / ('LabPlaca%s%d.mdx' % (color, i)))], check=True, stdout=subprocess.DEVNULL)
            mdl.unlink()
    print('8 placas')
    sys.exit()

src = Path(sys.argv[1]).read_text(encoding='latin-1')


def cambia(v, n):
    global src
    v, n = v.encode('utf-8').decode('latin-1'), n.encode('utf-8').decode('latin-1')
    assert src.count(v) == 1, v[:80]
    src = src.replace(v, n)


cambia('\nendglobals', '''
// laboratorio_camara
hashtable Lab_HT = InitHashtable()
integer array Lab_Ult
boolean array Lab_P
integer Lab_N = 0
unit Lab_U = null
trigger Lab_Enc = null
trigger Lab_Hit = null
trigger Lab_Chat = null
real Lab_AoA = 352.
real Lab_ZOff = 260.
real Lab_Dist = 1650.
real Lab_Fov = 70.
real array Lab_Alt
boolean Lab_Hecho = false
endglobals''')
cambia('function Ronda_Lanzar__0 takes nothing returns nothing\n', '''// laboratorio_camara: nombre de la placa k (fila r * 5 + columna; 100 + r las azules de detrás).
function Lab_Nombre takes integer k returns string
    if k >= 100 then
        return "AZUL detrás, altura " + I2S(R2I(Lab_Alt[k - 100]))
    endif
    return "F" + I2S(k / 5 + 1) + "C" + I2S(ModuloInteger(k, 5) + 1) + " (altura " + I2S(R2I(Lab_Alt[k / 5])) + ")"
endfunction

function Lab_Encima takes nothing returns nothing
    local integer h = GetHandleId(GetTriggeringTrackable())
    local integer p = LoadInteger(Lab_HT, h, 0)
    local integer k = LoadInteger(Lab_HT, h, 1)
    if Lab_Ult[p] != k + 1 then
        set Lab_Ult[p] = k + 1
        call DisplayTimedTextToPlayer(Player(p), 0., 0., 5., "|cffffcc00Encima: " + Lab_Nombre(k) + "|r")
    endif
endfunction

function Lab_Clic takes nothing returns nothing
    local integer h = GetHandleId(GetTriggeringTrackable())
    local integer p = LoadInteger(Lab_HT, h, 0)
    local integer k = LoadInteger(Lab_HT, h, 1)
    set Lab_N = Lab_N + 1
    call DisplayTimedTextToPlayer(Player(p), 0., 0., 8., "|cffff4040Clic " + I2S(Lab_N) + ": " + Lab_Nombre(k) + "|r")
endfunction

function Lab_Camara takes nothing returns nothing
    if Lab_P[GetPlayerId(GetLocalPlayer())] then
        call SetCameraField(CAMERA_FIELD_TARGET_DISTANCE, Lab_Dist, 0)
        call SetCameraField(CAMERA_FIELD_ANGLE_OF_ATTACK, Lab_AoA, 0)
        call SetCameraField(CAMERA_FIELD_ROTATION, 90., 0)
        call SetCameraField(CAMERA_FIELD_ROLL, 0., 0)
        call SetCameraField(CAMERA_FIELD_FIELD_OF_VIEW, Lab_Fov, 0)
        call SetCameraField(CAMERA_FIELD_ZOFFSET, Lab_ZOff, 0)
        call SetCameraField(CAMERA_FIELD_FARZ, 6000., 0)
    endif
endfunction

function Lab_Comando takes nothing returns nothing
    local string s = GetEventPlayerChatString()
    local integer n = StringLength(s)
    if SubString(s, 0, 5) == "-aoa " then
        set Lab_AoA = S2R(SubString(s, 5, n))
    elseif SubString(s, 0, 3) == "-z " then
        set Lab_ZOff = S2R(SubString(s, 3, n))
    elseif SubString(s, 0, 6) == "-dist " then
        set Lab_Dist = S2R(SubString(s, 6, n))
    elseif SubString(s, 0, 5) == "-fov " then
        set Lab_Fov = S2R(SubString(s, 5, n))
    else
        return
    endif
    call DisplayTimedTextToPlayer(GetTriggerPlayer(), 0., 0., 8., "Cámara: aoa " + R2S(Lab_AoA) + ", z " + R2S(Lab_ZOff) + ", dist " + R2S(Lab_Dist) + ", fov " + R2S(Lab_Fov))
endfunction

function Lab_Placa takes integer p, string model, real x, real y, integer k returns nothing
    local string path = ""
    local trackable t
    if GetLocalPlayer() == Player(p) then
        set path = model
    endif
    set t = CreateTrackable(path, x, y, 0.)
    call SaveInteger(Lab_HT, GetHandleId(t), 0, p)
    call SaveInteger(Lab_HT, GetHandleId(t), 1, k)
    call TriggerRegisterTrackableHitEvent(Lab_Hit, t)
    call TriggerRegisterTrackableTrackEvent(Lab_Enc, t)
    set t = null
endfunction

function Lab_Iniciar takes nothing returns nothing
    local real cx = -21760.
    local real cy = -23808.
    local integer p = 0
    local integer r
    local integer c
    local texttag tt
    local rect rc = Rect(cx - 2600., cy - 2600., cx + 2600., cy + 2600.)
    set Lab_Alt[0] = 70.
    set Lab_Alt[1] = 200.
    set Lab_Alt[2] = 330.
    set Lab_Alt[3] = 460.
    set Lab_U = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'dumi', cx, cy, 0.)
    set Lab_Enc = CreateTrigger()
    call TriggerAddAction(Lab_Enc, function Lab_Encima)
    set Lab_Hit = CreateTrigger()
    call TriggerAddAction(Lab_Hit, function Lab_Clic)
    set Lab_Chat = CreateTrigger()
    call TriggerAddAction(Lab_Chat, function Lab_Comando)
    loop
        exitwhen p > 11
        if GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING and GetPlayerController(Player(p)) == MAP_CONTROL_USER then
            set Lab_P[p] = true
            if Game_Pair[p] != 0 then
                call s__RapidPair_finish(Game_Pair[p], false)
            endif
            call IssueImmediateOrder(Game_Hero[p], "stop")
            if not Shop_Open[p] then
                set Shop_Open[p] = true
                set Shop_Abiertos = Shop_Abiertos + 1
            endif
            call FogModifierStart(CreateFogModifierRect(Player(p), FOG_OF_WAR_VISIBLE, rc, true, true))
            call TriggerRegisterPlayerChatEvent(Lab_Chat, Player(p), "-", false)
            if GetLocalPlayer() == Player(p) then
                call ResetToGameCamera(0)
                call SetCameraBoundsToRect(bj_mapInitialPlayableArea)
                call SetCameraTargetController(Lab_U, 0., 0., false)
                call ClearSelection()
            endif
            set r = 0
            loop
                exitwhen r > 3
                set c = 0
                loop
                    exitwhen c > 4
                    call Lab_Placa(p, "war3mapImported\\\\LabPlacaR" + I2S(r) + ".mdx", cx + (c - 2) * 280., cy, r * 5 + c)
                    set c = c + 1
                endloop
                call Lab_Placa(p, "war3mapImported\\\\LabPlacaB" + I2S(r) + ".mdx", cx + 140., cy + 500., 100 + r)
                set r = r + 1
            endloop
            call DisplayTimedTextToPlayer(Player(p), 0., 0., 30., "|cff80ff80Laboratorio de cámara tumbada.|r Pasa el ratón y haz clic en las placas. Chat: -aoa N (352), -z N (260), -dist N (1650), -fov N (70).")
        endif
        set p = p + 1
    endloop
    set r = 0
    loop
        exitwhen r > 3
        set c = 0
        loop
            exitwhen c > 4
            set tt = CreateTextTag()
            call SetTextTagText(tt, "F" + I2S(r + 1) + "C" + I2S(c + 1), 0.022)
            call SetTextTagPos(tt, cx + (c - 2) * 280. - 45., cy - 2., Lab_Alt[r] - 12.)
            call SetTextTagColor(tt, 255, 255, 255, 255)
            call SetTextTagPermanent(tt, true)
            call SetTextTagVisibility(tt, true)
            set c = c + 1
        endloop
        set r = r + 1
    endloop
    call TimerStart(CreateTimer(), 0.05, true, function Lab_Camara)
    call RemoveRect(rc)
    set rc = null
    set tt = null
endfunction

function Ronda_Lanzar__0 takes nothing returns nothing
        // laboratorio_camara: en vez de la wave 1.
        if not Lab_Hecho then
            set Lab_Hecho = true
            call Lab_Iniciar()
            return
        endif
''')
Path(sys.argv[2]).write_text(src, encoding='latin-1')
print('laboratorio ok')
