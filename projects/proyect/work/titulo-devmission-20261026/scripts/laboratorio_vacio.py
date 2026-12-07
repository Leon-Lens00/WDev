"""Laboratorio de cámara tumbada en un mapa vacío (07/12/2026). En v33l-camara Leon lo vio negro y sin avisos; pidió
probarlo en un mapa vacío y con el día a las 12. Base: copia de CalibracionYDWE.w3x (FrozenThone/maps/pruebas-ydwe;
el original no se toca). Se allana la malla a 0 (sin agua, rampas ni cliffs), se vacían doodads y sombras, y el script es
sólo el laboratorio: placas de clic verticales visibles en (0, 0), 4 alturas × 5 columnas rojas y una azul detrás por
altura; avisos al pasar el ratón y al hacer clic; cámara y hora fijadas cada 0,05 s; chat -aoa/-z/-dist/-fov.
Variante 2 (tercer argumento "2", 07/12/2026, tras jugar la 1): cámara horizontal (aoa 360) a la altura del centro
de la cuadrícula (265) para que las placas salgan rectas y proporcionadas, y huecos iguales (columnas cada 240).
Uso: laboratorio_vacio.py DIR_EXTRAIDO_BASE DIR_SALIDA [2]   (escribe war3map.j, war3map.w3e, war3map.doo, war3map.shd)"""
import re
import struct
import sys
from pathlib import Path

x, out = Path(sys.argv[1]), Path(sys.argv[2])
V2 = len(sys.argv) > 3 and sys.argv[3] == '2'
AOA, ZOF, PASO, AZUL = ('360.', '265.', '240.', '120.') if V2 else ('352.', '260.', '280.', '140.')
out.mkdir(parents=True, exist_ok=True)

# Malla llana: altura 8192 (= 0), capa 2, sin agua/rampa/plaga, misma textura de suelo; conserva el borde 0x4000.
b = bytearray((x / 'war3map.w3e').read_bytes())
o = 4 + 4 + 1 + 4
n = struct.unpack_from('<i', b, o)[0]; o += 4 + 4 * n
n = struct.unpack_from('<i', b, o)[0]; o += 4 + 4 * n
W, H = struct.unpack_from('<ii', b, o); o += 16
for k in range(W * H):
    p = o + 7 * k
    h, w, f, v, c = struct.unpack_from('<hhBBB', b, p)
    struct.pack_into('<hhBBB', b, p, 8192, (w & 0x4000) | 0x1000, f & 0x8F, v, 0x02)
(out / 'war3map.w3e').write_bytes(bytes(b))
(out / 'war3map.doo').write_bytes(b'W3do' + struct.pack('<iiiii', 8, 11, 0, 0, 0))
(out / 'war3map.shd').write_bytes(bytes(len((x / 'war3map.shd').read_bytes())))

src = (x / 'war3map.j').read_text(encoding='latin-1')
config = src[src.index('function config takes nothing returns nothing'):]
config = config[:config.index('endfunction') + len('endfunction')]
config = config.replace('call SetMapName("TRIGSTR_000")', 'call SetMapName("Lab camara tumbada")')
camara = re.search(r'    call SetCameraBounds\(.*\)\n', src).group(0)
extra = ''
for nombre in ('InitCustomPlayerSlots', 'InitAllyPriorities'):
    i = src.index('function %s takes' % nombre)
    extra += src[i:src.index('endfunction', i) + len('endfunction')] + '\n\n'

J = r'''// Laboratorio de cámara tumbada en mapa vacío (scripts/laboratorio_vacio.py, 07/12/2026).
globals
    hashtable Lab_HT = InitHashtable()
    integer array Lab_Ult
    boolean array Lab_P
    integer Lab_N = 0
    trigger Lab_Enc = null
    trigger Lab_Hit = null
    trigger Lab_Chat = null
    real Lab_AoA = ''' + AOA + r'''
    real Lab_ZOff = ''' + ZOF + r'''
    real Lab_Dist = 1650.
    real Lab_Fov = 70.
    real array Lab_Alt
endglobals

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
    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 12.)
    call SetCameraPosition(0., 0.)
    call SetCameraField(CAMERA_FIELD_TARGET_DISTANCE, Lab_Dist, 0)
    call SetCameraField(CAMERA_FIELD_ANGLE_OF_ATTACK, Lab_AoA, 0)
    call SetCameraField(CAMERA_FIELD_ROTATION, 90., 0)
    call SetCameraField(CAMERA_FIELD_ROLL, 0., 0)
    call SetCameraField(CAMERA_FIELD_FIELD_OF_VIEW, Lab_Fov, 0)
    call SetCameraField(CAMERA_FIELD_ZOFFSET, Lab_ZOff, 0)
    call SetCameraField(CAMERA_FIELD_FARZ, 6000., 0)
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
    local integer p = 0
    local integer r
    local integer c
    local texttag tt
    call DestroyTimer(GetExpiredTimer())
    set Lab_Alt[0] = 70.
    set Lab_Alt[1] = 200.
    set Lab_Alt[2] = 330.
    set Lab_Alt[3] = 460.
    call FogEnable(false)
    call FogMaskEnable(false)
    call SuspendTimeOfDay(true)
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
            call TriggerRegisterPlayerChatEvent(Lab_Chat, Player(p), "-", false)
            set r = 0
            loop
                exitwhen r > 3
                set c = 0
                loop
                    exitwhen c > 4
                    call Lab_Placa(p, "war3mapImported\\LabPlacaR" + I2S(r) + ".mdx", (c - 2) * ''' + PASO + r''', 0., r * 5 + c)
                    set c = c + 1
                endloop
                call Lab_Placa(p, "war3mapImported\\LabPlacaB" + I2S(r) + ".mdx", ''' + AZUL + r''', 500., 100 + r)
                set r = r + 1
            endloop
            call DisplayTimedTextToPlayer(Player(p), 0., 0., 60., "|cff80ff80Laboratorio de cámara tumbada (mapa vacío).|r Pasa el ratón y haz clic en las placas. Chat: -aoa N (''' + AOA.rstrip('.') + r'''), -z N (''' + ZOF.rstrip('.') + r'''), -dist N (1650), -fov N (70).")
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
            call SetTextTagPos(tt, (c - 2) * ''' + PASO + r''' - 45., -2., Lab_Alt[r] - 12.)
            call SetTextTagColor(tt, 255, 255, 255, 255)
            call SetTextTagPermanent(tt, true)
            call SetTextTagVisibility(tt, true)
            set c = c + 1
        endloop
        set r = r + 1
    endloop
    call TimerStart(CreateTimer(), 0.05, true, function Lab_Camara)
    set tt = null
endfunction

''' + extra + '''function main takes nothing returns nothing
''' + camara + r'''    call SetDayNightModels("Environment\\DNC\\DNCLordaeron\\DNCLordaeronTerrain\\DNCLordaeronTerrain.mdl", "Environment\\DNC\\DNCLordaeron\\DNCLordaeronUnit\\DNCLordaeronUnit.mdl")
    call NewSoundEnvironment("Default")
    call InitBlizzard()
    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 12.)
    call TimerStart(CreateTimer(), 0.5, false, function Lab_Iniciar)
endfunction

''' + config + '\n'
(out / 'war3map.j').write_bytes(J.encode('utf-8').decode('latin-1').encode('latin-1'))
print('laboratorio vacío ok')
