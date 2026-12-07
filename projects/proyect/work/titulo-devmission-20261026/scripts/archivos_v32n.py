#!/usr/bin/env python3
"""v32n (06/12/2026), sólo archivos, sobre v32m; el script no se toca (Leon: "primero quita los modelos y lo que mencione,
el script aun no, te voy a dar un nuevo flujo para la intro, mas ligera ... limpia todo").
Fuera:
- Modelos de jefe para la presentación (por raza PresRaza*, los antiguos PresJefe*/PresHydra), sus barras
  (HealthJefeRaza*, HealthJefe*) y las imágenes de nombre (JefeNombreRaza*, JefeNombre*). Queda el fondo de la presentación
  (JefePresFondo y JefeRayo) y PresTema.
- Intro, título, modos, estrategia, selección y guía: nebulosa de intro, logo, fondo radial de la presentación, paneles,
  gemas, fondos y brillos de héroe, cuadros de modo/estrategia, páginas de la guía, piezas de clic y sus sonidos
  (IntroCancion, SecodIntoEfect, XC_LU_CURSOR_MOVES). Quedan Nebula_PlusZ (fondo de tienda, cartas y listos), ReadyNebula,
  los retratos y los círculos de selección del juego.
- Dinosaurios (Dino*, Carnivores*) y lo que sólo ellos usaban.
- Música: sólo quedan OleadaTema1..10; fuera 11..17 y DialogoTema.
- Restos sin uso de la selva (Zerus): ni el script ni los objetos ni otro modelo los nombran.
- Modelos de unidades y efectos sin uso (lista SIN_USO_V32N) y las texturas que sólo ellos usaban.
Recodificado (mismo nombre): voces y sonidos mp3 a mono 22050 Hz 32 kbps; los wav a MP3 dentro de WAV (formato 0x55),
mono 22050 Hz 32 kbps. Sólo si el resultado es más pequeño. La música 1..10 no se toca.
Paneles de tienda, cartas y mutaciones (9 BLP de paleta 512x512 con alfa) a BLP JPEG calidad 75 con blp_jpeg.py
(Leon, 06/12/2026: "aplica ese ahorro"); a la vista igual que el original.
Fondo de la presentación de jefes (Leon, 06/12/2026: "quitemos los rayos del modelo y aplicas eso tambien de optimizar
las rafagas"): JefePresFondo.mdx regenerado con jefe_fondo_v32n.py (sin los 5 rayos), fuera JefeRayo1..5 y JefeRafaga
de 512x64 a 256x32 en BLP JPEG calidad 75 (estela borrosa, mismas UV).
Uso: archivos_v32n.py EXTRAIDO_DIR J SALIDA_DIR [J_FINAL]
(J_FINAL: el script tras toda la cadena; con él se podan los datos de objetos, objetos_v32n.py.)
"""
import json
import os
import re
import subprocess
import sys
import zlib
from pathlib import Path
from struct import pack, unpack_from

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blp_jpeg import blp_jpeg, quitar_mip0  # noqa: E402
from PIL import Image  # noqa: E402

X, JF, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
JFIN = Path(sys.argv[4]) if len(sys.argv) > 4 else None  # script final (tras esferas_fx_v32n.py): poda de objetos
files = {}
for p in X.rglob('*'):
    if p.is_file():
        n = str(p.relative_to(X)).replace('/', '\\')
        files[n.lower()] = (n, p)


def base(k):
    return k.split('\\')[-1]


SEMILLAS = [
    r'^war3mapimported\\presraza', r'^war3mapimported\\presjefe', r'^war3mapimported\\preshydra',
    r'^war3mapimported\\pres(w|tri|aro|nombre)\.blp$',
    r'healthjeferaza', r'^ui\\healthbarshorizontal\\healthjefe[0-9a]\.mdx$',
    r'^war3mapimported\\jefenombre',
    r'^intrownebulav8fade\\', r'^logoarmilarv9\\', r'^war3mapimported\\nebula_radial_plusz\.mdx$',
    r'^war3mapimported\\(guia|herobg|heroglow|heropanel|lockglow|mode|strat|bosspick|bosshit)',
    # Title*: sólo las piezas del título; TitleDummy* es la base de todo el HUD y se queda.
    r'^war3mapimported\\title(gem|logo|start|hit|plano)',
    r'^war3mapimported\\(introcancion|secodintoefect|xc_lu_cursor_moves|dialogotema)\.mp3$',
    r'^war3mapimported\\oleadatema1[1-7]\.mp3$',
]
MEDIA = ('.mdx', '.mdl', '.blp', '.tga', '.mp3', '.wav')
media = [k for k in files if k.endswith(MEDIA)]
quitar = {k for k in media if any(re.search(r, k) for r in SEMILLAS)}


def norm(by):
    return by.decode('latin-1').lower().replace('\\\\', '\\').replace('/', '\\')


def lee(n):
    return files[n.lower()][1].read_bytes()


def claves(k):
    bb, e = os.path.splitext(k)
    if e in ('.mdx', '.mdl'):
        t = bb.rstrip('0123456789')
        return {bb + '.mdl', bb + '.mdx', t + '.mdl', t + '.mdx'}
    return {bb + '.blp', bb + '.tga'} if e in ('.blp', '.tga') else {k, base(k)}


# Dinos: los modelos por nombre; sus texturas caen por el cierre de abajo.
quitar |= {k for k in media if re.match(r'^(dino|carnivores)', base(k))}

# Modelos de unidades y efectos sin uso (06/12/2026, Leon: "aplica esa limpieza"): ninguna función viva desde main los
# crea, sólo Precarga_Todo los precarga, o nadie los nombra; fuera las rutas del juego (Doodads\\, UI\\).
SIN_USO_V32N = ['AncientWall1x5_00.mdx', 'AncientWall1x5_01.mdx', 'AncientWall1x5_02.mdx', 'Barrens_Spires0.mdx', 'Barrens_Spires1.mdx', 'Barrens_Spires2.mdx', 'Barrens_Spires3.mdx', 'Barrens_Spires4.mdx', 'Barrens_Spires5.mdx', 'war3mapImported\\BigDangerous.mdx', 'war3mapImported\\BossFlamestrikeR.mdx', 'war3mapImported\\BossNeon.mdx', 'war3mapImported\\BossShieldL.mdx', 'war3mapImported\\BossShieldR.mdx', 'war3mapImported\\BossSoulBeamR.mdx', 'war3mapImported\\BossSpark.mdx', 'war3mapImported\\BossSparkL.mdx', 'war3mapImported\\BossSparkR.mdx', 'war3mapImported\\CommandAuraTarget.mdx', 'war3mapImported\\CullingCleave1.mdx', 'war3mapImported\\CullingCleave2.mdx', 'war3mapImported\\CullingCleave3.mdx', 'war3mapImported\\CullingCleave4.mdx', 'war3mapImported\\CullingCleave5.mdx', 'war3mapImported\\CullingCleave6.mdx', 'war3mapImported\\CullingSlash1.mdx', 'war3mapImported\\CullingSlash2.mdx', 'war3mapImported\\CullingSlash3.mdx', 'war3mapImported\\CullingSlash4.mdx', 'war3mapImported\\CullingSlash5.mdx', 'war3mapImported\\CullingSlash6.mdx', 'war3mapImported\\DangerousCircle.mdx', 'war3mapImported\\ExclamationMarkMini.mdx', 'war3mapImported\\HFMWaterLily_Glade0.mdx', 'war3mapImported\\HFMWaterLily_Glade1.mdx', 'war3mapImported\\LightningCircle.mdx', 'war3mapImported\\LightningGround.mdx', 'war3mapImported\\MrWar3_XZ4.mdx', 'war3mapImported\\MrWar3_XZ4Pink.mdx', 'war3mapImported\\PruebaA.mdx', 'war3mapImported\\PruebaB.mdx', 'war3mapImported\\PruebaC.mdx', 'war3mapImported\\PruebaD.mdx', 'war3mapImported\\Snipe Target.mdx', 'war3mapImported\\SpawnCircle.mdx', 'war3mapImported\\StormLuz.mdx', 'war3mapImported\\SueloAzur.mdx', 'war3mapImported\\WhiteBox.mdx', 'war3mapImported\\WhiteBox3X2.mdx', 'war3mapImported\\az_firering1a.mdx', 'war3mapImported\\bossjinggaoh.mdx']
quitar |= {k.lower() for k in SIN_USO_V32N}
assert all(k.lower() in files for k in SIN_USO_V32N)
# Mapa sólo Rush (rush_v32n.py): tienda vieja, tutorial del Tauren y restos que el j nuevo ya no nombra.
SOLO_RUSH = ['war3mapImported\\PuntFanfarria.wav', 'war3mapImported\\BossNereus.blp', 'war3mapImported\\ShopPanelC.blp',
             'war3mapImported\\ShopPanelR.blp', 'war3mapImported\\ShopPanelL.blp', 'war3mapImported\\RetratoCairne.mdx',
             'war3mapImported\\RetratoGolem.mdx', 'war3mapImported\\RetratoTauren.mdx', 'war3mapImported\\EscCirculo0.blp',
             'war3mapImported\\EscCirculo1.blp', 'war3mapImported\\EscCirculo2.blp', 'war3mapImported\\M3D_imp.mp3',
             'war3mapImported\\M3D_FinishBuster.mp3', 'war3mapImported\\M3D_df1.mp3', 'war3mapImported\\M3D_BrolyCast.mp3',
             'war3mapImported\\M3D_meleeHitClash.mp3', 'war3mapImported\\M3D_nuke.mp3', 'war3mapImported\\M3D_SS.mp3',
             'war3mapImported\\ShopBtnOn.blp', 'war3mapImported\\ShopRowOn.blp', 'war3mapImported\\ShopRowOff.blp',
             'war3mapImported\\ShopGem.blp', 'war3mapImported\\ShopHitBtn.mdx', 'war3mapImported\\ShopHitRow.mdx',
             'war3mapImported\\ShopHitWide.mdx', 'war3mapImported\\ShopHitCat.mdx', 'war3mapImported\\BossTitleL.blp',
             'war3mapImported\\BossTitleR.blp', 'war3mapImported\\BossOrnL.blp', 'war3mapImported\\BossOrnR.blp',
             'war3mapImported\\BTNHydra.blp', 'war3mapImported\\HeroColon.blp', 'war3mapImported\\KoboldDigger.mdx',
             'war3mapImported\\TutMano.blp', 'war3mapImported\\TutFoco.blp', 'war3mapImported\\TutPanel.blp',
             'war3mapImported\\TutMira.blp', 'war3mapImported\\TutCasilla.blp', 'az_firering1a.blp', 'SelectionCircle.blp',
             'ExclamationMark.blp']
quitar |= {k.lower() for k in SOLO_RUSH if k.lower() in files}
# Piezas de interfaz que se creaban ocultas (hud_muerto_v32n.py): icono de ronda, esfera del golem, marcos de batería y
# sobrecarga, caja y marco de racha.
HUD_MUERTO = ['UI\\HealthBarsHorizontal\\RondaIcono.blp', 'UI\\HealthBarsHorizontal\\RondaIcono.mdx',
              'war3mapImported\\TiendaEsfera.mdx', 'war3mapImported\\HudBlindaje.blp', 'war3mapImported\\HudCarga.blp',
              'war3mapImported\\RachaCaja.blp', 'war3mapImported\\RachaMarco.blp']
assert all(k.lower() in files for k in HUD_MUERTO)
quitar |= {k.lower() for k in HUD_MUERTO}

# Referencias directas: script, objetos y tablas (el script sigue igual: lo que sólo nombra el código de la intro sigue
# nombrado, por eso las semillas van por patrón).
RAICES = ['war3map.j', 'war3map.w3u', 'war3map.w3a', 'war3map.w3h', 'war3map.w3t', 'war3map.w3q', 'war3map.w3d',
          'war3map.w3b', 'war3mapSkin.txt', 'war3mapMisc.txt', 'war3map.w3s', 'war3map.w3i']
directo = ''.join(norm(lee(r)) for r in RAICES if r.lower() in files)
directo = norm(JF.read_bytes()) + directo
mdx = {k: norm(files[k][1].read_bytes()) for k in media if k.endswith('.mdx')}
mdx_txt = mdx
# También cuenta el nombre sin extensión (el decorado lo guarda así, p. ej. ToysHierba) y sin su número final (el
# script arma nombres como "BatLuz" + I2S(n)).
def sin_ext(k):
    bb = os.path.splitext(k)[0]
    return {bb, bb.rstrip('0123456789')}


ref_directa = {k for k in media if any(c in directo for c in claves(k) | sin_ext(k))}
padres = {k: {m for m, t in mdx.items() if m != k and any(c in t for c in claves(k))} for k in media}

# Restos sin uso: ni referencia directa ni padre. Sólo los restos Zerus de la selva: otros nombres se arman en el script o el motor los carga por su ruta.
sin_uso = {k for k in media if k not in ref_directa and not padres[k] and 'zerus' in k}
quitar |= sin_uso

# Cierre: un archivo sin referencia directa cuyos padres se van todos, se va también.
cambio = True
while cambio:
    cambio = False
    for k in media:
        if k in quitar or k in ref_directa:
            continue
        if padres[k] and padres[k] <= quitar:
            quitar.add(k)
            cambio = True

# ---- recodificado de voces y sonidos
rep = {}
tmp = OUT / 'tmp'
tmp.mkdir(parents=True, exist_ok=True)
(OUT / 'archivos').mkdir(parents=True, exist_ok=True)
for k in sorted(media):
    if k in quitar or not k.endswith(('.mp3', '.wav')) or re.search(r'oleadatema([1-9]|10)\.mp3$', k):
        continue
    n, p = files[k]
    dst = tmp / ('a' + str(len(rep)) + os.path.splitext(k)[1])
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', str(p), '-map_metadata', '-1', '-ac', '1', '-ar', '22050',
           '-c:a', 'libmp3lame', '-b:a', '32k']
    cmd += (['-f', 'wav', '-bitexact'] if k.endswith('.wav') else ['-id3v2_version', '0', '-write_xing', '0'])
    subprocess.run(cmd + [str(dst)], check=True)
    if dst.stat().st_size < p.stat().st_size * 0.8:
        o = OUT / 'archivos' / n.replace('\\', '/')
        o.parent.mkdir(parents=True, exist_ok=True)
        o.write_bytes(dst.read_bytes())
        rep[n] = [p.stat().st_size, o.stat().st_size]
    dst.unlink()
tmp.rmdir()

# ---- paneles grandes de paleta a BLP JPEG
PANELES = ['ShopWindow', 'CuaCarta', 'CuaPanel', 'CuaDetalle', 'CuaMutCarta',
           'CuaMutDes']


def paleta_rgba(b):
    comp, alfa, w, h = unpack_from('<4I', b, 4)
    assert b[:4] == b'BLP1' and comp == 1 and alfa == 8
    o, k, pal = unpack_from('<I', b, 28)[0], w * h, b[156:1180]
    im = Image.frombytes('P', (w, h), b[o:o + k])
    im.putpalette(bytes(x for i in range(256) for x in (pal[i * 4 + 2], pal[i * 4 + 1], pal[i * 4])))
    im = im.convert('RGBA')
    im.putalpha(Image.frombytes('L', (w, h), b[o + k:o + 2 * k]))
    return im


for nom in PANELES:
    k = ('war3mapimported\\' + nom + '.blp').lower()
    assert k in files and k not in quitar, k
    n, p = files[k]
    j = blp_jpeg(paleta_rgba(p.read_bytes()), 75)
    o = OUT / 'archivos' / n.replace('\\', '/')
    o.parent.mkdir(parents=True, exist_ok=True)
    o.write_bytes(j)
    rep[n] = [p.stat().st_size, len(j)]

# ---- v32n (Leon: "si bajalas"): fondo nebulosa NebulaV8 ('uidn', tienda, cartas y listos) a JPEG; Clouds, Density
# y Halo además de 256 a 128.
for nom in ('Clouds', 'Density', 'Flow0', 'Flow1', 'Flow2', 'Halo'):
    k = ('nebulav8\\' + nom + '.blp').lower()
    assert k in files and k not in quitar, k
    n, p = files[k]
    im = paleta_rgba(p.read_bytes())
    assert im.size == (256, 256), (k, im.size)
    # Flow*: hojas de animación con filamentos de 1 píxel; a 128 se borran (comparado): sólo JPEG, a 256.
    j = blp_jpeg(im, 85) if nom.startswith('Flow') else blp_jpeg(im.resize((128, 128), Image.LANCZOS), 80)
    o = OUT / 'archivos' / n.replace('\\', '/')
    o.parent.mkdir(parents=True, exist_ok=True)
    o.write_bytes(j)
    rep[n] = [p.stat().st_size, len(j)]

# ---- fondo de jefes sin rayos y ráfaga a la mitad
quitar |= {('war3mapimported\\jeferayo%d.blp' % i) for i in range(1, 6)}
assert all(k in files for k in quitar if 'jeferayo' in k)
d = Path(__file__).resolve().parent
mdl, mdx = OUT / 'JefePresFondo.mdl', OUT / 'archivos' / 'war3mapImported' / 'JefePresFondo.mdx'
mdx.parent.mkdir(parents=True, exist_ok=True)
subprocess.run([sys.executable, '-I', str(d / 'jefe_fondo_v32n.py'), str(mdl)], check=True, stdout=subprocess.DEVNULL)
subprocess.run(['node', str(d / 'mdl_a_mdx.cjs'), str(mdl), str(mdx)], check=True, stdout=subprocess.DEVNULL)
mdl.unlink()
n, p = files['war3mapimported\\jefepresfondo.mdx']
rep[n] = [p.stat().st_size, mdx.stat().st_size]
n, p = files['war3mapimported\\jeferafaga.blp']
j = blp_jpeg(paleta_rgba(p.read_bytes()).resize((256, 32), Image.LANCZOS), 75)
o = OUT / 'archivos' / n.replace('\\', '/')
o.write_bytes(j)
rep[n] = [p.stat().st_size, len(j)]

# v32n (esferas_fx_v32n.py): la esfera de cada localizador pasa a efecto pegado al icono. Modelos nuevos con la escala
# relativa esfera/icono y el color dentro (esfera_fx_v32n.cjs); fuera JefeEsfera.mdx y OroEsfera.mdx (sus texturas
# JefeEsferaBrillo/OroEsferaBrillo se quedan: las usan los nuevos).
K = 0.544 / 718.18930543
ESF_J = 60. * K * 397. / (2. * 78.54) / 0.5                      # jefes y bolsas: icono a escala 0,5
ESF_SC = 60. * K * 331. / (2. * 78.54)
ESF_M = ESF_SC / (0.5 * 40. * 330. / 400. * K * 400.)            # objetivos (y muestras: icono y esfera al 90 %)
ESF_C = ESF_SC / (0.5 * 48. * 330. / 400. * K * 400.)            # perseguir
ESFERAS = [('EsfJefe', 'JefeEsfera', ESF_J, (255, 255, 255), 0), ('EsfOro', 'OroEsfera', ESF_J, (255, 255, 255), 0),
           ('EsfMis', 'OroEsfera', ESF_M, (255, 255, 255), -0.2), ('EsfMisAzul', 'OroEsfera', ESF_M, (90, 160, 255), -0.2),
           ('EsfMisMorada', 'OroEsfera', ESF_M, (190, 90, 255), -0.2),
           ('EsfMisAmarilla', 'OroEsfera', ESF_M, (255, 210, 60), -0.2),
           ('EsfMisVerde', 'OroEsfera', ESF_M, (90, 255, 110), -0.2), ('EsfCaz', 'OroEsfera', ESF_C, (190, 90, 255), -0.2)]
agregar = []
for nom, base_m, f, (cr, cg, cb), dz in ESFERAS:
    src_m = files['war3mapimported\\%s.mdx' % base_m.lower()][1]
    o = OUT / 'archivos' / 'war3mapImported' / (nom + '.mdx')
    subprocess.run(['node', str(d / 'esfera_fx_v32n.cjs'), str(src_m), str(o), '%.6f' % f, str(cr), str(cg), str(cb),
                    str(dz)], check=True, stdout=subprocess.DEVNULL)
    n = 'war3mapImported\\%s.mdx' % nom
    assert n.lower() not in files
    rep[n] = [0, o.stat().st_size]
    agregar.append(n)
quitar |= {'war3mapimported\\jefeesfera.mdx', 'war3mapimported\\oroesfera.mdx'}

# v32n (Leon: "borremos las sombras, y limpiar eso que no se usa"):
# - war3map.shd (sombras fijas del decorado) fuera; wct/wtg (texto de disparadores del editor; el juego no los lee)
#   fuera; las copias sin extensión de un modelo dummy (ZerusLargeVines, Barrens_Spires, AncientWall1x5_0...) fuera.
# - Datos de objetos: los objetos propios que nadie usa fuera (objetos_v32n.py), y con ellos las texturas que sólo
#   nombraban esos objetos (iconos de equipo de InventorySys...).
SIN_EXT = [k for k in files if '.' not in base(k) and '\\' in k or k in ('zeruslargevines', 'barrens_spires', 'ancientwall1x5_0')]
assert len(SIN_EXT) == 10, SIN_EXT
assert all(files[k][1].stat().st_size == 0 or files[k][1].read_bytes()[:4] == b'MDLX' for k in SIN_EXT)
quitar |= set(SIN_EXT) | {'war3map.shd', 'war3map.wct', 'war3map.wtg'}
# Reemplazo de las rocas de Barrens (BRrk): ninguna colocada en war3map.doo ni objeto propio basado en ellas.
ROCAS = ['doodads\\barrens\\rocks\\barrens_rocks\\barrens_rocks%d.mdx' % i for i in range(6)]
assert all(k in files for k in ROCAS)
quitar |= set(ROCAS)
# YtxChillStar.blp: ninguna ruta, objeto ni modelo la nombra. PuntTabla.blp (tabla de resultados del modo normal, 'DSP4')
# no cae sola: su nombre es el principio de PuntTablaRush.blp; la poda de objetos quita 'DSP4' (hud_muerto_v32n.py deja
# sólo 'DSP6').
for k in ('war3mapimported\\ytxchillstar.blp', 'war3mapimported\\punttabla.blp'):
    assert k in files
    quitar.add(k)
# Modelos de héroe del podio del MVP (MvpFrente*, unidades hMf*): fuera (Leon: "borremos esas tambien, la trabajemos de
# otro modo"); el MVP se rehace. Sus texturas propias caen por el cierre de huérfanos.
MVP = [k for k in files if re.match(r'^war3mapimported\\mvpfrente\w+\.mdx$', k)]
assert len(MVP) == 9, MVP
quitar |= set(MVP)
objetos_quitados = {}
if JFIN:
    sys.path.insert(0, str(d))
    import objetos_v32n
    poda = objetos_v32n.podar(X, JFIN)
    viejo = ''.join(norm(lee('war3map.' + e)) for e in objetos_v32n.EXT)
    nuevo = ''.join(norm(poda[e][0]) for e in objetos_v32n.EXT)
    jfin = norm(JFIN.read_bytes())
    otros = ''.join(norm(lee(f)) for f in ('war3mapSkin.txt', 'war3mapMisc.txt', 'war3map.w3i', 'war3map.doo'))
    for e, (bb, q) in poda.items():
        if q:
            n = files['war3map.' + e][0]
            (OUT / 'archivos' / n).write_bytes(bb)
            rep[n] = [len(lee(n)), len(bb)]
            objetos_quitados[e] = q
    huerfanos = []
    for k in media:
        if k in quitar or not k.endswith(('.mdx', '.mdl', '.blp', '.tga')):
            continue
        c = claves(k) | sin_ext(k)
        if any(x in viejo for x in c) and not any(x in nuevo or x in jfin or x in otros for x in c) and \
                not any(m != k and m not in quitar and any(x in t for x in c) for m, t in mdx_txt.items()):
            huerfanos.append(k)
    quitar |= set(huerfanos)
    print('objetos quitados', {e: len(q) for e, q in objetos_quitados.items()}, '; texturas/modelos huérfanos',
          len(huerfanos))

# ---- v32n texturas de unidades y efectos a la mitad (Leon: "apliquemos solo a las texturas, dejemos los sonidos sin
# tocar"). Fuera de esto la interfaz (UI\\, piezas de tienda/cartas/HUD, retratos del diálogo, READY): se revisa aparte
# con comparación. JPEG de 256 o más: se quita su primer mipmap (sin recomprimir). Paleta de 256 o más: a JPEG a la
# mitad. Sólo si el archivo comprimido baja al menos un 15 %. Tampoco el minimapa ni las losetas del terreno.
INTERFAZ = re.compile(r'^(ui\\|replaceabletextures\\commandbuttons|readynebulav4\\|war3mapimported\\(shop|cell|cua|hero|boss|'
                      r'jefebarra|supcaja|punt|barrac|tut|dlg|title|guia|ronda|mis|mal|evo|res|mvp|arma-|charla|jefeaviso|tiendaet))'
                      r'|^terrainart\\|^war3mapmap\.blp$')
mitad = []
for k in sorted(media):
    if k in quitar or k in {x.lower() for x in rep} or not k.endswith('.blp') or INTERFAZ.match(k):
        continue
    n, p = files[k]
    b = p.read_bytes()
    comp, ab, w, h = unpack_from('<4I', b, 4)
    if b[:4] != b'BLP1' or max(w, h) < 256 or min(w, h) < 64:
        continue
    if comp == 0:
        nb = quitar_mip0(b)
    elif comp == 1 and ab in (0, 8):
        im = paleta_rgba(b) if ab == 8 else None
        if im is None:
            o_, kk, pal = unpack_from('<I', b, 28)[0], w * h, b[156:1180]
            im = Image.frombytes('P', (w, h), b[o_:o_ + kk])
            im.putpalette(bytes(x for i in range(256) for x in (pal[i * 4 + 2], pal[i * 4 + 1], pal[i * 4])))
        nb = blp_jpeg(im.convert('RGBA').resize((w // 2, h // 2), Image.LANCZOS), 80)
    else:
        continue
    if len(zlib.compress(nb, 6)) > 0.85 * len(zlib.compress(b, 6)):
        continue
    o = OUT / 'archivos' / n.replace('\\', '/')
    o.parent.mkdir(parents=True, exist_ok=True)
    o.write_bytes(nb)
    rep[n] = [len(b), len(nb)]
    mitad.append(n)
print('texturas a la mitad', len(mitad))

# ---- war3map.imp sin los quitados
imp = lee('war3map.imp')
iv, inn = unpack_from('<II', imp, 0)
pos, filas = 8, []
for _ in range(inn):
    e = imp.index(b'\0', pos + 1)
    filas.append((imp[pos:pos + 1], imp[pos + 1:e]))
    pos = e + 1
assert pos == len(imp)


def nombre_imp(fl, ruta):
    r = ruta.decode('latin-1')
    return r if fl[0] in (10, 13) or '\\' in r else 'war3mapImported\\' + r


sal = [f for f in filas if nombre_imp(*f).lower() not in quitar and f[1].decode('latin-1').lower() not in quitar]
sal += [(b'\x0d', n.encode('latin-1')) for n in agregar]
(OUT / 'archivos' / 'war3map.imp').write_bytes(pack('<II', iv, len(sal)) + b''.join(fl + r + b'\0' for fl, r in sal))
rep['war3map.imp'] = [len(imp), (OUT / 'archivos' / 'war3map.imp').stat().st_size]

q = sorted(files[k][0] for k in quitar)
(OUT / 'manifiesto.json').write_text(json.dumps({'quitar': q, 'reemplazar': sorted(rep), 'agregar': agregar, 'objetos_quitados': objetos_quitados, 'texturas_mitad': mitad, 'tamanos': rep,
                                                 'sin_uso': sorted(files[k][0] for k in sin_uso)}, indent=1))
print('quitar %d archivos (%.1f MB sin comprimir), de ellos sin uso %d; recodificados %d: %.1f -> %.1f MB; imp %d -> %d'
      % (len(q), sum(files[k][1].stat().st_size for k in quitar) / 1e6, len(sin_uso), len(rep) - 1,
         sum(a for n, (a, b) in rep.items() if n != 'war3map.imp') / 1e6,
         sum(b for n, (a, b) in rep.items() if n != 'war3map.imp') / 1e6, inn, len(sal)))
