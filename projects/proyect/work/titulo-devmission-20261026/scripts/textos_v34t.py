"""v34t: textos por nivel (2, 3, 4), pasiva que lleva y añadido de la cargada de las técnicas de los 8 personajes
que no son el Tauren. Los usan v34t.py (Tec_MejTxt) y objetos_v34t.py (descripciones)."""

# (pasiva, técnica que la lleva)
PAS = [(71, 72), (77, 73), (76, 74), (106, 107), (109, 108), (104, 110), (93, 89), (94, 92), (100, 95), (99, 97),
       (96, 101), (102, 98), (44, 40), (45, 41), (46, 42), (47, 43), (52, 48), (54, 49), (53, 50), (59, 55), (60, 56),
       (62, 57), (61, 58), (164, 160), (166, 161), (165, 162)]
HOST = {h: x for x, h in PAS}


def t(x, l2, l3, l4, pas, cg):
    return dict(x=x, l2=l2, l3=l3, l4=l4, pas=pas, cg=cg)


TX = {
    # Cairne
    'ACb1': t(72, 'pone la Marca ancestral al lanzarla', 'dos grietas más en abanico',
              'aturde 1 s en la punta', 'Marca ancestral', 'abre otras 3 grietas hacia atrás y a los lados'),
    'ACb5': t(73, 'Réplica al caer el tótem', 'un segundo tótem a un lado', 'atrae a los enemigos hacia el punto',
              'Réplica', 'otro tótem al otro lado y una Réplica más'),
    'ACb3': t(74, 'un segundo espíritu en abanico', 'pisotón que ralentiza al salir', 'un tercer espíritu',
              'Espíritus guardianes', 'tres espíritus más a los lados y detrás'),
    'ACb4': t(70, 'aturde 1,5 s en el centro', 'atrae a todos al centro al lanzarla', 'se repite a los 2 s (60 %)',
              '', 'una Réplica en el centro'),
    # Ivan
    'AIq1': t(107, 'un rayo sale también de ti', 'una segunda copia en abanico', 'una nova al llegar',
              'Chispa arcana', 'una tercera copia y una nova grande'),
    'AIq2': t(108, 'te pone el Energy Shield', 'un rayo desde el centro de las novas', 'una nova final enorme',
              '', 'dos copias más a los lados'),
    'AIq5': t(110, 'una nova a tu alrededor al lanzarla', 'un segundo fénix', 'un Excellion Buster seguro',
              'Raising Heart', 'un tercer fénix y un Starlight Breaker'),
    'AIq4': t(105, 'una nova a tu alrededor', 'un Excellion Buster al centro', 'se repite a los 2 s (60 %)',
              '', 'un Starlight Breaker al centro'),
    # Fénix
    'AFq1': t(89, 'una segunda Icarus en espejo', 'estalla en fuego al salir', 'marca con Plumas a los del punto',
              'Plumas ardientes', 'dos Icarus más en abanico'),
    'AFq2': t(90, 'los espíritus salen durante 10 s', 'una nova de fuego al invocar', 'una Icarus corta hacia el punto',
              '', 'espíritus durante 15 s y una nova que aturde'),
    'AFq3': t(91, 'quema alrededor del blanco', 'marca con Plumas alrededor del blanco', 'un segundo rayo más lejos',
              '', 'dos rayos más a los lados'),
    'AFq4': t(92, 'una nova de fuego al lanzarla', 'una Icarus central', 'se repite a los 2 s (60 %)',
              'Renacer', 'marca con Plumas a todos en el área'),
    # Invoker
    'AVq1': t(95, 'un Sun Strike en el punto', 'dos meteoros más en abanico', 'un EMP en el punto',
              'Sun Strike', 'un Sun Strike grande y dos meteoros más'),
    'AVq2': t(97, 'un Muro de hielo en el punto', 'dos tornados más en abanico', 'un Sun Strike en el punto',
              'Muro de hielo', 'un EMP grande y dos muros más'),
    'AVq3': t(101, 'un EMP en el punto', 'dos ondas más en abanico', 'la onda en círculo a tu alrededor',
              'EMP', 'ondas hacia atrás y a los lados'),
    'AVq4': t(98, 'tres Sun Strike alrededor del centro', 'un meteoro al centro', 'se repite a los 2 s (60 %)',
              'Lanzamiento en círculo', 'la onda en círculo y un EMP grande'),
    # Soldado
    'ASq1': t(40, 'un segundo mortero al lado', 'una granada de humo que frena', 'un tercer mortero al otro lado',
              'Balas de fósforo', 'granadas de fragmentación y morteros'),
    'ASq2': t(41, 'te cura el 15 % al ponerla', 'más barriles', 'una segunda torreta',
              'Analgésico', 'una tercera torreta y te cura el 30 %'),
    'ASq3': t(42, 'una granada de fragmentación', 'morteros sobre el punto', 'un segundo bombardeo a un lado',
              'Granadas', 'otro bombardeo al otro lado y humo'),
    'ASq4': t(43, 'los 2 aviones en X', 'morteros sobre el punto', 'se repite a los 2 s (60 %)',
              'Apoyo por radio', 'te cura el 30 %'),
    # Lob
    'ALq1': t(48, 'hace sangrar a los del punto', 'una segunda embestida en abanico', 'un zarpazo al llegar',
              'Desgarro', 'desatada y una tercera embestida'),
    'ALq2': t(49, '2 lobos de la manada', 'hace sangrar a los aullados', '2 lobos más',
              'Manada', 'desatado y los lobos extra también desatados'),
    'ALq3': t(50, '5 nubes', 'zarpazos a tu alrededor', 'un segundo anillo de 5 nubes',
              'Eco de garras', 'desatadas'),
    'ALq4': t(51, 'hace sangrar a todos en el área', 'una segunda cacería', 'frena a todos en el área',
              '', 'desatada'),
    # Yetix
    'AYq1': t(55, '3 bolas en abanico', 'una nova de hielo en el punto', 'congela 1 s a los del punto',
              'Congelación', '4 bolas más'),
    'AYq2': t(56, 'carga detrás el abanico de 5 rayos, que salen al acabar el principal', 'un cubo de hielo en el punto',
              'congela 1,5 s alrededor del punto', 'Fragmentos', 'dos rayos más a los lados'),
    'AYq3': t(57, 'un segundo Yetix volador', 'tres cubos de hielo alrededor del punto', 'una nova helada al lanzarlo',
              'Señuelo', 'un tercer Yetix volador'),
    'AYq4': t(58, '3 Yetix voladores', 'una ventisca en el centro', 'congela 2 s a todos en el área',
              'Ventisca', 'otra ventisca en ti'),
    # Shinigami
    'AKq1': t(160, 'una Mano del alma en el punto', 'una guadaña que cruza el punto', 'una segunda cadena detrás',
              'Marca de la muerte', 'dos guadañas más y maldice a todos'),
    'AKq2': t(161, 'una Mano del alma grande', 'dos guadañas', 'maldice a todos dentro',
              'Mano del alma', 'cuatro guadañas más'),
    'AKq3': t(162, 'dos segadores a los lados', 'un tercer segador detrás', 'maldice a los del punto',
              'Cosecha', 'un cuarto segador delante y una Mano del alma'),
    'AKq4': t(163, 'cuatro guadañas', 'una Mano del alma gigante', 'maldice a todos en el área',
              '', 'cuatro guadañas más'),
}
assert len(TX) == 32 and all(v['pas'] == '' or v['x'] in HOST for v in TX.values())
