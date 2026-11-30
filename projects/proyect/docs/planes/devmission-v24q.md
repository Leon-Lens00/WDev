# Dev Mission v24q y v24r: 2 oleadas por mapa y 7 tiers

Base: v24p (`TerrainDev-Titulo-v24p.w3x`, sha256 63dd2e6f…). Carpeta `Proyect/work/titulo-devmission-20261026/`.
Classic 1.27b, JASS. Pedido de Leon del 26/11/2026; se reparte en dos entregas.

## v24q: flujo (entregada 26/11/2026, sin jugar)

Fuentes: `scripts/v24q.py`, `scripts/prueba_v24q.py`, `scripts/hacer-v24q.sh`, lanzadores `entrar-v24q*.sh`.

| Pedido | Cómo quedó |
|---|---|
| 2 oleadas por mapa, 5 jefes y enemigos; la 2.ª suma el resto | `Ronda_Numero` 5 y 10, `Ronda_Paso` 5; 3 mapas, fin tras el 3.º (sin cambios) |
| Música y rótulos wave 1..6 | `Ola_N` (sube en `Ronda_Siguiente` y `Etapa_Montar`); `Ronda_Tema[Ola_N]`, First Blood y cabecera |
| Subida al pasar de mapa | `Etapa_Subir` (desde `Ronda_AlTerminar`): armas que se tienen al tier del mapa (`Arm_AlDia`); mutaciones de nivel 1 a nivel 2 |
| Sólo se compra el arma extra entre mapas | mano especial de arma nueva sólo al cerrar un mapa; la nueva entra al tier del mapa; sin "Subir tier" en la mano normal |
| 5 mutaciones al azar por rango tras cada wave, sin votación | `Cua_Recuento`: las 5 candidatas de cada grupo suben un nivel; `Cua_Libres` sube el tope hasta tener 5; `Cua_Paso` empieza en 3 (sección bloqueada) |
| Resultado 20 s | `Ronda_Resta` 20; `Mut_Hud` sale a 19,5 s; 5 iconos de 44 px por grupo (`Mut_I5`), título del grupo y una línea "Nombre · Nivel N" por mutación |
| Tienda 45 s | `Ronda_DESCANSO` 45 |
| Sin textos de depuración | fuera "Mejoras del héroe", "Mutación Evo" y "Mutación sorpresa" del chat |
| Misiles 50 % | `Arm_Int[0..5]` × 0,5 (0,4 s) |
| READY 0,75 s antes | voz a 1,15 s |
| Cajas de élite | el cargador base no cambia; la caja suma un cargador al cartucho hasta 10 cargadores (15 → 30 → … 150) y uno a la reserva; la zona verde deja al menos un cargador sin quitar lo sobrante; la recarga no resta si el cartucho supera el cargador |
| Vida del controlador | `Ctrl_Vida`: misma vida máxima que el héroe en cada paso de RapidPair |
| Jefe siguiente en la bolsa | la bolsa del jefe (no la del élite-jefe) frena al siguiente (`Jefe_Espera` en `killGatePassed`); al cogerla o a los 60 s sale en ese punto; no parpadea; si caduca cuenta como perdida y no da oro |
| Vida por mapa | tras `Mut_Vida`: comunes +100 %, élites +50 %, jefes +35 % por mapa pasado (sustituye el +50 % de comunes de v24n) |
| Intro | selección de héroe al momento (sin esfera ni espera de 5,6 s); tras elegir, fundido a negro 1 s y entrada (`Esc_Entrar`), sin la presentación de Nereus |

Hashes (sha256):
- `TerrainDev-Titulo-v24q.w3x` 795d3e452795a2cdad5736851b633f4d6c5fc6357a2e3a7665e00c3297e980d0
- `TerrainDev-Titulo-v24q-intro-original.w3x` 8bebff5882f62122bfaa7ebebfa2e05a082a054f862476f08678796457ee463d
- `TerrainDev-Titulo-v24q-prueba.w3x` bf86cfe4a2d007f07a3489f944c8b1d8f850f0908978445a7e1eb60114537226

Estado: **Validated** (pJASS de los tres j, dos pasadas idénticas, reextracción por hash, `mpq verify`, sólo cambia
`war3map.j`). No jugado. La -prueba registra en `CustomMapData/lat/v24q-1.txt`: oleada total, mutaciones con nivel,
subida por mapa, jefe que espera/sale en la bolsa, cajas de élite y vida de élites y jefes.

Por comprobar al jugar: tamaño de las 5 líneas del cuadro de mutación; que el jefe no quede dentro de un obstáculo al
salir en la bolsa; ritmo de las oleadas con 5 jefes.

## v24r: 7 tiers en armas y mutaciones (entregada 26/11/2026, sin jugar)

Base: v24q. Fuentes: `scripts/v24r.py`, `scripts/prueba_v24r.py`, `scripts/efectos_v24r.cjs`, `scripts/hacer-v24r.sh`,
lanzadores `entrar-v24r*.sh`; modelos en `modelos-v24r/`.

| Pedido | Cómo quedó |
|---|---|
| 7 tiers de armas | índice `w = c*7 + t - 1` en todo el j (Arm_W, bala, sonido, cadencia, recarga, tiendas, cartas, subida); arrays literales de armas y `Son_Arma` reindexados; topes de tier a 7 (Subir tier, `ArmC_Subir`, `ArmC_Des`, `Arm_AlDia`, `Cua_Hacer`, mano del héroe) |
| Armas T7 (8000 oro) | Starstreak, KRISS Vector, HK416, CheyTac M200, AA-12, Karambit táctico, DM51; daño ~1,6× el T6 en las de fuego; misil T7 también a la mitad de intervalo; sonido del T6 |
| T6 naranja, T7 rojo | `Arm_TierTexto` T6 `fd7a00`, T7 `fd0006`; `Arm_ColorTier` 6 = Orange; mutaciones igual (`Mut_TierCol`/`Mut_TierRGB`) |
| Balas naranjas | Shot, Shot II y Firebrand Orange ya estaban; nuevas: Daemonic Arrow Orange (+2 texturas), Chain Grenade Orange (Vinz, sin luz), `InterceptorShellNaranja` (tono de la roja), BalaLigera Sub/Fus/Fra/Esc_Orange. Todas con Death 0,3 s como las rojas; T7 usa las rojas |
| Mutaciones a 7 niveles | `Mut_Val` 1, 2, 3, 4, 5, 7, 9; tope 7 en `Mut_Subir`, `Car_MutLibre`, `Cua_Libres`; textos "/7"; `Mut_Parte` corrige el valor 7 (octavo, antes decía noveno) |

Comprobaciones de los modelos (en `efectos_v24r.cjs`): acortar2 sobre la Daemonic Arrow Red de balas-colores y
sin_luz + acortar2 sobre la Chain Grenade Blue de Vinz dan el mismo sha256 que las del mapa; el cambio de color de
BalaLigera sobre `_Yellow` reproduce la `_Red`. Texturas naranjas 256 y 64 px.

Hashes (sha256):
- `TerrainDev-Titulo-v24r.w3x` 06276a516e948a86d60a244c7b836c6c901a33ffb1f51213724d995d01690d55
- `TerrainDev-Titulo-v24r-intro-original.w3x` 94d6437a018dd77d74e4bd713c7153c35dd221c0090b1ec9c142826254550633
- `TerrainDev-Titulo-v24r-prueba.w3x` 986d290133b9b2a6d520713cbe517f32ab9521903db8c9d64d96a9c5ff6c0d6e

Estado: **Validated** (pJASS de los tres j, dos construcciones idénticas, reextracción por hash del j y de los 9
imports, `mpq verify`, sólo cambia `war3map.j` y se añaden los 9). No jugado; modelos naranjas no vistos en el juego.
Registro de la -prueba en `CustomMapData/lat/v24r-1.txt` (el de v24q-prueba).

Límites: con 3 mapas los tiers automáticos llegan a T3 (`Arm_Req(t) = t - 1`); T4-T7 sólo se ven con más mapas o en
pruebas. La tienda vieja y la del tutorial (apagadas) siguen con 6 filas. La carta Subir tier a T6/T7 sigue con la
calidad 6 (roja).

## v24s: cartas a 7 tiers (hecho, sin jugar)

Fuentes: `scripts/v24s.py`, `prueba_v24s.py`, `hacer-v24s.sh`, `entrar-v24s{,-intro-original,-prueba}.sh`. Parte de
v24r y sólo cambia `war3map.j` (sin imports nuevos).

- `Her_Tabla` pasa a 7 calidades: índice `x*7+q` (205 valores efectivos reindexados desde Tec_Init, Cua_Construir y
  V24k_Cartas, que gana). T6 = T5 + d y T7 = T5 + 2d, con d = T5 − T4 (extrapolado; cartas 117 y 118: 2 y 3). Las de
  valor constante (24, 80, 81, 82) no cambian.
- Colores: calidad 5 (T6) naranja 253,122,0; T7 rojo; la maldita lila pasa a `Her_ColorTxt(9)`. `Her_Tinte` q5 naranja.
- Tiradas: normales siguen hasta T3; compradas (`Her_TiraCalBruto`) llegan a T6 (r>105) y T7 (r>115). Subir tier de
  Armas usa `Her_Cal = t − 1`; técnicas siguen con 6 niveles y su T6 sale naranja (`Tec_Cal` 5). `Cua_Hacer` admite
  hasta calidad 6.
- Al pasar de mapa (`Etapa_Subir`), `Her_SubirT1(p)` sube a T2 cada carta T1 del registro Pan (no técnicas, malditas,
  Rara 85 ni de valor fijo, tomadas como Únicas) aplicando sólo la diferencia (`Her_SubirCarta`, casos especiales para
  evasión, Vampirismo, Imán y NMag). No vuelve a contar la carta (`Car_Contar`). La -prueba registra `cartasT1=` en
  `lat\v24s-1.txt`.

Estado: **Validated** (pJASS correcto en las tres; reextracción del j por hash; `mpq verify`; sólo difieren
`war3map.j`, `(attributes)` y `(listfile)`; dos construcciones con sumas iguales). No jugado.

| Mapa | SHA-256 |
|---|---|
| TerrainDev-Titulo-v24s.w3x | 6ae976b34e8107a2f7e3295bee6b061f26544b4168c3113e56cfb48c063bb0af |
| TerrainDev-Titulo-v24s-intro-original.w3x | 277379ed168d6c75dcb6857e9542c2b073960e29ed3e06a2910ce310543b6fd7 |
| TerrainDev-Titulo-v24s-prueba.w3x | 33d351af8dab0c3659081d51c2f8e15ced08539e81bdcea9f0f742ff8fb83dcc |

Sin comprobar: que la subida T1→T2 se vea en el panel de cartas, los valores T6/T7 en partida, y el equilibrio.

## v24t: jefe siguiente al coger la bolsa (hecho, sin jugar)

Aviso de Leon (26/11, jugando v24s): al coger la bolsa del jefe anterior el siguiente no salía hasta que no quedaban
refuerzos ni enemigos de la oleada. Causa: `s__Wave_killGatePassed` exige `toKillRemaining <= killGate` (sólo jefes por
matar) además de la bolsa (`Jefe_Espera`, v24q). Fuentes: `scripts/v24t.py`, `prueba_v24t.py`, `hacer-v24t.sh`,
`entrar-v24t{,-intro-original,-prueba}.sh`.

- `Jefe_Libre` (bolsa cogida o caducada) deja pasar sin contar muertes al jefe con `killGate == Jefe_Pend` (el
  siguiente). Se apaga al salir el jefe y al empezar la oleada. El primer jefe de la oleada no cambia.
- Con `Jefe_Libre` el jefe tampoco espera al tope del mapa (`DevWave_Limite`) ni al de bot: con topes llenos sólo puede
  salir él, con el dueño por defecto (8) si ningún bot tiene hueco. La presentación sigue igual (unos 6 s).
- La -prueba registra `jefe tras bolsa pend= porMatar= enMapa=` en `lat\v24t-1.txt`.

Estado: **Validated** (pJASS, reextracción, `mpq verify`, sólo cambia `war3map.j`, dos construcciones iguales). No jugado.

| Mapa | SHA-256 |
|---|---|
| TerrainDev-Titulo-v24t.w3x | 879fc128f2875bf783eef7f76c7de1587075a293fede4aff39d0a72a6af55955 |
| TerrainDev-Titulo-v24t-intro-original.w3x | 79d5e064fe744bb96cbf04ad9902b8b102893387969bdcf5b98351a0d5f6ee2d |
| TerrainDev-Titulo-v24t-prueba.w3x | 5c618b2e33546486a96c74d044655d21d85278c1340f4c89f6b5c238c6ff6900 |

## v24u: oleadas por fases, munición con el jefe, 60 s, panel (hecho, sin jugar)

Pedido de Leon (26/11, tras jugar v24s/v24t). Fuentes: `scripts/v24u.py`, `prueba_v24u.py`, `hacer-v24u.sh`,
`entrar-v24u{,-intro-original,-prueba}.sh`.

- Oleadas por fases (respuestas de Leon: el jefe trae anteriores + las suyas; el siguiente al coger la bolsa; la 2.ª
  oleada empieza con los tipos 0-4). `DevWave_Slots` empieza con la oleada antigua k0 = max(1, n − 5) (tipo 0 en la
  1.ª; tipos 0-4 en la 2.ª) y pone jefes k0..n−1, sin el jefe-élite del tipo 0. Al matar todo sale el jefe k0; cada
  jefe, al salir (`DevJefe_Aparece`), añade con `DevWave_Entrada(w, k + 1)` las unidades de la oleada antigua k + 1
  (grupos 700 + k, mismo reparto que antes). `DevWave_NTipos`, la élite por muertes (`DevWave_EliteE`) y
  `DevWave_Total` siguen a la fase.
- Al salir cada jefe, `ArmC_Municion` (munición llena en todas las armas de todos).
- `Ronda_DESCANSO` 45 → 60 s.
- Panel de resultado de Mutación Evo: por mutación "n. Nombre · Nivel N" con el color del nivel y debajo su
  descripción en gris claro, partida a 34 bytes (`Mut_Envolver`); renglón vacío entre mutaciones. 1-3 en `Mut_DT`,
  4-5 en `Mut_DT2`, calculados una vez por muestra (`Mut_Textos`); letra 0,0135 (14 px); caja `DS1W` de 400 de alto
  con el borde de arriba en el mismo sitio.
- La -prueba registra `fases n= k0= unidades=` y `entrada tipos= total= porMatar=` en `lat\v24u-1.txt`.

Estado: **Validated** (pJASS, reextracción, `mpq verify`, sólo cambia `war3map.j`, dos construcciones iguales). No jugado.
Sin comprobar: que el texto quepa en la caja con descripciones largas, el estirado del marco `DS1W` y la cantidad total
de unidades (cada jefe trae una oleada antigua entera, más que antes).

| Mapa | SHA-256 |
|---|---|
| TerrainDev-Titulo-v24u.w3x | 6a8316ddbf611f0f44c4f760340bd7278724a8997cb9f315db5b20763adf5ed7 |
| TerrainDev-Titulo-v24u-intro-original.w3x | 593b162b6132d43c3fc6caf72671e7f6e5cdf074089afa3ca0d3565a6e5e2e45 |
| TerrainDev-Titulo-v24u-prueba.w3x | cb6f14ae14b55f7db1ec72ab4a77b8a83626301cb6ab63a0161dc1137d6752ac |

## v24v: luz con el jefe, fases a la mitad, aviso y READY (hecho, sin jugar)

Pedido de Leon (26/11). Fuentes: `scripts/v24v.py`, `prueba_v24v.py`, `hacer-v24v.sh`, `entrar-v24v{,-intro-original,-prueba}.sh`.

- READY: escala 0,29 → 0,40; voz a 0,65 s (antes 1,15).
- Batería: ilimitada en la oleada; al salir el jefe (`Luz_JefeEmpieza`) `Bat_T` = 30 para todos y se gasta (Bat_Pilas
  la alarga); últimos 10 s por pasos BatLuz5..0. El jefe lleva BatLuz al revés según el jugador con menos luz (4..0 →
  0..4, apagado → 5). Al morir el jefe (`Luz_JefeFin`): `Bat_T` = 100 e ilimitada. Pacto de sombras sigue limitado.
- Aviso local: "PERDIENDO ILUMINACIÓN" (0,040, rojo, parpadea 4 veces/s) y "Aproxímate al jefe" en el centro, mientras la
  luz del jugador está apagándose o apagada y está a más de 1750 del jefe vivo (Leon: sin límite de tiempo).
- Fases (respuestas de Leon): vuelve el jefe 0 (élite-jefe); fase k = oleada antigua k + 1; su jefe sale con más de la
  mitad de la fase muerta (`Fase_Muertos`, `Jefe_Libre`); la bolsa del jefe (también de la élite-jefe) trae la fase
  siguiente (`Fase_Siguiente`), no el jefe. Sin refuerzo de entrada (v24u) y sin salir donde la bolsa. Munición llena al
  salir el jefe sigue. 2.ª oleada: empieza con la oleada antigua 6 (tipos 0-5) y jefe 5 a la mitad.
- -prueba: `fase`, `mitad`, `luzJefe` en `lat\v24v-1.txt`.

Estado: **Validated** (pJASS, reextracción, `mpq verify`, sólo cambia `war3map.j`, dos construcciones iguales). No jugado.
Sin comprobar: radio real de BatLuz en el jefe (escalado), luces totales (8 como máximo), lectura del aviso.

| Mapa | SHA-256 |
|---|---|
| TerrainDev-Titulo-v24v.w3x | b0196b204cf58d057edc8fa6589d24941f57892af49d482b2e604e26e700aeab |
| TerrainDev-Titulo-v24v-intro-original.w3x | 49e10486a0286c99bf997e959357d938a24e6d75c3272fac7f9d02b02e677efe |
| TerrainDev-Titulo-v24v-prueba.w3x | d18921fcb3c549375fef7006e3a68de9c6eacb0fefc74720629d4718d4236dd0 |

## v24w: aviso en un renglón, barra de batería y luz del jefe en una pieza (hecho, sin jugar)

Tras jugar v24v (Leon, 26/11, captura): el título se partía en dos renglones, la barra bajo la vida estaba vacía y el
jefe 2 no se iluminaba. Fuentes: `scripts/v24w.py`, `prueba_v24w.py`, `hacer-v24w.sh`, `entrar-v24w*.sh`.

- Título: dos texttags contiguos "PERDIENDO" (x 700) y "ILUMINACIÓN" (x 943), 0,040, y 330; a 0,040 un solo texttag
  de ~520 px pasa del ancho que envuelve el motor (~508 px). +1 texttag por jugador.
- Barra de batería también sin Pacto (`Bat_Pct`): ilimitada llena con "Batería ilimitada"; con el jefe % de sus 30 s,
  rojo desde los 10 s. Pacto igual.
- Luz del jefe: BatLuz iba pegado al jefe escalado (élite-jefe × 4) y la luz (pivote a 400, alcance 825-1500) subía
  fuera de alcance del suelo (causa deducida, no medida). Ahora en una pieza 'dumi' a escala 1 (`Luz_JefeU`) que lo
  sigue cada 0,03 s. -prueba: `piezaLuz` en `lat\v24w-1.txt`.

Estado: **Validated** (pJASS, reextracción, `mpq verify`, sólo `war3map.j`, dos construcciones iguales). No jugado.

| Mapa | SHA-256 |
|---|---|
| TerrainDev-Titulo-v24w.w3x | 01cabf603d35a46e70c78229a9160d04ed0ba084b3bab1b9988ebe9200187ed9 |
| TerrainDev-Titulo-v24w-intro-original.w3x | ebe4c4aded000220d8c9259a5c95ce24a16ae4c586ba0b6cd94451173d28daf1 |
| TerrainDev-Titulo-v24w-prueba.w3x | 4e144e56dc60b8d14cb132da33677c716f3dfbd0b1946edc6a5b21461dc3daf4 |

## v24x: noche más oscura (hecho, sin jugar)

Leon (26/11, captura de v24v): "hazlo más oscuro el escenario... más noche la hora del juego". A las 0 h el modelo de
día y noche (v14zi) ya está casi en su mínimo (luz directa y ambiental 0,05), así que `scripts/noche_v24x.cjs` añade
una meseta a las 23,0 h con ambas a 0,02 (mismo color) y `v24x.py` pone la noche de la partida a esa hora
(`Noche_Hora`). Tutorial (0 h), día (3,0 h) y tarde (18,8 h) sin cambios. Cambian `war3map.j` y los dos DNC
(`noche-v24x/`). Incluye v24w (aviso, barra y luz del jefe), que Leon aún no había abierto.

Estado: **Validated** (pJASS, reextracción del j y de los dos modelos, `mpq verify`, modelos reproducibles). No jugado:
falta ver si 0,02 es lo bastante oscuro o demasiado.

| Mapa | SHA-256 |
|---|---|
| TerrainDev-Titulo-v24x.w3x | 46edb5104c1f4a2d0e2dbf6ddca6f2c8a51955e0c14223eba2172f11a3f4b773 |
| TerrainDev-Titulo-v24x-intro-original.w3x | 9d2451d661bd386ba7e6ba4f975e1835288327f9c93118281d825bfbccccabab |
| TerrainDev-Titulo-v24x-prueba.w3x | 3e5f60924c8445f06851a54b3ea2bd223830702877fb400c57ba17d8173677b9 |

## v24y: mitad de enemigos comunes, más vida y Curtidos (hecho, sin jugar)

Leon (26/11), tras el análisis de cantidades (8 jugadores: 740 comunes en la última tanda, siempre al tope de 120):
reducir un 50 %, comunes algo más tanques y rehacer la mutación que también reducía. `scripts/v24y.py`:

- Tandas (`Mut_Cantidad`) y llamadas del jefe (`DevJefe_Aplicar`, `e = (o + 1) / 2`) a la mitad, mínimo 1. Élites y
  jefes igual.
- Comunes (también los de llamadas) ×1,5 de vida sobre la anterior: `f = 1,5 × (f + 2) − 1` en `Mut_Aparece`.
- Tope en el mapa `min((5 n J + 1) / 2, 60)` (antes máx. 120): 1 jugador 13/25, 8 jugadores 60/60.
- "Pocos pero fuertes" → "Curtidos": no cambia la cantidad; comunes +25 % de vida y daño por nivel.

Cuentas (tanda [llamada 1/llamada 2], suponiendo 2 llamadas por jefe):
- 1 jugador O1: 2 [2/4], 4 [9/9], 7 [16/20], 10 [30/30], 14 [42/48]; O2: 19 [7/14], 25 [24/24], 32 [36/45], 40 [60/60],
  49 [77/88]. Las llamadas siguen pesando más que las tandas con 1 jugador.
- 8 jugadores O1: 14, 30, 50, 74, 104; O2: 140, 184, 236, 298, 370 (mismas llamadas); pico en el mapa 60.

Estado: **Validated** (pJASS, reextracción, `mpq verify`, sólo `war3map.j`, dos construcciones iguales). No jugado.

| Mapa | SHA-256 |
|---|---|
| TerrainDev-Titulo-v24y.w3x | 9cd5d85fa08a6a7aa2ea9b84aa447be837f598fbb45adabd6b8e0bea2cf9be25 |
| TerrainDev-Titulo-v24y-intro-original.w3x | e421a15c0cb9ac85846987a1052361735028d2b473af93bc45ec089e34ba0ff9 |
| TerrainDev-Titulo-v24y-prueba.w3x | 5e5f85eaf85e26b76172ae5b3c350ad4f72878326c4a59c1ef98a935d067039c |

## v24z: tandas de número fijo con tipos sorteados, llamadas y élites fijas (hecho, sin jugar)

Leon (26/11): número fijo por tanda con 1 jugador y un porcentaje por jugador; tipos por probabilidad; élites fijas.
Números elegidos con Leon (propuesta 6..24, +50 % y otro +50 %; +25 % por jugador). `scripts/v24z.py`:

- Tanda m (oleada antigua m): `3,375 × (4 + 2 m) × (1 + 0,25 (J − 1))`, Horda aparte. 1 jugador: 20, 27, 34, 41, 47 |
  54, 61, 68, 74, 81. 4 jugadores (×1,75): 35, 47, 59, 71, 83 | 95, 106, 118, 130, 142. 8 jugadores (×2,75): 56, 74, 93,
  111, 130 | 149, 167, 186, 204, 223.
- `DevWave_Sorteo` (azar común) reparte en los grupos 700 + k: tipo del jefe de la tanda 35 %, resto a partes iguales.
- Llamadas del jefe: `20,25 × (1 + 0,25 (J − 1))` (20 / 35 / 56) sorteadas igual; ya no crecen por llamada.
- Élites: 2 por aviso y 2 en la primera llamada; dueño de la bolsa por turnos (`DevWave_EliteRR`).
- Tope: `min((25 + 3 (n − 5)) × (1 + 0,25 (J − 1)), 60)`: 25/40 con 1 jugador, 44/60 con 4, 60 con 8.
- Sigue la vida ×1,5 de comunes y Curtidos (v24y). La vida de las élites no se escala por jugadores (pendiente de ver).
- -prueba: "llamada" en `lat\v24z-1.txt`.

Estado: **Validated** (pJASS, reextracción, `mpq verify`, sólo `war3map.j`, dos construcciones iguales). No jugado.

| Mapa | SHA-256 |
|---|---|
| TerrainDev-Titulo-v24z.w3x | 532db0b598df6c9109131acb7f6f6256b304535240bb512fe0ed89150e6a53f2 |
| TerrainDev-Titulo-v24z-intro-original.w3x | 26428949499189d2e8ebe1307d7defded82c1d1e48f3e2f58545a00d89d9ec2d |
| TerrainDev-Titulo-v24z-prueba.w3x | 48428f9778670c51f9a624416a7927ec77dcd78f26089b6615d63bf1af018779 |

## v25a: llamadas del jefe más seguidas (hecho, sin jugar)

Leon (26/11): con la llamada fija, más constante. `scripts/v25a.py`: la primera sigue a los 15-20 s de salir el jefe;
las siguientes cada 20-25 s (antes 41,5-51,5). Sólo cambia `war3map.j`.

Estado: **Validated** (pJASS, reextracción, `mpq verify`, dos construcciones iguales). No jugado.

| Mapa | SHA-256 |
|---|---|
| TerrainDev-Titulo-v25a.w3x | 13b5de85b6caabac0bd3e93d8a17575f44221d54b751b35f613d0c2fffcfe054 |
| TerrainDev-Titulo-v25a-intro-original.w3x | bf4f46c9237fab2989d555e82d4f823c8cac98c740208413196d374c0717ff76 |
| TerrainDev-Titulo-v25a-prueba.w3x | cc0466d1186b83b20d788b3ee9f193715ddb3430f5d6312a6bace131be6e35be |

## v25b: las llamadas del jefe salen del jefe (hecho, sin jugar)

Leon (26/11): las unidades de la llamada ya no aparecen en los puntos `nPto` ni alrededor del héroe; salen del centro
del jefe, sin efecto previo pero con su efecto de salida. `scripts/v25b.py`, en `s__Wave_trySpawn`: si el slot es de un
grupo 800..899 y el jefe está vivo y visible (`DevWave_DesdeJefe`), la posición es la del jefe, la reserva se ejecuta a
los 0,01 s (antes 1,5 s, el tiempo del efecto previo) y `WaveSpawnFx__OnReserve` guarda el fxId (MassTeleportTarget a
la salida) sin crear el efecto previo. Sin jefe, la llamada usa los puntos y efectos de siempre. Tandas y élites no
cambian. La -prueba registra `desdeJefe grupo= x= y=`. `CreateUnit` coloca cada unidad en el hueco libre más cercano al
jefe (motor), no se mide en estático.

Estado: **Validated** (pJASS, reextracción, `mpq verify`, dos construcciones iguales). No jugado.

| Mapa | SHA-256 |
|---|---|
| TerrainDev-Titulo-v25b.w3x | 001a4f38bc4c851ce3a4efbf6b8007b7ac961d150fa572505d04080cc98ecee0 |
| TerrainDev-Titulo-v25b-intro-original.w3x | a5c786995992176a9299e49a587d1b083a8ab49d77bd92e9adc4e896c16e4fe4 |
| TerrainDev-Titulo-v25b-prueba.w3x | b897ba5ee25b169334b7954bf12e425af0215117b3aa13eeabe64e1238135558 |

## v25c: tope por fase, goteo y reparto por jugador (hecho, sin jugar)

Leon (26/11), tras la tabla de topes. `scripts/v25c.py`:
- Tope por fase m (DevWave_Entrada): `(8 + 0,5 × tanda de 1 jugador) × (1 + 0,25 (J − 1))`, máx. 90. 1 jugador:
  18 22 25 29 32 | 35 39 42 45 49; 4: 32..55 | 61..85; 8: 50..87 | 90. Antes 25/40 por oleada, máx. 60.
- Goteo: intervalo `0,25 / (1 + 0,25 (J − 1)) / (1 + Cua_Activa[9])`: 4/s con 1 jugador, 7/s con 4, 11/s con 8 (antes 10/s).
- Reparto: los comunes (grupos 700..899) se asignan por turnos al jugador con cupo libre (cupo = ⌈tope / jugadores⌉;
  si todos llenos, el que menos tiene). Persiguen a ese héroe (clave 1 de DevWave_HT, como las élites) y salen cerca:
  15 % a 400-800 del héroe, si no el nPto más cercano de 8 al azar (a más de 500 si hay). Las llamadas siguen saliendo
  del jefe pero también se asignan. Cuenta DevWave_RepN (clave 6): baja al morir/retirarse y si la reserva falla; vuelve
  a 0 al empezar cada oleada. Élites y jefes sin cambios. El límite de 40 sigue siendo por dueño enemigo (6 dueños).
- La -prueba registra `tope fase= tope= tanda= rep0= rep1= cerca=`.

Estado: **Validated** (pJASS, reextracción, `mpq verify`, dos construcciones iguales). No jugado; el reparto toca
la persecución de los comunes (antes al héroe más cercano) y conviene probarlo en LAN con 2 jugadores.

| Mapa | SHA-256 |
|---|---|
| TerrainDev-Titulo-v25c.w3x | 1a302a8b223cce3bef66c88b827058c7e99dc4bace199bf2e03c4a9d174d7152 |
| TerrainDev-Titulo-v25c-intro-original.w3x | 25448dca8e444c08511d15928c2e5ae8edc3a98338ad473a586a5b64907ef9f4 |
| TerrainDev-Titulo-v25c-prueba.w3x | 6ea3ae812f674ee3d245539069d67881bf677fdb1543441fd247012543895c02 |

## v25d (26/11/2026), sobre v25c

Pedido de Leon: recargas más cortas, premio al matar un jefe y refuerzos lanzados.

- **Recargas**: los 50 puentes de habilidades de personaje (AGk, AFz, ATr, ANa, ATb, ACb, AKp, AVp, AVt) pasan
  al 65 % de su recarga; los que van en la R, al 50 %. Se cambian también el texto del botón (aub1) y los 50
  textos del libro V (`Hab_L`). Power Up de Trunks (ATr1) decía 30 s pero su recarga real era 10 s: el texto
  pasa al valor real, 6,5 s. Fuente: `scripts/objetos_v25d.py` y `v25d.py`.
- **Premio del jefe**: al morir cada jefe (`DevJefe_Muere` → `Premio_Dar`, con un hilo por jugador en
  `Premio_Jug`), cada jugador gana 4 mejoras al azar, sin elegirlas:
  - 2 de Armas: salen de una mano de `ArmC_Cartas` sin malditas. La mano guardada se restaura después.
  - 2 técnicas que aún se puedan subir (`Tec_Puede`).
  - Si faltan cartas, Filo o Afilado (`Car_Filo`).
  - Se aplican igual que al elegirlas (`ArmC_Efecto` / `Her_Aplicar` + `Pan_Registrar`) y suben el nivel de
    la carta (`Car_Contar`).
- **Panel del premio** (`Premio_Hud`):
  - Sube desde abajo en 0,5 s, dura 10 s y baja en 0,5 s.
  - Título en amarillo: "¡Jefe derrotado! Recompensas". Debajo, 4 cajas `DS1V` con icono, nombre en el color
    del tier y descripción.
  - Usa 9 textos locales, que sólo existen mientras se ve.
  - Mientras está el cuadro de resultados (`Punt_T`), espera.
  - Se oculta con la tienda o las cartas abiertas.
- **Refuerzos lanzados**:
  - Al reservar un refuerzo que sale del jefe, `DevWave_Destino` elige un ángulo al azar y una distancia de
    550 a 950 con línea libre (`DevWave_Abierto`).
  - Hay 8 intentos, cada uno un 8 % más corto. Si ninguno sirve, el refuerzo no se lanza.
  - Al aparecer, `Lanz_Empezar` lo lleva hasta ahí en 0,6 s frenando (1 − (1 − a)³), con la unidad pausada.
- **Prueba** (`lat/v25d-1.txt`): conserva los registros de v25c, incluido "tope" con los cupos de los jugadores 0
  y 1 para la prueba LAN del reparto, y añade:
  - "premio": cartas y renglones de la descripción;
  - "panel": cuándo se ve y cuándo se oculta;
  - "lanza": distancia de cada lanzamiento.

| Mapa | SHA-256 |
|---|---|
| v25d | c9a3b29b8a09516eb2fa4a153508cbd2e4c7378d141d94b2026139d9ab3f892b |
| v25d-intro-original | 48362a129da86c3b6b7fa643c2edaed99911c7b0f0b12e7256b44c748cbac255 |
| v25d-prueba | 8ebbdadfc1f3ec7e6e5ab14a885a960a7088c17f3ae12bd496e44a207efbdce1 |

**Estado: Validated.**
- pJASS correcto en los tres mapas.
- j y w3a reextraídos e idénticos.
- `mpq verify` correcto.
- Sólo difieren `war3map.j` y `war3map.w3a`.

**Sin jugar.** Falta comprobar:
- la posición y el tamaño de las cajas y los textos del panel;
- el lanzamiento en el terreno;
- que las recargas nuevas se ven en los botones.

## v25e (26/11/2026), sobre v25d

Leon confirma la regla:
- Las cartas de nivel 2 sólo entran cuando ya no quedan de nivel 1 para completar la mano de 5. Las manos ya
  lo hacían.
- Las armas suben solas al tier del mapa (`Etapa_Subir` → `Arm_AlDia`).
- Un arma nueva elegida entre mapas entra al tier del mapa. La etapa sube antes del descanso, y en el caso de la
  carta 87 `ArmC_Efecto` llama a `Arm_AlDia`.

Corrección del premio del jefe (`Premio_Jug`):
- **Armas:** cada una de las 2 cartas sale de las de nivel más bajo de la mano (`Car_Nivel`), y el nivel se
  recalcula tras aplicar la primera.
- **Reserva:** antes era Filo sin mirar su nivel. Ahora es `Car_Heroe`, la carta del héroe del nivel más bajo
  (Afilado si no queda ninguna), y se usa cuando no hay cartas de Armas o técnicas que subir.

| Mapa | SHA-256 |
|---|---|
| v25e | 7107f416578d17d5dae154fd3ea9a3f2fb871a0a61c95286e03fcaa81c7705e7 |
| v25e-intro-original | 94cf404836d8e50ff624c8144f1310b1e6357d733ff214ff8e0a9a70979693e6 |
| v25e-prueba | 5e2d4777a5ebd51bb1bdda840dcbe5fb8fd542a73ef547a4f21bee364d207242 |

**Estado: Validated.**
- pJASS correcto.
- j reextraído e idéntico; `mpq verify` correcto.
- Sólo difiere `war3map.j`.

Sin jugar. El registro de la prueba es `lat/v25e-1.txt`.
