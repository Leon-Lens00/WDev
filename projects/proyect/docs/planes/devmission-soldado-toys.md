# Dev Mission: soldado de Toy Soldiers (estudio, 01/12/2026)

Pedido de Leon: "quiero traer al soldado, y veamos que habilidades fuertes hay ahi [...] bombas que caen del cielo, una
habilidad de objeto que crea una torreta que apunta a los objetivos cercanos, eso y explora otras mas".

Fuente (sólo lectura): `work/titulo-devmission-20261026/puntos/toys156-terreno/toysoldiers_156-Open.w3x` (Toy Soldiers
1.56, SnaKy; originales en ~/Descargas/Toys). Leído con wc3ctl `object get` y el war3map.j extraído.

## Cuerpo

`Model\Marine.mdx` (qassamzed, v800, textura `US_Ranger.blp` en la raíz; gutz/GenericGlowX en los MPQ). Secuencias:
Stand, Stand - 2, Stand - 3, Walk, Attack, Spell, Death, Portrait. Las 8 clases usan el mismo Marine.
Torreta `Model\Turret.mdx` (Lord-T-Rex; Stand, Attack, Death, Portrait; texturas de los MPQ). Tanque `Model\Tank.mdx`
(textura M1A2Abrams.blp importada).

## Habilidades (código en `Spell*` del j)

| Habilidad (clase) | Qué hace | Números del original |
|---|---|---|
| Airstrike (Operator, A00D) | línea de bombas que caen desde 2000 en la dirección del héroe | ~16 bombas cada 0,25 s, separación 180, ±72; 600 de daño a 312 que baja con la distancia; árboles caen a 250; un solo uso |
| Artillery Barrage (Operator, A00R) | 8 s de cohetes rojos cayendo al azar en un círculo | cohete cada 0,5 s en radio 500; 250 a 300; CD 40 |
| Sentry Turret (objeto I00G, A00E) | deja torreta `hgtw` que usa Targeting (Afae) sobre enemigos a 1200 y dispara ráfaga | ráfaga 2,4 s, bala cada 0,15 s, 40 de daño, apunta adelantándose al blanco en movimiento; dura la ronda; hasta 3 |
| Mortar (Machinegunner, A00J) | 6 obuses (`rocket.mdl`) a distancia, poco daño y frenan mucho | cada 0,2 s; CD 9 |
| Sticky Bomb (Sniper, A00X) | granada que se pega a lo que toca, estalla y suelta racimos | 80 a 300; racimos 0,6 s a 150-200; CD 16 |
| C4 (objeto I006, A004/A00H) | cargas plantadas, detonador remoto | 200 a personas, 2000 a tanques, radio 600 |
| Grenade / Smoke / LSD | granada 270; humo que frena y daña poco 5 s; alucinaciones | CD 5 / 40 / 10 |
| Phosphorous Bullets (Marine, A00T) | balas explosivas +50 % durante un cargador | gasta 5 balas; CD 9 |
| Bear Trap (Stalker, A00U) | cepo que inmoviliza 4,5 s, dura 200 s | CD 8 |
| Painkiller / Morphine / Medikit | +500 vida máx. 8 s y cura bajo 50 %; revive aliado; curación | CD 16 / 16 / 2 |
| Barricade, Explosive Barrel, Satellite, Binoculars | muro; barril 100-125; mapa visible 10 s; revela zona 20 s | — |

Efectos propios: `EXground`, `EXground2`, `EXair`, `Flare` (explosiones), `redrocket`/`bluerocket`, `Bullet`,
`muzzleflash`, `AOE` (marca en el suelo), GyroCopterMissile para las bombas, sonidos `Whistle.mp3`, `Flyby.mp3`,
`explosion_L/R.mp3`, `turret.mp3`.

## Propuesta (pendiente de Leon)

Celda 5, técnicas en 40-62 (contiguas). Q Mortero o Granada pegajosa, W Torreta centinela, E Bombardeo de artillería,
R Ataque aéreo (línea de bombas); pasivas por disparo: Balas de fósforo y Analgésico. Daños y recargas al nivel de
los demás personajes. Créditos: SnaKy, qassamzed, Lord-T-Rex, WILLTHEALMIGHTY (en el mapa).

## v28x (01/12/2026): implementado

Leon: "podrian entrar bomba y mortero en la misma Q? adaptarla" y "implementa, toma los efectos usa el mapa ya que se
vean bien". Sobre v28w. Fuentes: `scripts/v28x.py`, `objetos_v28x.py`, `modelos_v28x.py`, `retrato_soldado_v28x.cjs`,
`hacer-v28x.sh`, `entrar-v28x*.sh`; recursos copiados de Toys en `fuentes/v28x` (SHA256SUMS).

| Técnica | Qué hace (valores T6) |
|---|---|
| Q Mortero pegajoso (40, ASq1) | 6 obuses Nade cada 0,18 s en arco (cumbre 400) a puntos al azar a 250 del punto (150-1400). Se pegan al enemigo más cercano a 140 o al suelo, parpadean en rojo y a los 0,6 s: 350 a 250, frenan 2,5 s, EXground2 ×1,5 y Flare; 3 racimos a 100-200 (120 a 150, EXground2 ×0,8) |
| W Torreta centinela (41, ASq2) | Turret de Toys 20 s en el punto (150-600). Ciclo de 3,9 s: ráfaga de 2,4 s, un disparo cada 0,15 s al más cercano a 1000 (110 a 90; regla de área de Leon). Bullet en el blanco, muzzleflash y sonido cada dos disparos |
| E Bombardeo (42, ASq3) | marca aoe magenta de 500 durante 8 s; cada 0,3 s cae un redrocket de 1400 en 0,42 s a un punto al azar: 400 a 250, EXground2 ×1,5 |
| R Ataque aéreo (43, ASq4) | girocóptero del juego a 700 cruza a 750/s el punto en la dirección del lanzamiento con Flyby; 16 bombas (GyroCopterMissile con silbido) cada 0,24 s, separación 180 ±72, caen de 700 en 0,6 s: 700 a 320, EXground ×3 como en Toys |
| Balas de fósforo (44, pasiva) | por disparo, 4-25 % según arma, cada 1 s: 250 a 200, EXair y Flare |
| Analgésico (45, pasiva) | por disparo con menos del 50 % de vida, cada 8 s: cura 15 % de la vida máxima × factor del tier (mínimo 5 %) |

- Objetos: hSld (Marine ×1,5, mide como Kael), dps5 retrato fijo (pose Portrait; el animado ligero no cabe: geoset 0
  pasa de 256 grupos), hMfS frente del MVP, hbiS barra, piezas hSk1/4/5/7/8/9 (copias de hIk6 con uhpr 0), puentes
  ASq1-ASq4 (copias de AVq1-AVq4: recargas 9,75/14,62/14,62/27), DT5S, cartas DS40-DS45. Cohetes, bombas, balas,
  destellos y fogonazos van como efecto en dumi; la inclinación hacia abajo es el índice de animación 0.
- Tec_FacAb empieza ahora en 40 (40-45 y salta a 63). Voces del fusilero (15-17). `-pj 5`.
- Sonidos de Toys a WAV 22050 mono s16 (Flyby recortado a 5 s): SldSilbido, SldAvion, SldExplota, SldExplota2,
  SldTorreta, SldPastillas, SldPega.
- Validated: pJASS correcto en las seis; reextracción por hash del j, objetos, imp y 24 imports; `mpq verify` 1634.

| Mapa | SHA-256 |
|---|---|
| v28x | 05cbc38e |
| -intro-original | f7052102 |
| -prueba | 02cec97f |
| -lan | b15bb810 |
| -jugadores | 87843f60 |
| -jugadores-registro | 5f7518a5 |

Sin jugar. Por comprobar en el juego: que la dumi apunta el cohete y la bomba hacia abajo, giro de la torreta
(SetUnitFacing en una pieza), tamaños de EXground/aoe, sonidos 3D de los WAV convertidos, que la torreta no muera
antes de 20 s, daños frente a los demás personajes.

v28x jugada por Leon: "funciona bien".

## v28y (01/12/2026): Granadas, Apoyo por radio y R con 4 aviones

Leon: "apoyo por radio nos la quedame, agregaremos 2 mas, fusionaremos ambas granadas", "Mortero del Machinegunner
ira unido a la pasiva de granadas, asi que habra posibilidad de lanzar humo, fragment o machinegunner, la otra apoyo
de radio" y "a la R la mejoraremos, ahora pasaran 4 aereos, 2 en cruz y tras un tiempo otros 2 en X". La ráfaga de
su vídeo (recording_2026-12-01_03.23.55) es `SpellMortar` de Toys: 5 cohetes `Model\rocket.mdl` cada 0,2 s en arco
(±10°), con la estela blanca de `Model\bluerocket.mdx` (habilidad AId8 de brillo) y explosión = Death de rocket.mdl
×1,5 + Flare ×4 y `explosion_blast.mp3`. Sobre v28x. Fuentes: `scripts/v28y.py`, `objetos_v28y.py`,
`modelos_v28y.py`, `hacer-v28y.sh`, `entrar-v28y*.sh`; recursos de Toys en `fuentes/v28y` (SHA256SUMS).

| Técnica | Qué hace (valores T6) |
|---|---|
| Granadas (46, pasiva, ASqG) | por disparo, 4-25 % según arma, cada 3 s; al azar: fragmentación (Nade en arco, 450 a 280, EXground ×2 y Flare), humo (Nade cian; nube Smoke.mdl ×3 de 5 s: 60 a 300 cada 0,5 s y frena 1 s) o 5 morteros (uno cada 0,21 s desde el héroe al blanco, ±10° y ±100; vuelo a 900/s con cumbre 200 + 0,3·distancia, morro siguiendo el arco; 250 a 250, frena 1 s, Death de rocket ×1,5 y Flare ×2,5) |
| Apoyo por radio (47, pasiva, ASqR) | al lanzar Q/W/E, 30 %: Q otros 6 obuses al punto, W otra torreta a 200 de lado, E otro círculo a 350 de lado; factor de la pasiva; aviso Hint.wav |
| R Ataque aéreo (43) | 4 girocópteros: a 0° y 90° del lanzamiento y, a los 1,5 s, a 45° y 135°; cada uno 16 bombas como antes |

- Piezas Ink nuevas 19 granada, 20 humo, 21 lanzador de morteros, 22 cohete (Ink_Tick ahora 11-22).
- Tec_FacAb salta de 48 a 63; Hab_N[5] = 8 con 8 iconos (1340-1634). Cartas DS46 (BTNgrenade de Toys) y DS47
  (BTNCallToArms). Descripción de ASq4 con los 4 aviones.
- `rocket.mdx` pide `Textures\HeroTinker.blp`, que falta en Toys y en 1.27b: SldMortero.mdx lo cambia por
  `Textures\white.blp` (blanco como se ve en Toys). SldEstela = bluerocket, SldHumo = Smoke; sonidos SldHumo y
  SldMortero a WAV 22050 mono.
- Validated: pJASS correcto en las seis; reextracción por hash del j, w3a, w3b, imp y 6 imports; `mpq verify` 1640.

| Mapa | SHA-256 |
|---|---|
| v28y | 6ce66684 |
| -intro-original | 4db44b78 |
| -prueba | 9aa57d9b |
| -lan | 5115e052 |
| -jugadores | c0dc684c |
| -jugadores-registro | 1d3bd184 |

Sin jugar. Por comprobar: que el morro del cohete siga el arco (índice 90 + grados en la dumi), tamaño del humo,
que la Death del cohete se vea entera (dumi a 3,2 s), daño de la R con 4 aviones (64 bombas) frente a los demás.

## v28z (01/12/2026): radio en la R, MVP del Fénix, retrato con Stand y recargas

Leon: "la pasiva de radio tambien apoyara a la R [...] 2 aviones mas que se encontraran orbitando el area, primero a
poca distancia y con el tiempo se iran expandiendo [...] durara hasta que termine el par de aviones de la que va en X",
"el fenix en la parte de mvp necesita una subida", "el soldado tener su movimiento de stand en el portrait de la
seleccion, no tiene talk pero estara siempre con stand" y "CD de todas las habilidades activables subiran a un 35%".
Sobre v28y. Fuentes: `scripts/v28z.py`, `objetos_v28z.py`, `retrato_soldado_v28z.cjs`, `hacer-v28z.sh`,
`entrar-v28z*.sh` (Marine de `fuentes/v28x`).

- Apoyo por radio (47) en la R: 30 % al lanzarla, 2 girocópteros más (pieza Ink 23, `Sld_PasoOrbita`) opuestos,
  desde el ángulo del lanzamiento, orbitando el punto a 600/s a 700 de altura; el radio crece de 300 a 1300 en 210
  pasos (6,3 s, lo que tarda en acabar el par en X); bomba cada 0,24 s donde está el avión (700 a 320, como la R) con
  el factor de la pasiva. Textos de la carta y del panel con la R.
- MVP: `Mvp_Sube` coloca el modelo del Fénix (hMfF) 70 px más arriba en los dos cuadros.
- Selección: `RetratoSoldado.mdx` es ahora animado (método de Ivan/Fénix) con la Stand del Marine (83867-84967,
  renombrada Portrait); Hero_Say ya no cambia la secuencia del Soldado. El tope de 256 grupos se evita horneando sólo
  los vértices que caben por geoset (aquí 15, ninguno se quedó fuera). Error final rms 0,083, máx. 0,95; 75,8 KB.
- Recargas ×1,35 en ASq1-ASq4: Q 13,16, W 19,74, E 19,74, R 36,45 s (descripciones y panel).
- Validated: pJASS correcto en las seis; reextracción por hash del j, w3a y RetratoSoldado.mdx (únicos cambios según
  bytes-diff); `mpq verify` 1640; retrato y objetos iguales en dos pasadas.

| Mapa | SHA-256 |
|---|---|
| v28z | a28674ec |
| -intro-original | b35b54a3 |
| -prueba | 58e54f8a |
| -lan | f937e949 |
| -jugadores | 17eebbf6 |
| -jugadores-registro | e871195d |

Sin jugar. Por comprobar: que los aviones en órbita miren hacia donde avanzan, la subida justa del Fénix en el MVP,
que el retrato animado no salga del marco en el juego, daño de la R con apoyo (64 + 52 bombas).

v28z jugada por Leon: "modelo no se muestra en el cuadro", "resto bien". Causa: el retrato animado pedía
`US_Ranger.BLP`, que el mapa no trae (informe `informes/errores/2026-12-01-041549-devmission-v28z-retrato-soldado.md`).

## v29a (01/12/2026): retrato del Soldado visible

Sobre v28z, sólo `RetratoSoldado.mdx`: `retrato_soldado_v29a.cjs` pone la textura `war3mapImported\SldRanger.blp`
antes de guardar (lo que hacía `modelos_v28x.py` con el retrato fijo). `hacer-v29a.sh`, `entrar-v29a*.sh`.
Validated: j igual al de v28z y pJASS correcto; bytes-diff sólo en el retrato; reextracción por hash; `mpq verify` 1640.

| Mapa | SHA-256 |
|---|---|
| v29a | 5d66368b |
| -intro-original | 9a52831a |
| -prueba | ee7864ff |
| -lan | e87d5315 |
| -jugadores | be42e943 |
| -jugadores-registro | 2d14cb6f |

Sin jugar.

v29a jugada por Leon: el retrato ya se ve; pide el ángulo del retrato del HUD del juego.

## v29b (01/12/2026): barriles en la torreta y retrato como en el juego (cierre del personaje)

Leon: "ahora si se muestra, solo ajustemos el angulo a como lo muestra el juego", "la torreta tendra a su alrededor
los barriles explosivos, unas 8, con esa cerramos al pj". Sobre v29a. Fuentes: `scripts/v29b.py`, `objetos_v29b.py`,
`retrato_soldado_v29b.cjs`, `hacer-v29b.sh`, `entrar-v29b*.sh`.

- Retrato de la selección con la secuencia Portrait del Marine (6, la del HUD del juego: cuerpo girado y arma en
  diagonal a la derecha) en lugar de Stand (de frente, arma baja). Animada; error final rms 0,040, máx. 0,59, sin
  horneo; 73,3 KB.
- Barriles explosivos (Explosive Barrel de Toys: `Units\Other\TNTBarrel\TNTBarrel.mdl` de los MPQ, 100-125 a 450 y
  cadena con 0-0,3 s): 8 en círculo a 230 de la torreta (también la doble del Apoyo por radio), pieza Ink 24
  (`Sld_PasoBarril`, `Sld_Barriles`). Estallan 0,06 s después de tener un enemigo a 140: 350 a 250, EXground2 ×1,5,
  destello ×3, SldExplota2; prenden los barriles a 250 con 0,06-0,3 s. Al acabar la torreta estallan los que queden
  (0-0,36 s escalonados). Factor de la W. Descripción de ASq2 y panel.
- Validated: pJASS correcto en las seis; bytes-diff sólo j, w3a y RetratoSoldado.mdx; reextracción por hash;
  `mpq verify` 1640.

| Mapa | SHA-256 |
|---|---|
| v29b | 2036488a |
| -intro-original | 76c721af |
| -prueba | 18699da3 |
| -lan | 82104e04 |
| -jugadores | 4befc03c |
| -jugadores-registro | b9019aaf |

Sin jugar. Por comprobar: tamaño del barril (dumi ×1,2), que su Death se vea al estallar, daño de la cadena (hasta
8 × 350 cerca de la torreta).

v29b jugada por Leon: "mejoro", pero el retrato sale del marco (arma y hombro sobre el borde).

## v29c (01/12/2026): retrato dentro del marco

Sobre v29b, sólo `RetratoSoldado.mdx` (`retrato_soldado_v29c.cjs`, `hacer-v29c.sh`, `entrar-v29c*.sh`): la pared
que contiene el modelo pasa de 12,9 × 10,2 a la abertura visible 12,1 × 9,4, con zoom 1,0, TX 1 y TY -1,5. Lo que toca
la pared se hornea con su trayectoria (268 vértices; error final rms 0,015, máx. 0,13; 116 KB). Revisado con `DUMP`:
en el fotograma de más error todo queda dentro de la abertura. Validated: bytes-diff sólo en el retrato, reextracción
por hash, `mpq verify` 1640.

| Mapa | SHA-256 |
|---|---|
| v29c | 8f7c850b |
| -intro-original | e6941121 |
| -prueba | 18d7b560 |
| -lan | 42830e6d |
| -jugadores | 41958e83 |
| -jugadores-registro | 70fc1615 |

Sin jugar.

v29c jugada por Leon: el retrato queda dentro pero recortado en medio del hueco; pide "un poco atras [...] para que
el cuadro cubra esa parte".

## v29d (01/12/2026): retrato detrás del marco

Sobre v29c (`v29d.py`, `hacer-v29d.sh`, `entrar-v29d*.sh`). El marco DT3E está a 403 del ojo y los retratos a 405,
pero la losa del Soldado tiene varias unidades de grosor y su parte delantera quedaba delante del marco. `Ret_Prof`
pone la celda 5 a 418 (las demás a 405) en Ret_Crear y Ret_Mover, y Ret_Pon escala ×418/405 para conservar el tamaño
en pantalla. El modelo vuelve al de v29b (`retrato_soldado_v29b.cjs`, pared 12,9 × 10,2): lo que pasa de la abertura
queda tapado por el borde. Validated: pJASS correcto; bytes-diff sólo j y RetratoSoldado.mdx; `mpq verify` 1640.

| Mapa | SHA-256 |
|---|---|
| v29d | 88fdb053 |
| -intro-original | 1b0db465 |
| -prueba | a82eaa62 |
| -lan | ac7a8c20 |
| -jugadores | 606007d2 |
| -jugadores-registro | 8e1062ec |

Sin jugar. Por comprobar: que el borde tape el arma y el hombro, y que el modelo no quede detrás del fondo.
