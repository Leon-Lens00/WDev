"""v24h (25/11/2026): v24g más la mutación 150 (Súper élite). v24g: icono nativo (BTN de war3.mpq/War3x.mpq 1.27b) de cada mutación de Mutación Evo.
Hasta v24f casi todas usaban los cuadros naga del primer mapa ('DC00'-'DC0E': tortugas, murlocs, langostas).
Lo comparten objetos_v24g.py (w3b 'DYnn') y v24g.py (Cua_Tex).
"""
ICONOS = [
    # jefe
    (0, 'MountainGiant'), (1, 'CallToArms'), (2, 'BloodLustOn'), (3, 'HelmOfValor'),
    (130, 'ThoriumArmor'), (131, 'Regenerate'), (132, 'Stampede'), (142, 'ClawsOfAttack'),
    (143, 'AdvancedMoonArmor'), (144, 'Berserk'), (145, 'ScrollOfHaste'), (146, 'GauntletsOfOgrePower'),
    (147, 'ChaosWarlord'),
    # élites
    (4, 'OrcBattleStandard'), (5, 'TheCaptain'), (6, 'UnholyFrenzy'), (7, 'CorpseExplode'), (13, 'Thorns'),
    (133, 'ArmoredOge'), (134, 'HeadHunterBerserker'), (135, 'BerserkForTrolls'), (148, 'SteelArmor'),
    (149, 'RegenerationAura'),
    # comunes y oleada
    (8, 'HardenedSkin'), (9, 'BootsOfSpeed'), (10, 'SkeletalOrcChampion'), (11, 'ChaosGrunt'), (12, 'OgreLord'),
    (14, 'ImprovedBows'), (15, 'Ensnare'), (16, 'BattleRoar'), (17, 'Rejuvenation'), (136, 'HumanArmorUpTwo'),
    (137, 'DireWolf'), (138, 'GhoulFrenzy'), (139, 'Defend'), (140, 'CrushingWave'), (141, 'FragmentationBombs'),
    # v24h: élites, al final para no mover los DYnn de v24g
    (150, 'AdvancedUnholyStrength'),
]
B36 = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'


def rid(i):
    return 'DY' + B36[i // 36] + B36[i % 36]


assert len(ICONOS) == 39 and len({x for x, _ in ICONOS}) == 39
