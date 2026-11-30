# Dev Mission: Zona militar (Toy Soldiers) con no-muertos y pingüinos de Yetix

Pedido de Leon (27/11/2026): "pasaremos al siguiente terreno, /home/snz/Descargas/Toys aqui, toma cualquiera, vamos a
copiar su terreno, no tiene unidad pero usaremos estas, /home/snz/Documentos/PenguinPack_ByEpsilon.zip, el mapa en tipo
zona militar y pinguinos kcheros la invadieron, comandados por alguien llamado Yetix, los pinguinos fueron infectados y
estan asi, te dejo a realizar todos el detalle de los dialogos para este mapa, como contiene dos apartados vamos hacer
dos waves ahi con dialogo, en la primera muertos vivientes y la segundo agregaremos a los pinguinos".

## Base y fuentes

- Base: v25z (`a45e4a7e…`, intro-original `56be9194…`, prueba `06d87a2e…`). Nueva versión: v26a.
- Terreno: `toysoldiers_156 - Open.w3x` (Toy Soldiers 1.56, SnaKy), copia en `puntos/toys156-terreno/`. Ashenvale,
  161 × 97 vértices, origen (-6144, -6144). Dos zonas: el campo abierto (casillas x 41..97) y la base amurallada
  (x 100..158). El trozo de la izquierda (selección del original) no se copia.
- Pingüinos: PenguinPack de Epsilon (2010), copia en `modelos/pinguinos-v26a/`. Texturas del juego. PenguinMarine y
  PolarTankImpact traen una luz: se quita (máximo 8 luces).

## Decisiones

- Los dos apartados son dos escenarios seguidos del flujo de siempre (Etapa_Montar): 4 = campo, no-muertos (raza 2,
  ya existe); 5 = base de Yetix, pingüinos (raza 8, nueva). Cada uno, una oleada Rush de 10 tandas con su diálogo de
  14 mensajes al entrar, READY, tienda y descanso. VP deja de ser el último: el Pozo del Sol se dora al acabar VP y el
  epílogo va tras la base de Yetix.
- Ubicación: hueco sin uso al este de Swamped. Casillas de Toys x 41..158, y 0..96 en las casillas (218, 186) de la
  malla grande: X 12544..27520, Y -7936..4352. La malla no crece.
- Tiles (los 16 están ocupados): Adrt → Zdrt, Adrd → Ydrt, Agrs → Zgrs, Arck → Vdrr, Agrd → Vgrt, Adrg → Zgrs,
  Alvd → Zvin, Vgrs → Vgrt, Avin → Zvin, Dlav → Dlav. Cliffs CAdi → CZdi, CAgr → CZlb.
- Doodads: los del juego tal cual; los propios de Toys (muros de fábrica, tejados, polvorín, barriles, montañas
  ArathiRock, tanque destruido) con códigos nuevos; sin luces (D006), brillos (D003), sonidos de ambiente
  (D008/D009), logotipo, manchas de sangre ni sombras.
- Puntos de oleada, tienda, munición e inicio: generados desde el pathing de Toys (holgura de 128), porque Leon no
  los ha marcado. Leon puede corregirlos luego con marcadores en el editor.
- Pingüinos (raza 8): 10 comunes, 10 élites y 9 jefes con los modelos del paquete (variando escala y color). El
  jefe de la tanda 10 es Yetix (HeroPandarenRider).

- Diálogos: 98 mensajes no caben en un juego de datos (story.mjs: 8190 prefijos Classic). El de v25x (0-69) queda en
  el j; uno segundo de 42 (campo 0-13, base 14-27, epílogo nuevo tras Yetix 28-41) se carga encima de los mismos
  arrays al llegar a la zona militar (`Dlg_Datos`). Voces de ese juego en las páginas 70-111 de `Dlg_VozArchivo`.
- El Pozo del Sol se dora al acabar VP; la base de Yetix es el último escenario (`Esc_Final`, epílogo y victoria).
- La precarga de tipos y presentaciones cubre los seis escenarios (antes sólo 0-2; VP no se precargaba).

## Construcción (v26a)

`scripts/hacer-v26a.sh`: objetos_v26a.py → jefe_pres_v25r.py → toys_pegar.py → puntos_toys_v26a.py → guion_v26a.py
+ story.mjs (copia) → v26a.py (+ prueba_v26a.py). Dos pasadas iguales, pJASS, reextracción por hash de j y de los 64
miembros, bytes-diff (difieren j, w3u, w3b, imp, w3e, wpm, doo, w3d; 56 nuevos; la shd sale igual) y `mpq verify`.

| Mapa | SHA-256 |
|---|---|
| v26a | `515ce51e…` |
| v26a-intro-original | `f404e80c…` |
| v26a-prueba (entra en el campo, sigue a la base; `lat\v26a-1.txt`) | `7e1bbbd6…` |

Puntos generados: `v26a/puntos-v26a.json` y su imagen `v26a/puntos-v26a.png` (campo: 20 oleada, 4 tienda,
10 munición; base: igual). Cámara de los dos: X 10816..29248, Y -7936..4352.

## Estado

Construido el 27/11/2026: **Validated** (pJASS y comprobaciones del paquete). Sin jugar: falta ver en el juego
el terreno pegado, los puntos generados (tienda, munición, inicio), los pingüinos (escalas, ataques, Yetix), la carga
del segundo diálogo y el tamaño del j (7,9 MB, antes 6,0).

## v26b: orden invertido (27/11/2026)

Leon: "inviertelo, la derecha sera primero, al completar la tanda de 10 pasamos a la otra que obviamente empezara con
su dialogo". Las razas siguen en su orden; cambian los sitios:

- Escenario 4 **Base Militar**: la base amurallada de la derecha, no-muertos (soldados de los Militares de Tubbyland
  muertos por la natilla del comedor). Su diálogo anuncia que algo grazna en el campo del oeste.
- Escenario 5 **Campo de Yetix** (el último): el campo de la izquierda, pingüinos que cruzan el campo a por la base
  recién limpiada. El epílogo es el de v26a.
- `scripts/v26b.py` (sólo el j): reconstruye los bloques de v26a (Esc_Datos 4/5, DevTienda_Datos4/5,
  DevWave_Marcadores4/5 y el segundo juego de diálogo), comprueba que están tal cual y los sustituye con las zonas
  cambiadas de `v26a/puntos-v26a.json` y con `dialogo_v26b`. Raza_DeEsc, voces y flujo de Etapa_Montar no cambian.
- `hacer-v26b.sh`: dos pasadas iguales, pJASS, sólo `war3map.j` difiere de v26a, verify, copia a WOE.
- Hashes: v26b `1c086332…`, intro-original `8205a93d…`, prueba `ff43d507…` (entra en la base, registro
  `lat\v26b-1.txt`). **Validated**; sin jugar.

## v26c: cliffs deformes (27/11/2026)

Leon: "estan los cliff rectos, y ese terreno lleva los cliff de tipo deformes". Causa: toys_pegar.py pasó el CAgr de
Toys (piezas `Cliffs`) al índice 1 del mapa, CZlb, que usa `CityCliffs` (rectas). `scripts/toys_cliffs_v26c.py` pone
los vértices del recorte de Toys (x 218..335, y 186..282; 2930 con cliff) en el índice 0, CZdi (piezas `Cliffs`,
textura Cliff0). Sólo cambia `war3map.w3e` (y el nombre del registro en la -prueba). No cabe la textura propia de CAgr
(Cliff1): los dos tipos de cliff del motor están ocupados por Swamped.
Hashes: v26c `801b4603…`, intro-original `d9e43e28…`, prueba `d52812e0…` (`lat\v26c-1.txt`). **Validated**; sin jugar.

## v26d: tiles originales con SetTerrainType (27/11/2026, experimento)

Leon: "podemos aplicarlo con la funcion vjass de cambiar tile en punto de terreno?". El w3e tiene los 16 tiles que
caben; Toys salía entero con sustitutos (Agrs → Zgrs, etc.) y VP con cuatro (Vdrt, Vgrs, Vrck/Ddkr/Drds, Vcbp).
`scripts/v26d.py` añade `Til_Originales` (main, tras Esc_Datos): 14485 vértices en 3402 tramos, 10 trozos por
ExecuteFunc, `SetTerrainType(x, y, tile, -1, 1, 1)` sólo donde el vértice sigue con su sustituto. 13 tiles nuevos
(29 en total): no se sabe si 1.27b los acepta. Cada vértice se comprueba con GetTerrainType; la -prueba registra
`tile k id= pedidos= malos=` al empezar la partida. El minimapa no cambia. Sólo cambia el j.
Hashes: v26d `c36546f8…`, intro-original `5b6232bf…`, prueba `e13e169c…` (`lat\v26d-1.txt`). **Validated**; sin jugar.
- Resultado (v26d-prueba, Leon 27/11): los 13 tiles fallan (`malos` = `pedidos` en todos) y Toys se ve con manchas
  de suelo rojo. **Descartado**: el límite de 16 rige también en el juego. v26d no debe usarse; base buena: v26c.

## v26e: tiles de Toys en el w3e (27/11/2026)

Leon: "intentemos" (liberar huecos). `scripts/tiles_v26e.py` sobre el w3e de v26c (el j es el de v26c):
- Huecos: Ydrt (1237) y Ydtr (1503, caminos de la ciudad y Gold Port) → Zdrt; Yblm (253) → Ysqd.
- En las posiciones 10-12: Adrt, Agrs, Adrg (Ashenvale, orden de Toys). Toys: Agrs 9950, Adrg 554, Adrt 351 y
  Adrd 122 (→ Adrt) recuperan su tile. Siguen sustituidos Agrd/Vgrs (Vgrt), Alvd (Zvin) y Arck (Vdrr). VP sin cambios.
- Hashes: v26e `c8964d62…`, intro-original `30938a50…`, prueba `330bda65…` (`lat\v26e-1.txt`). **Validated**; sin jugar.
- Por ver: Toys con su hierba; caminos de la ciudad y Gold Port con la tierra de Swamped; mármol negro como baldosas.

## v26f (27/11/2026): Costa del Caribe, escenario 6

Leon: el import del Caribe de otro agente (`work/devmission-caribbean/completo`, malla ensanchada 128 columnas al
oeste, `Entrada_Directa`) salía sin la interfaz de la partida, también con el arranque normal y la cámara calibrada
(variantes Elfos, Elfos2, Elfos3 en `devmission-caribbean/elfos/`). Pidió traer el terreno a v26e.
- `caribe_v26f.py`: The Caribbean v1.10.2 completo (96 × 160 casillas) en el hueco libre del suroeste, casillas
  x 12..108, y 14..174, sin cambiar la malla; cliffs a CZdi; fuera de su zona jugable sin paso; 8878 doodads, 171 tipos
  con código nuevo, 189 imports (`puntos/caribe-terreno`, extraídos del original, iguales a los del otro agente).
- `v26f.py`: escenario 6 (puntos trasladados del otro agente y comprobados, `puntos-v26f.json`), Elfos de la noche,
  cámara 1,5:1, sin diálogo (Dlg_Abrir → Dlg_Fin tras Montar). El orden del mapa normal no cambia.
- `prueba_v26f.py`: la -prueba entra al Caribe tras elegir héroe; registro `lat/v26f-1.txt`.
- Hashes: v26f 705aec5f…, intro-original 51732694…, prueba 98aab7c9…. Validated; sin jugar.

## v26g (27/11/2026): diálogo del Caribe, -calibrar y mapa de puntos

Pedido de Leon: comando para recalibrar la cámara que además le sirva para avisar; mapa de puntos del Caribe; diálogo
fundiendo la historia del mapa original (*Eurica: The Caribbean*, Strydhaizer) con la infección Evo.

- `scripts/v26g.py` (+ `prueba_v26g.py`), `hacer-v26g.sh`: sólo cambia el j sobre v26f.
  - Segundo juego de diálogo de `dialogo_v26g` (56 páginas, 5751 prefijos): 0-41 como v26b, 42-55 Costa del Caribe.
    Dlg_Abrir abre 42-55 en el escenario 6; voces 112-125.
  - `-calibrar`: repite `s__Camera_calibrateHeightForPlayer` a los 0,10 s para quien lo escribe y le muestra la altura
    antes/después; no con tienda abierta ni durante la técnica de Ivan. En la -prueba, línea `calibrar j… antes … ahora …
    zoff … tienda …` en `lat/v26g-1.txt`.
  - Mapas: v26g `0a6b0862…`, v26g-intro-original `e623e58c…`, v26g-prueba `77c726ef…`. pJASS correcto, j reextraído
    igual, bytes-diff sólo war3map.j, verify 1884 legibles, copiados a WOE. **Validated**, sin jugar.
- `puntos/Caribe-Puntos.w3x` (`ea8012cf…`, `hacer-puntos-caribe-v26g.sh`, `puntos_caribe_v26g.py`): base el guardado
  `guardado-vp-1747/VP-Puntos.w3x`; terreno y doodads de v26f, 189 imports del Caribe, unidades de su guardado más 16
  `nPto`, 4 `nPtA` con `hpea` (facing de la tienda), 8 `nPtB`; inicio del jugador 1 en el centro del Caribe. Vista:
  `puntos/Caribe-Puntos-vista.png`. No abierto en el editor. `puntos_caribe_v26g.py leer` lee lo que quede dentro de la
  zona jugable del Caribe (X -13056..-2304, Y -29440..-10496).
- Pendiente para que el Caribe sea zona del mapa normal: entrar en el orden de escenarios (Etapa_Montar `IMinBJ(5,…)`,
  `Esc_Final = e >= 5`), precarga de razas (`exitwhen e > 5` no incluye el 6), minimapa, puntos de Leon.

## v26h (27/11/2026): doodads del Caribe sin luz

Pedido de Leon: quitar la iluminación de los complementos del Caribe "como hicimos antes" (v25z).

- Revisión de los 163 modelos de los doodads del recorte del Caribe: 15 importados tienen luz (≈412 piezas); ningún
  modelo del juego de esa zona la tiene. `Glow.mdx` (Yc0A) comparte ruta con el nuestro, que no tiene luz: sin tocar.
- `scripts/doodads_v26h.cjs` (método de `doodads_v25z.cjs`), salida en `doodads-v26h/war3mapImported/`:
  - `[pav]lantern.MDX` (Yc01, 8): luz, halo aditivo y Unshaded fuera.
  - Lt*light (Yc15-19, Yc2E; 163): sólo la luz; su único geoset es un punto, así que no queda nada visible.
  - Ventanas HFMWindow*IR (Yc86-8C; 240) y faro LightHouse1-1 (Yc2B): sólo la luz; el cristal/llama aditivos siguen.
- `hacer-v26h.sh`: los 15 modelos con el mismo nombre en el MPQ; j igual salvo en la -prueba (`lat/v26h-1.txt`).
  Dos pasadas iguales, sin chunk LITE, bytes-diff sólo esos 15 (+ j en la -prueba), reextracción igual, verify 1884
  legibles, copiados a WOE. Mapas: v26h `f482b8e1…`, v26h-intro-original `c7b1ff10…`, v26h-prueba `193675e9…`.
  **Validated**, sin jugar. `Caribe-Puntos.w3x` conserva los modelos con luz (sólo es para el editor).

## v26i (27/11/2026): puntos del Caribe, munición, subfusil/rifle, voladoras y marca del golem

- Puntos de Leon: copia `puntos/guardado-caribe-1015/` (Caribe-Puntos.w3x `c8947022…`, `unidades.json`): 100 de oleada,
  14 de tienda (facing del `hpea` más cercano, a 110-161), 44 de munición; todos en la zona transitable del centro con
  96 de holgura (wpm de v26f). Su w3e/wpm/doo guardados no se usan. Zonas de munición por escenario: tope 26 → 50
  (`p * 50 + z`).
- Caja de élite: sólo llena las balas cargadas hasta el cargador (antes +1 cargador hasta ×3 y reserva).
- Cadencias de v25n intercambiadas: subfusil 10/s, rifle 8/s. Rifle con medio cargador y media reserva (T1 25→13 …
  T7 50→25) y daño para el mismo daño sostenido con recarga: 28→44, 42→66, 63→98, 94→141, 143→212, 206→297, 297→425.
  El subfusil conserva su daño (gana ×1,25 de daño por segundo).
- Voladoras (34 tipos: grifo, dragón feérico, hipogrifo, quimera, gárgola, wyrm, jinete de viento, dragonhawk, fénix,
  serpiente alada, pingüino volador; común/élite/jefe): al nacer 'Amrf' y altura (hondo del modelo + 50) × escala, tope
  450 (comunes 86-185, jefes hasta 450). Al morir bajan a 400/s. Las balas aciertan por distancia en el plano.
- Golem: `Fountain of Souls` de Vinz (Hive, crédito; sin su luz, `efectos_v26i.cjs`; `Ghost3.blp` en la raíz) en el
  punto donde caerá mientras está arriba o bajando; se quita al aterrizar.
- `hacer-v26i.sh`: cambian j y imp, nuevos el modelo y Ghost3.blp; pJASS correcto, dos pasadas iguales, reextracción
  igual, verify 1886 legibles, copiados a WOE. Mapas: v26i `40f8ee7a…`, v26i-intro-original `9b754a0c…`, v26i-prueba
  `4ea4ccab…` (registro `lat/v26i-1.txt`: caja, 15 voladoras, marca del golem). **Validated**, sin jugar.
- Sigue pendiente meter el Caribe en el orden normal de escenarios.

## v26j (27/11/2026)

Leon, tras jugar v26i: la marca (Fountain of Souls) no debe irse cuando el golem baja, sino cuando sube para cambiar de
sitio, para ubicarlo mejor. `scripts/v26j.py` sobre el j de v26i: se quita el borrado al aterrizar (estado 2) y se
borra al principio de `DevTienda_Subir` (tras su `return` temprano); `DevTienda_Mudar` la sigue creando en el punto
nuevo. La -prueba registra "golem abajo, marca sigue 1" y "golem sube, marca fuera" en `lat/v26j-1.txt`.
Sólo cambia el j (`hacer-v26j.sh`, dos pasadas iguales, pJASS, bytes-diff sólo war3map.j, verify 1886 legibles).

- v26j `d6c0a1b7…`, v26j-intro-original `721235ef…`, v26j-prueba `a030e8b5…`; copiados a WOE Maps/Test.
- Registro de v26i-prueba (partida hasta el epílogo, ~920 s): marca creada en cada punto y quitada al aterrizar (como
  se construyó), caja élite sólo llena el cargador (subfusil 32/32, rifle 13/13 y 14/14 con mejoras, reserva igual),
  voladoras a 99 desde ~432 s, 10 fases y jefes, 44 zonas de munición.
- Estado: **Validated**. Sin jugar.

## v26k (27/11/2026)

Leon: la Costa del Caribe va después de VP, y los diálogos se ajustan a ese orden y a lo investigado de Evo.
`scripts/v26k.py` sobre el j de v26j:
- Etapa_Montar: VP (3) → Caribe (6) → base militar (4) → campo de Yetix (5, final). `Esc_Final` sólo en 5.
- Precarga de tipos de oleada, jefes y presentaciones: 7 razas (antes no se precargaban los elfos del 6).
- Segundo juego de diálogo `dialogo_v26k` (56 mensajes, 5945 prefijos): Caribe con llegada en barco desde la aldea y
  primer encuentro con los Militares (transporte derribado, cajas, mapa de su base); base militar a la que se llega en
  su transporte reparado; epílogo con muestras de elfos. Yetix y el primer juego (Swamped–VP) no cambian; todos los
  diálogos ya nombraban Evo/EVO según `lore-infeccion-evo.md`, que se ha puesto al día.
- -prueba: entra directa al Caribe con `Esc_Final` falso para seguir a la base; registro "etapa e final hechas" en
  `lat/v26k-1.txt`.
- Efecto en dificultad: hay un escenario más antes de la zona militar, así que `Etapa_Hechas` llega a 6 en Yetix (vida
  de comunes, tiers y mutaciones un paso más arriba que en v26j).

Hashes: v26k `f818b098…`, v26k-intro-original `4e7cebe4…`, v26k-prueba `3fdea901…`; copiados a WOE. Estado:
**Validated** (pJASS, dos pasadas iguales, bytes-diff sólo war3map.j, verify 1886). Sin jugar.

## v26l (27/11/2026)

Leon: compra de 65 s; en la tienda primero todas las mejoras, al usar la última pasa sola a lo que ganaron los jefes y
el jugador, y sólo se sale aceptando cada pantalla o al acabar el tiempo; revisar si las pasivas de Cairne y Tauren
suben con T2-T7. `scripts/v26l.py` sobre el j de v26k:
- `Ronda_DESCANSO` 60 → 65.
- Shop_Abrir entra en la pantalla de inicio. `Cua_Ver` (envoltorio de `Cua_VerPintar`): sin mejoras por usar
  (`Cua_Pendiente`: Armas y Habilidades cerradas) y sin oro para otra baraja, `Info_Ir` abre las 4 informativas. Con
  oro para una baraja se queda en el inicio y Esc/Salir lleva a las informativas. Esc/Salir no cierra hasta verlas
  (error si quedan mejoras). El "Entendido" de la 4/4 cierra la tienda. El tiempo la cierra como antes.
- Pasivas revisadas: Marca ancestral y Espíritus guardianes ya subían a T7 (Tec_T6, Rush_TecSubir). Disparo encantado
  (69) sólo crecía con la bala y Réplica (77) era un aturdido fijo sin daño. Ahora, por tier del mapa (Rush_TNiv):
  Disparo encantado radio 300 + 25/tier y daño ×(1 + 0,15/tier); Réplica radio 250 + 25/tier, aturdido +0,1 s/tier
  (+0,075 en el golpe) y daño 300 × Tec_Curva (75 T1, 300 T6, 375 T7). Descripciones nuevas en las cartas.
- -prueba: registro de pantallas de tienda, Esc y las primeras pasivas en `lat/v26l-1.txt`.

Hashes: v26l `befb61f9…`, v26l-intro-original `445ab873…`, v26l-prueba `13cd9f60…`; copiados a WOE. Estado:
**Validated**. Sin jugar.
