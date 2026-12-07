# Dev Mission v27w: sin D.O.N

Base: v27v (30/11/2026). Construcción: `work/titulo-devmission-20261026/scripts/hacer-v27w.sh` (log `hacer-v27w.log`).

## Petición de Leon

- "vamos a remover todo lo relacionado con DON, modelos personajes y otros, si en un futuro lo volvemos a agregar
  tendremos este mapa o anteriores versiones de referencia"

Referencia para volver a traerlo: v27v (o cualquier versión anterior) y los originales D.O.N 1.8c / 2.1a, sin tocar.

## Qué sale

- **Personajes** (ocultos desde v25q): Goku, Freezer y Golden Freezer, Future Trunks, Naruto, Naruto Kyuubi, Naruto
  Kurama, Vegeta y Vegito, con sus copias (`hCp*`), frentes del MVP (`hMf2-9`), iconos (`DT4*`, `hbi3-9`), libros
  `ALGk/ALFz/ALTr/ALNa` y puentes `AGk*/AFz*/ATr*/ANa*/AKp*/AVp*/AVt*`. Quedan Tauren (celda 0), Cairne (1) e Ivan (2).
- **Código** (`v27w.py`): 1777 funciones y 677 globales de D.O.N (motor `Don_MOT`, copias `Dcp_`, barrido `Dres_`,
  `G2*`, `Gk_`, `Fz_`, `Tr_`, `Na_`, `Ve_`, `Vt_`, `Ku_`, `Frm_`, `Jun_` —sólo lo usaba `Dcp_Lanzar`—, `Son_DON*`…).
  Recortes en lo nuestro: registro de personajes, piezas del MVP, formas de golpe, bonos Kaioken/Golden/Sword of Hope,
  cadencia por forma, cortes de canalización al disparar o hacer dash, procs de Freezer, técnicas 40-62 y 89-104 (tabla
  y menú de la intro), `Don_Init` (sólo Cop/Ivn, Gua_Tick, Tec_Init y V24k_Cartas), `Game_Cuerpo`, `-pj` (0-2),
  `Don_Botones`, precarga de copias y retratos ocultos de las celdas 3-8. Siguen `Don_Init`, `Don_Botones` y
  `Don_Nombre` (genéricos, con ese nombre). j: 295 037 → 273 440 líneas (registro: 273 538).
- **Objetos** (`objetos_v27w.py`, por alcance): w3u 221, w3a 140, w3b 46, w3h 23. Candidatos: mismo id y base que en
  D.O.N 2.1a/1.8c, ids que sólo nombraba el código quitado y objetos nuestros sin uso que agrupaban candidatos o llevan
  nombre de personaje. Se quita un candidato si nada de lo que queda lo alcanza (j sin comentarios, unidades y doodads
  colocados, campos de los demás objetos). Queda `e001` (mismo id que en D.O.N: es el dummy de cámara).
- **Imports**: 436 archivos (11,5 MB sin comprimir); `war3map.imp` 1501 → 1264 entradas. Candidatos por sha256 o nombre
  de D.O.N, por estar sólo en lo quitado, o nuestros sin uso que usan candidatos (MvpFrente*, HealthIcon* de D.O.N) o
  llevan nombre de personaje (sonidos M3D_ de Rasengan/Kame). Quedan, porque se usan: LaserStrike, NuclearExplosion
  (Ivan), Glow, InventoryDummy, TRSHerolevel, ping4 y shockwave1.
- No se tocan `war3map.wts` (textos de objetos quitados quedan sin uso) ni `wtg/wct` (el editor no se usa).

## Construcción

`mpq remove` reconstruye el mapa por cada archivo (~7 s × 436). En su lugar `mpq_crear.py` escribe un MPQ v1 con lo que
queda (sectores zlib, tablas cifradas; relee cada archivo y compara), `wc3ctl mpq rebuild` lo pasa a su formato y se
antepone la cabecera HM3W de v27v. **Es la primera versión construida así**: conviene que la primera carga sea la normal.

Comprobaciones de cada variante: pJASS; j igual en dos pasadas; objetos e imports iguales en dos pasadas; j reextraído
igual; `bytes-diff` frente a su v27v: cambian sólo j, w3u, w3a, w3b, w3h e imp, faltan exactamente los 436 quitados y
nada nuevo; `mpq verify` 1588 legibles. `wc3ctl validate`: 0 errores en v27v y v27w. `wc3ctl audit`: 683 avisos en v27w
frente a 763, ninguno nuevo.

## Estado

**Validated**. Sin jugar. Tamaño 82,7 → 76,0 MB.

Pendiente de Leon: entrar con la normal (intro, selección con Tauren/Cairne/Ivan, técnicas de los tres, MVP y retratos
del diálogo) y una partida con registro.

| Mapa | SHA-256 |
|---|---|
| v27w | e628e6de250efbde9473fb6ccf19c0a2d9515152d764ff80b8c467f4d03637ab |
| v27w-intro-original | 71a2d15b56ab435efbcb8b223b1cc60f496db5f1595c1b1b6252a241e1d006b1 |
| v27w-prueba | 36c5d4a1f6fbac7147dce6c2678e5dd3e26bc07a90112fd57837a0dff983a39b |
| v27w-lan | 7bc1f6ed394d0f40dbb2364f53572442e2afe3aacd4b14f832c513eeb452fc22 |
| v27w-jugadores | fa14808ce83399b1ea417562b4cad360e1252911e7cc16b9bb1db97dd72f33a7 |
| v27w-jugadores-registro | eda85a049182cc228f204c1cc12e55557e7e378e3e1de6c7da575d24daa942cf |

Lista completa de objetos e imports quitados: `work/titulo-devmission-20261026/v27w-manifiesto.json`.
