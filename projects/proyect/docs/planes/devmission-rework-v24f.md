# Dev Mission: rework de mejoras, rondas, jefes dobles y lore (v24f en adelante)

Pedido de Leon del 25/11/2026, tras jugar v24e. Base: v24e (`5d339433…`, `a9a9dc9c…` intro original). Objetivo
Classic 1.27b, JASS sin Blz/Frame/Lua. Cada fase es una versión nueva construida desde la anterior; nada jugado salvo
que se diga.

## Pedido (resumido, en sus palabras cuando importa)

1. Escenario: la vista previa cambia al pasar el cursor (no sólo al hacer clic) y hoy "se pelea" la muestra; la
   muestra del escenario pasa a ser **circular**, a la par con los efectos que tenía elegir jefe (esfera, rayo,
   llamarada, chispas).
2. Mejoras de enemigo (Mutación Evo, 2 por wave): al agotarse vuelven las ya tomadas **con niveles**; las de nivel 2
   no salen hasta que las de nivel 1 están por agotarse. Cartas con **color de tier** (débiles a nivel 1, muy fuertes
   en rojo). Lo mismo con las mejoras del jugador. Iconos de las mejoras de jefe acordes a cada mejora (hoy son
   iconos naga).
3. Voces al matar: desactivadas (sin borrar el código).
4. Lore nuevo de inicio sobre Slendytubbies: Devil Among Us (un virus que llega a Warcraft), con humor entre
   personajes; un diálogo por mapa: Swamped Temple **nagas**, la Ciudadela **peruanos**, Gold Port **humanos
   exclusivo** (las waves de cada mapa son de esa raza). Lo escribe Claude tras investigar el juego.
5. Música +25 %. Sonidos de D.O.N sin 3D, como eran; los oye bien quien está cerca según la distancia (como el
   temblor) y el resto al 3 %.
6. Élite: suelta 2 potes de vida (no 4) y 2 de munición que rellenan como las zonas verdes; modelos del juego con
   color (verde vida, otro para el arma) y Langosta, como la bolsa de oro.
7. 5 rondas como modo por defecto (el de 10 se conserva para elegirlo después). Mejoras del jugador por wave
   duplicadas: 4 de arma y 4 de habilidad.
8. Dos tipos de unidad por wave y dos jefes; presentación de jefes para los dos al salir. La unidad de la wave 1
   tendrá élite como jefe.
9. Panel de 4 casillas de élite: vida y ataque se calculan sobre la base sin bonificaciones previas. Ese panel pasa a
   ser una mejora de enemigo: al elegirla se activa el sistema de habilidades y mejoras de élite y jefe; con más nivel,
   más probabilidad de multiplicadores altos (vida, armadura, curación, daño...).
10. Rework de las cartas con desventaja que bloquea la suerte (p. ej. no poder coger runas de salud): una desventaja
    con menos perjuicio.

## Fases

| Versión | Contenido | Estado |
|---|---|---|
| v24f | 1, 3, 5, 6 | Validated, sin jugar |
| v24g | 2 (niveles y tiers de mutaciones y mejoras del jugador, iconos de jefe), 10 | Validated, sin jugar |
| v24h | 7 (5 rondas por defecto, 2+2 mejoras de enemigo, 4+4 del jugador), 9 | Validated, sin jugar |
| v24i | 8 (dos tipos y dos jefes por wave, presentación doble, élite-jefe de la wave 1) | Validated, sin jugar |
| v24j | 4 (lore Devil Among Us, diálogos por mapa, razas fijas por mapa) | Validated, sin jugar |

Riesgos: 8 toca DevWave/RazaJ y Nereus; 2 y 9 tocan Mut_V y las barajas de v22r-v23h. Revisar consumidores antes.

## v24f

- Escenario: `Boss_Land` mostraba `Boss_Card` (Swamped) para todos a la misma profundidad que las vistas previas de
  v24d, de ahí el parpadeo. La vista previa sigue al cursor (`Boss_Hover`) y, sin cursor, la celda marcada.
  Texturas circulares de los tres iconos (como BossNereus) y vuelven la esfera, el rayo, la llamarada y las chispas
  de `Boss_Display` (v24b) al elegir.
- Voces: fuera el registro de `Peru_Muere` en `DevWave_Arrancar`.
- Música: `Ronda_Tema` de 58 a 73.
- D.O.N: los CreateSound que v21e pasó a 3D vuelven a 2D; `Son_DONSuena*`, `PlaySoundOnUnitBJ` y
  `PlaySoundAtPointBJ` de D.O.N suenan con volumen local por distancia al héroe (lleno cerca, 3 % lejos).
- Élite: 2 de vida y 2 de munición como unidades con Langosta (copias de 'dumi'), modelos del juego teñidos.

Construida el 25/11/2026 (`scripts/hacer-v24f.sh`): v24f `8a1619d6…`, v24f-intro-original `14e9ad31…`. Cambian
war3map.j, w3b (DX03-DX05), w3u (nbv0, nbm0) y entran 3 texturas `EscCirculoN.blp`. **Validated** (pJASS,
reextracción de cada miembro, mpq verify, copia en WOE). 117 sonidos D.O.N pasan a 2D; 11 vuelven a su archivo
original (los otros 6 siguen con la copia mono). La munición del botín sustituye a la runa de maná.

No comprobado: tamaño de la esfera respecto a la muestra, cómo se ven los modelos teñidos, volumen real de lo lejano,
y el paso del cursor en LAN (el cursor viaja por la red, como el clic).

## v24g

- Mutación Evo con niveles 1-6 (`Mut_Nivel`) y color de tier (T1 amarillo .. T6 rojo, como `Arm_TierTexto`) en el
  aro, la banda y el nombre de la carta, en el resultado y en el panel. La fuerza va en `Cua_Activa` = `Mut_Val`:
  nivel 1 = 2, 2 = 3 (lo que daba una mutación desde v23f), 3 = 4, 4 = 5, 5 = 6, 6 = 8. Las descripciones se calculan
  por nivel (`Mut_DesN`): al votar se ve el nivel que tendría; en el resultado y el panel, el que tiene.
- Agotamiento: en cada grupo sólo salen las del nivel más bajo; si quedan menos que cuadros (`Cua_NE`, 5), entran
  también las del siguiente (`Cua_Libres`). Purga baja un nivel; Pacto mutante sube uno.
- Cartas del jugador (Habilidades `Car_Heroe`, Armas `ArmC_Cartas`): sin nivel 2 mientras quede alguna de nivel 1
  (`Car_Nivel`); Subir tier y Arma nueva valen siempre. Siguen con el color de su calidad y «Nivel n/máx».
- Iconos: las 38 mutaciones con un BTN nativo acorde (`scripts/iconos_mut_v24g.py`, w3b `DY00`-`DY11`); antes casi
  todas usaban los cuadros naga `DC00`-`DC0E`. El script comprueba que cada BTN está en los MPQ del juego.
- Desventajas suaves: Sed de sangre, las runas de vida curan la mitad (antes no se cogían). Codicia, la suerte sube la
  mitad (antes 0) y +150 de oro en cada descanso (su oro de bolsas no existía desde v23g); +1 de suerte cada 10 bolsas.

Construida el 25/11/2026 (`scripts/hacer-v24g.sh`): v24g `984f3af7…`, v24g-intro-original `68730d84…`. Cambian
war3map.j y w3b. **Validated** (pJASS, j igual en dos pasadas, reextracción, mpq verify, copia en WOE).

Nota de equilibrio: el primer nivel de una mutación es 2/3 de lo que daba en v24f; con 10 rondas el grupo del jefe
(13) empieza a dar nivel 2 hacia la 5.ª oleada. No comprobado: cómo se leen los colores T4 y T5 sobre el cuadro y el
largo de las descripciones nuevas en la carta.

## v24h

- 5 oleadas por defecto: `Ronda_Numero` sigue siendo la dificultad (1..10) y sube `Ronda_Paso` (2) por oleada; las
  oleadas son las dificultades 2, 4, 6, 8 y 10 (composición, vida, tiers de armas, música y final siguen la
  dificultad). Con `Ronda_Paso` = 1 vuelve el modo de 10, que queda sin botón para elegirlo después. "Wave n", First
  blood y "Mutación Evo · oleada n" muestran el número de oleada.
- Mejoras de enemigo: siguen 2 por grupo en cada paso de Mutación Evo.
- Mejoras del jugador por oleada: Armas 4 (2 la primera vez; antes 2 y 1), héroe 4 pasos (antes 2). El bloque de
  cartas por jugador en `Cua_HCand`/`Her_Cal`/`Her_Tipo` pasa de 40 a 50 (4 base + 5 extra, la mano de Armas en 45);
  `Her_Mald` sigue en 40.
- Súper élite (punto 9): mutación 150 del grupo de élites (`Mut_V` 22, comunes 23-38; icono `DY12`
  BTNAdvancedUnholyStrength). Sin ella no sale el panel de 4 casillas. Cada tirada sortea calidad 0-4 (`Sup_Cal`: 1-100
  + 6 por nivel; nivel 1 da 20 % de calidad 3-4, nivel 6 da 50 %) para el multiplicador (×1,25 .. ×2,55) y cada
  estadística (daño 10-50 % de la base, armadura 1-9, robo de vida y evasión 5-25 %, ataque 10-42 %, regeneración
  0,5-2,5 % de la vida base por segundo, carrera 10-50), con su color. Vida y daño sobre la base (`Bono_Base`,
  `Sup_Base`). También el jefe, con la mitad de lo extra. Antes: por ronda y con daño plano de hasta 200.

Construida el 25/11/2026 (`scripts/hacer-v24h.sh`): v24h `9cd4cc98…`, v24h-intro-original `e7ede9c2…`. Cambian
war3map.j y w3b. **Validated** (pJASS, j igual en dos pasadas, reextracción, mpq verify, copia en WOE).

No comprobado: si 4 pasos del héroe más extras caben bien en el descanso de 75 s; el equilibrio de empezar en la
dificultad 2; el largo de "Élites y jefe: vida y daño ×M" en el panel; los tiers de armas con 5 oleadas (T6 a partir de
la 4.ª). Con 5 oleadas hay la mitad de pasos de Mutación Evo, así que las mutaciones llegan a menos nivel.

## v24i

- Cada oleada ya traía los dos tipos nuevos de su dificultad (v24h, `Ronda_Paso` 2); ahora trae también **dos jefes**,
  los de esos dos tipos, **uno tras otro**: el primero sale cuando sólo quedan jefes por matar (killGate 2) y el
  segundo al morir el primero (killGate 1). Cada uno con su presentación, su barra con icono y su nombre:
  `DevJefe_Muere` avanza `JefePres_Ronda` y vuelve a pedir presentación (`Jefe_Pend`). Con `Ronda_Paso` 1, un jefe.
- Oleada 1: el tipo 0 no tiene gigante, así que su jefe es su **élite** ('ze' r 0, `DevJefe_Id`), "Campesino de
  élite", "Arquera de élite", "Acólito de élite", "Peón de élite" o "Alta elfa de élite". Lleva presentación ('yp' r 0),
  barra ('yk' r 0), icono ('yi' r 0) y nombre ('YN' r 0) hechos como los de v23j (`objetos_v24i.py`,
  `jefe_pres_v24i.py`, medidas en `JefePres_Medidas[1]`). Sale con la mitad de la vida de un jefe de la dificultad
  por jugador, no gasta la cola de élites, recibe las mutaciones de jefe y cuenta como jefe en bolsas, puntos y MVP
  (`Jefe_Elite`).

Construida el 25/11/2026 (`scripts/hacer-v24i.sh`): v24i `c9c1f29f…`, v24i-intro-original `48d801f3…`. Cambian
war3map.j, w3u, w3b, imp y entran 20 recursos. **Validated** (pJASS, objetos, recursos y j iguales en dos pasadas,
reextracción de cada miembro, mpq verify, copia en WOE).

No comprobado: el paso de la barra del primer jefe a la presentación del segundo en partida; el tamaño de la élite en
la presentación (medidas calculadas, no vistas); el equilibrio de dos jefes seguidos (vida de cada uno como antes).

## v24j

- Raza fija por escenario (`Raza_DeEsc`): Swamped Temple **nagas** (raza 5), la Ciudadela **peruanos** (raza 6), Gold
  Port **humanos** (raza 0; también la intro original). Antes era al azar entre las cinco razas de v23j. Se fija en
  main y otra vez al abrir la partida (`Title_Partida`), ya con el escenario votado.
- Nagas (`objetos_v24j.py`, modelos del juego en `modelos/razas-v24j`): Esclavo mur'gul, Atracador mur'gul,
  Lanzasombras mur'gul, Bruja del mar, Mirmidón naga, Dragón mordedor, Serpiente alada, Invocadora naga, Tortuga
  dragón y Guardia real naga, con élites y jefes como las razas de v23j (y el daño de élite de v23l).
- Peruanos: copias de la oleada de pattack (comunes, élites ne0k y jefes nj) con sus presentaciones, barras, iconos
  y nombres; perfil de distancia el de v23i (tipos 2, 4, 5 y 7). La élite-jefe de la oleada 1 es "El Caníbal de élite"
  (modelo Ghoul) con presentación nueva.
- 11 presentaciones nuevas (10 nagas y la élite peruana; `jefe_pres_v24j.py`), barras, círculos de impacto, IA
  (carrera, salto, prisa) y medidas por raza. La precarga calienta las tres razas de los escenarios.
- Lore nuevo sobre *Slendytubbies: The Devil Among Us*: la natilla infectada de Tubbyland cruza una grieta a Azeroth.
  Un diálogo de 14 mensajes por escenario (`scripts/dialogo_v24j/guion_v24j.py`; DialogueData con `tools/story.mjs`
  desde una copia), los tres en un solo DialogueData de 42 mensajes; `Dlg_Abrir` abre el del escenario
  (`Dlg_Desde`, `Dlg_Hasta`). Hablan Cairne y el Tauren, con los retratos que ya había.
- Fuentes del lore: [PixelCore en itch.io](https://pixel-core.itch.io/slendytubbies-the-devil-among-us-2018) (diez
  años después de la masacre, buscar muestras de natilla infectada para la cura),
  [The Infection](https://slendytubbies.fandom.com/wiki/The_Infection) y
  [Tinky Winky](https://slendytubbies.fandom.com/wiki/Tinky_Winky) (la natilla de Noo-Noo; Tinky Winky, el primero).

Construida el 25/11/2026 (`scripts/hacer-v24j.sh`): v24j `4f30b841…`, v24j-intro-original `864f2917…`. Cambian
war3map.j, w3u, w3b, imp y entran 44 recursos. **Validated** (pJASS, objetos, recursos, guion, DialogueData y j
iguales en dos pasadas, reextracción de cada miembro, mpq verify, copia en WOE). Con esto el plan queda completo.

No comprobado: el largo del texto en los renglones del diálogo en partida (lo calcula story.mjs); que la precarga de
tres razas no alargue la carga; el tamaño de las presentaciones nuevas (medidas calculadas, no vistas); el equilibrio
de nagas y peruanos frente a los humanos. El j pasa de 3,3 a 4,5 MB por los tres diálogos.
