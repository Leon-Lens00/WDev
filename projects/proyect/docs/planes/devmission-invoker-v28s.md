# Dev Mission v28s: Invoker elegible

Base: v28r (30/11/2026). Construcción: `work/titulo-devmission-20261026/scripts/hacer-v28s.sh`. Estudio de origen:
DotA 6.83d (`work/dota-ref-20261130/`, sólo leído). Guía: `WDev/skills/claude/mapa-dev-mission/references/personaje-nuevo.md`
(sección «Invoker (v28s)»).

## Petición de Leon

"ahora traeremos al invoker, como portrait creo es la misma que ivan solo que con traje blanco [...] traeremos el
meteorito, el rayo ese que roba mana y se carga en el suelo, tornado, muro de hielo, cataclims, y esa habilidad que
empuja y quitar el ataque, meteorito tendra su maximo de longitud y sera el mismo area, el rayo que carga y roba mana
ahora pasara a hacer un fuerte danio al terminar de carga, muro de hielo se generara con probabilidad de ataques sobre
la unidad, tornado sera lo mismo solo que las unidades al volar no estaran invulnerable [...] la R sera un invoker que
saldra del jugador e ira al aire haciendo animacion de channel, saldran efectos de rayo inpactando con el, al llegar a
su punto ejecutara su Deafening Blast en radial, hara Caer meteoritos en aleatorio con el 2,5 de tamanio y danio, los
rayos que crecen tambien, y tornados [...] La R tambien casteara en aleatorio su Sun Strike [...] 4 veces mas grande
[...] los ataque tambien como pasiva adicional sera castear ese mismo Sun Strike en las unidades aleatorias [...] todos
los danios ajustaremos a como tenemos los otros personajes" y "los CD tambien seran como de nuestros personajes".

## Comprobado antes de hacerlo

- El Invoker de DotA (H00U) es `units\human\HeroBloodElf` con la textura `Textures\Hero_BloodElf.blp` cambiada por una
  de túnica blanca (`n683/textures/hero_bloodelf.blp`, vista). Ivan usa `units\human\Kael\Kael.mdl` con esa misma
  textura, así que basta cambiar la ruta.
- Datos de DotA leídos: Chaos Meteor (InfernalBirth, rodillo DemonHunterMissile ×5, 300/s, 1550, 300 de radio cada
  0,5 s), EMP (FarseerMissile que crece 2,9 s, 700), Tornado (TornadoElemental, 225, hasta 3200, CycloneTarget),
  Ice Wall (FreezingBreathTargetArt ×14 a 80, de través), Sun Strike (VampPotionCaster, 1,7 s, DoomDeath, 200),
  Deafening Blast (NeutralizationMissile, 1000, empuje y desarme).

## Qué entra

Celda 4, cuerpo `hInv` (copia de `hIvb` con `InvokerKael.mdl`), `-pj 4`. Técnicas 95-100, sin maná,
`Tec_T6 = Tec_Base` (factor = curva del tier), Q y pasivas empiezan en T1. Recargas copiadas del Fénix.

| # | Técnica | Puente | Recarga | Daño con factor 1 |
|---|---|---|---|---|
| 95 | Q Chaos Meteor | AVq1 | 9,75 s | cae al punto (150-1200) a 0,75 s: 500 en 300; rueda 1550 a 300/s: 200 en 300 cada 0,5 s |
| 96 | W EMP | AVq2 | 14,62 s | carga 2,9 s en el punto (crece ×4, rayos desde el suelo), estalla 1800 en 700 |
| 97 | E Tornado | AVq3 | 14,62 s | 3200 a 1000/s, radio 225: 200 al tocar, levanta 2,9 s (no invulnerable), 500 al caer |
| 98 | R Cataclismo | AVq4 | 27 s | copia sube 1,5 s; anillo hasta 1000: 600, empuje 500, sin ataque 4 s; 8 s de lluvia |
| 99 | Muro de hielo (pasiva) | AVqH (falso) | 5 s interna | 15 bloques de través sobre el blanco, 6 s: 80 cada 0,5 s y frena |
| 100 | Sun Strike (pasiva) | AVqS (falso) | 3 s interna | enemigo al azar a 1500: marca 1,7 s, 800 en 800 |

- **Lluvia de la R** (cada 0,6 s en 1200 del punto): Sun Strike 35 %, meteorito ×2,5 de tamaño y daño 25 %, EMP ×2,5
  20 %, tornado de 1600 20 %. Rayo de la copia al punto de cada caída; rayos del cielo sobre la copia al subir y
  durante la lluvia. Al acabar la copia hace Dissipate y se quita.
- **Pasivas**: sólo por disparo (regla del 30/11), cada una con su tirada (4-25 % según el arma, como las demás).
- **Sun Strike 4×**: radio 800 (200 en DotA) y efectos a ×4.
- **Meteorito más grande**: sin copia horneada; los efectos están pegados a una dumi y escalan con ella (×2,5 en la R).

Objetos: `hInv`, `hCpV` (copia de la R), `dpv4` (retrato del panel), `hMfV` (frente del MVP), `hbiV` (icono de barra),
puentes AVq1-AVq4 (copias de AFq1-AFq4, todos a punto), icono `DT4V`, cartas DL0S-DL0X (BTNInfernal, BTNManaBurn,
BTNTornado, BTNStarfall, BTNGlacier, BTNFlare). Voces de Kael distintas de las de Ivan: What3, YesAttack1, Yes3.

Imports nuevos: `war3mapImported\` InvokerKael.mdx, InvokerKael_portrait.mdx, InvokerKael.blp (DotA), RetratoInvoker.mdx,
MvpFrenteInvoker.mdx, BTNInvoker.blp; `UI\HealthBarsHorizontal\HealthIconInvoker.mdx`.

## Estado

**Validated** (30/11/2026): `hacer-v28s.sh` salida 0. pJASS correcto en las seis variantes; j, objetos y modelos
iguales en dos pasadas; reextracción igual; bytes-diff sólo j, w3u, w3a, w3b, imp y 7 nuevos; `mpq verify` 1610
legibles; cabecera de 512 bytes conservada; cfg lan/4j/2j/4jb; copias en WOE `Maps/Test` comprobadas con cmp.

| Mapa | SHA-256 |
|---|---|
| TerrainDev-Titulo-v28s.w3x | f453c37cfc223bbe… |
| -intro-original | d0cbf7ae68c57407… |
| -prueba | 3880c95a6a313071… |
| -lan | 6bdd8077440c1373… |
| -jugadores | 1e3a646255c82419… |
| -jugadores-registro | e4ceb18ea312200e… |

Sin jugar. Por comprobar en el juego:

- Que `Abun` quite el ataque y se lo devuelva (truco sin probar en este mapa).
- Aspecto: túnica blanca en cuerpo, retrato y MVP; tamaño de InfernalBirth ×1,5 y del rodillo ×3 (×2,5 más en la R);
  EMP ×4; Sun Strike ×4; ondas del anillo.
- Levantados: que caigan bien, que las armas les acierten en el aire (las técnicas sí, por el filtro de tierra).
- Daños y frecuencia de las pasivas frente a Ivan y el Fénix.
- Lanzadores: `scripts/entrar-v28s*.sh`.

## v28s jugada y v28t: efectos como DotA

Leon (30/11): "funciona bien, hace falta ajustar modelos a lo que usa el dota 1 ahora, ejemplo el meteoro del dota 1 es
rojizo y mas grande, el tornado al levantar a las unidades los hace girar [...] y ver las otras habilidades tambien".

Comparado con `n683/units/unitui.slk` (e01K, e01L, e01O, u00O, n01X) y el código de A0VN, A0VS, A0VK y A0VM:

- Meteoro: InfernalBirth rojo (255,0,0) a ×2 y velocidad 0,58; cae a 1,3 s. Rodillo DemonHunterMissile rojo a ×5 que
  hace Death al acabar. En la R, ×2,5 más.
- EMP: estallido ThunderClapCaster ×3 a velocidad 0,3 (el modelo sólo tiene stand, por índice 1).
- Tornado: DotA usa Cyclone nativo, que deja al blanco invulnerable. Aquí se imita: giro (facing +40 por paso), vueltas
  de radio 20 sumadas a la posición y balanceo ±35 en el aire.
- Muro de hielo: bloques azulados (175,175,255) ×1,25, orientación al azar, Birth → Stand → Death.
- Deafening Blast: ondas NeutralizationMissile ×4.
- Sun Strike ya usaba lo mismo que DotA (VampPotionCaster y DoomDeath).

Objetos hIk1, hIk2, hIk4, hIk5, hIk6 (copias de hFn1). Construcción `scripts/hacer-v28t.sh`; sólo cambian j y w3u.

**Validated** (30/11): pJASS en las seis, dos pasadas iguales, reextracción y bytes-diff (j, w3u), verify 1610.
v28t 704191263528b2b4…, -intro-original 3a5e7f9e8fa2b72e…, -prueba 23a3c6026583bd64…, -lan ecd2fbf34c4880ee…,
-jugadores 89d54d7499c2fdf1…, -jugadores-registro dc8f2e8e9319b955…. Sin jugar; por ver si `SetUnitFacing` gira a una
unidad en pausa (si no, quedan las vueltas y el balanceo).

## v28t jugada y v28u: caída del meteoro

Leon (01/12): v28t "va bien", pero el meteoro caía en sentido contrario al que rueda. InfernalBirth baja hacia atrás de
su orientación: en v28u la pieza hIk1 se crea con facing a + 180°. `scripts/hacer-v28u.sh`, sólo cambia el j.
**Validated** (01/12): pJASS en las seis, dos pasadas, reextracción, bytes-diff sólo j, verify 1610. Sin jugar.
v28u 54379e47e0d959d0…, -intro-original fae70a77e655b759…, -prueba 1162211006938335…, -lan 725f5037ce977a50…, -jugadores a8d74083b3a19eb8…, -jugadores-registro 6ce9b41ce31d31f2….

## v28v: botones reordenados, EMP pasivo que cura y Blast en círculo

Leon (01/12): "ahora la W pasa a activarse con los ataques de disparo como pasiva, Deafening Blast pasa a ser la E y la E
de tornado se va a la W, ahora otra pasiva, que al castear Q W E habra una chance de castearla en radial como el blast de
R, adicional el blast se casteara varias veces en la R [...] el Sun Strike en dota 1 tiene un efecto visual inicial antes
de aplicar el danio" y "y EMP curara ahora al jugador al explotar".

| # | Técnica | Puente | Cambio |
|---|---|---|---|
| 96 | EMP (pasiva) | AVqE (falso) | por disparo sobre el blanco, tirada 4-25 %, cada 6 s; empieza sabido; al estallar cura 12 % de la vida máxima (también los de la R) |
| 97 | W Tornado | AVq2 | antes E |
| 101 | E Deafening Blast | AVq3 | nuevo: onda ×4, 1000 × área a 1100/s, radio 200 × área, 600, empuje 500, sin ataque 4 s |
| 102 | Blast en círculo (pasiva) | AVqR (falso) | nuevo: 30 % al lanzar Q, W o E, anillo como el de la R alrededor del héroe |
| 98 | R Cataclismo | AVq4 | el anillo sale 5 veces (pasos 50, 110, 170, 230, 290) |

- Sun Strike: la marca VampPotionCaster queda 1,7 s hasta el golpe; antes se destruía al crearla (sólo su Death de
  0,17 s, casi invisible).
- Invoker con 8 técnicas (Pj_Fijar 95, 8; Tec_FacAb salta 103 → 104; Hab_N[4] = 8; iconos en orden Q W E R y pasivas).
- Objetos: textos e iconos de AVq2 (Tornado), AVq3 (Deafening Blast, BTNWandOfNeutralization) y AVq4; cartas DL0Y
  (BTNWandOfNeutralization) y DL0Z (BTNHowlOfTerror). Recargas sin cambiar.

**Validated** (01/12): `scripts/hacer-v28v.sh` salida 0; pJASS en las seis, dos pasadas, reextracción, bytes-diff sólo
j, w3a y w3b, verify 1610. v28v 9abd8e5e4a45978c…, -intro-original 5423976bc17f4091…, -prueba ffabd4810326038d…, -lan
e82d617321b8c274…, -jugadores 2f18a240657f0ed9…, -jugadores-registro c85d8f7f70b05284…. Sin jugar.

## v28w: Lanzamiento en círculo según la técnica

Leon (01/12): "hagamos que aplique radial con Q y W, asi habra tornado radial como meteorito tambien, ira de acuerdo con
que habilidad se usa". La pasiva 102 pasa a llamarse Lanzamiento en círculo: al lanzar, 30 % de que la misma técnica
salga además en las otras 7 direcciones (cada 45°), con el factor de la pasiva (AVqR). Q: 7 meteoritos a la distancia del
lanzado rodando hacia fuera; W: 7 tornados desde el héroe; E: el anillo de Deafening Blast. `scripts/hacer-v28w.sh`,
sólo cambia el j. **Validated** (01/12): pJASS en las seis, dos pasadas, reextracción, bytes-diff sólo j, verify 1610.
v28w bce264dcd160a222…, -intro-original af11ec01322ec320…, -prueba 97be33c5fe384bbc…, -lan 11d9e9dfcaa95f77…,
-jugadores 8f14ce4ea3f92382…, -jugadores-registro 0a38c0b170e367f0…. Sin jugar.
