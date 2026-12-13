#!/usr/bin/env python3
"""v34q (08/12/2026): tabla de los poderes de Ivan, Fénix, Invoker, Soldado, Lob, Yetix y Shinigami (personajes 2-8).

Cada poder es una fila del motor genérico (scripts/v34q_gen*.j). w = personaje × 24 + poder × 2 (+1 cargado); los
subpoderes (lo que nace al chocar, caer o acabar) van de 216 en adelante. Tiempos en tics de 0,03 s, velocidades en
unidades por tic, daño en «disparos» (el del Disparo básico actual).
Tipos t: 1 balas, 2 arcos, 3 zona, 4 nova, 5 dash, 6 compañero, 7 muro, 8 bumerán, 9 órbita, 10 rebote, 11 embestida,
12 rayo en línea, 13 cadena. Efectos ef/ef2: 1 frena, 2 aturde, 3 aparta, 4 empuja, 5 levanta, 6 congela, 7 raíces,
8 a un lado, 9 atrae, 10 red, 11 maldición (frena). Banderas fl: a atraviesa, g guiada, x estalla al acabar (radio x2),
c carriles paralelos (separación ex), h zona en el héroe, s zona que sigue al héroe, t héroe translúcido, f frena el
área, l lluvia de golpes (radio x2), m mina (radio x2), k compañero cuerpo a cuerpo, o compañero que gira, r anillo,
n color natural de la unidad.
"""

FLAG = dict(a=1, g=2, x=4, c=8, h=16, s=32, t=64, f=128, l=256, m=512, k=1024, o=2048, r=16384, n=32768)
PJ = ['Ivan', 'Fénix', 'Invoker', 'Soldado', 'Lob', 'Yetix', 'Shinigami']
UNIDAD = ['hIvb', 'hFnx', 'hInv', 'hSld', 'hLob', 'hYtx', 'hShi']


def I(n):
    return 'war3mapImported\\' + n + '.mdx'


def G(n):
    return n + '.mdl'


# Modelos del juego (comprobados en los MPQ de 1.27b).
FOG = G('Abilities\\Spells\\Human\\CloudOfFog\\CloudOfFog')
MSHIELD = G('Abilities\\Spells\\Human\\ManaShield\\ManaShieldCaster')
BOLT = G('Abilities\\Weapons\\Bolt\\BoltImpact')
MFLARE = G('Abilities\\Spells\\Human\\ManaFlare\\ManaFlareMissile')
MFIMP = G('Abilities\\Spells\\Human\\ManaFlare\\ManaFlareBoltImpact')
ARCANE = G('Abilities\\Spells\\Human\\Feedback\\ArcaneTowerAttack')
GLAIVE = G('Abilities\\Weapons\\GlaiveMissile\\GlaiveMissile')
PROC = G('Abilities\\Weapons\\ProcMissile\\ProcMissile')
SORC = G('Abilities\\Weapons\\SorceressMissile\\SorceressMissile')
FWYRM = G('Abilities\\Weapons\\FrostWyrmMissile\\FrostWyrmMissile')
ZIGF = G('Abilities\\Weapons\\ZigguratFrostMissile\\ZigguratFrostMissile')
FNOVA = G('Abilities\\Spells\\Undead\\FrostNova\\FrostNovaTarget')
FARMOR = G('Abilities\\Spells\\Undead\\FrostArmor\\FrostArmorTarget')
FBREATH = G('Abilities\\Spells\\Undead\\FreezingBreath\\FreezingBreathMissile')
COLDA = G('Abilities\\Weapons\\ColdArrow\\ColdArrowMissile')
BLIZ = G('Abilities\\Spells\\Human\\Blizzard\\BlizzardTarget')
TORN = G('Abilities\\Spells\\Other\\Tornado\\TornadoElemental')
TORNT = G('Abilities\\Spells\\Other\\Tornado\\Tornado_Target')
CYCL = G('Abilities\\Spells\\NightElf\\Cyclone\\CycloneTarget')
STARF = G('Abilities\\Spells\\NightElf\\Starfall\\StarfallTarget')
BLINKC = G('Abilities\\Spells\\NightElf\\Blink\\BlinkCaster')
BLINKT = G('Abilities\\Spells\\NightElf\\Blink\\BlinkTarget')
MTELE = G('Abilities\\Spells\\Human\\MassTeleport\\MassTeleportTarget')
HOLY = G('Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt')
PHX = G('Abilities\\Weapons\\PhoenixMissile\\Phoenix_Missile')
FBALL = G('Abilities\\Weapons\\FireBallMissile\\FireBallMissile')
RDRAG = G('Abilities\\Weapons\\RedDragonBreath\\RedDragonMissile')
BFIRE = G('Abilities\\Spells\\Other\\BreathOfFire\\BreathOfFireMissile')
FSTRK1 = G('Abilities\\Spells\\Human\\FlameStrike\\FlameStrike1')
FSTRKT = G('Abilities\\Spells\\Human\\FlameStrike\\FlameStrikeTarget')
LBFIRE = G('Environment\\LargeBuildingFire\\LargeBuildingFire1')
DEMOF = G('Abilities\\Weapons\\DemolisherFireMissile\\DemolisherFireMissile')
RAINF = G('Abilities\\Spells\\Demon\\RainOfFire\\RainOfFireTarget')
RESU = G('Abilities\\Spells\\Human\\Resurrect\\ResurrectTarget')
OBSID = G('Abilities\\Spells\\Undead\\RegenerationAura\\ObsidianRegenAura')
CHIM = G('Abilities\\Weapons\\ChimaeraLightningMissile\\ChimaeraLightningMissile')
FARSEER = G('Abilities\\Weapons\\FarseerMissile\\FarseerMissile')
WARDEN = G('Abilities\\Weapons\\WardenMissile\\WardenMissile')
AXE = G('Abilities\\Weapons\\Axe\\AxeMissile')
GYRO = G('Abilities\\Weapons\\GyroCopter\\GyroCopterMissile')
MORTAR = G('Abilities\\Weapons\\Mortar\\MortarMissile')
DDECAY = G('Abilities\\Spells\\Undead\\DeathandDecay\\DeathandDecayTarget')
BARK = G('Abilities\\Spells\\NightElf\\Barkskin\\BarkSkinTarget')
HOWL = G('Abilities\\Spells\\Other\\HowlOfTerror\\HowlCaster')
ENSM = G('Abilities\\Spells\\Orc\\Ensnare\\ensnareMissile')
ENST = G('Abilities\\Spells\\Orc\\Ensnare\\ensnareTarget')
DCOIL = G('Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilMissile')
DCOILA = G('Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt')
SKMAGE = G('Abilities\\Weapons\\SkeletalMageMissile\\SkeletalMageMissile')
SOV = G('Abilities\\Weapons\\SpiritOfVengeanceMissile\\SpiritOfVengeanceMissile')
BANSH = G('Abilities\\Weapons\\BansheeMissile\\BansheeMissile')
POSS = G('Abilities\\Spells\\Undead\\Possession\\PossessionMissile')
ANIMD = G('Abilities\\Spells\\Undead\\AnimateDead\\AnimateDeadTarget')
NECRO = G('Abilities\\Weapons\\NecromancerMissile\\NecromancerMissile')
IMPHIT = G('Abilities\\Spells\\Undead\\Impale\\ImpaleHitTarget')
CATAP = G('Abilities\\Weapons\\catapult\\catapultmissile')
SWALK = G('Abilities\\Spells\\Orc\\EtherealForm\\SpiritWalkerChange')

# Rayos de LightningData.slk del mapa.
L_CADENA, L_CADENA2, L_MUERTE, L_CURA, L_CURA2, L_MANA, L_DRENA, L_ATADURA = \
    'CLPB', 'CLSB', 'AFOD', 'HWPB', 'HWSB', 'MFPB', 'DRAL', 'LEAS'

# Subpoderes (lo que nace de otra pieza).
SUB = {
    'ivan_bala': dict(t=1, m=PROC, e=1.2, v=24, nt=50, r=55, d=1.5, fl='g', fx=MFIMP),
    'ivan_hielo': dict(t=3, m=FARMOR, e=2.5, nt=90, p=10, r=180, ef=1, efv=1.0),
    'ivan_blink': dict(t=4, m=BLINKT, e=1.5, r=220, d=2, ef=1, efv=1.5),
    'ivan_meteoro': dict(t=4, m=STARF, e=2.5, r=380, d=8, ef=2, efv=1.2, cf=MTELE),
    'ivan_tiempo': dict(t=3, m=I('EmpyreanSigil'), e=1.8, nt=100, p=33, r=600, ef=2, efv=1.1),
    'fnx_bala': dict(t=1, m=FBALL, e=1.0, v=24, nt=50, r=55, d=1.6, fl='g', fx=I('Firaga_2')),
    'fnx_brasa': dict(t=3, m=FSTRK1, e=0.5, nt=60, p=10, r=120, d=0.4),
    'fnx_huevo': dict(t=4, m=I('FireNova2'), e=1.15, r=400, d=7, ef=3, efv=120),
    'fnx_picado': dict(t=4, m=I('FireNova2'), e=0.6, r=200, d=1.5),
    'fnx_picado2': dict(t=4, m=I('FireNova2'), e=1.3, r=450, d=8, ef=2, efv=1.0, cf=I('PhoenixDown_2')),
    'fnx_eclipse': dict(t=4, m=I('FireNova2'), e=1.45, r=500, d=6, cf=I('Firaga_2')),
    'inv_brasa': dict(t=3, m=FSTRK1, e=0.6, nt=75, p=10, r=130, d=0.5),
    'inv_chispa': dict(t=1, m=CHIM, e=0.8, v=26, nt=50, r=55, d=1.5, fl='g', fx=BOLT),
    'inv_fuego': dict(t=1, m=FBALL, e=1.0, v=24, nt=50, r=55, d=1.6, fl='g', fx=I('Firaga_2')),
    'inv_frio': dict(t=3, m='', nt=90, p=30, r=150, d=0.6, ef=6, efv=0.4, fx=FNOVA),
    'inv_meteoro': dict(t=4, m=I('FireNova2'), e=1.15, r=400, d=8, ef=2, efv=1.0, cf=RAINF),
    'inv_paso': dict(t=4, m=BLINKT, e=1.2, r=200, d=1.5, ef=1, efv=2.0),
    'sld_humo': dict(t=3, m=I('SldHumo'), e=1.2, nt=180, p=15, r=300, d=0.3, ef=1, efv=1.0),
    'sld_mortero': dict(t=1, m=I('SldMortero'), e=0.8, v=22, nt=45, r=60, d=2, x2=160, fl='gx', fx=I('SldExpSuelo')),
    'sld_bala': dict(t=1, m=I('SldBala'), e=1.0, v=34, nt=35, r=45, d=1.2, fl='g', fx=I('SldFogonazo')),
    'sld_hielo': dict(t=3, m=FARMOR, e=2.5, nt=90, p=10, r=180, ef=1, efv=1.0),
    'sld_mina': dict(t=3, m=I('SldMarca'), e=0.6, nt=600, r=90, x2=200, d=4, ef=2, efv=1.0, fl='m', fx=I('SldExpSuelo')),
    'sld_pega': dict(t=3, m=DDECAY, e=0.55, nt=150, p=15, r=260, d=0.3, ef=10, efv=0.6),
    'sld_bomba': dict(t=4, m=I('NuclearExplosion'), e=0.6, r=420, d=9, ef=2, efv=1.0),
    'lob_cepo': dict(t=3, m=ENST, e=1.0, nt=600, r=90, x2=160, d=3, ef=10, efv=2.0, fl='m', fx=I('LobHemorragia')),
    'lob_hielo': dict(t=3, m=FARMOR, e=2.0, nt=75, p=10, r=150, ef=1, efv=1.0),
    'lob_yugular': dict(t=4, m=I('LobExplosion'), e=1.5, r=300, d=8, ef=2, efv=1.0, cf=I('LobHemorragia')),
    'ytx_bala': dict(t=1, m=I('PingPenguinRockMageMissile'), e=1.0, v=24, nt=50, r=55, d=1.5, fl='g', fx=FNOVA),
    'ytx_panza': dict(t=4, m=FNOVA, e=2.5, r=380, d=8, ef=6, efv=1.5),
    'ytx_era': dict(t=3, m='', nt=150, p=15, r=650, ef=1, efv=1.0, fl='f'),
    'shi_alma': dict(t=1, m=SOV, e=1.0, v=24, nt=50, r=55, d=1.4, fl='g', fx=DCOILA),
    'shi_guadana': dict(t=4, m=I('ShiGarra'), e=2.0, r=380, d=8, ef=2, efv=1.2, cf=ANIMD),
    'shi_reloj': dict(t=4, m=I('ShiImpale'), e=1.5, r=400, d=10, cf=DCOILA),
}

# Poderes por personaje: 12 pares (normal, cargado) = (nombre, icono, descripción, datos).
POD = {}

POD['Ivan'] = [
    (('Niebla arcana', 'BTNCloudOfFog', 'Una niebla arcana 4,5 s a 300 del punto: 0,6 disparos cada 0,45 s y frena.',
      dict(t=3, m=FOG, e=0.9, nt=150, p=15, r=300, d=0.6, ef=1, efv=1.0)),
     ('Velo arcano', 'BTNInvisibility', '8 s translúcido con +10 de armadura; quien se acerca a 260 recibe 0,8 disparos cada 0,45 s y se frena.',
      dict(t=3, m=MSHIELD, nt=240, p=15, r=260, d=0.8, ef=1, efv=1.0, arm=10, fl='st'))),
    (('Lightning Avenger', 'BTNChainLightning', 'Un rayo al enemigo más cercano al punto que salta a 4 más: 3 disparos.',
      dict(t=13, lc=L_CADENA, n=4, r=80, d=3, fx=BOLT)),
     ('Muro de rayos', 'BTNPurge', 'Un muro de rayos de 640 de ancho avanza 900: 5 disparos y aturde 1 s a quien toca.',
      dict(t=7, lc=L_CADENA, m=FARSEER, e=1.5, ex=320, v=14, nt=65, r=60, d=5, ef=2, efv=1.0, fx=BOLT))),
    (('Esfera arcana', 'BTNOrbOfLightning', 'Una esfera que atraviesa 800: 2,5 disparos a cada enemigo.',
      dict(t=1, m=MFLARE, e=2.0, v=20, nt=40, r=90, d=2.5, fl='a')),
     ('Esfera gigante', 'BTNManaFlare', 'Una esfera enorme y lenta atraviesa 840 (6 disparos) y estalla al final a 350 (6 disparos).',
      dict(t=1, m=MFLARE, e=4.0, v=12, nt=70, r=200, d=6, x2=350, fl='ax', fx=ARCANE))),
    (('Disco de energía', 'BTNGlyph', 'Un disco que va 550 y vuelve a ti atravesando: 2 disparos a la ida y otros 2 a la vuelta.',
      dict(t=8, m=GLAIVE, e=1.8, v=25, nt=22, r=80, d=2)),
     ('Energy Shield', 'BTNManaShield', '9 s con 4 orbes girando a 150 (1 disparo cada 0,12 s) y +15 de armadura.',
      dict(t=9, m=MFLARE, e=1.2, n=4, ex=150, v=0.12, nt=300, r=80, p=4, d=1, arm=15))),
    (('Orbes guiados', 'BTNAdvancedEnergyTower', 'Tres orbes que buscan enemigos: 2 disparos cada uno.',
      dict(t=1, m=PROC, e=1.5, n=3, ex=0.35, v=22, nt=60, r=60, d=2, fl='g', fx=MFIMP)),
     ('Raising Heart sola', 'BTNStaffOfSanctuary', '10 s Raising Heart gira a tu lado y dispara un orbe guiado cada 0,45 s (1,5 disparos).',
      dict(t=6, m=SORC, e=2.0, z=120, nt=330, p=15, sig='ivan_bala', fl='o'))),
    (('Boreas', 'BTNFrostBolt', 'Cinco esquirlas de hielo en abanico que atraviesan: 1,5 disparos y congelan 1 s.',
      dict(t=1, m=FWYRM, e=0.9, n=5, ex=0.2, v=25, nt=30, r=60, d=1.5, ef=6, efv=1.0, fl='a')),
     ('Deslizarse sobre hielo', 'BTNFrostArmor', 'Te deslizas hasta 700: 4 disparos y congela 1,5 s; dejas hielo que frena 2,7 s.',
      dict(t=5, m=FNOVA, e=1.0, max=700, r=130, d=4, ef=6, efv=1.5, sig='ivan_hielo'))),
    (('Viento estelar', 'BTNCyclone', 'Una ráfaga que atraviesa 700: 2 disparos y empuja 120.',
      dict(t=1, m=TORNT, e=0.6, z=0, v=20, nt=35, r=120, d=2, ef=4, efv=120, fl='a')),
     ('Vórtice estelar', 'BTNStarfall', '4,5 s a 350 del punto: atrae a los enemigos y cae una estrella cada 0,3 s (1 disparo a 120).',
      dict(t=3, m=TORN, e=1.2, nt=150, p=10, r=350, d=1, x2=120, tira=6, fl='l', fx=STARF))),
    (('Parpadeo', 'BTNBlink', 'Apareces hasta 600 más allá: 2 disparos en el camino y 2 a 220 al llegar, que frenan.',
      dict(t=5, m=BLINKC, e=1.0, max=600, r=100, d=2, cf=BLINKC, sig='ivan_blink')),
     ('Caída como meteoro', 'BTNStarfall', 'Saltas hasta 700 y caes como meteoro: 8 disparos a 380 y aturde 1,2 s.',
      dict(t=5, m=MFLARE, e=1.5, max=700, r=110, d=2, sig='ivan_meteoro'))),
    (('Disco lunar', 'BTNMoonArmor', 'Un disco que rebota en 5 enemigos: 2,5 disparos a cada uno.',
      dict(t=10, m=GLAIVE, e=1.5, n=5, v=25, nt=60, r=70, d=2.5, fx=MFIMP)),
     ('Círculos que atan', 'BTNSpellSteal', 'Cinco círculos caen cerca del punto: 2 disparos a 150 y atan 2 s.',
      dict(t=2, m=MFLARE, e=1.2, n=5, ex=250, p=3, v=30, z=250, r=150, d=2, ef=2, efv=2.0, fx=MTELE))),
    (('Fénix familiar', 'BTNMarkOfFire', '10 s un fénix pequeño te sigue y lanza una bola de fuego guiada cada 0,6 s (1,6 disparos).',
      dict(t=6, m=PHX, e=1.5, z=150, nt=330, p=20, sig='fnx_bala')),
     ('Círculo sanador', 'BTNHeal', '6 s a tu alrededor (400): curan un 2 % cada 0,45 s a los héroes y frenan a los enemigos (0,5 disparos).',
      dict(t=3, m=I('RhCirculo'), e=1.0, nt=200, p=15, r=400, d=0.5, ef=1, efv=1.0, cura=0.02, fl='h'))),
    (('Singularidad', 'BTNDarkPortal', '3,6 s a 300 del punto: atrae a los enemigos al centro (0,8 disparos cada 0,3 s).',
      dict(t=3, m=I('EmpyreanSigil'), e=0.9, nt=120, p=10, r=300, d=0.8, tira=8)),
     ('Detención del tiempo', 'BTNStasisTrap', 'Todo a 600 se para: 2 disparos y aturde 3 s, y el tiempo sigue parado 3 s más.',
      dict(t=4, m=MTELE, e=3.0, r=600, d=2, ef=2, efv=3.0, sig='ivan_tiempo'))),
    (('Haz divino', 'BTNHolyBolt', 'Un haz en línea de 900: 4 disparos a quien toca.',
      dict(t=12, m=HOLY, e=1.0, lc=L_CURA, ex=900, r=90, d=4)),
     ("Twilight's Eve", 'BTNStarfall', '4,8 s a 450 del punto: cae una estrella cada 0,12 s sobre los enemigos (2 disparos a 150).',
      dict(t=3, m=I('EmpyreanSigil'), e=1.4, nt=160, p=4, r=450, d=2, x2=150, fl='l', fx=STARF))),
]

POD['Fénix'] = [
    (('Brasas', 'BTNFire', 'Brasas 4,5 s a 250 del punto: 0,5 disparos cada 0,3 s.',
      dict(t=3, m=FSTRK1, e=1.0, nt=150, p=10, r=250, d=0.5)),
     ('Manto de humo ardiente', 'BTNCloudOfFog', '8 s translúcido con +8 de armadura; quien se acerca a 250 recibe 0,6 disparos cada 0,3 s.',
      dict(t=3, m=FOG, e=0.8, nt=240, p=10, r=250, d=0.6, arm=8, fl='st'))),
    (('Chispa solar', 'BTNFlare', 'Un rayo de fuego al enemigo más cercano al punto que salta a 3 más: 3 disparos.',
      dict(t=13, lc=L_MUERTE, n=3, r=80, d=3, fx=I('FireRayTarget'))),
     ('Muro de llamas', 'BTNWallOfFire', 'Un muro de llamas de 600 de ancho avanza 840: 4 disparos a quien toca.',
      dict(t=7, m=FSTRK1, e=0.7, ex=300, v=14, nt=60, r=70, d=4))),
    (('Bola de sol', 'BTNOrbOfFire', 'Una bola de sol que atraviesa 800: 2,5 disparos.',
      dict(t=1, m=I('OrbFireX'), e=1.0, v=20, nt=40, r=90, d=2.5, fl='a')),
     ('Sol rodante', 'BTNSearingArrows', 'Un sol enorme rueda 1000 (5 disparos), deja brasas y estalla al final a 350 (2,5 disparos).',
      dict(t=11, m=I('OrbFireX'), e=3.0, z=40, v=12, nt=85, r=180, d=5, x2=350, sig='fnx_brasa', fx=I('FireNova2')))),
    (('Disco de fuego', 'BTNFireBolt', 'Un disco de fuego que va 550 y vuelve: 2 disparos a la ida y 2 a la vuelta.',
      dict(t=8, m=RDRAG, e=1.5, v=25, nt=22, r=80, d=2)),
     ('Huevo que absorbe', 'BTNPhoenixEgg', '3 s un huevo a 350 del punto atrae a los enemigos (0,4 disparos cada 0,3 s) y estalla: 7 disparos a 400.',
      dict(t=3, m=I('PhoenixDown_2'), e=2.0, nt=100, p=10, r=350, d=0.4, tira=7, sig='fnx_huevo'))),
    (('Polluelos', 'BTNMarkOfFire', 'Tres polluelos de fuego que buscan enemigos: 2 disparos cada uno.',
      dict(t=1, m=PHX, e=0.8, n=3, ex=0.4, v=20, nt=60, r=60, d=2, fl='g', fx=I('Firaga_2'))),
     ('Polluelo guardián', 'BTNPhoenixEgg', '10 s un polluelo gira a tu lado y lanza una bola guiada cada 0,36 s (1,6 disparos).',
      dict(t=6, m=PHX, e=1.6, z=120, nt=330, p=12, sig='fnx_bala', fl='o'))),
    (('Llama azul', 'BTNFrostBolt', 'Tres llamas azules en abanico que atraviesan: 1,5 disparos y congelan 1 s.',
      dict(t=1, m=ZIGF, e=1.5, n=3, ex=0.25, v=24, nt=32, r=60, d=1.5, ef=6, efv=1.0, fl='a')),
     ('Cometa azul', 'BTNFreezingBreath', 'Un cometa azul cruza 1000: 5 disparos y congela 1,5 s; estalla al final a 300.',
      dict(t=11, m=FWYRM, e=2.5, v=30, nt=35, r=130, d=5, ef=6, efv=1.5, x2=300, fx=FNOVA))),
    (('Corriente térmica', 'BTNBreathOfFire', 'Una corriente de aire caliente atraviesa 660: 2 disparos y empuja 140.',
      dict(t=1, m=BFIRE, e=1.5, v=22, nt=30, r=130, d=2, ef=4, efv=140, fl='a')),
     ('Columna de fuego', 'BTNWallOfFire', '3,6 s una columna a 220 del punto: 1 disparo cada 0,24 s y levanta a los enemigos.',
      dict(t=3, m=FSTRK1, e=1.4, nt=120, p=8, r=220, d=1, ef=5, efv=60))),
    (('Icarus', 'BTNMarkOfFire', 'Te lanzas hasta 600 envuelto en fuego: 3 disparos en el camino y 1,5 a 200 al llegar.',
      dict(t=5, m=LBFIRE, e=0.8, max=600, r=120, d=3, sig='fnx_picado')),
     ('Picado en área', 'BTNMarkOfFire', 'Picado hasta 700: 3 disparos en el camino y 8 a 450 al caer, que aturden 1 s.',
      dict(t=5, m=LBFIRE, e=1.0, max=700, r=120, d=3, sig='fnx_picado2'))),
    (('Ala de fuego', 'BTNFireRocks', 'Cinco plumas de fuego en abanico que atraviesan: 1,4 disparos cada una.',
      dict(t=1, m=FBALL, e=1.0, n=5, ex=0.15, v=24, nt=28, r=70, d=1.4, fl='a')),
     ('Plumas que clavan', 'BTNImmolationOn', 'Siete plumas caen cerca del punto: 2 disparos a 120, aturden 0,8 s y dejan brasas.',
      dict(t=2, m=PHX, e=0.6, n=7, ex=300, p=3, v=30, z=300, r=120, d=2, ef=2, efv=0.8, sig='fnx_brasa', fx=I('FireRayTarget')))),
    (('Fénix menor', 'BTNMarkOfFire', '10 s un fénix te sigue y lanza una bola guiada cada 0,54 s (1,6 disparos).',
      dict(t=6, m=PHX, e=1.8, z=150, nt=330, p=18, sig='fnx_bala')),
     ('Renacer', 'BTNResurrection', '4,5 s a tu alrededor (450): curan un 3 % cada 0,45 s a los héroes y queman a los enemigos (1 disparo).',
      dict(t=3, m=I('PhoenixDown_2'), e=2.0, nt=150, p=15, r=450, d=1, cura=0.03, cf=RESU, fl='h'))),
    (('Sol que atrae', 'BTNOrbOfFire', '3,6 s un sol a 320 del punto atrae a los enemigos: 0,8 disparos cada 0,3 s.',
      dict(t=3, m=I('OrbFireX'), e=2.0, z=120, nt=120, p=10, r=320, d=0.8, tira=7)),
     ('Eclipse', 'BTNStarfall', '5,4 s a 500 del punto: un rayo de sol cada 0,15 s (2 disparos a 150) y al final estalla: 6 disparos.',
      dict(t=3, m=I('Warmth'), e=2.5, nt=180, p=5, r=500, d=2, x2=150, ef=1, efv=1.0, sig='fnx_eclipse', fl='l', fx=I('FireRayTarget')))),
    (('Rayo solar', 'BTNSearingArrows', 'Un rayo de sol en línea de 950: 4 disparos.',
      dict(t=12, m=I('FireRayTarget'), e=1.0, lc=L_MUERTE, ex=950, r=90, d=4)),
     ('Lluvia de meteoros', 'BTNFireRocks', 'Ocho meteoros caen cerca del punto, uno cada 0,12 s: 3 disparos a 180 cada uno.',
      dict(t=2, m=DEMOF, e=1.5, n=8, ex=350, p=4, v=30, z=500, r=180, d=3, fx=I('Firaga_2')))),
]

POD['Invoker'] = [
    (('Campo de brasas', 'BTNFire', 'Brasas 4,5 s a 250 del punto: 0,6 disparos cada 0,3 s.',
      dict(t=3, m=FSTRK1, e=1.0, nt=150, p=10, r=250, d=0.6)),
     ('Ghost Walk', 'BTNInvisibility', '8 s translúcido: los enemigos a 300 van frenados.',
      dict(t=3, m='', nt=240, p=15, r=300, fl='stf'))),
    (('Pulso eléctrico', 'BTNPurge', 'Un pulso a tu alrededor (300): 2,5 disparos y aturde 0,5 s.',
      dict(t=4, m=BOLT, e=2.0, r=300, d=2.5, ef=2, efv=0.5)),
     ('Muro de rayos', 'BTNChainLightning', 'Un muro de rayos de 600 de ancho avanza 900: 4 disparos y aturde 1 s.',
      dict(t=7, lc=L_CADENA, m=FARSEER, e=1.5, ex=300, v=14, nt=65, r=60, d=4, ef=2, efv=1.0, fx=BOLT))),
    (('Orbes errantes', 'BTNOrbOfLightning', 'Tres orbes en abanico que estallan al chocar o al acabar: 2 disparos a 150.',
      dict(t=1, m=PROC, e=1.4, n=3, ex=0.3, v=16, nt=45, r=60, d=2, x2=150, fl='x', fx=MFIMP)),
     ('Chaos Meteor', 'BTNFireRocks', 'Un meteoro rueda 900 (4 disparos), deja brasas y estalla al final a 300 (2 disparos).',
      dict(t=11, m=RDRAG, e=3.0, z=40, v=10, nt=90, r=170, d=4, x2=300, sig='inv_brasa', cf=RAINF, fx=I('FireNova2')))),
    (('Escudo de orbes', 'BTNOrbOfLightning', '4,5 s tres orbes giran a 130: 1,2 disparos cada 0,12 s.',
      dict(t=9, m=PROC, e=1.2, n=3, ex=130, v=0.15, nt=150, r=70, p=4, d=1.2)),
     ('Orbes protectores', 'BTNLightningShield', '9 s seis orbes giran a 170 (1,2 disparos), +15 de armadura y frenan a quien se acerca.',
      dict(t=9, m=PROC, e=1.3, n=6, ex=170, v=0.12, nt=300, r=70, p=4, d=1.2, arm=15, fl='f'))),
    (('Chispas buscadoras', 'BTNOrbOfLightning', 'Cuatro chispas que buscan enemigos: 1,6 disparos cada una.',
      dict(t=1, m=CHIM, e=0.9, n=4, ex=0.3, v=22, nt=60, r=50, d=1.6, fl='g', fx=BOLT)),
     ('Orbe guardián', 'BTNOrbOfLightning', '10 s un orbe gira a tu lado y lanza una chispa guiada cada 0,3 s (1,5 disparos).',
      dict(t=6, m=CHIM, e=2.0, z=120, nt=330, p=10, sig='inv_chispa', fl='o'))),
    (('Cold Snap', 'BTNFrost', 'Congela al enemigo más cercano al punto: 3 disparos a 120 y lo vuelve a congelar 3 s.',
      dict(t=13, n=0, r=120, d=3, ef=6, efv=1.5, fx=FNOVA, sig='inv_frio')),
     ('Ola de hielo', 'BTNFreezingBreath', 'Una ola de hielo atraviesa 800: 4 disparos y congela 1,5 s.',
      dict(t=1, m=FBREATH, e=2.0, v=18, nt=45, r=180, d=4, ef=6, efv=1.5, fl='a'))),
    (('Tornado', 'BTNTornado', 'Un tornado atraviesa 800: 2,5 disparos y levanta a los enemigos.',
      dict(t=1, m=TORN, e=0.5, z=0, v=18, nt=45, r=110, d=2.5, ef=5, efv=120, fl='a')),
     ('Tornado gigante', 'BTNCyclone', 'Un tornado gigante avanza 960: 5 disparos y levanta muy alto.',
      dict(t=11, m=TORN, e=1.2, z=0, v=8, nt=120, r=200, d=5, ef=5, efv=200))),
    (('Paso alterado', 'BTNBlink', 'Apareces hasta 650 más allá: 2 disparos en el camino y 1,5 a 200 al llegar, que frenan.',
      dict(t=5, m=BLINKC, e=1.0, max=650, r=100, d=2, cf=BLINKC, sig='inv_paso')),
     ('Caer como meteoro', 'BTNFireRocks', 'Saltas hasta 700 y caes como meteoro: 8 disparos a 400 y aturde 1 s.',
      dict(t=5, m=LBFIRE, e=0.8, max=700, r=110, d=2, sig='inv_meteoro'))),
    (('Hoja de viento', 'BTNWhirlwind', 'Una hoja de viento que va 570 y vuelve: 2 disparos y aparta a un lado.',
      dict(t=8, m=WARDEN, e=1.5, v=26, nt=22, r=80, d=2, ef=8, efv=100)),
     ('Anillo de hielo', 'BTNFrostArmor', 'Diez esquirlas salen en anillo y atraviesan 750: 3 disparos y congelan 1,5 s.',
      dict(t=1, m=FWYRM, e=1.0, n=10, v=10, nt=25, r=70, d=3, ef=6, efv=1.5, fl='ar'))),
    (('Forge Spirit', 'BTNFire', '10 s un espíritu de fuego te sigue y lanza una bola guiada cada 0,45 s (1,6 disparos).',
      dict(t=6, m=I('FireSpirit_2'), e=1.5, z=80, nt=330, p=15, sig='inv_fuego')),
     ('Círculo que cura', 'BTNRegenerationAura', '6 s a tu alrededor (400): curan un 2 % cada 0,45 s a los héroes.',
      dict(t=3, m=OBSID, e=2.0, nt=200, p=15, r=400, cura=0.02, fl='h'))),
    (('Vórtice', 'BTNCyclone', '3,6 s a 320 del punto: atrae a los enemigos (0,8 disparos cada 0,3 s).',
      dict(t=3, m=CYCL, e=2.0, nt=120, p=10, r=320, d=0.8, tira=7)),
     ('Tiempo helado', 'BTNFrost', 'Todo a 600 se congela: 3 disparos y congela 3 s.',
      dict(t=4, m=FNOVA, e=3.0, r=600, d=3, ef=6, efv=3.0, cf=FNOVA))),
    (('Sun Strike en línea', 'BTNWallOfFire', 'Fuego del cielo en línea de 900: 4 disparos.',
      dict(t=12, m=I('FireRayTarget'), e=1.0, ex=900, r=100, d=4)),
     ('Cataclismo', 'BTNWallOfFire', '4,5 s a 550 del punto: cae fuego del cielo cada 0,09 s sobre los enemigos (3 disparos a 160).',
      dict(t=3, m='', nt=150, p=3, r=550, d=3, x2=160, fl='l', fx=FSTRKT))),
]

POD['Soldado'] = [
    (('Mancha de aceite', 'BTNSlow', 'Aceite 5,4 s a 250 del punto: frena y hace 0,2 disparos cada 0,3 s.',
      dict(t=3, m=DDECAY, e=0.6, nt=180, p=10, r=250, d=0.2, ef=1, efv=1.0)),
     ('Granada de humo', 'BTNCloudOfFog', 'Una granada de humo al punto: 2 disparos a 150 y humo 5,4 s a 300 que frena.',
      dict(t=2, m=I('SldNade'), e=1.0, v=30, z=250, r=150, d=2, sig='sld_humo'))),
    (('Taser', 'BTNPurge', 'Una descarga al enemigo más cercano al punto que salta a 2 más: 3 disparos y aturde 1 s.',
      dict(t=13, lc=L_CADENA2, n=2, r=70, d=3, ef=2, efv=1.0, fx=BOLT)),
     ('Alambrada eléctrica', 'BTNChainLightning', 'Una alambrada de 600 de ancho avanza 900: 4 disparos y atrapa 1,5 s.',
      dict(t=7, lc=L_CADENA2, m=I('SldMarca'), e=0.6, ex=300, v=14, nt=65, r=60, d=4, ef=10, efv=1.5, fx=BOLT))),
    (('Granadas saltarinas', 'BTNStrongDrink', 'Tres granadas caen cerca del punto, una tras otra: 3 disparos a 200.',
      dict(t=2, m=I('SldNade'), e=1.0, n=3, ex=200, p=6, v=30, z=250, r=200, d=3, fx=I('SldExpSuelo'))),
     ('Tanque de juguete', 'BTNHumanArtilleryUpOne', 'Un tanque de juguete embiste 1000: 5 disparos y aparta; al final dispara a 300 (2,5 disparos).',
      dict(t=11, u='hmtt', e=0.6, v=12, nt=85, r=150, d=5, ef=3, efv=100, x2=300, fx=I('SldExpSuelo'), fl='n'))),
    (('Escudo lanzado', 'BTNDefend', 'Un escudo que rebota en 4 enemigos: 2,5 disparos y aturde 0,5 s.',
      dict(t=10, m=GLAIVE, e=1.6, n=4, v=25, nt=60, r=70, d=2.5, ef=2, efv=0.5)),
     ('Trinchera', 'BTNHumanArmorUpOne', '9 s con +20 de armadura y los enemigos a 220 frenados.',
      dict(t=3, m='', nt=270, p=15, r=220, arm=20, fl='sf'))),
    (('Cohetes buscadores', 'BTNFlare', 'Tres cohetes que buscan enemigos y estallan: 2 disparos a 150.',
      dict(t=1, m=I('SldCohete'), e=1.0, n=3, ex=0.4, v=24, nt=60, r=50, d=2, x2=150, fl='gx', fx=I('SldExpAire'))),
     ('Dron', 'BTNFlyingMachine', '10 s un dron gira a tu lado y dispara una bala guiada cada 0,36 s (1,2 disparos).',
      dict(t=6, u='hgyr', e=0.6, nt=330, p=12, sig='sld_bala', fl='on'))),
    (('Nitrógeno', 'BTNFrostBolt', 'Tres chorros de nitrógeno en abanico que atraviesan: 1,5 disparos y congelan 1 s.',
      dict(t=1, m=FBREATH, e=1.0, n=3, ex=0.25, v=22, nt=30, r=70, d=1.5, ef=6, efv=1.0, fl='a')),
     ('Moto de nieve', 'BTNFrostArmor', 'Cruzas hasta 700 sobre hielo: 4 disparos y congela 1,5 s; dejas hielo que frena.',
      dict(t=5, m=FNOVA, e=1.0, max=700, r=130, d=4, ef=6, efv=1.5, sig='sld_hielo'))),
    (('Ventilador', 'BTNCyclone', 'Una ráfaga atraviesa 660: 1,5 disparos y empuja 160.',
      dict(t=1, m=TORNT, e=0.5, z=0, v=22, nt=30, r=120, d=1.5, ef=4, efv=160, fl='a')),
     ('Remolino de hélices', 'BTNGyrocopter', '7 s cuatro hélices giran a 160: 1,2 disparos cada 0,09 s.',
      dict(t=9, m=GYRO, e=1.2, n=4, ex=160, v=0.25, nt=240, r=80, p=3, d=1.2))),
    (('Placaje', 'BTNHumanMissileUpOne', 'Cargas hasta 500: 3 disparos y apartas 120 a los del camino.',
      dict(t=5, m=I('SldEstela'), e=1.0, max=500, r=120, d=3, ef=3, efv=120)),
     ('Paracaídas con bomba', 'BTNGoblinZeppelin', 'Una bomba cae del cielo en el punto: 9 disparos a 420 y aturde 1 s.',
      dict(t=2, m=MORTAR, e=2.0, v=22, z=700, r=60, d=0, sig='sld_bomba', cf=I('SldMarca')))),
    (('Disco de lata', 'BTNThoriumMelee', 'Un disco de lata que va 550 y vuelve: 2 disparos a la ida y 2 a la vuelta.',
      dict(t=8, m=AXE, e=1.5, v=25, nt=22, r=80, d=2)),
     ('Minas pegajosas', 'BTNGoblinLandMine', 'Cinco minas caen cerca del punto; estallan cuando alguien pisa: 4 disparos a 200 y aturden 1 s.',
      dict(t=2, m=I('SldNade'), e=0.8, n=5, ex=300, p=3, v=30, z=250, r=60, d=0, sig='sld_mina'))),
    (('Torreta', 'BTNHumanWatchTower', 'Una torreta 6 s en el punto dispara a enemigos a 600: 1,5 disparos cada 0,36 s.',
      dict(t=3, m=I('SldTorreta'), e=1.0, nt=200, p=12, r=600, d=1.5, x2=80, fl='l', fx=I('SldExpAire'))),
     ('Puesto médico', 'BTNHealingSalve', '8 s a tu alrededor (400): curan un 2,5 % cada 0,45 s a los héroes.',
      dict(t=3, m=OBSID, e=2.0, nt=240, p=15, r=400, cura=0.025, fl='h'))),
    (('Imán', 'BTNMagicVault', '3,6 s un imán a 330 del punto atrae a los enemigos (0,5 disparos cada 0,3 s).',
      dict(t=3, m=I('SldMarca'), e=1.2, nt=120, p=10, r=330, d=0.5, tira=8)),
     ('Granada de pegamento', 'BTNSlow', 'Una granada de pegamento: 2 disparos a 200 y pegamento 4,5 s a 260 que atrapa.',
      dict(t=2, m=I('SldNade'), e=1.0, v=30, z=250, r=200, d=2, sig='sld_pega', fx=I('SldExpSuelo')))),
    (('Láser', 'BTNHumanMissileUpTwo', 'Un láser en línea de 1000: 4,5 disparos.',
      dict(t=12, m=I('SldDestello'), e=1.0, lc=L_MUERTE, ex=1000, r=70, d=4.5)),
     ('Bombardeo aéreo', 'BTNFlare', '4,5 s a 450 del punto: cae una bomba cada 0,12 s sobre los enemigos (3 disparos a 160).',
      dict(t=3, m='', nt=150, p=4, r=450, d=3, x2=160, cf=I('SldMarca'), fl='l', fx=I('SldExpSuelo')))),
]

POD['Lob'] = [
    (('Huellas sangrantes', 'BTNCriticalStrike', '6 s quien se acerca a 150 sangra: 0,6 disparos cada 0,3 s y se frena.',
      dict(t=3, m='', nt=180, p=10, r=150, d=0.6, ef=1, efv=0.6, fl='s', fx=I('LobHemorragia'))),
     ('Acecho', 'BTNAmbush', '8 s translúcido con +10 de armadura; quien se acerca a 200 recibe 1 disparo cada 0,45 s.',
      dict(t=3, m='', nt=240, p=15, r=200, d=1, arm=10, fl='st', fx=I('LobGota')))),
    (('Mordida en cadena', 'BTNSpiritWolf', 'Muerdes al enemigo más cercano al punto y saltas a 3 más: 3 disparos.',
      dict(t=13, lc=L_DRENA, n=3, r=80, d=3, fx=I('LobHemorragia'))),
     ('Manada en fila', 'BTNDireWolf', 'Seis lobos lado a lado cruzan 800 atravesando: 3 disparos y empujan.',
      dict(t=1, m=I('LobLobo'), e=0.8, z=0, n=6, ex=70, v=20, nt=40, r=80, d=3, ef=4, efv=60, fl='ac'))),
    (('Garra saltarina', 'BTNClawsOfAttack', 'Tres zarpazos caen cerca del punto, uno tras otro: 2,5 disparos a 150.',
      dict(t=2, m=I('LobGarra'), e=1.0, n=3, ex=200, p=5, v=30, z=200, r=150, d=2.5, fx=I('LobExplosion'))),
     ('Remolino de garras', 'BTNWhirlwind', '6 s cuatro garras giran a 150: 1,2 disparos cada 0,09 s.',
      dict(t=9, m=I('LobGarra'), e=1.0, n=4, ex=150, v=0.3, nt=200, r=80, p=3, d=1.2))),
    (('Zarpazo-disco', 'BTNClawsOfAttack', 'Un zarpazo que va 550 y vuelve: 2 disparos a la ida y 2 a la vuelta.',
      dict(t=8, m=I('LobMisil'), e=1.2, v=25, nt=22, r=80, d=2)),
     ('Pelaje de hierro', 'BTNNaturesBlessing', '9 s con +25 de armadura; quien se acerca a 220 recibe 0,8 disparos y sale apartado.',
      dict(t=3, m=BARK, nt=270, p=15, r=220, d=0.8, ef=3, efv=60, arm=25, fl='s'))),
    (('Lobos rastreadores', 'BTNSpiritWolf', 'Tres lobos que buscan enemigos: 2 disparos cada uno.',
      dict(t=1, m=I('LobLobo'), e=0.6, z=0, n=3, ex=0.4, v=20, nt=60, r=60, d=2, fl='g', fx=I('LobHemorragia'))),
     ('Lobo alfa', 'BTNDireWolf', '12 s un lobo alfa caza al enemigo más cercano: 2,5 disparos a 160 cada 0,6 s.',
      dict(t=6, u='osw2', e=1.3, nt=360, p=20, r=160, d=2.5, fl='kn', fx=I('LobHemorragia')))),
    (('Aliento invernal', 'BTNFrostBolt', 'Tres soplos helados en abanico que atraviesan: 1,5 disparos y congelan 1 s.',
      dict(t=1, m=COLDA, e=1.5, n=3, ex=0.25, v=24, nt=30, r=60, d=1.5, ef=6, efv=1.0, fl='a')),
     ('Lobo de hielo', 'BTNFrostWyrm', 'Un lobo de hielo embiste 1000: 4 disparos y congela 1 s; deja hielo que frena.',
      dict(t=11, u='osw2', e=1.2, v=26, nt=40, r=140, d=4, ef=6, efv=1.0, x2=250, sig='lob_hielo', fx=FNOVA))),
    (('Aullido', 'BTNHowlOfTerror', 'Un aullido a 450: 1,5 disparos y aparta 140.',
      dict(t=4, m=HOWL, e=1.0, r=450, d=1.5, ef=3, efv=140)),
     ('Ciclón de aullidos', 'BTNCyclone', '4,5 s a 350 del punto atrae a los enemigos: 1 disparo cada 0,3 s.',
      dict(t=3, m=CYCL, e=2.0, nt=150, p=10, r=350, d=1, tira=6, fx=I('LobHemorragia')))),
    (('Embestida', 'BTNSpiritWolf', 'Cargas hasta 550: 3 disparos y apartas 100 a los del camino.',
      dict(t=5, m=I('LobGota'), e=1.0, max=550, r=120, d=3, ef=3, efv=100)),
     ('Salto a la yugular', 'BTNCriticalStrike', 'Saltas hasta 650: 8 disparos a 300 al caer y aturde 1 s.',
      dict(t=5, m=I('LobGota'), e=1.0, max=650, r=110, d=2, sig='lob_yugular'))),
    (('Garra en media luna', 'BTNClawsOfAttack', 'Un zarpazo ancho atraviesa 500: 2,5 disparos y aparta a un lado.',
      dict(t=1, m=I('LobGarra'), e=2.0, v=20, nt=25, r=150, d=2.5, ef=8, efv=90, fl='a')),
     ('Cepos', 'BTNEnsnare', 'Cinco cepos caen cerca del punto; atrapan 2 s a quien los pisa (3 disparos a 160).',
      dict(t=2, m=ENSM, e=1.2, n=5, ex=300, p=3, v=30, z=200, r=60, d=0, sig='lob_cepo'))),
    (('Lobo', 'BTNSpiritWolf', '10 s un lobo caza al enemigo más cercano: 2 disparos a 150 cada 0,6 s.',
      dict(t=6, u='osw2', e=0.9, nt=330, p=20, r=150, d=2, fl='kn')),
     ('Guarida', 'BTNDireWolf', '10 s tres lobos cazan a los enemigos cercanos: 2,5 disparos a 150 cada 0,6 s.',
      dict(t=6, u='osw2', e=1.0, n=3, nt=330, p=20, r=150, d=2.5, fl='kn'))),
    (('Cerco', 'BTNHowlOfTerror', '3,6 s a 300 del punto atrae a los enemigos: 0,6 disparos cada 0,3 s.',
      dict(t=3, m=I('LobSuelo'), e=1.0, nt=120, p=10, r=300, d=0.6, tira=6)),
     ('Luna llena', 'BTNMoonArmor', '9 s con +15 de armadura: un zarpazo cada 0,18 s a enemigos a 300 (2 disparos) y te curas un 0,3 % cada vez.',
      dict(t=3, m=I('LobSuelo'), e=1.0, nt=270, p=6, r=300, d=2, x2=120, arm=15, cura=0.003, fl='sl', fx=I('LobGarra')))),
    (('Zarpazo en línea', 'BTNClawsOfAttack', 'Un zarpazo en línea de 800: 4 disparos.',
      dict(t=12, m=I('LobHemorragia'), e=1.0, ex=800, r=100, d=4)),
     ('Cacería', 'BTNSpiritWolf', 'Doce lobos salen en anillo a tu alrededor y atraviesan 800: 3 disparos y empujan.',
      dict(t=1, m=I('LobLobo'), e=0.8, z=0, n=12, v=20, nt=40, r=80, d=3, ef=4, efv=80, fl='ar'))),
]

POD['Yetix'] = [
    (('Charco helado', 'BTNFrost', 'Hielo 5,4 s a 250 del punto: frena y hace 0,3 disparos cada 0,3 s.',
      dict(t=3, m=I('YtxSenda'), e=1.0, nt=180, p=10, r=250, d=0.3, ef=1, efv=1.0)),
     ('Bajo la nieve', 'BTNFrostArmor', '8 s translúcido: los enemigos a 260 van frenados y reciben 0,6 disparos cada 0,45 s.',
      dict(t=3, m=FARMOR, nt=240, p=15, r=260, d=0.6, fl='stf'))),
    (('Aurora', 'BTNSpiritLink', 'Una luz de aurora al enemigo más cercano al punto que salta a 3 más: 3 disparos y congela 0,5 s.',
      dict(t=13, lc=L_CURA2, n=3, r=80, d=3, ef=6, efv=0.5, fx=FNOVA)),
     ('Cortina de aurora', 'BTNSpiritLink', 'Una cortina de aurora de 640 de ancho avanza 840: 4 disparos y congela 1 s.',
      dict(t=7, lc=L_CURA2, m=FARMOR, e=1.0, ex=320, v=12, nt=70, r=60, d=4, ef=6, efv=1.0, fx=FNOVA))),
    (('Pingüino rebotador', 'BTNPenguin', 'Un pingüino que rebota en 5 enemigos: 2,5 disparos a cada uno.',
      dict(t=10, m=I('YtxPinguino'), e=1.0, z=0, n=5, v=24, nt=60, r=70, d=2.5, fx=FNOVA)),
     ('Bola de nieve gigante', 'BTNFrostBolt', 'Una bola de nieve gigante rueda 1000: 5 disparos y congela 1 s; estalla al final a 320.',
      dict(t=11, m=FWYRM, e=3.5, z=50, v=11, nt=90, r=170, d=5, ef=6, efv=1.0, x2=320, fx=FNOVA))),
    (('Cubo rodante', 'BTNIceShard', 'Un cubo de hielo que va 550 y vuelve: 2 disparos a la ida y 2 a la vuelta, y frena.',
      dict(t=8, m=I('YtxHielo'), e=1.0, v=25, nt=22, r=80, d=2, ef=1, efv=1.5)),
     ('Coraza de hielo', 'BTNFrostArmor', '9 s con +25 de armadura; quien se acerca a 220 recibe 0,5 disparos y se congela 0,6 s.',
      dict(t=3, m=FARMOR, nt=270, p=15, r=220, d=0.5, ef=6, efv=0.6, arm=25, fl='s'))),
    (('Pingüinos que se deslizan', 'BTNPenguin', 'Tres pingüinos que buscan enemigos: 2 disparos cada uno.',
      dict(t=1, m=I('PingFlyingPenguinMissile'), e=1.0, n=3, ex=0.4, v=20, nt=60, r=60, d=2, fl='g', fx=FNOVA)),
     ('Yetix volador', 'BTNPenguin', '10 s un pingüino volador gira a tu lado y lanza una piedra guiada cada 0,36 s (1,5 disparos).',
      dict(t=6, m=I('PingFlyingPenguin'), e=1.0, z=150, nt=330, p=12, sig='ytx_bala', fl='o'))),
    (('Escarcha', 'BTNFrostBolt', 'Cinco esquirlas en abanico que atraviesan: 1,4 disparos y congelan 0,8 s.',
      dict(t=1, m=ZIGF, e=1.2, n=5, ex=0.18, v=24, nt=30, r=60, d=1.4, ef=6, efv=0.8, fl='a')),
     ('Pingüino gigante', 'BTNPenguin', 'Un pingüino gigante se desliza 1000: 5 disparos y aparta 120; estalla al final a 250.',
      dict(t=11, u='npng', e=3.0, v=22, nt=45, r=150, d=5, ef=3, efv=120, x2=250, fx=FNOVA, fl='n'))),
    (('Ventisca', 'BTNBlizzard', 'Una ventisca atraviesa 660: 1,5 disparos, empuja 120 y frena.',
      dict(t=1, m=FBREATH, e=1.5, v=22, nt=30, r=130, d=1.5, ef=4, efv=120, ef2=1, efv2=1.0, fl='a')),
     ('Remolino', 'BTNCyclone', '4,5 s a 340 del punto: atrae a los enemigos (1 disparo cada 0,3 s) y los congela un poco.',
      dict(t=3, m=CYCL, e=2.0, nt=150, p=10, r=340, d=1, ef=6, efv=0.3, tira=6))),
    (('Barriga deslizante', 'BTNPenguin', 'Te deslizas sobre la barriga hasta 600: 3 disparos y apartas 100.',
      dict(t=5, m=I('YtxSenda'), e=0.8, max=600, r=120, d=3, ef=3, efv=100)),
     ('Panzazo', 'BTNFrostArmor', 'Saltas hasta 650 y caes de panza: 8 disparos a 380 y congela 1,5 s.',
      dict(t=5, m=I('YtxSenda'), e=0.8, max=650, r=110, d=2, sig='ytx_panza'))),
    (('Disco de hielo', 'BTNIceShard', 'Un disco de hielo atraviesa 770: 2,5 disparos y frena.',
      dict(t=1, m=I('YtxHielo'), e=0.8, v=24, nt=32, r=90, d=2.5, ef=1, efv=1.5, fl='a')),
     ('Muro de picos', 'BTNFrostArmor', 'Picos de hielo salen en línea de 800: 5 disparos y levantan.',
      dict(t=12, m=I('YtxHielo'), e=0.9, ex=800, r=110, d=5, ef=5, efv=100))),
    (('Pingüino guardián', 'BTNPenguin', '10 s un pingüino grande caza al enemigo más cercano: 2 disparos a 150 cada 0,6 s.',
      dict(t=6, u='npng', e=2.0, nt=330, p=20, r=150, d=2, fl='kn', fx=FNOVA)),
     ('Iglú', 'BTNIceCrownObelisk', '8 s a tu alrededor (350): curan un 2 % cada 0,45 s a los héroes y frenan a los enemigos.',
      dict(t=3, m=I('YtxHielo'), e=2.0, nt=240, p=15, r=350, d=0.3, ef=1, efv=1.0, cura=0.02, fl='h'))),
    (('Remolino que atrae', 'BTNTornado', '3,6 s a 320 del punto atrae a los enemigos: 0,6 disparos cada 0,3 s.',
      dict(t=3, m=TORNT, e=1.5, nt=120, p=10, r=320, d=0.6, tira=8)),
     ('Era de hielo', 'BTNFrost', 'Todo a 650 se congela: 4 disparos y congela 3 s; luego frenados 4,5 s.',
      dict(t=4, m=FNOVA, e=3.5, r=650, d=4, ef=6, efv=3.0, sig='ytx_era'))),
    (('Rayo glacial', 'BTNFrostBolt', 'Un rayo helado en línea de 900: 4 disparos y congela 1,2 s.',
      dict(t=12, m=FARMOR, e=1.2, lc=L_CURA2, ex=900, r=90, d=4, ef=6, efv=1.2)),
     ('Granizo', 'BTNBlizzard', '4,5 s a 420 del punto: cae granizo cada 0,12 s sobre los enemigos (2,5 disparos a 130) y frena.',
      dict(t=3, m='', nt=150, p=4, r=420, d=2.5, x2=130, ef=1, efv=1.0, fl='l', fx=BLIZ))),
]

POD['Shinigami'] = [
    (('Tierra maldita', 'BTNDeathAndDecay', 'Tierra maldita 5,4 s a 260 del punto: 0,6 disparos cada 0,3 s y maldice (frena).',
      dict(t=3, m=DDECAY, e=0.65, nt=180, p=10, r=260, d=0.6, ef=11, efv=1.0)),
     ('Forma espectral', 'BTNEtherealFormOn', '8 s translúcido con +10 de armadura; quien se acerca a 200 recibe 0,8 disparos cada 0,45 s.',
      dict(t=3, m='', nt=240, p=15, r=200, d=0.8, arm=10, cf=SWALK, fl='st'))),
    (('Cadena maldita', 'BTNCurse', 'Una cadena al enemigo más cercano al punto que salta a 3 más: 3 disparos y maldice.',
      dict(t=13, lc=L_ATADURA, n=3, r=80, d=3, ef=11, efv=1.0, fx=I('ShiImpale'))),
     ('Cadenas del inframundo', 'BTNCurse', 'Una barrera de cadenas de 600 de ancho avanza 840: 4 disparos y aturde 1 s.',
      dict(t=7, lc=L_ATADURA, m=NECRO, e=1.0, ex=300, v=13, nt=65, r=60, d=4, ef=2, efv=1.0, fx=DCOILA))),
    (('Calavera', 'BTNDeathCoil', 'Una calavera que atraviesa 800: 2,5 disparos.',
      dict(t=1, m=DCOIL, e=1.5, v=20, nt=40, r=80, d=2.5, fl='a')),
     ('Rueda de calaveras', 'BTNRaiseDead', '7 s seis calaveras giran a 160: 1,2 disparos cada 0,09 s.',
      dict(t=9, m=SKMAGE, e=1.5, n=6, ex=160, v=0.18, nt=240, r=80, p=3, d=1.2))),
    (('Losa sepulcral', 'BTNGraveYard', 'Una losa cae sobre el punto: 3,5 disparos a 200 y aturde 0,8 s.',
      dict(t=2, m=CATAP, e=2.0, v=24, z=500, r=200, d=3.5, ef=2, efv=0.8, fx=IMPHIT)),
     ('Sarcófago', 'BTNUnholyArmor', '9 s con +25 de armadura; quien se acerca a 220 recibe 0,5 disparos y queda maldito.',
      dict(t=3, m='', nt=270, p=15, r=220, d=0.5, ef=11, efv=1.0, arm=25, fl='s', fx=DCOILA))),
    (('Almas cazadoras', 'BTNSpiritOfVengeance', 'Cuatro almas que buscan enemigos: 1,8 disparos cada una.',
      dict(t=1, m=SOV, e=1.0, n=4, ex=0.3, v=22, nt=60, r=55, d=1.8, fl='g', fx=DCOILA)),
     ('Espectro guardián', 'BTNBanshee', '10 s un espectro gira a tu lado y lanza un alma guiada cada 0,36 s (1,4 disparos).',
      dict(t=6, u='uban', e=1.0, nt=330, p=12, sig='shi_alma', fl='o'))),
    (('Toque de la muerte', 'BTNDeathCoil', 'Toca al enemigo más cercano al punto: 5 disparos a 60 y aturde 1 s.',
      dict(t=13, n=0, r=60, d=5, ef=2, efv=1.0, fx=DCOILA)),
     ('Carga del segador', 'BTNAnimateDead', 'El segador embiste 1000: 5 disparos y aparta 100; al final golpea a 250.',
      dict(t=11, m=I('ShiSegador'), e=1.0, z=0, v=24, nt=45, r=140, d=5, ef=3, efv=100, x2=250, fx=DCOILA))),
    (('Viento del inframundo', 'BTNPossession', 'Un viento de almas atraviesa 640: 2 disparos y empuja 130.',
      dict(t=1, m=BANSH, e=2.0, v=20, nt=32, r=130, d=2, ef=4, efv=130, fl='a')),
     ('Vórtice de almas', 'BTNDarkRitual', '4,5 s a 330 del punto atrae a los enemigos: 1 disparo cada 0,3 s.',
      dict(t=3, m=DDECAY, e=0.8, nt=150, p=10, r=330, d=1, tira=7, fx=ANIMD))),
    (('Paso fantasma', 'BTNPossession', 'Cruzas hasta 600 como fantasma: 2 disparos y maldices a los del camino.',
      dict(t=5, m=POSS, e=1.0, max=600, r=120, d=2, ef=11, efv=1.0)),
     ('Caída con guadaña', 'BTNAnimateDead', 'Saltas hasta 650 y caes con la guadaña: 8 disparos a 380 y aturde 1,2 s.',
      dict(t=5, m=POSS, e=1.0, max=650, r=110, d=2, sig='shi_guadana'))),
    (('Guadaña giratoria', 'BTNInnerFire', 'Una guadaña que va 550 y vuelve: 2 disparos a la ida y 2 a la vuelta.',
      dict(t=8, m=GLAIVE, e=2.0, v=25, nt=22, r=90, d=2)),
     ('Cadenas del juicio', 'BTNCurse', 'Cinco cadenas caen cerca del punto: 2,5 disparos a 150 y atan 2 s.',
      dict(t=2, m=NECRO, e=1.2, n=5, ex=300, p=3, v=30, z=250, r=150, d=2.5, ef=10, efv=2.0, fx=I('ShiImpale')))),
    (('Espectro', 'BTNBanshee', '10 s un espectro caza al enemigo más cercano: 2 disparos a 150 cada 0,6 s.',
      dict(t=6, u='uban', e=1.0, nt=330, p=20, r=150, d=2, fl='k', fx=DCOILA)),
     ('Altar de almas', 'BTNRegenerationAura', '8 s a tu alrededor (400): curan un 2 % cada 0,45 s a los héroes; los enemigos reciben 0,8 disparos y quedan malditos.',
      dict(t=3, m=OBSID, e=2.0, nt=240, p=15, r=400, d=0.8, ef=11, efv=1.0, cura=0.02, fl='h'))),
    (('Demon Hand', 'BTNDevourMagic', '2,7 s una mano a 300 del punto atrae a los enemigos: 1 disparo cada 0,3 s.',
      dict(t=3, m=I('ShiManoDemonio'), e=1.0, nt=90, p=10, r=300, d=1, tira=9)),
     ('Reloj de la muerte', 'BTNCorpseExplode', '4,5 s a 400 del punto los enemigos quedan malditos; al acabar el reloj: 10 disparos.',
      dict(t=3, m=DDECAY, e=1.0, nt=150, p=30, r=400, d=0.5, ef=11, efv=1.0, sig='shi_reloj'))),
    (('Corte del juicio', 'BTNCleavingAttack', 'Un corte en línea de 850: 4,5 disparos.',
      dict(t=12, m=I('ShiImpale'), e=0.7, ex=850, r=110, d=4.5)),
     ('Lluvia de guadañas', 'BTNAnimateDead', '4,5 s a 450 del punto: cae una guadaña cada 0,12 s sobre los enemigos (2,5 disparos a 140).',
      dict(t=3, m='', nt=150, p=4, r=450, d=2.5, x2=140, fl='l', fx=I('ShiGarra')))),
]

assert list(POD) == PJ and all(len(v) == 12 for v in POD.values())

CAMPOS_I = ['t', 'n', 'nt', 'p', 'ef', 'ef2', 'fl', 'sig', 'u']
CAMPOS_R = ['e', 'v', 'r', 'd', 'efv', 'efv2', 'ex', 'x2', 'z', 'min', 'max', 'arm', 'tira', 'cura']
CAMPOS_S = ['m', 'fx', 'cf', 'lc']
JNOM = dict(t='T', n='N', nt='NT', p='P', ef='Ef', ef2='Ef2', fl='Fl', sig='Sig', u='U', e='E', v='V', r='R', d='D',
            efv='EfV', efv2='EfV2', ex='Ex', x2='X2', z='Z', min='Min', max='Max', arm='Arm', tira='Tira', cura='Cura',
            m='M', fx='Fx', cf='Cf', lc='Lc')
SUBW = {k: 216 + j for j, k in enumerate(SUB)}


def completa(d):
    d = dict(d)
    t = d['t']
    d.setdefault('e', 1.)
    d.setdefault('n', 1)
    d.setdefault('z', 60. if t in (1, 8, 9, 10, 11) else (250. if t == 2 else 0.))
    d.setdefault('v', 30. if t == 2 else 0.)
    d.setdefault('min', 150.)
    d.setdefault('max', 800.)
    d.setdefault('m', '')
    return d


def jreal(x):
    s = repr(float(x))
    return s


def jstr(s):
    return '"' + s.replace('\\', '\\\\') + '"'


def filas():
    """[(w, datos completos)] de todos los poderes y subpoderes."""
    out = []
    for c, pj in enumerate(PJ, start=2):
        for k, (nor, car) in enumerate(POD[pj]):
            out.append((c * 24 + k * 2, completa(nor[3])))
            out.append((c * 24 + k * 2 + 1, completa(car[3])))
    for k, d in SUB.items():
        out.append((SUBW[k], completa(d)))
    return out


def linea(w, d):
    ls = []
    for k, v in d.items():
        assert k in JNOM, (w, k)
        if k in CAMPOS_S:
            if v:
                ls.append(f'    set Pg_{JNOM[k]}[{w}] = {jstr(v)}')
        elif k == 'fl':
            n = 0
            for ch in v:
                n |= FLAG[ch]
            ls.append(f'    set Pg_Fl[{w}] = {n}')
        elif k == 'sig':
            ls.append(f'    set Pg_Sig[{w}] = {SUBW[v]}')
        elif k == 'u':
            ls.append(f"    set Pg_U[{w}] = '{v}'")
        elif k in CAMPOS_I:
            ls.append(f'    set Pg_{JNOM[k]}[{w}] = {int(v)}')
        else:
            ls.append(f'    set Pg_{JNOM[k]}[{w}] = {jreal(v)}')
    return ls


def jass():
    """Funciones PodG_Datos2..8 y PodG_DatosSub, y PodG_Datos que las llama con ExecuteFunc."""
    grupos = {}
    for w, d in filas():
        g = w // 24 if w < 216 else 'Sub'
        grupos.setdefault(g, []).append((w, d))
    out = []
    for g, fs in grupos.items():
        out.append(f'function PodG_Datos{g} takes nothing returns nothing')
        for w, d in fs:
            out += linea(w, d)
        out.append('endfunction\n')
    out.append('function PodG_Datos takes nothing returns nothing')
    for g in grupos:
        out.append(f'    call ExecuteFunc("PodG_Datos{g}")')
    out.append('endfunction\n')
    return '\n'.join(out) + '\n'


def nombres():
    out = []
    for c, pj in enumerate(PJ, start=2):
        for k, (nor, car) in enumerate(POD[pj]):
            out.append((c * 24 + k * 2, nor[0]))
            out.append((c * 24 + k * 2 + 1, car[0]))
    return out


def modelos():
    ms = set()
    for _, d in filas():
        for k in ('m', 'fx', 'cf'):
            if d.get(k):
                ms.add(d[k])
    return sorted(ms)


def comprobar():
    for w, d in filas():
        t = d['t']
        assert 1 <= t <= 13, w
        if t in (1, 8, 9, 10, 11):
            assert d['v'] > 0 and d.get('nt', 0) > 0, w
        if t in (1, 8, 10, 11, 12, 13, 2, 4, 5, 7):
            assert d.get('r', 0) > 0, w
        if t == 3:
            assert d.get('nt', 0) > 0 and (d.get('p', 0) > 0 or 'm' in d.get('fl', '')) and d.get('r', 0) > 0, w
        if t == 6:
            assert d.get('p', 0) > 0 and d.get('nt', 0) > 0, w
            if 'k' not in d.get('fl', ''):
                assert SUB[d['sig']]['t'] == 1, w
        if 'l' in d.get('fl', '') or 'm' in d.get('fl', '') or 'x' in d.get('fl', ''):
            assert d.get('x2', 0) > 0, w
        if t == 2:
            assert d['m'], w
        for k in ('fx', 'cf', 'm'):
            v = d.get(k, '')
            assert '"' not in v and (v == '' or v.endswith('.mdl') or v.endswith('.mdx')), (w, v)
    return True


if __name__ == '__main__':
    comprobar()
    print(len(filas()), 'filas;', len(SUB), 'subpoderes;', len(modelos()), 'modelos')
