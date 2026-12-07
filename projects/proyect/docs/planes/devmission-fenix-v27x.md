# Dev Mission v27x: Fénix elegible

Base: v27w (30/11/2026). Construcción: `work/titulo-devmission-20261026/scripts/hacer-v27x.sh` (log `hacer-v27x.log`).
Estudio de origen: `docs/planes/dota-683d-heroes-e-ia.md` (DotA 6.83d, sólo leído).

## Petición de Leon

"Fenix, el Icarus lo casteara una copia de el, su W a lanzar a un punto explota (podriamos poner el efecto de nuke) y
genera el rayo de su 3ra del cielo al suelo en donde exploto la W, la E sera de tipo target [...] 2 fenix copia a la
izquierda y derecha del original que lanzaran el rayo [...] 5 segundos de duracion, ahora la R, sera 2 fenix [...]
icarus [...] en partes contraria [...] rotaran uno y el otro en circulo luego iran al centro que generara el huevo [...]
maximo 4 rayos [...] proyectiles de W y Q del mismo huevo [...] la duracion del huevo podria ser de 10 segundos".

## Qué entra

Celda 3 de la selección, cuerpo `hFnx` (phoenix.mdl del juego, escala 0,75), icono BTNMarkOfFire. `-pj 3`.
Técnicas 89-92 (libres desde v27w), sin maná, `Tec_T6 = Tec_Base` (factor = curva del tier), Q empieza en T1.

| # | Técnica | Puente | Recarga | Blanco | Daño T6 |
|---|---|---|---|---|---|
| 89 | Q Icarus Dive | AFq1 | 20 s | punto | 2900 una vez por enemigo (225), frena 4 s |
| 90 | W Bola solar | AFq2 | 30 s | punto 150-1200 | 1400 en 400 + rayo del cielo 3 s: 60 cada 0,24 s en 250 |
| 91 | E Rayo solar | AFq3 | 30 s | unidad enemiga | cada 0,24 s: 100 en 250 del blanco + 35 a lo largo de cada rayo (90) |
| 92 | R Supernova | AFq4 | 90 s | punto 300-1500 | Icarus 1000 (200); huevo 10 s: 130 + 45 por rayo cada 0,24 s, fénix 1200, bolas 900; estallido 1500 en 500 + 1 s aturdido |

- **Q**: copia `hCpF` en la elipse de DotA (centro a 700, 1400 × 500, 2 s): sale por la izquierda, punta a mitad,
  vuelve por la derecha.
- **W**: proyectil en arco (dumi + Phoenix_Missile); estalla con la pieza nuclear `hFn1` (NuclearExplosion a 0,3) y
  deja dos rayos AFOD naranjas del cielo 3 s (se apagan en los 0,3 s finales).
- **E**: dos copias a ±180 del Fénix, perpendicular a la línea al blanco; siguen al Fénix, miran al blanco y repiten
  "spell". Rayos AFOD que se estiran con la distancia. Si el blanco muere o pasa de 1800, el enemigo más cercano (600
  del sitio, luego 1200 del Fénix); si no hay, termina. También termina si muere el Fénix.
- **R**: dos copias a ±150 hacen la elipse en espejo con la punta en el punto; giran 40 pasos (radio hasta 220, en lados
  opuestos) y la del lado izquierdo crea el huevo `hFe1` (PhoenixEgg.mdl, escala 1,3). El huevo elige hasta 4 enemigos
  distintos a 900 (los pierde a 1000) y, cada 1,2 s por turnos, lanza un fénix (Icarus que vuelve al huevo) o una bola
  solar a un enemigo al azar a 900.

**Elecciones mías (por confirmar con Leon)**: sin pasiva; estallido final del huevo; todos los números; iconos de los
botones (WallOfFire, FireBolt, OrbOfFire, PhoenixEgg).

## Código y objetos

- j (`v27x.py`): lista única `Fnx_*` de 64 piezas (1 Icarus, 2 bola, 3 rayos de la E, 4 huevo) con un reloj de 0,03 s,
  quitada por intercambio con la última; enganches de personaje según
  `WDev/skills/claude/mapa-dev-mission/references/personaje-nuevo.md`. pJASS correcto.
- Objetos (`objetos_v27x.py`, todo copia de Ivan): w3u hFnx, hCpF, hFe1, hFn1, dpf3, hMfF, hbiF; w3a AFq1-AFq4 (la E con
  `Ncl2` 1 y `atar` "air,ground,enemy,neutral"); w3b DT4F, DL0L-DL0O.
- Imports nuevos: RetratoFenix.mdx (`retrato_fenix_v27x.cjs`), MvpFrenteFenix.mdx, HealthIconFenix.mdx. Modelos del juego
  en `fuentes/v27x/` con SHA256SUMS; PhoenixEgg y phoenix.mdl se usan del juego, sin importar.

## Comprobaciones

Hechas por `hacer-v27x.sh`: SHA de las bases; modelos y objetos iguales en dos pasadas; j igual en dos pasadas; pJASS;
reextracción del j y de cada archivo puesto; `bytes-diff` (cambian j, w3u, w3a, w3b, imp; 3 nuevos); `mpq verify` 1591
legibles; map.cfg de LAN, 4j, 2j y 4jb.

## Estado

**Validated**. Sin jugar. Sin comprobar en el juego: blanco de unidad con el controlador en la esquina
(`GetSpellTargetUnit`), que la copia vuele con el truco Amrf, tamaño del huevo y de la explosión, y el reparto de daño.

| Mapa | SHA-256 |
|---|---|
| v27x | 66430935dbf0025740f78248ef5860d0c5d621946a2158d80800e3e4f27b5b62 |
| v27x-intro-original | 1c095e5f1d0b9f3a0e023fb9999250a674c3993f5b736eb90dbab31c24970fb2 |
| v27x-prueba | 81965960b42030f20de86bfc25703b646ee742300dd11ca73745ba453ecd9433 |
| v27x-lan | 3cb80cd7c1674941901f334c7bad4520d50a1b1ed1705d8d32758ffb85cf91f5 |
| v27x-jugadores | 369e664880c010da276a8f90fc5c5f9711e1054ac53603c94d4a6940edddd3f7 |
| v27x-jugadores-registro | 165c3b0bb7a68edd652f8e0231badbc1ac790b0f359a354a1efd07fcf579ce57 |

Después: Invoker con habilidades fijas, Tinker, Io, efectos de Cairne y 2 bots aliados.

## v27y: W como Fire Spirits y recargas bajas

Leon: "La W sera como en el dota que solo cambiamos al momento de explotar el proyectil al punto con adicionales, genera
4 proyectiles que se pueden lanzar orbitando al hero, adicional los CD sera como el resto de personajes, bajos CD".
Construcción `scripts/hacer-v27y.sh` (`v27y.py`, `objetos_v27y.py`), sobre v27x; sin imports nuevos.

- **W Espíritus de fuego** (AFq2, sin blanco): 4 espíritus (dumi + Phoenix_Missile) giran 20 s a 160 del Fénix. Mientras
  queden, el botón W es **AFq5** (al punto 150-1400, 0,3 s): lanza el espíritu que mire más hacia el punto. Al llegar:
  bomba `hFn1` (ahora escala 0,22), 600 en 300 y frena 3 s; rayo del cielo 3 s, 30 cada 0,24 s en 200 (T6).
  AFq2/AFq5 se alternan con `SetPlayerAbilityAvailable` (la recarga de AFq2 corre desde la invocación); también en
  `Tec_Aplicar` y `Don_Botones`. Si el Fénix muere o se cambia de personaje, los espíritus se apagan.
- **Recargas**: los mismos valores que Tauren/Cairne/Ivan: Q 9,75 s, W 14,62 s, E 14,62 s, R 27 s.

Estado: **Validated**, sin jugar. Sin comprobar: que ocultar AFq2 conserve su recarga y que AFq5 ocupe el hueco de W.

| Mapa | SHA-256 |
|---|---|
| v27y | 95dce956e9fc65ffa76a96a4cb90ac19a2b37489cd93fbf7b79aa6ccc562a7e3 |
| v27y-intro-original | ce52a7c2e4cfff07ea39c02f61c89b27e6034d1758f0745f1d7b06801895ce4e |
| v27y-prueba | 2cc13a4a12d2829d290bab8741ee34bbc7fbbbe6aee8cf6504844516262c9d32 |
| v27y-lan | 390c94db3828a7591858f491487a810d79b6ea0ea5ad08ccba076b6b823e1f36 |
| v27y-jugadores | 4af7757f106a6cb5e5d3c463593efc0224f1c73b6fc5988d5fe30aa2c6a31225 |
| v27y-jugadores-registro | ce5c3a2023c10ef06e2448b572a3154f0a9f1feb0b6f3fd4da0fec0f673e3e2c |

## v27z: efectos y sonidos de DotA, huevo que estalla y Fénix en el aire

Leon: "se ve bien, solo seria ajustar los efectos que lleva el dota 1, usa un diferente rayo huevo y otros efectos de sus
habilidades propio" y "hasta sonidos en las habilidades como el huevo, algo adicional el huevo al terminar explota como
en el dota 1, aumentemos su area mucho mas tambien, adicional como es unidad volar hay que darle altura en el juego,
usando el truco de los misiles que agrega habilidad de cuervo para aumentar altura sin necesidad de convertir a volador".
Construcción `scripts/hacer-v27z.sh` (`v27z.py`, `objetos_v27z.py`), sobre v27y.

Imports de DotA 6.83d (`fuentes/v27z/`, con SHA256SUMS; copiados de `dota-ref-20261130/x683/_unnamed`, bloques 65, 101,
150, 512, 590, 784, 794 y 1130; sus texturas son del juego): FireNova2, Firaga_2, FireRayTarget, FireSpirit_2, OrbFireX,
Warmth, PhoenixDown_2 y DrainManaLightning.blp. Créditos: autores de DotA Allstars 6.83d (IceFrog y modeladores del mapa).

- **Rayo SRAY** (fila 26 de `Splats\LightningData.slk`, mismos valores que en DotA) en la E, los 4 rayos del huevo y el
  rayo del cielo de la W, sin teñir; FireRayTarget donde quema.
- **Icarus** (Q, R y los del huevo): estela LargeBuildingFire1 de 1,2 s (pieza tipo 6) y FireNova2 al acabar.
- **Espíritus** (W y bolas del huevo): unidad `hFsp` con FireSpirit_2 ×2,5; al estallar Firaga_2 + FireNova2 (sigue la
  bomba pequeña de v27y; se quita WarStomp).
- **Huevo**: `hFe1` pasa al sol OrbFireX ×2 sobre `hFw1` (Warmth) con PhoenixDown_2. Rayos y salidas a 1300 (antes
  900). Al acabar: FireNova2 en el centro y anillos (6 a 450, 10 a 850), ThunderClap, FireTrapUp sobre los enemigos (hasta
  24), daño 1500 en **1100** (antes 500) y aturde 1 s.
- **Sonidos** (del juego, por `Son_3D`): Q BreathOfFire1; W FlameStrikeBirth1 al invocar, PhoenixAttack al lanzar,
  RainOfFireTarget2 al estallar y fuego OrcHumanLargeBuildingFire1 con el rayo del cielo; E ese fuego (como el Sun Ray de
  DotA) al empezar y a los 3,3 s; R PhoenixToEgg; huevo PhoenixEggWhat1 (como DotA) y RainOfFireLoop1 cada 4 s (DotA usa
  VolcanoLoop, que no está en los MPQ de 1.27b); explosión ThunderClapCaster (como DotA) y PhoenixBirth.
- **Fénix a 150** con `Amrf` en `Game_Cuerpo` (también al revivir y con `-pj`); copias de la E a 150 y rayos desde 260.
- Lista de piezas a 128 (antes 64); `Fnx_Soltar` a 128.

Estado: **Validated** (pJASS, j igual en dos pasadas, reextracción, bytes-diff con sólo j, w3u, imp y LightningData.slk
cambiados y 8 nuevos, verify 1599 legibles). Sin jugar. Sin comprobar: que el rayo SRAY se vea (lo carga el
LightningData.slk del mapa), tamaño del sol y de los espíritus, que el Fénix conserve la altura en toda la partida y la
altura de sus disparos.

| Mapa | SHA-256 |
|---|---|
| v27z | a22d340da3eee83b41bc3a1d7a824efb0bc8207ea29ea055d23151b1bb0b155e |
| v27z-intro-original | 886f9a35e9f527b45c8476def71d32446aaaae7eafe06cb12e3fd0d38ab5c06f |
| v27z-prueba | 9cf7d376156031f8a41a206b33ebdc261fe171fe2dcd5cf8c162e2eb2e48ab08 |
| v27z-lan | a127383904bfce4a8a7921460421ae01689a1e140ad77420749d8afeb09edee3 |
| v27z-jugadores | 3f3fe92c9d4dc5fa216aff60197bebbe9231760ec9eeafad305214c970887259 |
| v27z-jugadores-registro | 2e37532843e5bc9b7c609b55d0e0a058409ba179702a96fff6f29e0f5e627623 |

## v28a: arreglos tras jugar v27z

Leon: "la R esta chocando con la tecla de la Q, otro el huevo sale a un costado de lo que es el centro, segundo el dota
1 va al centro y lleva algo de altura tambien, la W la habilidad que cambie de icono para cuando entra en modo lanzar
los proyectiles, adicional cuando terminaraba o desaparecian los misiles que rotan de la W aun se podian lanzar, y creo
bug cuando el personaje moria con eso activado". Con captura: los rayos salen del centro y el sol queda abajo a la
derecha. Construcción `scripts/hacer-v28a.sh` (`v28a.py`, `objetos_v28a.py`), sobre v27z.

- **Causa del choque**: AFq1-AFq5 (copias de AIq1) tenían todas la orden `blizzard` en la misma unidad. Ahora, como
  Tauren: Q blizzard, W flamestrike, E impale, R banish y lanzar espíritu sleep. Probable causa también de que la W
  siguiera lanzando (otra tecla con la misma orden disparaba AFq5).
- **Icono**: lanzar espíritu (AFq5) es BTNFireRocks; invocar sigue con BTNFireBolt.
- **Sol de la R**: `SetUnitX/Y` al punto exacto y altura 150; los rayos salen de +300 (su centro).
- **Botón W**: `Fnx_Tick` cuenta los espíritus vivos por jugador; si no coincide con `Fnx_Esp` o se pidió, ajusta
  AFq2/AFq5 desde el reloj (no dentro del evento de AFq2/AFq5).

Estado: **Validated**, sin jugar. El fallo al morir con espíritus no está reproducido: si sigue, hace falta saber qué
se ve (botón, espíritus o el Fénix).

| Mapa | SHA-256 |
|---|---|
| v28a | f69e1267bde09054fe91be8cee023d1ef7b17e150585ed69a8a13b941946d735 |
| v28a-intro-original | 8e02cd436269ee7d90ec1b738f5a4a6649ac3f6cc3ea1494371f722c8b3f657c |
| v28a-prueba | ba44bf44c6b4ff8877deb151c86bef04d36939c60ea32e7d5a21c6b01da41f36 |
| v28a-lan | 2fc0b6da647a06e3606ae06a9570cd6b91c804fdea7146ac89f9d17d13ea2e1f |
| v28a-jugadores | 2e6863d22ba0bfe5ce54110a3917d7bba5656581f189b0589cdf96b3de4690c2 |
| v28a-jugadores-registro | 95faaad4cbd1119f8f8623f4cfc9c18df7fa88721d0250897d4dc8d80eb81149 |

## v28b: sol sobre dumi, huevo más grande y W como la Q

Leon: "mejoro, el sol aun sale mal [captura] la W termina cuando los proyectiles que orbitan se acaban? cuando
desaparecian aun se podia lanzar W, el danio de la W al impactar debe ser alto como la Q, el modo huevo hay que hacer
mas grande los modelos y efectos". Construcción `scripts/hacer-v28b.sh` (`v28b.py`), sobre v28a; sólo cambia el j.

- **Sol**: en la captura sigue debajo del cruce de los rayos. hFe1 era unidad de vuelo (su altura no parte del mismo
  suelo que `Cop_Z`). Ahora sol y suelo van sobre `dumi` (tierra + Amrf, como los misiles) con los modelos pegados:
  OrbFireX ×3,5 a 100 de altura (rayos desde +370) y Warmth + PhoenixDown_2 ×2,5. hFe1/hFw1 quedan sin uso.
- **Efectos del huevo** más grandes con `Fnx_Efe` (dumi escalada + efecto pegado, se quita a los 2 s): FireNova2 ×3 al
  nacer; al estallar FireNova2 ×4, ThunderClap ×3 y anillos ×2.
- **W**: 2900 en 300 al estallar cada espíritu (como la Q; antes 600).
- **Registro** (prueba, lan, jugadores-registro): `fnx-w` (botón), `fnx-lanzar` (lanzamiento y espíritu elegido) y
  `fnx-fin-espiritu`, para ver qué pasa cuando desaparecen y al morir.

La W termina al lanzar los 4 espíritus o a los 20 s; su recarga (14,62 s) cuenta desde que se invocan, como en DotA, así
que al desaparecer ya se puede volver a invocar. Pendiente de Leon si prefiere que cuente desde que se acaban.

Estado: **Validated**, sin jugar.

| Mapa | SHA-256 |
|---|---|
| v28b | 75320e0a38c919b49e387492f94f820dff077c3538db2c17b836b2def46461ba |
| v28b-intro-original | 1b7b6824edc433b56940fbd8cb428df00f3aafd2c32dc995b2eac8102114d128 |
| v28b-prueba | 12eafd4144a7e443a56d79952ae15f59c34a7618457ff674bcc196e32bce8f8c |
| v28b-lan | d3f50a49084fe2769af5aa7825cceef0cc0d1608aafe4926198602dc0c264faf |
| v28b-jugadores | 4d1b30b315fb52e40ee44124341e832d336f8f4d6d0a21daf90dd78843cb7ab6 |
| v28b-jugadores-registro | 139a0ed57ea38074d8849bbfdf5093359c504c5168cef687e7bfe14c9a8aabcd |

## v28c: botón W, E más fuerte y huevo que lanza Q y W

Leon (v28b jugada, sol bien): "la W aun sale el lanzar el proyectil cuando estos ya desaparecieron, aumentemos danio a
la E y, la R tambien lanzara proyectiles de W durante su estancia, el sonido de la R ajustemos para que dure 10
segundos, los Q W E que lanza el huvo tambien debe tener un danio mas alto por provenir de la R". Construcción
`scripts/hacer-v28c.sh` (`v28c.py`, `objetos_v28c.py`), sobre v28b; cambian j y w3a.

- **Registro de v28b-prueba** (`CustomMapData/lat/v27w-1.txt`, el nombre del registro no se actualizó desde v27w): 6
  invocaciones, 4 lanzamientos en cada una, el botón pasa a `invocar=1 lanzar=0` con 0 espíritus y no hubo ningún
  lanzamiento sin espíritu ni fin por tiempo. Lo que falla es el botón que se ve.
- **Botón W**: AFq5 se quita del controlador sin espíritus y se da al invocar, 5 pasos después de la orden; el registro
  anota `fnx-w-ctrl afq5=` (nivel real).
- **E**: 220 al blanco y 60 por rayo cada 0,24 s (antes 100/35).
- **R**: cada 0,6 s sale un fénix (Q, 2900) o un espíritu de W (bomba 2900 y rayo del cielo), dos W por Q; Q, W y
  rayos del huevo ×1,5 sobre el factor de la R; estallido sin cambio. Sonido en bucle propio de 10 s, cortado al
  estallar (antes la última vuelta seguía 2 s).
- Textos: AFq2 (al acabarse, W vuelve a invocar) y AFq4 (fénix y espíritus del huevo).

Estado: **Validated**, sin jugar.

| Mapa | SHA-256 |
|---|---|
| v28c | bbac06307f6e92f9ff743657c5c228525988464449396fc0d63bdc1c14916ab3 |
| v28c-intro-original | e03252eda646a57352c7cbfe440fe1f0ed8c485d5907defe0aefa6d38404ce8a |
| v28c-prueba | 35706fc91c17da14da2146793cdc9d3a41113bedd6bb73b757d817c98ca960f4 |
| v28c-lan | c9a54da19bf3270240f955e510e59118bd7df7b2695ce8e844a07740751cf86b |
| v28c-jugadores | c3b32bdc192fa310e1646289c6e1109f1e78fb2591aaa7accaa07e4dd4b80b75 |
| v28c-jugadores-registro | 8356b06d56ef8e6482bf1084d9bcda7c6fa35f8b0b75342fdfefe05c95b3b578 |

## v28d: E rehecha

Leon: "aún cambio a la E, ahora los dos fénix se van a dirigir hacia el target y la orbitaran con el rayo, a su vez
hasta daño al alrededor o con quienes choque como la Q, al terminar el rayo ira hacia la unidad y soltaran explosión de
W, agrégale más area a la punta del la E también". Construcción `scripts/hacer-v28d.sh` (`v28d.py`,
`objetos_v28d.py`), sobre v28c; cambian j y w3a (texto de AFq3).

- Las copias vuelan al blanco (55 por paso, máx. 1,35 s) a lados opuestos de una órbita de 300 y giran 5 s (3 rad/s)
  con el rayo; si el blanco muere pasan al más cercano.
- Punta 220 en 400 (antes 250) y 60 por rayo cada 0,24 s; cada copia golpea lo que toca como la Q (1000 en 200, frena;
  cada enemigo una vez por segundo) y deja fuego.
- Al final, cada copia lanza un espíritu de W al blanco (bomba 2900 y rayo del cielo).

Estado: **Validated**, sin jugar.

| Mapa | SHA-256 |
|---|---|
| v28d | e3906edf76568e02a48efb531dc431a267f9ed794a07cb15c8ae18a22d01d96f |
| v28d-intro-original | 92bf4fb3fc61f6e03641dcf4978f6f1869ea23e694fcc2788069c4d50c1d85c2 |
| v28d-prueba | 4021e3fbb1db2e69627dc8dca419e8345476fdec2dbb3f52b3829ddcceeecc23 |
| v28d-lan | 7fc438e40d78e6237e58da469ce0369bbdf563ab7d65b0da3b01bb9aa8260ae8 |
| v28d-jugadores | 62b2c42b378d36343c0befb734cc208f991ec840385ecb4b1122e2664cea739d |
| v28d-jugadores-registro | 6e33144c96943d4deaf5dedf9e11c98cadd2ec385a7866aa4fcc97162558c420 |

## v28e: W rehecha (espíritus de las muertes)

Leon: "Un rework a la W ahora, ya no activará misiles en si … al activar la unidades que mate … saldrá un proyectil de W
que se va dirigir hacia el hero … orbitar … formaría como un círculo orbital … al terminar el tiempo esos proyectiles se
van a dirigir a blancos aleatorios y explotar … área de 1500 … solo 1 todos … 2 mitad mitad … uno a cada uno, maximo 10".
Construcción `scripts/hacer-v28e.sh` (`v28e.py`, `objetos_v28e.py`), sobre v28d; cambian j y w3a (texto de AFq2).

- W activa 15 s (relanzarla renueva el tiempo), fuego ImmolationRedTarget en el Fénix. Sin botón de lanzar (AFq5 fuera).
- Cada enemigo de oleada que mata el jugador (enganche en `Oro_Muerte`) suelta un espíritu en su sitio que vuela al
  Fénix y ocupa su puesto en un círculo repartido por igual (radio 180 + 12 por espíritu), máx. 10.
- Al acabar (o si muere el Fénix): enemigos a 1500 barajados; espíritu j → blanco j mod min(m, n); estallan como la W
  (2900 y rayo del cielo). Sin blancos, se apagan. La prueba anota `fnx-wsoltar`.
- Los espíritus de W de la R y del final de la E no cambian.

Estado: **Validated**, sin jugar.

| Mapa | SHA-256 |
|---|---|
| v28e | 1f20037ef8336898e8872231be04a1550a7ff5af2ddfa2f5e505390457acdd7c |
| v28e-intro-original | 1cd28279516b47633f9fec200cd91ff374ca49b379e3ca0672e88e2539091504 |
| v28e-prueba | a01684ba5bf492d982ae015171e342fb9c90ccab5393491614c6d344c6c2dcce |
| v28e-lan | 8e2dcf6830dff18f7035dfdab194cbd76e3887f23b371892142e1d925ff47e88 |
| v28e-jugadores | 6539692265b868f26414a0aeae0eab8c7f64aa913925462b7483298c0f7ad550 |
| v28e-jugadores-registro | cf86083628f39b0154e29a810e563073ed43ec69f442db3ec44e00a8ef42a71b |

## v28f: W acumula 5 s

Leon: "Ponle el tiempo de generación o acumulacion de proyectiles a 5 segundos". `scripts/hacer-v28f.sh` (`v28f.py`,
`objetos_v28f.py`), sobre v28e: `Fnx_WT` 167 pasos (antes 500) y texto de AFq2. Estado: **Validated**, sin jugar.

| Mapa | SHA-256 |
|---|---|
| v28f | 68eae614bd56c3cb6272c5a34f01e24bd67e20077314b9613a4521cb110fd025 |
| v28f-intro-original | 443990e9f514d4584cc3eca5b8f201edc4cc9a1371ab16d58e6054cb007a8666 |
| v28f-prueba | cbcfaf9cb3a6826fef008d3b69ef4aafd6c9fad5bccd8b30a8069c7780c64705 |
| v28f-lan | 37c62a515c8e5be6b729d41cda9f610f72967a4740bad22a3a249cb50a976535 |
| v28f-jugadores | 79ae17347ee4a54d615b91368c9b5b8a478f1fa03636504fa227cacfe2631c0a |
| v28f-jugadores-registro | 0684af29685d53728b99dc52cb3628a305bc7ab4a332b7735502f419865561bf |

## v28g: espíritu base de la W

Leon: "como último paso habrá un espíritu base de la W que estará encima del fénix, este base será más fuerte en
explosión y más grande". `scripts/hacer-v28g.sh` (`v28g.py`, `objetos_v28g.py`), sobre v28f.

- Al activar la W nace un espíritu base (escala 4,5, a 330 sobre el Fénix), fuera del círculo y del tope de 10;
  relanzar la W no crea otro.
- Al acabar va al primer blanco barajado: 5800 en 500, FireNova2 ×3 y ThunderClap ×2,5; rayo del cielo 80 en 350.
  Sin blancos, se apaga.

Estado: **Validated**, sin jugar.

| Mapa | SHA-256 |
|---|---|
| v28g | 4cdb364963b7f299fb6ee84e778b5ef655f6fd5419cafa36d95ea88710d3198e |
| v28g-intro-original | 7854f0d21855fb41f798f568fe7322c561ebe02c99070ca673fc2b41b7e023e8 |
| v28g-prueba | d5fc87d5ce7ee625e8afe7b5b6d36ea62c09e82a885f8912da0dc5ca55528c51 |
| v28g-lan | 67dfe2994b092c282b385e940a255c3aa3f052729a2529e4527b09f738c08cd3 |
| v28g-jugadores | 85a489c75fee7a2d17762081e0ab07f6b6a8053736ad4067906caede3c465a05 |
| v28g-jugadores-registro | 141bcf470efb666f937c25ebbf9dbc573c0930a0a61fa781cbe8d80b562147e6 |

## v28h: áreas de los espíritus y grande en la R

Leon: "Ponle área de 1000 al grande como ajustando los efectos a ese área también, de los peques será a 750 de area.
Esa misma area aplica a la R también que también tendrá la posibilidad de lanzar un espíritu grande".
`scripts/hacer-v28h.sh` (`v28h.py`, `objetos_v28h.py`), sobre v28g.

- Grande: 5800 en 1000; FireNova2 ×4 + 6 ×2,5 a 550 y ThunderClap ×4; rayo del cielo 80 en 500.
- Pequeños (W, final de la E y huevo): 2900 en 750; FireNova2 ×3 + 3 ×2 a 400; rayo del cielo 30 en 375.
- Huevo: 25 % de los espíritus de W salen grandes. Texto de la R.

Estado: **Validated**, sin jugar.

| Mapa | SHA-256 |
|---|---|
| v28h | 3bc4ab4775823b3fe6eabc2a5797175fb9afb3cf19ec48c0f946f3864e508ef5 |
| v28h-intro-original | 0215e74053cd8472469b53b28d2cec9ce077c780a512225af20e349590c5e33c |
| v28h-prueba | 017a340b22e436fd464ad5b6864b21e94b6bdb0b5fe97e2f018ad358d6147b77 |
| v28h-lan | ed7044ef14960530e826830fe8fbb9fec9d4e72eb63c6ca1995c4992847db4dc |
| v28h-jugadores | a67923f2a350f7b353358f6ca1bc6d6d634831885f80dea54951186d1f6d2436 |
| v28h-jugadores-registro | 60f03a657284959d5c6339c253b25792332a6a95070a6e0f313ba944d166402a |

## v28i: rayo del cielo ancho

Leon: "Si hay posibilidad de hacer el rayo más ancho y grande quedaría genial". `scripts/hacer-v28i.sh` (`v28i.py`), sobre
v28h; cambian j y `Splats\LightningData.slk` (fila 27 SRAW: DrainManaLightning.blp, ancho 110, segmento 80).

- Rayo del cielo de los espíritus desde 2400 (antes 1600) con SRAW: pequeños 3 haces en 20, grande 6 en 45.
- Los rayos de la E y del huevo siguen con SRAY (ancho 40).

Estado: **Validated**, sin jugar.

| Mapa | SHA-256 |
|---|---|
| v28i | 091c9ab612165ff0c072c42c8251f43501c9a1616fa686df11b54f2fd094cf81 |
| v28i-intro-original | 21bca28f70cac3a9635476cd2179bc1516f3e29289af19ed58c539d25904f4bc |
| v28i-prueba | 2877c031d70c90f1e993298a15f68030e1f4be00cf63fb0b717d44dc1115bc5d |
| v28i-lan | 1a3fdeebbb4f3bcfa2b8f95c42531b40d08e8f151ec089c474c4f3e08d56e9e1 |
| v28i-jugadores | ede7b8db65cdac96a50394f5f06d22f7273c1b66b6f8bbe82aa6c250af0bfea4 |
| v28i-jugadores-registro | 7a90ff4db063c86ff6670365253931c606e7727d00c1df9f5a7a026b72e29305 |

## v28j: rayo del cielo a la medida del área

Leon: "Así irá más de acuerdo al área que hace danio". `scripts/hacer-v28j.sh` (`v28j.py`), sobre v28i; cambian j y
`Splats\LightningData.slk` (fila 28 SRAX, ancho 180).

- Rayo del cielo: haz central + 5 en anillo. Pequeños SRAW a 300 (borde ~355, quema 375); grande SRAX a 430 (borde ~520,
  quema 500).

Estado: **Validated**, sin jugar.

| Mapa | SHA-256 |
|---|---|
| v28j | 006c04ac19bf8e32df958ff7e5122b55382eb71e1fc2895f7df57ac5dd9c0b26 |
| v28j-intro-original | 9b9069747a166b9a27a35f6dd03da73b1b7f09f8dd9c4351769cf8f9469db1c6 |
| v28j-prueba | 766542520901639ef577087608ca20571f6486ddb2bcc6ae94f00f3b1737ba67 |
| v28j-lan | bda1392006fb1c07830bc173f297e342a9ee9fe3c1b43aed5fce123420279248 |
| v28j-jugadores | 35d5d467b3a86416ea3cbc95af7d9a9675b788a2d689a83eeed47875b91ceff3 |
| v28j-jugadores-registro | 511b30a29ab80558b38f84e6b11436c9610a81edd9413dd1d39c7a0f67be4024 |

## v28k: huevo más grande que el rayo

Leon: "En ancho sobrepasará el huevo de la R que lanza? Sino para hacer más grande el huevo también". `scripts/hacer-v28k.sh`
(`v28k.py`), sobre v28j; sólo cambia el j.

- Medido en los MDX: OrbFireX ±85 ×3,5 ≈ 300 de radio y Warmth ±200 ×2,5 ≈ 500; el rayo grande (~520) los sobrepasaba.
- Sol ×6 (≈ 510) a 150 de altura, rayos del huevo desde +610; suelo Warmth + PhoenixDown_2 ×4 (≈ 800).

Estado: **Validated**, sin jugar.

| Mapa | SHA-256 |
|---|---|
| v28k | 8af9f24ac909f4033dc6490d47d86d9e2975f9e92e95701eac56932c56ccc015 |
| v28k-intro-original | 29a216e067f0873efc27e1cc50d8ed23fe84c1554cb1ba299202ccfd50d8a5bd |
| v28k-prueba | 66cb3095764f1add6c4bd2767d8a24a6d71a5eb831a2b3773613af08b4e372f5 |
| v28k-lan | e9f85466612a3501319e7a14ea6b066d9a145c1678f2db0759da57f3c8ddbf7f |
| v28k-jugadores | 43fb538877e5b7a1cc3bf31889731ea1b55cccf46b85a787af17fbf04994b974 |
| v28k-jugadores-registro | ebf8eac27ddf8ded84d4ef884ecc6125271c34e4549fb9474b062c49c6a6b645 |

## v28l: retratos animados de Ivan y el Fénix

Leon: "llevas como se hizo los portraits que están en el apartado de selección de hero, cairne y Tauren tiene su portrait
con animación stand y hablar, necesitamos eso para Iván y Phoenix, esos portrait están ajustados para que no sobresalgan
del cuadro". `scripts/hacer-v28l.sh` (`v28l.py`, `retrato_v28l.cjs`), sobre v28k; cambian j, `RetratoIvan.mdx` y
`RetratoFenix.mdx` (mismas rutas, sin tocar w3u ni imp).

- `retrato_v28l.cjs`: método de `retrato_cairne.cjs` (retrato ligero + horneo parcial + pared 12,9 × 10,2) con encuadre
  [zoom, tx, ty], sin partículas/cintas/luces/enganches y conservando las animaciones de geoset (boca y ojos de Kael).
  - Ivan: Kael_portrait, `Portrait` (reposo) y `Portrait Talk` (habla). RMS 0,15, máx. 2,57; 4 vértices horneados; 97 KB.
  - Fénix: phoenix_portrait sólo trae `Portrait`; el habla se crea copiándola con 3 cabeceos de la cabeza (0,45 rad) en el
    eje horizontal de la cámara. Encuadre 0,95 / -4,9 / -1,9 (antes 0,7, salía pequeño y a la derecha). RMS 0,18, máx. 1,01; 22 KB.
  - Medido sobre el archivo final cada 10 ms: todos los vértices dentro de la pared en las dos secuencias (igual que Cairne).
- j: `Hero_Idle` pone reposo a `Hero_Ret[2]`/`[3]`; `Hero_Say` pone habla en el de la celda 2 o 3. Voces del Fénix 9-11
  (PhoenixWhat1 3065 ms, PhoenixYes3 2299, PhoenixYes1 1553); `Hero_StopVoices` hasta 11.

Estado: **Validated** (dibujo por CPU de 5 fotogramas por secuencia revisado), sin jugar.

| Mapa | SHA-256 |
|---|---|
| v28l | 91a8cc23d3c46883328454e8460152ead990ccc5cde59f26f4cd3345c0935e8f |
| v28l-intro-original | a2adcdcc069a05d537ed6d4cfd16130b4467b69683d0de8cad98833777ecf197 |
| v28l-prueba | 2209187a2bace4f619a4f0bbf82563cac9997b671c78f7d322c1d786562ba2b5 |
| v28l-lan | e391fe6ba7f51f0557f1fe8dd473b2bf23c630cb0af4dbfef4599c24a6f2cdd9 |
| v28l-jugadores | 17c482a06b9c381a8597028c777a995fedce2d4d910eee0e87a2b8bf92e2a487 |
| v28l-jugadores-registro | 3f406817efc33cc789cd9b0384911f8f462f5bd00b8797313b11c5ad75675547 |

## v28m: daños, ondas a la medida del área, rayo único, 5 espíritus, retratos y R de Ivan

Leon: "ajustemos los danios ahora a como estan con cairne tauren e ivan [...] el efecto especial de splash [...] en la Q
[...] ajustar segun las area [...] la W, al iompactar que genere solo un rayo grande en el centro [...] el maximo de
espiritus sera de 5. otro en ajustar sera las portrait de la seleccion analizando las nativas con las porteadas [...] la
ulti de ivan ya no atraera o jalara unidades, a cambio va relentiza a quienes entran al area, los efecto tambien creceran
y se expandiran de acuerdo al area que afectara la R". `scripts/hacer-v28m.sh` (`v28m.py`, `objetos_v28m.py`,
`retrato_v28m.cjs`), sobre v28l; cambian j, w3a, `Splats\LightningData.slk` y los dos retratos.

- Daños del Fénix: Q 2900→600, fénix del huevo 2900→600, Icarus en espejo de la R 1000→400, W 2900→500 (grande
  5800→1000), rayo del cielo 30/80→15/40, bola menor 900→300, choque de la E 1000→300, quema de E y huevo 220/60→50/15.
  Estallido del huevo 1500 sin cambio.
- Ondas FireNova2 (~350 a escala 1) a escala radio×Amplitud/350: fin de la Q (225), bola (300), W 750/1000 con anillo
  interior dentro del borde, estallido del huevo 1100 (antes hasta 1550).
- W: un solo rayo en el centro (SRAX 180; el grande SRAZ 300, fila 29 nueva). Espíritus: máximo 5 (texto AFq2).
- Retratos: encuadre medido sobre los vídeos 14.36.06 y 14.57.04 (HUD nativo) frente a 14.20.45 (selección v28l): Ivan
  1,3/-0,4/-0,1 y Fénix 1,3/0,85/0,77; los bordes cortan la cabeza como en el nativo. Ivan RMS 0,218, máx. 2,83, 114 KB;
  Fénix 0,208/1,46, 26 KB; pared: 0 vértices fuera. El resplandor de partículas del nativo no se incluye.
- R de Ivan: sin atracción; `Cop_FrenarArea` frena al 50 % cada décima a los de dentro. Efectos repartidos hasta 0,7·r,
  centro a r/400, piezas a √(r/580), sigilo a r/320 cada 5 pasos, lluvia a ±r (pasos 20, 50, 80), estallido con piezas
  a 0,6 del área. Texto AIq4.

Estado: **Validated** (pJASS de las seis variantes, reextracción por hash, verify 1599). Sin jugar: tamaños de
ThunderClap/WarStomp/Great Lightning y de las piezas hIv estimados, no medidos en el juego.

| Mapa | SHA-256 |
|---|---|
| v28m | 7a80849aff517f52f88a56f52d516d26034011813fc73151f6c09101ba253400 |
| v28m-intro-original | 60ff526826d7deb5c9b8ff9e2f1f92dcded6e19686eec658993aecce6235c84c |
| v28m-prueba | bba206715a3a37d0564abbb83a44d11f7a67f776394ff3a2854339a5a6670a10 |
| v28m-lan | a3ccaa737e0a4a42bbdbe9beee841f9c2fba9e507814c30f3cf0000e576424f6 |
| v28m-jugadores | 9935f701f79a8564e4637decb0661850103c76f5b4cd8c7536757bb1ac802f5d |
| v28m-jugadores-registro | 3bc279cde9beea0a656583150d4abb69c12a5abea02f2ffe6f487779eac62572 |

## v28n: planeta en la R de Ivan, fondo y habla del retrato del Fénix

Leon (30/11, vídeo 15.13.01): evaluar el retrato; la R de Ivan trae su planeta, que crece en el área, suelta las
explosiones de la animación original y estalla al terminar; el habla del Fénix mueve la cabeza de forma rara.

- Retrato: el encuadre ya coincide con el nativo (vídeos 14.36.06 / 14.57.04). Faltaba el fondo rojo del Fénix, que es
  su plano de team glow (no partículas): `retrato_v28n.cjs` lo conserva con TeamGlow00. Habla: cabeceo suave ≤ ~7° con
  ritmo de sílabas y leve giro (antes |sin| de 26° a rebotes). Ivan sin cambios (mismo archivo que v28m).
  Fénix rms 0,118, máx 1,46, 20 947 bytes, pared sin restos.
- R (`v28n.py`): planeta hIv4 desde el paso 10, radio 0,3 del área (120 → 390), flota; explosiones pequeñas
  (NuclearExplosion, DoomDeath, ExplosionBIG por turnos) cada 0,6 s sobre él (pasos 25-82); la secuencia grande del
  original (85, 90, 94, 97) en su cara delantera; al final DoomDeath + ExplosionBIG a su altura y se quita. Freno,
  efectos que crecen, Q/W/E dentro y daño final como v28m. Texto de AIq4 (`objetos_v28n.py`).
- `hacer-v28n.sh` rc 0: pJASS correcto en las seis; difieren j, w3a y RetratoFenix.mdx; verify 1599 legibles.
- Estado: **Validated**. Sin jugar: tamaño y altura del planeta en la cámara del juego, legibilidad de enemigos debajo,
  aspecto del fondo rojo y del habla en el panel.

| Mapa | SHA-256 |
|---|---|
| v28n | 032cb534adfe7a64d209d6d6e56329df76073c08d438aa3d9ee1867ccb5bf9fd |
| v28n-intro-original | e9189cd95cb868c24e61bef07fa6b38d754669fd8a16771af31e89994d131be0 |
| v28n-prueba | ecbb34dd1eeb04e20d154bd8ed9b145b04aa86e204c59e67ec1bf7a225c6603b |
| v28n-lan | 4c0294da2689fa11aaad212c86f63f44bdea61c351e7926bcbdd6f17cee2a1f0 |
| v28n-jugadores | fbffd04f7aa0d20c2b0f8a0ff402b7dd9a3b38b7050d7a98baead796704120e6 |
| v28n-jugadores-registro | 6a3023fd50f08efc52e8ddd37b8f6b9d76bf3a176ae85ceb7e2f318920441b25 |

## v28o: planeta en lo alto y retrato de Ivan sin cortes

Leon (30/11): el planeta está muy al suelo; el retrato de Ivan sale entrecortado (pelo y cara a trozos, como en 15.13.01).
- Planeta (`v28o.py`): vuela a 500 + 0,5·rp (560 → ~695; centro ~1100 al final; antes ≤ 100). Sus explosiones siguen la
  altura nueva. Cámara de partida 1650/56°: ojo ~920 al sur y ~1370 de alto, sin tocarlo.
- Retrato de Ivan (`retrato_v28o.cjs`): causa probable, la losa de ±0,45 de profundidad (ds 0,0085): capas a 1 unidad
  quedaban a 0,0085 y el búfer de profundidad no las separaba a la distancia de la cámara. Losa 4 (ds 0,075, ×9) y
  horneo desde error 1 (antes 3): rms 0,150, máx. 1,0 (antes 2,83), 127 154 bytes, pared sin restos. Fénix igual.
- `hacer-v28o.sh` rc 0; difieren j y RetratoIvan.mdx; verify 1599 legibles. **Validated**; sin jugar.

| Mapa | SHA-256 |
|---|---|
| v28o | 36411bf7cc3422aa9cf90e172fa0fa2c030a7abcfbca1743a4649b42ed90feee |
| v28o-intro-original | 2f28eb02b7885b98dbf5d3c89e56ae3ca0467c50cb2c366bcb8463ee6e201b68 |
| v28o-prueba | e9a7f7a230ee9a9cb994f2597fb28b7e267aefadf60ac121c66f4d4bdad85e1a |
| v28o-lan | 784da5c1572bdd989691dfb0c846ec5907953c4de382e626b2f2fa90c9fc5418 |
| v28o-jugadores | 091d30e3e5abb54b6233875abf54cfbaa2f17e3ca0c594cb1ed4239b84ff64f0 |
| v28o-jugadores-registro | c960fc2f99255429d7f083b8979f446a237c52a60fe53dcef5036a1aad63e2c5 |

## v28p: Raising Heart, Plumas ardientes, Renacer y panel de selección

Leon (30/11): pasivas para el Fénix a la par de los demás; Raising Heart del objeto de Ivan en TwilightsEve-Solo;
escudo de maná que no se borra; técnicas retiradas en el panel del Tauren y Cairne; nombre sobre el retrato.
- **Raising Heart** (Ivan, 104, pasiva; `Ivn_Corazon` + `Ivh_*`): al lanzar Q/W/E/R, 40 % Starlight Breaker (cada 8 s
  como mucho: copia carga 3 s con círculo y esfera que crece; rayo de 2000, 1000 en 300); si no, 70 % Excellion Buster
  (cada 3 s: rayo de 1000, 350 en 150). Factor 1050/350 como la Chispa (×0,75).
- **Plumas ardientes** (Fénix, 93; `Fpl_*`): disparos y técnicas queman (hasta 3, 60/s por quemadura × factor, 3 s);
  con 3, un espíritu de W (`Fnx_Bola` m 0) del Fénix al enemigo, uno cada 1,5 s.
- **Renacer** (Fénix, 94; `Fnx_Renacer`, `Fnx_M` 1): bajo el 25 %, huevo de 5 s que le sigue, invulnerable, puede
  disparar y lanzar; 2 rayos, fénix/espíritus cada 40 pasos, ×1; estalla en 550 con 750 y renace con la vida llena;
  recarga 60 s, a 0 si cae o muere.
- **Escudo de Ivan**: ManaShieldCaster no tiene Death; va en una dumi que le sigue (`Ive_D`, 0,03 s) y se esconde.
- **Selección**: fuera Tauren 64/66 y Cairne 75; textos de Disparo encantado (69) y de la R de Ivan (105: frena y
  planeta) al día; iconos centrados como los busca `Hab_Clic`; nombre del personaje sobre el retrato (`Hab_NomTag`).
- Cartas DL0P (BTNImmolationOn), DL0Q (BTNResurrection), DL0R (BTNStarWand), copias de DL0L.
- Recursos de TwilightsEve-Solo (`fuentes/v28p`, SHA256SUMS): OrbitalRay.mdx → RhRayo.mdx (tumbado a +X, 1000 de
  largo, sin su luz), NanohaMG.mdx → RhCirculo.mdx y RhCirculoV.mdx, NanohaMidx.blp. Créditos a sus autores en ese mapa.
- `hacer-v28p.sh` rc 0; difieren j, w3b, imp + 4 nuevos; verify 1603 legibles. **Validated**; sin jugar.

| Mapa | SHA-256 |
|---|---|
| v28p | 28115b0bd3057dcf9f4affebe885a0b09bde8ef36f07ab3b518b5590be1c9bb8 |
| v28p-intro-original | acde55b602102acf69c04833e1aade265b854e0530b1c1e874cb7589e21bb529 |
| v28p-prueba | 777ba0be8a118f5bd8d0cfdb6ebe35efc2af32a65783373f479bb0ead612f18d |
| v28p-lan | 61f01c818f81b7e1d545acfbce2e4b27c7a83f22e0588c8b7205d543befc57c3 |
| v28p-jugadores | 9b58970e26fc299419814b6c923970e8c078a9fad5e92c1dd9941a379cf2b704 |
| v28p-jugadores-registro | 1dc1bc265cd4a366759e92df3ade5163d7fe17f316a3344670cadc9e7b6a70eb |

## v28q: Raising Heart como el original y pasivas sólo por disparo

Leon (30/11): Raising Heart más grande y con más área, como en TwilightsEve; el disparo de Ivan ya no lanza Q/W/E/R
sino Raising Heart (poca probabilidad; con técnicas igual); Plumas lanza la Q y sólo con disparos; el resto de pasivas
sólo por disparo (salvo Ivan); el Fénix oculto dentro del huevo, que debe seguirle con sus efectos.
- Medidas del original (w3u h03U/h045/h044/h049/h03V y su disparador): Starlight círculo ×3,4, esfera hasta ×10,
  resplandor ×6, rayo ×7 a 20 %, daño 1000 en 400 a lo largo de 3000; Excellion círculo ×2,5, rayo ×5 a 60 %, 350 en
  300 a lo largo de 2000 (el original daña en 400/300 alrededor de puntos hasta 400/300 delante). RhRayo con las
  proporciones del original (`modelos_v28q.cjs`: 1672 de largo, r 24).
- Ivan: fuera `Ivn_Proc` del disparo; 25 % de las veces que salta la Chispa (cada 2 s como mucho), Raising Heart.
- Fénix: Plumas sólo en `Prc_Golpe`; con 3, `Fnx_Icaro` (m 2) hacia el enemigo, cada 2 s como mucho.
- Cairne: Réplica fuera de las 6 técnicas; sale en `Prc_Golpe` junto a la Marca.
- Tauren: Disparo encantado ya era sólo por disparo.
- Renacer: Fénix a escala 0 en el huevo, 0,75 al acabar (y en el seguro de `Gua_Tick`). El huevo ya movía sus dos
  piezas y el origen de los rayos con el Fénix cada 0,03 s; las partículas ya soltadas se quedan donde salieron.
- `hacer-v28q.sh` rc 0; difieren j y RhRayo.mdx; verify 1603. **Validated**; sin jugar.

| Mapa | SHA-256 |
|---|---|
| v28q | 94da1312451493e89983703bb3517f0e1095109dae8acedd111113acf165a865 |
| v28q-intro-original | d47c9584bdd3c7a7dda983957d32637aa8fe71e6968da40792b162f8a09b0d03 |
| v28q-prueba | 692ebfbbfd64a8c9137b30b1e068472c17bb7f40482a732956e0d021da0135e2 |
| v28q-lan | b591702639d783c817957f03de386aeff856d700d9e2efd0c3b5102383f238ef |
| v28q-jugadores | b7fd8fc133f762b4321076d2186c98dab09e43c2eb57fc575c4c292011c42916 |
| v28q-jugadores-registro | 6fc3ba4c5836831186d1114fedc1ce8958ed5d52953f0c055f4491019da8111b |

## v28r: Raising Heart al doble y Renacer cada 30 s

Leon (30/11): "a la pasiva de kael aumentemos al doble la escala y area, al fenix su pasiva de renace reducir a 30 de cd".
- Starlight: círculo ×6,8, esfera hasta ×20, resplandor ×12, rayo ×14, 1000 en 800 a lo largo de 6000. Excellion:
  círculo ×5, rayo ×10, 350 en 600 a lo largo de 4000. Alturas y distancias delante de la copia ×2.
- Renacer: recarga 30 s (textos al día). `hacer-v28r.sh` rc 0; sólo cambia el j; verify 1603. **Validated**; sin jugar.

| Mapa | SHA-256 |
|---|---|
| v28r | fcf336a87744fc3eebbbc48d47198e55ff06fb8c75046696982aa8769a4ea400 |
| v28r-intro-original | c107dc375187de4f930a143e45167c394e60f11a598165158f655cf688a45dc8 |
| v28r-prueba | 027abde7601c459b5c8038c5c484e206834d6e3185364ee5b562bca9231304e5 |
| v28r-lan | 6b30da7c05aa67621d39b243146c52c2284c897d7a910286635a9fdea6ac5d3f |
| v28r-jugadores | 7021f880c08891704d7d08f9b64b739c0ff60c23f0fa7682617af46ef608ce49 |
| v28r-jugadores-registro | 53eb90ff289616a5f9fe32c667473a0e9b119a7637a3976203645bb8c5cf7d56 |
