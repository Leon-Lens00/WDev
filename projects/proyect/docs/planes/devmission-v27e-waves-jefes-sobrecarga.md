# Dev Mission v27e: 5 waves por mapa, dos jefes con portal y sobrecarga

Estado: **En implementación** (28/11/2026; Leon aprobó la integración completa).
**Alcance:** todo esto es para el modo viaje (Rush). La sobrecarga sustituye la munición sólo en Rush; el modo normal
conserva la munición y todo lo suyo (cajas de cargador, munición al matar jefe, zonas `nPtB`, Abastecer, recarga).
Base prevista: v27d (`TerrainDev-Titulo-v27d.w3x` `724eba93…`, j en `work/titulo-devmission-20261026/v27d/`).
Objetivo Classic 1.27b, JASS, sin Blz/Frame/Lua.

## Waves

1. Cada mapa pasa de 10 tandas (`Rush_Tanda` 1..10) a **5 waves**. Los tiers no cambian: van por mapa.
   **Tipos por wave:** cada wave nueva junta los tipos de unidades normales de dos tandas antiguas (wave 1 = tandas 1 y
   2, wave 2 = 3 y 4 … wave 5 = 9 y 10). Los 10 jefes de las tandas pasan a 2 por wave en ese mismo orden.
2. **Enemigos base con 1 jugador:** −35 % de unidades por tanda (ahora 1,6875 × (4 + 2 m)) y **vida ×2,5**
   (100 → 250).
3. **Unidades por jugador de más:** +15 % (ahora +25 %, `0.25 * (DevWave_Jug - 1)` en la tanda, el tope, el goteo y las
   llamadas).
4. **Sin cofre:** al morir los jefes de la wave, la siguiente empieza sola. Se quita la espera de la bolsa
   («jefe espera bolsa», «jefe suelto cogida»).
5. **Cajas:** se regeneran en cada wave (ahora cada 2) y van saliendo poco a poco: pocas en la wave 1 y todas activas
   en la 5. Las cajas **curan por completo**.
6. **Música:** la segunda entra al salir el jefe de la wave 3.
7. **Sonido de fin:** la voz que ahora suena siempre en la última muerte de la wave (`Peru_Final`, v23n, con su texto
   encima de la unidad) sonará cada vez que muere un jefe. Se borra la voz 0, la que saca el texto «¡Música,
   música!» (`Peru_Txt[0]`, su sonido `Peru_H[0]` y su duración): sale del grupo de voces y se renumeran o saltan
   las demás.

## Dos jefes al final de cada wave

8. Al limpiar la wave salen **los dos jefes**. Su vida es la de la tanda actual w + 5 (w1 = tanda 6 … w5 = tanda 10;
   ahora 2000 + 169 (t − 2), luego +65 %/mapa, −30 % Rush y × jugadores).
9. **Jefe 1, élites:** cada 30–35 s llama **3 élites + 1 por jugador activo**, élites comunes surtidas de la wave actual y de las anteriores del
   mismo mapa (nunca de waves posteriores). Llevan la misma vida, para que no salgan frágiles.
10. **Jefe 2, refuerzos:** cada 30–35 s llama **15 unidades normales**, más resistentes.
    **Con más jugadores:** refuerzos y portales suman **+1 enemigo por jugador activo** (no el +15 % de las waves).
    **Primera vez:** la primera llamada y el primer portal salen a la mitad de su intervalo.
11. **Vida de los refuerzos** (élites del jefe 1, refuerzos del jefe 2 y unidades del portal): **×2,5** y la misma para
    todos, según la wave actual (ligeros en la w1 y fuertes en la w5). No usan la vida distinta de cada tipo.

## Portales

12. **Cada jefe** lanza un portal con su animación de ataque, como un misil en arco, hacia un punto de aparición
    (`nPto`) cercano. El modelo es el portal morado circular nativo del juego.
13. Cada portal saca **5 enemigos cada 10 s** (+1 por jugador activo). **Cada jefe lanza un portal nuevo cada 20–25 s**
    (el primero a la mitad), hasta **3 portales a la vez por jefe, 6 con los dos** (confirmado).
14. Un portal desaparece **sólo al morir el jefe que lo lanzó**.
15. **Origen:** en la wave 1 del primer mapa, enemigos de su misma wave. Desde la wave 2, un mapa ya jugado elegido al
    azar. Trae **5 tipos al azar** de entre todos los tipos de ese mapa (algunos mapas, como VP, tienen más de 10).
16. Encima del portal aparece el **nombre del mapa** del que vienen (un texttag por portal, dentro del tope de 100).

## Enemigos y jugadores

17. Fuera la mutación **Espinas** (`Cua_Activa[13]`, `Esp_Tr`/`Esp_Dano` y su versión Rush en comunes).
18. Fuera **toda curación por segundo del jugador**: Vampirismo (robo de vida, curación al matar, regeneración; v24k,
    `Cua_Nom[123]`), su regeneración cada 0,1 s y similares.
19. **Runa de las élites** (`nbm0`, v26n): +1 de vida máxima (ahora +2).

## Armas: sobrecarga en lugar de munición

20. Sin munición: cada disparo sube la **barra de sobrecarga**, que baja con el tiempo.
21. Al tope, el arma **no dispara hasta que la barra baja a 0**.
22. Con cualquier arma, disparando sin parar a su intervalo (`Arm_IntJ`), se llega al tope en **13 s**.
23. **Enfriamiento:** del tope a 0 en **3,5 s**, en todas las armas. Calor por disparo = `Arm_IntJ × (1/13 + 1/3,5)`
    del tope; enfriamiento = 1/3,5 del tope por segundo.
24. **Caja verde:** deja la sobrecarga en la mitad de lo que tenga (10 → 5, 2 → 1).
25. **Mejoras de sobrecarga** (en Rush, en lugar de las de munición; tienda y mejoras al azar): **1–7 % según el
    tier** (T1 1 % … T7 7 %). Alargan el tiempo hasta sobrecargar: **13 s × (1 + suma de mejoras)** (confirmado). Se suman
    las que se van eligiendo (2 %, 3 %, 5 %…). **Independiente por arma**, como las mejoras actuales por categoría.
26. **HUD** (imagen de Leon, 28/11): bajo el retrato están la barra verde de vida y la barra amarilla de batería; debajo,
    «Batería ilimitada», el nombre del arma («KRISS Vector T7») y los números de balas «55/550». La sobrecarga será una
    barra **igual que la amarilla de batería**, en el sitio de «55/550».

## Presentación de los jefes

28. **Precarga:** al empezar la wave se crean en ticks separados los modelos de sus dos jefes y su interfaz (cuadro,
    iconos, barras), ocultos y esperando. Al salir los jefes sólo se muestran; ya no se crea todo de golpe en ese
    momento. Ojo: nunca `Preload` de `TitleDummy*.mdl` (borra marcos); precargar creando las piezas ocultas.
29. **Cuadro del jefe:** se modifica el modelo del cuadro para que lleve **dos iconos y dos barras de vida**.
30. **Pantalla «WARNING»** (imagen de Leon, 28/11, con «Mur'gul Snarecaster»): el nombre del segundo jefe va **debajo**
    del primero, **en morado** para acompañar la paleta. El modelo del primer jefe se corre **un poco a la derecha**, y el segundo sale a su **izquierda, algo
    más pequeño**.

## Técnicas de Tauren y Cairne

Kits actuales (v27d, `Pj_Fijar`): Tauren 63–69 (R Bombardeo 63, Q Embestida 65, W Tótem arrojado 67, E Lanzar roca 68);
Cairne 70–77 (R Estampida 70, Q Grieta 72, W Tótem del trueno 73, E Espíritu ancestral 74). Motor de copias `Cop_*`.

31. **Cairne Q, Grieta ancestral (72):** grieta de **1500** (ahora 900). El enemigo que entra en la zona de la grieta
    queda ralentizado, para que no la esquiven tan fácil.
    **Tauren Q, Embestida (65):** alcance máximo también **1500** (ahora 350–1000).
32. **Cairne R (70), nueva:** en lugar de la Estampida, invoca **4 Tótems del trueno** (los de su W) **más grandes**,
    arriba, abajo, izquierda y derecha del punto. **Giran** alrededor del punto, dañan a los enemigos que atraviesan y
    a la vez lanzan **rayos** como el tótem de la W. Daño de definitiva (más que la W). Duración y radio: partir de la
    Estampida (8 s, radio que crece con el tier).
33. **Tauren E, Lanzar roca (68):** en vez de la roca vuela una **copia del modelo del Tauren**. Cada bote coincide con
    su animación de golpear el tótem contra el suelo: se mide en el MDX la duración de esa animación y el instante
    del golpe, y se ajusta la velocidad (`SetUnitTimeScale`) para que el golpe caiga justo en cada bote. En cada bote,
    **efecto de pisotón** sobre el Tauren y **aturdimiento** en el área.
34. **Tauren R (63), nueva:** en lugar del Bombardeo:
    - al lanzarla, **daño y aturdimiento en el centro**;
    - aparecen **4 Taurens grandes** en círculo, algo más lejos del centro que los tótems de Cairne;
    - uno tras otro **saltan en arco al centro**; la animación de golpe se ajusta para que golpeen el suelo al caer;
    - cada caída hace **buen daño** y el Tauren desaparece.
    Las cifras (daño, aturdimiento, radios, intervalo entre saltos) parten del Bombardeo actual y suben con el tier.
35. **Pasiva del Tauren (69, Disparo encantado) con tier como Cairne** (pedido 28/11). Comprobado en v27d: las
    técnicas activas del Tauren (63, 65, 67, 68) ya suben por `Tec_T6/Tec_Base × Tec_Curva` como las de Cairne; la
    pasiva sólo crecía +15 % de daño y +25 de radio por tier (`Enc_Onda`, T7 ×1,9), mientras Réplica y Marca de
    Cairne usan la curva (T1→T7 ×5). En v27e la onda suma un daño propio `300 × Tec_Curva[t]` (como Réplica) al de
    la bala, mantiene +25 de radio por tier y aturde 0,3 s + 0,05 por tier; la roca de la pasiva sigue con el tier
    de la E.
36. **Cambio de Leon (28/11, durante la implementación) en la sobrecarga:** el enfriamiento pasa de 3,5 s a **12 s**
    (calor por disparo = `Arm_IntJ` × (1/13 + 1/12); bloqueada sigue hasta llegar a 0). El **cuchillo** (categoría 5,
    cuerpo a cuerpo) no tiene sobrecarga y hace **×2,5 de daño** en todos sus tiers (interpretado como multiplicador).
37. **Cartas con el tipo de arma** (Leon 28/11): en pulls, mejoras al azar, el panel de armas y el resumen sale
    «T3 Rifle» en lugar del modelo («FN SCAR»); `Cat_Uno` = Lanzamisiles, Subfusil, Rifle, Francotirador, Escopeta,
    Cuchillo, Granada. El HUD y la tienda conservan el modelo.

Los textos de las técnicas (`Hab_L`, `Hab_Nom`) y las cartas de Poder/Amplitud se reescriben con los cambios.

## Cartas: recomendado

27. Al pie de cada carta del pull, **«Recomendado» en amarillo** en las de mayor tier del pull: si hay una T6, esa; si
    hay dos del mismo tier máximo, las dos; si el máximo es T5, las T5.

## Preguntas que quedan

Respondidas el 28/11: vida base ×2,5; llamadas cada 30–35 s y la primera a la mitad; +1 por jugador activo en
refuerzos y portales; mejoras de sobrecarga del 1 al 7 % por tier; munición intacta en el modo normal.

Respondidas también: élites 3 + 1 por jugador; portal nuevo cada 20–25 s hasta 3 por jefe; fórmula de sobrecarga e
independiente por arma; el sonido a borrar es la voz 0 «¡Música, música!».

Tope de portales confirmado: 3 por jefe, 6 en total.

## Dónde toca (comprobado en el j de v27d; volver a comprobar sobre la base real)

- **Tandas:** `Rush_Tanda` (l. ~235306), `DevWave_Entrada` (unidades y tope, l. ~248390), `DevWave_Sorteo` de las
  llamadas (l. ~248725), `s__Wave_create` (l. ~248538), título «Mapa N - Wave T».
- **Vida:** `Vida_Comun`, `Vida_Elite`, la rama de jefe 2000 + 169 (t − 2) y el +65 % por mapa (en `Mut_Aparece`,
  l. ~249270–249300), `Jefe_JugVida`.
- **Jefes:** ciclo de un jefe por tanda (`Jefe_Pend`, la puerta del jefe, la bolsa y la presentación «pres empieza»).
  Pasa a dos jefes por wave y la siguiente wave empieza al morir los dos.
- **Espinas:** `Esp_Tr`/`Esp_Dano`, su rotación en `Cua_MuestraFin`, y las cartas o mutaciones que la ofrecen.
- **Vampirismo:** `Cua_Nom[123]`, la regeneración cada 0,1 s (l. ~250821) y los textos de las cartas.
- **Runa:** `nbm0` (l. ~249712–249773).
- **Munición:** `Arm_Clip`, `Arm_Puede`, la recarga (`Arm_Fin`, `Arm_Ocio`), `Arm_MagJ`/`Arm_ResJ`, el texto «55/550»
  del HUD y las cajas verdes.
- **Portal:** modelo nativo por confirmar en el listfile de los MPQ de 1.27b. El lanzamiento en arco usa el motor
  Missile del mapa.
- **Música y sonidos:** temas 11–17 por mapa (v26p), y el sonido del último enemigo.

## Fases

1. **Waves y vida** (1–4, 8, 11): 5 waves, fórmulas nuevas y wave siguiente automática. Comprobación: registro de vida
   y unidades por wave con 1 y con 4 jugadores.
2. **Dos jefes** (8–10): llamadas de élites y de refuerzos.
3. **Portales** (12–16): misil en arco, salida de 5 cada 10 s, mapas jugados al azar, nombre encima, cierre al morir su
   jefe. Mirar handles y texttags.
4. **Cajas, música y sonido** (5–7).
5. **Curación** (17–19).
6. **Sobrecarga** (20–26, sólo en Rush) y mejoras de sobrecarga.
7. **Cartas recomendadas** (27).
8. **Presentación de dos jefes** (28–30): precarga por ticks, cuadro con dos iconos y dos barras, pantalla WARNING
   con los dos nombres y los dos modelos. Comprobar texttags, handles y el tirón al salir el jefe.
9. **Técnicas de Tauren y Cairne** (31–34): medir la animación de golpe del modelo del Tauren antes de fijar tiempos.
10. Variantes de siempre (prueba, lan, jugadores, jugadores-registro, auto4b) y LAN de 4 con el medidor de memoria.

Cada fase: patch `vNN.py` determinista, `hacer-vNN.sh`, pJASS y reextracción. Comprobación por registros; Leon juega.

## Siguiente paso

Sin preguntas abiertas. Empezar por la fase 1 sobre v27d cuando Leon lo diga.

## Estado 28/11/2026: v27e construida (Validated, sin jugar)

Fuentes: `scripts/v27e.py` + `v27e_b.py` (portales), `v27e_c.py` (sobrecarga, cuchillo, cartas), `v27e_d.py`
(presentación y barras de dos jefes), `v27e_e.py` (técnicas 31-35 y limpieza Cop_*), `auto4b_v27e.py`,
`hacer-v27e.sh` (registro en `hacer-v27e.log`). pJASS correcto en las 7; reextracción, bytes-diff (sólo war3map.j)
y verify en todas; destinos de ExecuteFunc comprobados (ninguno falta).

| Mapa | SHA-256 |
|---|---|
| v27e | 299abca7e5a6… |
| v27e-intro-original | f4276d9d6807… |
| v27e-prueba | e190dbd296e6… |
| v27e-lan | ce9ace2d4192… |
| v27e-jugadores | 3e966f7dd0fc… |
| v27e-jugadores-registro | f110c99fbc8e… |
| v27e-auto4b | 407a0a1060dd… (sin calentar, balas infinitas) |

Decisiones del agente aún por revisar con Leon: portal ShimmeringPortal (War3x) a escala 0,35 y apertura a ×3 (no
comprobado que el efecto pegado siga la velocidad de la unidad); golpe del Tauren al 60 % de «Attack Slam»; barra de
sobrecarga en y=211; «2,5 de daño» del cuchillo leído como ×2,5. Pendiente: partida de Leon y LAN de 4 con memoria.

## v27f (28/11/2026), sobre v27e (Validated, sin jugar)

Leon tras ver v27e: portales lanzan a sus unidades como los refuerzos del jefe; pasiva del Tauren = espíritu de la R
sobre el enemigo con más vida a 400 del golpeado (como la marca de Cairne), área 900 + 75/tier (triple de la onda),
daño 400 + 1200 × curva, cada 3 s como mucho (la onda por golpe sigue); tótem de la W ×2,2; barras de jefe ×0,6
pegadas al borde derecho, nombres a 0,6, % a 0,013. `scripts/v27f.py`, `auto4b_v27f.py`, `hacer-v27f.sh` (.log).
SHA-256: v27f 0c8cd59a8384…, intro-original a136da76e421…, prueba 4e0b407c59e4…, lan afecfdcab9f8…, jugadores
e5e1915b3a01…, jugadores-registro 7d1d8b725006…, auto4b b26564538a26…
Pendiente: proponer el kit de Ivan (Q W E R + pasiva con tiers) y esperar el sí de Leon.

## v27g (28/11/2026): Ivan elegible

Petición de Leon: "en la R usemos la version rapida de cast, creo esa no lleva planeta de animacion, implementa y
llevala al panel de seleccion para probarla". Kit propuesto en el chat y aceptado salvo la R.

- Celda 2 de la selección (la de Goku, oculta desde v25q; `Gk_Toca` devuelve false en la celda 2). Elegible también
  en Rush. La entrada directa por color sigue dando sólo Tauren/Cairne.
- Cuerpo `hIvb` (copia de h006 con Kael.mdl), retrato `dpi2` (RetratoIvan.mdx de Kael_portrait, sin el plano de
  brillo), frente MVP `hMfI`, barra `hbiI` (HealthIconIvan.mdx), icono DT4I, voces de Kael (6-8).
- Técnicas 105-109 (`Tec_FacAb` ampliado): R Twilight's Eve rápida (AIq4, 90 s, 3000/5800 a 650 + 4 % vida, frena
  3 s, sin cámara ni esperas), pasiva Chispa arcana (AIqP, cada 2 s como mucho), Q Lightning Avenger (AIq1, 20 s,
  4-10 saltos), W Boreas (AIq2, 30 s, radio 450 + 50/tier, congela 1 s el centro), E Energy Shield (AIq3, 30 s,
  absorbe 600 × factor 6 s; onda al romperse o acabar). Warmth fuera.
- Fuentes: `scripts/v27g.py`, `objetos_v27g.py`, `retrato_ivan_v27g.cjs`, `hacer-v27g.sh` (+ `.log`),
  `fuentes/v27g/` (Kael.mdx y Kael_portrait.mdx copiados de War3x.mpq).
- Estado: **Validated** (pJASS de las 6 variantes, reextracción por hash de j/w3u/w3a/w3b/imp/3 imports, verify).
  Sin jugar: retrato y encuadre, escala del cuerpo, absorción del escudo, aspecto de las piezas hIv* en la R.

| Variante | SHA-256 |
|---|---|
| v27g | 882388a1c38d… |
| intro-original | c6eceb67d5d9… |
| prueba | 0848b7d2e842… |
| lan | e92d4d98616c… |
| jugadores | c15976449ddd… |
| jugadores-registro | 74c36ef6a7bb… |

## v27h (29/11/2026): rayos de Ivan y R con carga

Leon tras jugar v27g: "ivan va bien, solo que sus rayos no se borran, adicional su ultimate, volvera a tener animacion
pero sera mas rapida y sin el planeta, en ese tiempo de animacion atraera enemigo a su centro, cada vez los arrastrara
con mas fuerza como aumentar el area de atraccion, el ultimate lo ira cargando un dummy o copia de ivan, al terminar
explotara y aplicara el doble de area".

- Causa de los rayos: `Cop_Tick` (el que borra `Ray_L` y quita frenado/aturdido) sólo arranca con `Cop_Arrancar`, y las
  técnicas de Ivan no lo llamaban. Ahora lo llaman Saltos, Chispa, Vengador, Boreas, EscudoFin y la R.
- R: copia `hCpI` (Kael, translúcida) junto al héroe con Spell Channel y orbes, 3 s; el punto atrae con radio 400→1300
  y fuerza 40→400/s, sello, relámpagos, láser al 1,2 s; estalla a 1300 (antes 650). Héroe libre.
- Fuentes: `scripts/v27h.py`, `objetos_v27h.py`, `hacer-v27h.sh` (+ `.log`). Cambian j, w3u, w3a.
- Estado: **Validated** (pJASS de las 6, reextracción por hash, verify). Sin jugar.

| Variante | SHA-256 |
|---|---|
| v27h | 9fdbe79affd0… |
| intro-original | 7a88288ee395… |
| prueba | aabc4129d6d6… |
| lan | 21cd681427a8… |
| jugadores | 44e1112b06f8… |
| jugadores-registro | ae8fce9dbdd9… |

## v27i (29/11/2026): Twilight's Eve en 10 s

Leon: "hace falta completar mayor parte de la animacion, podrias subirlo a 10 segundo, asegurate de que cumpla la
animacion completa y efectos en ese tiempo pero sin camara y planeta, dentro del area se casteara la Q y W de ivan en
intervalos durante la carga hasta el momento de explotar".

- Secuencia de Ivan_Eve (v16t, ~21 s) en 100 décimas: FlameStrike, ThunderClap, Monsoon, Great Lightning, copia en
  spell, sello hIv0 y lluvia LRma, 13 pasos de Revive/Monsoon/UCancelDeath/hIv1/Starfall, láser hIv2, 10 hIv3,
  Nuclear, Doom, ExplosionBIG, Nuclear, estallido a 1300. Fuera: cámara, planeta (hIv4), fundidos, noche y la frase.
- Atracción 400→1300 y 40→400/s en los 10 s. Q a 1,5/3,9/6,3/8,7 s y W a 2,7/5,1/7,5/9,9 s dentro del área, con su
  tier y el 60 % de su daño. Ivn_Pieza admite 64.
- Fuentes: `scripts/v27i.py`, `objetos_v27i.py`, `hacer-v27i.sh` (+ `.log`). Cambian j y w3a.
- Estado: **Validated** (pJASS de las 6, reextracción por hash, verify). Sin jugar.

| Variante | SHA-256 |
|---|---|
| v27i | 73ed6e4ff609… |
| intro-original | ffafd924d576… |
| prueba | dd11f13eba73… |
| lan | 6b43cac7f127… |
| jugadores | b27de009b88b… |
| jugadores-registro | 6a958166aa84… |

## v27j (29/11/2026): Ivan al nivel de Cairne y el Tauren

Leon: "el ulti de Ivan hay que reducirlo al nivel como esta del tauren o cairne, tambien me diras si es multi
instancia [...] el escudo sera una pasiva, se activara sola cada cierto tiempo luego de ser usado, cada tier lo hace
menos [...] el Q o rayo ahora sera un dummy o copia de kael que se lanza a un punto y castea su rayo cada vez, la W
tambien, se lanzara y el area ira creciendo 5 veces, con las mejoras tier crecera mas, los CD ajustalos como las de
cairne y tauren".

- R: estallido 1500 de base (2900 en T6) + 2 % de vida, Q/W dentro al 30 %, atracción hasta 300/s; ranuras propias
  (hasta 8 a la vez, también del mismo jugador). v27i era una por jugador (8 jugadores a la vez).
- E pasiva: sin botón, desde el inicio; se pone sola, espera 15 s (T1) → 7 s (T7) tras acabar; la primera a los 3 s.
- Q: copia hCpI vuela al punto (150-1200) en 0,5 s y suelta el rayo (más cercano a 900, 2 + tier saltos).
- W: copia vuela al punto (150-900) y suelta 5 novas cada 0,4 s, radio 150 + (60 + 15 × (tier − 1)) × n.
- Recargas: Q 9,75, W 14,62, R 27 (bytes de ACb1/ACb5/ACb4).
- Fuentes: `scripts/v27j.py`, `objetos_v27j.py`, `hacer-v27j.sh` (+ `.log`). Cambian j y w3a.
- Estado: **Validated** (pJASS de las 6, reextracción por hash, verify). Sin jugar.

| Variante | SHA-256 |
|---|---|
| v27j | 47bb74332133… |
| intro-original | b088865bbfa8… |
| prueba | 7530f0229376… |
| lan | ad8ee78fd1b0… |
| jugadores | 86e08c501306… |
| jugadores-registro | 78527e3ec16d… |

## v27k (29/11/2026): E Fénix de Ivan

Leon: "ahora la 3ra sera que varios fenix vuelan al punto y se elevan mirando hacia arriba rapidamente para luego caer
pico abajo con fuerza y generar danio en area grande".

- Técnica 110 (AIq5, copia de ACb3: tecla E, punto, recarga 14,62; carta DL0K BTNMarkOfFire). Ivan pasa a 6 técnicas;
  el escudo pasivo (109) va al último icono.
- 3 fénix en T1 (+1 cada 2 tiers, 6 en T7) en anillo de 220 alrededor del punto (150-1000), salen cada 0,06 s.
  Dumi + phoenix.mdl con inclinación por índice de animación: vuelo 0,54 s a 300, subida a 1000 en 0,36 s a 80°, giro
  0,18 s, picado a −85° en 0,24 s. Impacto: fuego, onda, 700/n de base a 450 y empuje 150 (T6 2000 / base 600).
- Fuentes: `scripts/v27k.py`, `objetos_v27k.py`, `hacer-v27k.sh` (+ `.log`). Cambian j, w3a y w3b.
- Estado: **Validated** (pJASS de las 6, reextracción por hash, verify). Sin jugar; sin comprobar la inclinación del
  dumi con el fénix ni que el modelo no se vea de canto.

| Variante | SHA-256 |
|---|---|
| v27k | 5181fef489fc… |
| intro-original | bed413d69b89… |
| prueba | f6d83efcf330… |
| lan | 5582a9d73a0a… |
| jugadores | c4ebe52281b5… |
| jugadores-registro | 0f7706391c65… |

## v27l (29/11/2026): W a punto, R con fénix, sin atravesar árboles, pasiva de Ivan, jefes a mitad de wave

- W a punto (AIq2 Ncl2 2), novas cada 1 s. R lanza fénix al 30 % a los 2,1/4,5/6,9 s. Arrastre, empujes y tirones
  con IsTerrainWalkable para unidades de tierra (también Cairne y Tauren). Pasiva de Ivan: desde la Chispa, cada 3 s
  como mucho, Q/W/E al 50 % sobre el blanco; R al 50 % 1 de 4 con su espera de 30 s. Rush: jefes con la mitad de los
  comunes de la wave muertos (Fase_Muertos × 2 > Fase_Total).
- Fuentes: `scripts/v27l.py`, `objetos_v27l.py`, `hacer-v27l.sh` (+ `.log`). Cambian j y w3a. **Validated**; sin jugar.
- SHA-256: v27l f8dbffc77ec5…, intro-original 7a16cd01612d…, prueba be8dff29835e…, lan 03808be78777…,
  jugadores d5b29b7c3942…, jugadores-registro e33a53088168….

### Aguante calculado (Rush, 1 jugador, sin cartas, mutaciones ni armadura)

Fórmulas del j de v27k: jefe (2000 + 169 (w + 3)) × (1 + 0,65 E) × 0,7; élite 6 × común más duro de la wave ×
(1 + 0,65 E); común 3,75 × Vida_Comun × (1 + 0,65 E) (E = mapas pasados). Arma del tier del mapa (Arm_Req), fuego
continuo; intervalos finales de Arm_Datos (misil 0,267, subfusil 0,1, rifle 0,125, franco 0,667, escopeta 0,444 × 3
perdigones), crítico ×2.

| Mapa | Tier | Jefe w1 | Jefe w5 | Élite w5 | s jefe w5 (misil / escopeta / subfusil) | s élite w5 (misil) |
|---|---|---|---|---|---|---|
| 1 | T1 | 1873 | 2346 | 2880 | 2,7 / 4,0 / 4,8 | 3,3 |
| 3 | T3 | 4308 | 5397 | 6624 | 2,1 / 3,5 / 3,6 | 2,6 |
| 5 | T5 | 6744 | 8447 | 10368 | 1,2 / 2,2 / 2,3 | 1,5 |
| 7 | T7 | 9179 | 11497 | 14112 | 0,6 / 1,2 / 1,1 | 0,7 |
| 9 | T7 | 11614 | 14548 | 17856 | 0,7 / 1,5 / 1,4 | 0,9 |

Conclusión: las armas crecen ×23 de T1 a T7 (×1,6-1,85 por tier) y la vida ×1,65 lineal por mapa (×6,2 en el 9);
la élite de la wave 5 tiene más vida que el jefe (no lleva el −30 % de Rush). Pendiente de que Leon fije el aguante
objetivo para ajustar en v27m.

## v27m (29/11/2026): aguante de Rush por tier y voces de pingüinos

- Rush: el +65 % por mapa se sustituye por Vida_TierF (daño medio de las armas del tier del mapa: 1, 1,48, 2,83, 4,39,
  7,24, 12,17, 19,83; mapas 8-9 +15 % cada uno) × aguante: jefe ×9,22 (wave 5 ~30 s), élite ×1,5 (wave 5 ~6 s), comunes
  ×1 (el más duro ~2,5 s). Fuera de Rush sin cambios. Jefe de la wave 5: 21630 (mapa 1) … ~567000 (mapa 9).
- Pingüinos (Raza 8): 1 de 2 al morir, PinguVoz1/2 al azar sin pisarse. Cualquier jefe: YetixGemi en canal propio,
  además de la voz de los peruchos. Audios de `pinguinos_v27m.sh` (mono 44100, −15/−12 LUFS, pico −1 dB).
- Fuentes: `scripts/v27m.py`, `pinguinos_v27m.sh`, `hacer-v27m.sh` (+ `.log`). Cambian j e imp; dos mp3 nuevos.
  **Validated**; sin jugar.
- SHA-256: v27m 8243313c0184…, intro-original ee821bc5712a…, prueba c46764d08dc5…, lan 11568a268371…,
  jugadores 73595b238d45…, jugadores-registro 69ebf372b564….

## v27n (29/11/2026): música +35 % y al mismo nivel

- Temas de oleada y diálogo (Ronda_TemaCrear) a volumen 113 (antes 84).
- Medido en v27m: todos los temas a −9,0..−9,2 LUFS, pero OleadaTema15-17 (Zandalari, añadidos en v26p) con 5-8 dB
  menos de graves: LUFS sobrevalora sus agudos y quedaban 1,1-1,7 dB por debajo en energía media. Desde v27n se nivela
  por RMS medio: 15-17 desde `musica-v26p/origen` a −12,5 dB (mediana de 1-14: −12,4); IntroCancion (−13,9) y PresTema
  (−15,5), sin volumen en el código, a −13,5 (nivel efectivo de los temas a 113/127).
- Fuentes: `scripts/v27n.py`, `musica_v27n.py`, `hacer-v27n.sh` (+ `.log`). Cambian j y 5 mp3. **Validated**; sin jugar.
- SHA-256: v27n 9d62d413fdc1…, intro-original 66225c66a1a8…, prueba b33882384d8c…, lan d8b092082601…,
  jugadores 05eebb7429ff…, jugadores-registro c7cdb692a03c….

## v27o (29/11/2026): técnicas al 100 % y refuerzos con tope por equipo

- Mvp_Golpe ya no devuelve al jefe la mitad del daño de habilidades (Jefe_Resiste 0,5 desde v25l).
- Portales: cada unidad al equipo enemigo (8-13) con menos vivas bajo su tope de 40 (DevWave_Dueno); con todos
  llenos no sale y el portal reintenta a los 10 s. Antes todas al equipo 8 sin tope. Cantidad (5 + J) / 2 arriba.
- Llamadas (ya con el reparto y tope de la wave): jefe B (15 + J) / 2, élites del A en Rush (3 + J) / 2, fuera de
  Rush 15 × (1 + 0,25 (J − 1)); todo redondeado arriba.
- Fuentes: `scripts/v27o.py`, `hacer-v27o.sh` (+ `.log`). Sólo cambia el j. **Validated**; sin jugar.
- SHA-256: v27o 92f8acec9fd0…, intro-original f2924e93da4e…, prueba 1690e0c8316e…, lan 74d09fa43043…, jugadores 1a8f1e32fc2e…,
  jugadores-registro c42f00752aa9….

## v27p (29/11/2026): llamadas y portales más espaciados

- Llamadas de jefe: Rush 45-52,5 s (antes 30-35), fuera de Rush 37,5-45 s (antes 25-30), carga de 1,5 s incluida.
- Portales: uno cada 30-37,5 s por jefe (antes 20-25); cada portal saca su tanda cada 15 s (antes 10).
- Primera llamada y primer portal 1 s después de salir el jefe (antes 10-20 s, a la mitad del intervalo).
- Fuentes: `scripts/v27p.py`, `hacer-v27p.sh` (+ `.log`). Sólo cambia el j. **Validated**; sin jugar.
- SHA-256: v27p 75a8a526e8e3…, intro-original 6fb03a05595c…, prueba e5fb3c24d62e…, lan dde5c8937455…,
  jugadores e68eb7c46c13…, jugadores-registro b35d4c01a8c7….

## v27q (29/11/2026): vida de jefe por jugador y por wave; Q y W de Ivan a 0,5 s

- Jefes: +35 % por jugador de más (Jefe_JugF; antes ×J), también los jefes-élite.
- Subida entre waves (Jefe_VidaBase): Rush 2676 en la wave 1 y +100 por wave (antes +169: wave 5 3076 en vez de 3352,
  ~27,5 s en lugar de 30 con el arma del tier); fuera de Rush 2000 + 100 (t − 2).
- Ivan: Q canaliza 5 rayos (cada uno con el daño del rayo de antes) cada 0,5 s con «spell channel»; W novas cada
  0,5 s. Textos del panel y de AIq1/AIq2.
- Fuentes: `scripts/v27q.py`, `objetos_v27q.py`, `hacer-v27q.sh` (+ `.log`). Cambian j y w3a. **Validated**; sin jugar.
- SHA-256: v27q 49b41d7f0480…, intro-original ceb7acb54143…, prueba 45d7325f8c02…, lan d1c4d700b1a0…,
  jugadores b0570c17225b…, jugadores-registro 0815b5113666….
