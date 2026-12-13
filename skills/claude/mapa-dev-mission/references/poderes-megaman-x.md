# Poderes estilo Mega Man X (v34o-v34q, 08/12/2026) y técnicas Q W E R por mapas (v34r, 09/12/2026)

Plan y tabla de los 12 poderes × 9 personajes: `Proyect/docs/planes/devmission-poderes-x.md`.
Scripts (en `Proyect/work/titulo-devmission-20261026/scripts/`): `v34o.py` (parche), `v34o_poderes.j` (bloque JASS
que se inserta antes de `Don_Init`), `objetos_v34o.py` (botones y war3map.imp), `firebolt_color_v34o.py` (8 Firebolt
del color del jugador), `hacer-v34o.sh [armar]`.

## Controles

- **A** buster `Arp1` de siempre (sin maná). **T** (`PoT0`) empieza la carga, 2,5 s. Llena: se corta el disparo por
  movimiento (`s__RapidPair_finish(Game_Pair[p], false)`) y A pasa a ser `Arpc` (un uso, Firebolt del color).
- **G** (`PoG0`) sección siguiente; **Q W E R** (`Psa0` + k·256 + q) eligen; **F** lanza `PFN<k>` (maná 6) o, con
  carga llena y mejora, `PFC<k>` (maná 25). A o F cargada gastan la carga; sólo se pierde al morir.
- T y A cargada para todos; G, Q W E R y F sólo si el cuerpo es 'h005' (Tauren) (`Pod_EsTauren`).

## Cómo está hecho

- **Botones dinámicos** (`Pod_Refrescar`, desde el reloj de 0,03 s cuando `Pod_Sucio[p]`): nunca se quitan dentro de
  su propio evento. Hay un botón de elegir por poder y posición (48) para que cada hueco, en orden de obtención,
  conserve el icono del poder. Las órdenes sólo tienen que ser únicas entre botones presentes a la vez: posiciones
  rainoffire/earthquake/volcano/starfall, F normal bloodlust, F cargada frostnova, T purge, G lightningshield, A
  cargada deathcoil (Arp1 carrionswarm, Ard1 shockwave, AUIt roar).
- Todos son copias de Canal del registro de `Arp1` (mismos campos; cambian anam, ahky, aart, atp1, aub1, abpx, abpy,
  Ncl6, Ncl2, aran, amcs, acdn). Punto = Ncl2 2 y aran 90000.
- `Luz_CastigoHechizo` deja libres `Arpc`, `PoT0`, `PoG0` y `Psa0`-`Psl3` (si no, cortaría el lanzamiento).
- **Daño** en «disparos»: `Pod_B` = daño actual del Disparo básico (`Arm_Calibrar`), 28 si no hay tier.
- **Piezas** `Pz_*` (lista con borrado por intercambio): tipo 1 bala, 2 arco, 3 zona, 4 órbita, 5 copia, 6 retorno,
  7 lobo, 8 caída, 9 pared. `Pz_Quitar` deshace armadura (+20 de la Armadura de piedra) y transparencia del Velo.
- Reutiliza los ayudantes `Cop_*` de las técnicas antiguas (empujar, aturdir, frenar, elevar, cadena, fisura,
  temblor); hace falta `Cop_Arrancar()` para que sus listas avancen.
- **Premio:** `Pod_Premio(Esc_Elegido)` en `Men_Volver`, fuera del `if not Men_Jugado` (Men_Jugado ya se marca al
  elegir el mapa). k = e (e < 8), e−1 (e > 8); 8 Zandalari y 13 Torre no dan. Mejora si `Mis_LargaRes == 1` (se pone a
  0 al empezar las waves del siguiente mapa, así que en Men_Volver aún vale). `-poderes` da los 12 y la mejora.

## Firebolt del color del jugador

Origen (sólo lectura): Vinz Fire Missiles `Firebolt Major.mdx` (SHA 3a3c0a31…). Las partículas no se tiñen por
script: las texturas con color (LavaLump, sun, Zap1_Red) se cambian por blancas y los colores de segmento de PRE2 y
la LITE se multiplican por el color de cada jugador (orden RGB en PRE2/LITE). 8 copias, `FireboltJ0`-`J7`
(~11 KB), más `FireboltZapW.blp` (BLP1 JPEG con `blp_jpeg.py`; PIL no guarda BLP).

## Cairne (v34p) y cómo añadir otro personaje

- `Pod_Pj(p)` decide el personaje (0 Tauren 'h005', 1 Cairne 'h006'); w = personaje × 24 + poder × 2 (+1 cargado).
  `Pod_BaseSel/BaseFN/BaseFC` dan el primer id de sus botones (Cairne `Pta0`, `PHNa`, `PHCa`). F y elegir sacan el
  poder del byte bajo / tercer byte (`ModuloInteger`), así sirven los mismos manejadores.
- Código: `v34p_cairne_toque.j` (`Pod_ToqueC`, antes de `Pod_Toque`, que la llama para w ≥ 24) y `v34p_cairne.j`
  (`Pod_LanzarCairne` y tipos de pieza 10-20 en `Pod_TCairne`, antes de `Pod_Lanzar`). Botones: `objetos_v34p.py`.
- `Pz_Quitar` devuelve la armadura guardada en `Pz_H` (Armadura de piedra 20, Guardia del jefe 15).
- Para el tercero: otro valor en `Pod_Pj` y en las tres `Pod_Base*`, otro rango libre en `Luz_CastigoHechizo`,
  registros en `Pod_Init`, nombres `Pod_Nom[personaje × 24 + w]`, su `Pod_Toque*`, su `Pod_Lanzar*` y tipos ≥ 21.
- Modelos del juego: en los MPQ los `.mdl` están como `.mdx` (comprobar con `wc3ctl extract`). No existen
  HeadhunterMissile, SpearMissile ni TauntCaster; jabalinas con ArrowMissile a escala 2.

## Los otros 7 personajes (v34q): motor por datos

- `Pod_Pj`: 2 Ivan 'hIvb', 3 Fénix 'hFnx', 4 Invoker 'hInv', 5 Soldado 'hSld', 6 Lob 'hLob', 7 Yetix 'hYtx',
  8 Shinigami 'hShi'. Botones del personaje c: elegir `'QAa0' + c × 65536 + poder × 256 + posición`, F
  `'RANa' + c × 65536 + poder` y cargada `'RACa' + c × 65536 + poder` (ningún id del mapa empieza por Q o R;
  `Luz_CastigoHechizo` exime `'QCa0'..'QIl3'`).
- Cada poder (w 48-215) y cada subpoder (216+) es una fila de `scripts/poderes_v34q.py`: tipo, modelo, escala,
  número, velocidad por tic, duración en tics, radio, daño en disparos, período, efectos (1 frena … 11 maldición),
  impacto, subpoder y banderas (atraviesa, guiada, estalla, carriles, en el héroe, sigue, translúcido, frena,
  lluvia, mina, cuerpo a cuerpo, gira, anillo, color natural). El generador escribe `PodG_Datos2..8/Sub`
  (`ExecuteFunc` desde `Pod_Init`) y `comprobar()` valida los campos que necesita cada tipo.
- Código: `v34q_gen.j` (`Pod_ToqueG`, antes de `Pod_Toque`) y `v34q_gen2.j` (`Pod_LanzarG`, piezas 21-31 en
  `Pod_TGen`, antes de `Pod_Lanzar`). `Pz_B` guarda el daño base al crear cada pieza; `Pod_TGen` lo repone para lo
  que nace de ella. `Pz_Quitar` devuelve armadura (`Pz_TY`) y opacidad (`Pz_TX`) de zonas/órbitas que siguen al héroe.
- Para cambiar un poder basta con su fila (y su texto); para comprobar modelos nuevos, `modelos()` da la lista.
- Iconos que no existen en 1.27b: BTNChimaeraLightning, BTNClusterRockets, BTNElunesBlessing, BTNFireForge,
  BTNFlameStrike, BTNFrostNova, BTNPhoenix, BTNSacrificialAltar, BTNSmoke.

## v34r: fuera los poderes, técnicas Q W E R por mapas

Leon retiró los poderes de v34o-v34q («estan algo raros»). En v34r (`scripts/v34r.py` sobre v34q):

- `Pod_FOn = false` quita G, elegir y F. Su código y sus botones quedan en el mapa sin uso.
- `Don_Botones` vuelve a dar las técnicas Q W E R. `Tec_Recalc(p)` pone `Tec_Niv` según `Tec_Apr[p]` (0-4) y
  `Tec_Mej[p]` (0-12), y `Tec_Aplicar` esconde las de nivel 0. `Tec_Ganar(p)`, llamado desde `Pod_Premio`, da la
  siguiente técnica o mejora con su aviso.
- `Tec_Lanzar` está registrado para las 36 habilidades. Llama a la función original con `Tec_Uno` y aplica las formas
  de `Tec_Mod[x*3+nivel-2]`:

  | Código | Forma |
  |---|---|
  | 1 | cono de 3 |
  | 2 | también hacia atrás |
  | 3 | lluvia |
  | 4 | eco (cola de `Tec_Paso`) |
  | 5 | más grande |

  Con la carga llena aplica todas las formas y +50 % de daño. En la R, `Tec_Clones` añade los clones.
- Sustitución (`Tec_Ov*`): `Cop_Inicio` toma jugador, punto, habilidad y origen (en los clones) de Tec_Ov. `Tec_FacAb`
  (envoltura de `Tec_FacAb0`) multiplica daño y área. `Fnx_EIni` usa `Tec_OvB`. Si se añade una técnica, debe arrancar
  por `Cop_Inicio` y entrar en `Tec_Llamar`.
- Disparo cargado: ×10/×15, escala 3/3,6, radio 60 × escala (núcleo del FireboltJ), 1600 de velocidad. No corta la
  ráfaga (`Pod_Lista`), y `Pod_ACargada` también lanza `s__RapidPair_castFamily`.
- Las paredes no dependen del radio de la bala (`Bala_Libre` devuelve true: las pone el motor por el dummy), así que un
  radio grande no la para al salir.

## v34s: cargadas aparte, maná y mejoras propias del Tauren

- Cargadas: `Tec_CA`/`Tec_CB`/`Tec_CX` (personaje × 4 + tecla) se llenan en `Tec_ModIni`, que también registra las 36
  `TC??` en `Tec_Lanzar`. `Tec_Lanzar` reconoce la cargada por `Tec_CB`, lanza la normal y pone `Tec_CdC` a +45 s.
  `Tec_Botones` se llama en `Pod_Jugadores` y sólo toca botones al cambiar; `Tec_Aplicar` pide un repaso
  (`Tec_CSuc`). La cargada se añade al controlador la primera vez que se muestra.
- Mejoras propias: `Tec_PLv` (nivel + 10 si es cargada) se copia en `Cop_Nuevo` a `Cop_Lv` y se mueve en
  `Cop_Quitar`. Un personaje con mejoras propias se salta las formas en `Tec_Lanzar` (hoy, x 63-69) y lee `Cop_Lv`
  en sus piezas; `Cop_Lv` 0 (piezas fuera de una técnica) vale como nivel 4, y en la R como cargada.
- Ayudas del Tauren: `Tau_Cerca` (enemigo más cercano) y `Tau_Rocas` (anillo de rocas tipo 25).
- Gotas: `Man_Baja` → `Gota_Soltar` (por ExecuteFunc, está definida después) → `Cur_Soltar` tipos 2-5;
  `Cur_Coger` los pasa a `Gota_Coger`.
- Textos: `Tec_MejTxt` (mejoras del Tauren o `Tec_ModTxt`); w3a en `scripts/objetos_v34s.py`.

## v34t: niveles propios en los 9 personajes

- `Tec_Lanzar` pone `Tec_PLv` para todos. Tauren: sus piezas con `Cop_Lv`. Los demás: `Tec_Uno` con m (R ×0,4,
  cargada ×5) y luego `Tec_Extra` (`scripts/extra_v34t.j`), que reparte por personaje (`Tec_XCai`, `Tec_XIvn`,
  `Tec_XFnx`, `Tec_XInk`, `Tec_XSld`, `Tec_XLob`, `Tec_XYtx`, `Tec_XShi`) con el contexto `Tec_Ov` del lanzamiento:
  `Tec_FacAb` ya trae el ×m, también para las pasivas que salen dentro.
- Ayudas: `Tec_XUno` (otra copia de la técnica y recupera el contexto), `Tec_XArea`, `Tec_XTodos` (congelar,
  maldecir, sangrar, Plumas), `Tec_XCura`, `Tec_XIvh` (Raising Heart forzado), `Tec_XEscudo` (registra el daño de Ivan
  la primera vez), `Tec_XMarca`, `Tec_XMortero`.
- `Tec_Lv()` (antes de `Cop_Inicio`): nivel del lanzamiento, 4 si `Tec_PLv` es 0 (ecos, clones, bots). Recortes de
  nivel 1 en Ytx_BotQ/W/R, Lob_BotW/E, Sld_BotR y Shi_BotE.
- Pasivas: `Tec_Espejo` (al empezar `Tec_Aplicar`) copia el nivel de la técnica a su pasiva (tabla `PAS` de
  textos_v34t.py). `Prc_Golpe` deja pasar con `Tec_Apr` > 0; el Tauren mira su Q, Ivan su Chispa y Cairne su Marca.
- Textos: `Tec_MejTxt` y descripciones (`objetos_v34t.py`) salen de `textos_v34t.py`.

## v34u: R normal corta

- `Tec_RC` = 1 mientras `Tec_Lanzar` lanza una R normal y en los ecos de `Tec_Paso` (sólo los usa la R de nivel 4).
- Piezas Ink: `Ink_RcDe`/`Ink_Rc` (en `Ink_Nueva`/`Ink_Quitar`); `Ink_Tick` salta `Ink_Rc` pasos al llegar a `Ink_RcDe`.
  Invoker 120→287, Yetix 1→134 (voladores c 250−133), Shinigami 61→228.
- Lob `s × 0,5`; Cairne `Cop_NT` 333−166·RC (tótems y tipo 26); Fénix `Fnx_RcP[p]` (lo lee `Fnx_Huevo`, NT 167);
  Ivan `Ivo_Rc[s]` (RC o m < 1): `Ivn_OcasoTick` da dos pasos por tick y la copia dura 167.
- Descripciones: `scripts/objetos_v34u.py`.

## v34v: niveles comprados (tienda, fase 1)

- `Tnd_Niv[p*16+m]` (tabla en `scripts/tienda_v34v.j`, antes de `Oro_Muerte`). `Tec_Recalc` lee el nivel 1-4 de ahí y
  `Tec_Empezar` pone `Tec_Apr` 4; `Tec_Lanzar` trata el nivel 5 como cargada (`Tec_PLv` +10, m 1; Tauren m 0,2).
- `Tec_Botones` ya no muestra las `TC??`; `Pod_Botones` no da la T; `Pod_Jugadores` llena la carga sola con la mejora 4.
- `Pod_Premio` da oro (`Tnd_Mapa` por ExecuteFunc); `Pod_Chat` (-poderes) llama a `Tnd_Todo`.
- Ráfaga en `Arm_Emitir` (`Raf_*`), restaurando `RapidPair_lastMissile`.
- `Tec_RC` queda en 0 (código de v34u inerte).

## v34w: interfaz de la tienda y R con 4 niveles

- `scripts/tienda_ui_v34w.j`, antes de `Men_Anfitrion` (necesita `Sel_PX`, `Sel_Modelo`, `Title_Pic`). Ganchos:
  `Men_ApFin` → `Tnd_MenuIni`, `Men_Elegir` → `Tnd_MenuCerrar`, `Men_Fin` → `Tnd_MenuFin`; `Men_Encima`/`Men_Clic` no
  actúan si `Tnd_Ab[Men_Host]`. `Men_Seg` 60.
- Textos: `Tnd_Fijar` calcula en sincronía (cadena, tamaño, posición) y `Tnd_Poner` aplica dentro de GetLocalPlayer.
  Texttags 0 botón, 1-3 secciones, 4-17 niveles, 18 oro, 19 nombre, 20 nivel, 21-26 descripción, 27 precio, 28 comprar.
- Placas: `Tnd_Track` (modelo sólo en el cliente del dueño; tipo en Tnd_HT 0 y jugador en 1). Tipos 0-13 iconos,
  20 comprar, 21 botón. Una vez por jugador (`Tnd_TrHecho`).
- R: 4 niveles en el w3a (`objetos_v34w.py`), `Tnd_Max[3]` 4, `Tnd_RNivel` tras `Tec_Aplicar` en `Tec_Recalc`.
- v34x: piezas de la tienda por delante del panel por distancia real al ojo (iconos 200, marco 196); el icono grande
  se rehace al elegir (`Tnd_GrandePon`): `Title_Skin` no cambia la piel de una pieza ya creada.
- v34y: 21 mejoras en dos páginas con pestañas (Tnd_Niv p*32; Tnd_Hueco/Tnd_SlotM/Tnd_Slot; placas por hueco
  100 + fila*8 + columna). Iconos con 'utI0' (TndIcono.mdl, TitleDummyBlend opaco) y fondo de los paneles 6 unidades
  detrás: con icono Blend y todo en un plano, los marcos del panel se dibujaban encima. Ataque normal en todas las
  categorías de arma; Botín vía Tnd_OroB.
- v34z: cartas Evo permanentes (Evo_Perm/Evo_PN, 4 por mapa en Tnd_MenuIni, nivel cada 2 mapas), Sanadores sin
  sumarse, oro por bajas/wave/misión/mapa (Tnd_OroBaja, Tnd_Wave, Tnd_Mision, Tnd_Mapa), requisitos por nivel
  (Tnd_ReqT) y pestaña ENEMIGOS. Rejilla de cartas alineada con la de los huecos para que ninguna placa se solape:
  los trackables no se pueden ocultar y una placa encima podría quitar el clic a otra.
- v35a: placas de clic solapadas entre tienda y hexágonos: la más cercana no ganaba; se crean primero las de la
  tienda (hipótesis: gana la primera creada) y, con la tienda cerrada, la tienda reenvía al hexágono de debajo.
  Capas translúcidas de la tienda con NoDepthSet. Centrado de texttags con Tnd_Ancho (mayúsculas más anchas).
- v35b: NoDepthSet de v35a hizo parpadear los cuadros; las capas de un mismo modelo van a profundidades distintas
  (fondo -20, marcos 0, huecos +8). v35b-pistas muestra las placas de clic (White.blp, alfa 0,35) y avisa qué placa
  recibe el clic: así se depuran solapes de trackables.
- 09/12: Leon con v35b: hexágonos bien; parpadeo sigue y los iconos no se eligen bien. En v35b-pistas (placas
  White.blp con alfa) ni parpadeo ni fallos de clic: la diferencia es la textura de las placas de la tienda
  (TitleHit.blp tiene alfa 0 en todos los píxeles). v35c (99d669b4…) y v35c-8 (5fea5273…): placas de la tienda con
  White.blp, negras, alfa 0,02 (tienda_v35c.py, v35c.py, hacer-v35c.sh); hexágonos sin cambio. Hipótesis sin jugar.
- 09/12: Leon con v35c: PODERES Y ARMA sin parpadeo; PARÁMETROS y ENEMIGOS parpadean; las placas siguen sin
  responder. El vídeo de v35b-pistas tampoco parpadea en PARÁMETROS/ENEMIGOS (fotogramas iguales). Hipótesis: lo de
  alfa 0 o casi 0 (TitleHit alfa 0 en v35b, GeosetAnim 0,02 en v35c) el juego no lo trata como visible. v35d
  (be558835…) y v35d-8 (fd8ec80e…): placas otra vez con TitleHit.blp y GeosetAnim 1, y TitleHit.blp rehecho blanco
  con alfa 3/255 (afecta también a las placas de los hexágonos). tienda_v35d.py, v35d.py, hacer-v35d.sh. Sin jugar.
- 09/12: vídeo de Leon con v35b-pistas (recording_2026-12-09_18.29.01.mp4, 63 s): con la tienda cerrada todas las
  placas responden (100-104, 205-231, 32, 21); abierta, sólo pestañas y casillas vacías de ENEMIGOS: el clic en el
  centro de un icono no llega a ninguna placa en ninguna pestaña (en el vídeo anterior llegaban porque el cursor estaba
  en las esquinas, fuera del icono de 84 px dentro de la placa de 96). Los iconos son utI0 (TndIcono.mdl, FilterMode
  None) desde v34y; hasta v34x eran uidb (TitleDummyBlend) y se elegían. Hipótesis: el icono opaco se queda el clic
  de la placa aunque esté detrás. v35e (0cd83d42…) y v35e-8 (94e17fc2…), sobre v35d: Tnd_Icono con uidb (v35e.py,
  hacer-v35e.sh). Sin jugar; puede volver el gris de los iconos de v34x.
- 09/12: Leon con v35e: sigue igual (los iconos de uidb no lo arreglan). La cámara no cambia al abrir la tienda y
  las placas caen sobre los iconos. Lo que aparece al abrir: paneles (300), iconos (200), marco (196), grande (200);
  las imágenes de los hexágonos (uidb, 400) no tapan las placas. Diagnóstico v35f-pistas (b4e5ca7c…, sobre v35e;
  v35f_pistas.py, hacer-v35f-pistas.sh): tienda abierta al aparecer el menú, mensajes de clic y de «encima N», y
  chat -d ico | panel | marca | z N | ver para quitar piezas una a una o mover los iconos de profundidad.
- 09/12: Leon: con v35f-pistas sale «encima N» pero no el clic. v35f-pistas rehecho (c640f0c6…, sustituye a b4e5ca7c…)
  con el menú a 600 s para probar sin entrar a un mapa.
- 09/12: Leon con v35f-pistas: con -d ico/marca/panel/z ningún clic, sólo «encima». El hit no llega a Tnd_Hit
  (su primera línea escribe). Hipótesis: piezas con Aloc puesta y quitada no se seleccionan pero se quedan el clic,
  incluso a escala 0. v35g-pistas (39a4a1a0…, v35g_pistas.py, hacer-v35g-pistas.sh): -d aloc (Aloc fija en piezas
  de la tienda e imágenes de hexágonos) y -d quitar (RemoveUnit de las piezas de la tienda). Sin jugar.
- 09/12: Leon con v35g-pistas: ni -d aloc ni -d quitar dan el clic: no son las unidades. v35h-pistas (c3460e38…,
  v35h_pistas.py sobre v35g-pistas): los disparadores de clic de guía, tienda vieja, hexágonos, selección y título
  también escriben en pantalla, y los mensajes de la tienda llevan el id de la placa, por si otra placa se queda el clic.
- 09/12: v35h-pistas: Leon «nada de nada»: ningún disparador de placas recibe el clic (sólo hover). Propuesta de Leon:
  v35i (v35i.py sobre v35e/v35e-8; v35i-pistas sobre v35h-pistas): toda la tienda Tnd_OFF = 1600 a la derecha (terreno
  a 850 como bajo el menú, X 3000-5800); al abrir, SetCameraTargetController(Sel_Ancla, Tnd_OFF, 0) local; botón TIENDA
  (placa 21, texto 0) queda en el menú y CERRAR (Tnd_Boton2, Tnd_TxC, otra placa 21) en la tienda. SHA v35i 8fad1a10…,
  v35i-8 c9aa3f90…, v35i-pistas 9b6663e4…. Sin jugar.
- 09/12: Leon con v35i: «ahora sí funciona»: los clics de la tienda llegan con la tienda a la derecha. Causa exacta sin
  aislar. Informe movido a informes/errores/resueltos/. Parpadeo de PARÁMETROS/ENEMIGOS por confirmar.
- 09/12: v35j (v35j.py sobre v35i/-8/-pistas): Tnd_OFF 2000 (terreno igual al menú hasta X 5888; más allá cambia de
  altura), cámara animada 0,5 s con curva suave (reloj común Tnd_CamT, valores locales), iconos de la tienda otra vez
  utI0 (con uidb se veían grises). SHA v35j 5c14986e…, v35j-8 a2dff6f1…, v35j-pistas 63908973…. Sin jugar.
- 09/12: v35k (v35k.py sobre v35j/-8/-pistas): COMPRAR elegía Impulso extra; a la rama k 20 de Tnd_Hit le faltaba
  return y el final tomaba 20 como índice de mejora. SHA v35k d1694ce9…, v35k-8 73b10ada…, v35k-pistas 15384510….
  Propuesta pendiente de Leon: votación de escenario + LISTO para varios jugadores.
- 09/12: v35l (v35l.py sobre v35k/-8/-pistas), aprobado por Leon: todos votan escenario y marcan LISTO. Placas de
  hexágono por jugador (Men_HT clave 1 = jugador), resalte Men_HovP[p] visible sólo para su dueño (UI_HT 4), nombre local;
  efectos de la esfera con el anfitrión. Voto = clic (cambia hasta LISTO); números de color bajo cada hexágono (Sel_Tx
  6-18). LISTO: caja utB0 250 px a la izquierda de TIENDA, placa de tienda tipo 22, texto Sel_Tx 19; arriba «Listos N/M».
  Todos listos: 5 s (Men_SegG guarda el reloj si alguien lo quita). Men_Resolver: más votado; empate, voto del anfitrión
  o azar; sin votos, Men_Azar. SHA v35l 11dc3096…, v35l-8 0da5d268…, v35l-pistas 5aa012f1…. Sin jugar ni probar en LAN.
- 09/12: v35m (v35m.py + musica_v35m.py sobre v35l/-8/-pistas): música de MMX Regenesis (~/Descargas, OGG), un tema
  fijo por escenario: OleadaTema(e+1) = escenario e (Swamp, IntroLevelSong, Train, FireSong, SigmaFortress2, Snow, Water,
  DesertSong, GBD, Air, SigmaFortress3, Space, SigmaWolf, SigmaFortress1). MP3 64k, mediana −9,3 dB como v27u; tono 1,0
  (el diálogo sigue a 1,07). 14 temas 11,6 MB frente a 10 temas 10,2 MB. SHA v35m 225f2c52…, v35m-8 d3fd21f2…,
  v35m-pistas 20b3f2db…. Sin jugar.
- 09/12: v35n (v35n.py sobre v35m/-8/-pistas): Dlg_Abrir pone el tema del escenario (Ronda_TemaEmpezar) en lugar de
  Heat Capacity; sigue en READY y las waves. DialogoTema.mp3 queda sin uso en el mapa. SHA v35n 3a671436…, v35n-8
  156dc3c7…, v35n-pistas d4092346…. Sin jugar.
- 09/12: v35o (objetos_v35o.py + v35o.py sobre v35n/-8/-pistas): uhpm de los 130 jefes zj ×1,85/3 (11226-12904 ->
  6923-7957); la Torre (zjD0-zjD9, 2 jefes por wave) sin cambio. +25 %/jugador (Rdjv) y cartas Evo siguen encima.
  SHA v35o f3c8acec…, v35o-8 6a991bf0…, v35o-pistas 1d82d015…. Sin jugar.
- 09/12: v35p (v35p.py + objetos_v35p.py sobre v35o/-8/-pistas): R siempre nivel 4 (Tec_Recalc y Tec_Lanzar; Tauren
  con la forma cargada a daño normal, m 0,2), nivel comprado sólo recarga; gotas vuelan 0,4 s hacia quien mató (Vue_*,
  caen a 100 de él, máx. 450); gotas de maná 50; élites ze/zw/zx a la mitad (×6 → ×3 del común); Q W E 7 de maná;
  Res_Poner también con la Misión Secreta. Esfera del localizador de jefes: sin causa encontrada (mismo código y modelo
  que el de bolsas). SHA v35p 8cfddd5c…, v35p-8 3608cb99…, v35p-pistas 6ad9d68f…. Sin jugar.
- 09/12: v35q sobre v35p (sin objetos; scripts/v35q.py, hacer-v35q.sh). Música 105 (+15 %). Supervivientes
  repartidos por tramo: Mis_LargaMeta*(Tramo+1)/(Tramo_Max+1) - Mis_LargaProg; los que quedan pasan al tramo nuevo.
  Menú 120 s (la -pistas 600). LISTO se quita 3 veces por menú (Men_Quita) y luego queda fijo. En el menú tras un
  mapa HealthBarsSetVisible(false) y Ronda_Hud con not Men_On; Men_Fin las devuelve. Jefe_Inmune (DevJefe/B/C):
  sin Cop_Aturdir, Ytx_Congelar, Cop_Empujar, Ink_Empujar, Cop_Atraer, Cop_Arrastrar, tirar de Cop_Area, Cop_Elevar,
  Ink_Levantar, jalón y alma azul de Shinigami ni arrastre de Pod. Torre: Ptl_* (Tor_ ya era de otro sistema),
  3+Tramo portales dumi+ShimmeringPortal en DevWave_Marca con Esc_Nom encima, 1 enemigo/s cada uno 10 s, grupo 1300,
  se cierran y Rfz_Matar(1300,1400) al caer los jefes. Jefes salen con Fase_Muertos*2 >= Fase_Total u Ola_Limpia.
  v35q-lan (map.cfg, lan-v35q.sh) y entrar-memmix-v35q.sh (v35q-memmix/). Variedad de jefes de la Torre pendiente
  del mapa original. SHA v35q 9bbe92d6…, -8 860a863e…, -pistas 727db6b4…, -lan cb6bd57a…. Sin jugar.
- 09/12: v35r (sobre v35q, -8, -pistas, -lan): Torre con 10 jefes de TD Dark Citadel v1.6d (zjT0-zjT9, copia del
  zjD del mismo índice: misma base, vida y daño; modelos del juego: Centauro y Mala'gaShai CentaurKhan, Boss
  ChaosHellscream, Colosus Naga NagaRoyalGuard, Coloso del Mar SeaGiantGreen, 4 Spectrum VoidWalker con tinte,
  Illidan demonio IllidanEvil). Jefe_Nuevo(w): segunda wave de los tramos 0-3 y primera del 4 (el Cuy cierra);
  Jefe_IdK(k) en huecos y Tramo_Rehacer; Raza_KDe acepta r 36; presentación por JefePres_Base sin voz; iconos yiT
  (JefeIconoRazaTk.mdx con el BTN del juego). Presentación con las medidas de los memes (sin calibrar). Canibal Torres
  no entra como jefe. SHA v35r 9f66d665…, -8 ae590460…, -pistas 94f2e3e4…, -lan 111e8388…. Sin jugar.
- 11/12: memmix de v35r (1 jugador, ~50 min): 1.008→1.107 MB, ~5 MB/min los primeros 14 min y ~1 MB/min después;
  game.dll +24 MB: CDataAllocator +27k bloques, ChildDataReg +7k, CAgentBaseAbs 43→129, HSOUND +94, COrderTarget +104.
  Leon: en multijugador hubo mucho lag; antes estable en ~850 MB. Revisión estática sin culpable claro (tablas por
  unidad limpiadas al morir; grupos y locales correctos). v35r-fugas (80595c73…): registro cada 60 s en
  CustomMapData/fugas/v35r-fugas.txt (handle nuevo, unidades de los 16 jugadores, objetos y 10 tipos más numerosos);
  lanzador entrar-memmix-v35r-fugas.sh. Sin jugar.
- 11/12: v35r-fugas jugada (13 min, escenarios 1, 11 y 0): unidades estables ~600 (260 Missile Dummy del reciclador,
  ~300 piezas de interfaz), handle nuevo estable ~17.000 desde el minuto 2: sin fuga de unidades ni de handles del script.
  Memoria 999→1052 MB al cargar 3 escenarios. memmix.csv no se generó; el registro se copió a mano. "free(): corrupted
  unsorted chunks" al cerrar sale también en partidas anteriores (v26u-v27u): cierre de Wine, no del mapa. Lag de
  multijugador sin causa: pedir a Leon si es retraso de órdenes o bajada de FPS, cuántos jugadores y en qué momento.
- 11/12: v35s (d799a87d…, sólo mapa normal; v35s.py, hacer-v35s.sh, entrar-v35s.sh). Leon tras 3 R a la vez en
  multijugador: Fénix con explosión (FireNova2/ThunderClap) sólo al terminar el huevo; W, Q, E, inicio del huevo,
  Renacer y extras por nivel con Firaga_2; W sin bomba hFn1 ni rayo del cielo (quema 3 s sin efecto); rayo del cielo
  sólo en espíritus lanzados por el huevo (Fnx_DeR); huevo sin rayos a enemigos; espíritus de W sin enemigos a 1800
  estallan donde están (hipótesis de «W nivel 1 no hace nada», sin confirmar). Shinigami W/R al 60 %, Lob R al 65 %,
  Ivan R al 60 % (sólo efectos, mismas áreas de daño). Pod_RVivas: cada R cuenta 12 s; con 2+ (Pod_Ligero) huevo,
  gotas de Lob y destellos de Ivan a la mitad, 8 lobos, Shinigami sin bocanadas. Sin jugar.
- 11/12: v35t (d3772719…, sólo mapa normal; v35t.py, hacer-v35t.sh, entrar-v35t.sh), «dale revisión a todas»:
  modo ligero (2+ R en curso) también en Tauren (espíritus cada 1,08 s), Cairne (kodos igual), Invoker (meteoros cada
  1,2 s) y Yetix (escarcha cada 0,42 s, deslizamientos a la mitad). Soldado sin cambio (3 aviones, 16 bombas). En
  ligero hay menos golpes, así que esas R hacen menos daño total. Tamaños de Tauren/Cairne/Invoker/Soldado/Yetix sin
  tocar. Sin jugar.
- 11/12: evaluación de daño (estática): Tec_Curva fija en 0,25 desde v27s; con base medida, daño total por enemigo
  Q 725, W 500, E 525, R 1450 (0,25·Tec_T6; Ivan Q 350). Base = T6 (sin medir) en Soldado Q W E R, Lob W E, Yetix W E,
  Fénix W E, Shinigami W: estimado leyendo el código, Soldado Q ~575, W ~800 en 20 s a un blanco, E ~830, R ~1680;
  Fénix W 370 sin bajas (+170 por espíritu), E ~750; Lob/Yetix W E sin estimar. v35u (22cdcdea…, sólo normal;
  v35u.py, hacer-v35u.sh, entrar-v35u.sh): Tec_Escala en Tec_FacAb0, +30 %/nivel de tienda (1-4), cargada (Tec_PLv
  >= 10) ×1,5, +12 %/mapa superado (Etapa_Hechas); pasivas sin T6 sólo cargada y mapas. Sin jugar.
- 11/12: corrección: la tabla anterior suponía Tec_Base = daño bruto; en las 14 técnicas de v30t no lo es (castigo
  por alcance ×0,6/×0,7 dentro de Tec_Base). Leon: el daño por unidad tocada no se reduce por alcance ni interacciones.
  v35v (18f42b14…, sólo normal; v35v.py, hacer-v35v.sh, entrar-v35v.sh): Tec_Base de las R de Lob 10860, Yetix 7380,
  Fénix 9660, Invoker 11580, Shinigami 9960 (×0,6) y E Shinigami 3675, Q Ivan 389 (×0,7). Multiplicador por técnica
  supuesto (v30t no lo guardó). Cop_Area, Shi_Golpe y jalones ya daban daño completo por unidad; Ivan E reparte 700
  entre 3-6 fénix superpuestos, sin cambio. Sin jugar.
- 11/12: v35w (033d0262…, sólo normal; v35w.py, hacer-v35w.sh, entrar-v35w.sh): fuera del menú Swamped Temple (0),
  Gold Port (2), Base Militar (4) y Campo de Yetix (5) por Men_Off (celdas 0, 2, 10, 11: no aparecen ni responden al
  ratón) y Men_Jugado; Men_Hechos parte de 4 (umbrales de 12 intactos), «Mapas N/8», «Completa los 8 mapas». 8 mapas y la
  Torre = 9; técnicas llegan a la Torre con +96 % por mapas. Sin jugar.
- 11/12: v35x (3b114eef…, sólo normal; v35x.py, torre_v35x.py -> torre_v35x.j, hacer-v35x.sh, entrar-v35x.sh): menú en
  anillo de 8 (celdas 0 2 3 4 6 8 9 10 = esc 1 3 9 6 7 10 11 12; apagadas 1 5 7 11 con esc 0 2 4 5; placas MenHitF de
  las filas que ya había); Tnd_R × 2/3 (máx. 6, R 2/4/6, QWE 1/3/5); oro × 1,5 (baja 3, wave 225, misión 1200, mapa 1500);
  Torre: Hielo 321 piezas y Laberinto 343 con muros (anillos con puertas y huecos), Pueblo/Bosque/Santuario idénticos
  (el original AAA sólo tiene esos 3 escenarios); portales: llamadas cada 30 s, Ptl 1 cada 2 s, ambos con
  DevWave_Limite. Jefes Torre: tramo t wave 1 zjD(2t) zjD(2t+1), wave 2 zjT(2t+1) zjT(2t); tramo 4 al revés (zjT8 zjT9,
  luego zjD9 zjD8). Sin jugar.
- 11/12: v35y (sobre v35x, sin jugar): Torre con jefes de dos en dos (t1 Chupetín+Sideral / Faraón+Gahela; t2 Turry+Pio / Sideral bebasaurio+Susana; t3 Castillo+Cuy / 3XE+Nadacash; t4 LoconM17+Toleshy / Colosus Naga+Centauro; t5 Coloso del Mar+Boss / Mala'gaShai+Illidan demonio; 'zjT' desde la wave 6). Vida del jefe de la Torre por tramo (11226 + 419,5 por tramo, igual en sus 2 waves) y vida Evo de jefes como mucho +10 %. Causa de los comunes que salían al morir el jefe: los huecos de refuerzos (800-899, 1100-1299) ganaban el reparto por fracción pendiente y llenaban el tope; ahora van tras los comunes y portales/llamadas dejan sitio a los comunes pendientes (Ola_PendC). Portales de la Torre: 8 fijos por wave, 5 de los niveles (Pueblo 0-3, Bosque 4-5, Hielo 6-7, Laberinto 8-9, Santuario todos) y 3 de mapas jugados distintos; 3 enemigos cada uno cada 8 s con tope. Variante v35y-torre (Prueba_Torre): 8 mapas superados, entra sola en la Torre y -poderes a todos en la wave 1.
- 11/12: v35z (sobre v35y y v35y-torre, sin jugar): JefePres_Medidas sólo tenía razas 0-8; Torre (13) y razas 9-12 usaban la escala/sitio del mapa anterior (0 sin mapa anterior: jefe invisible en la presentación, visto por Leon en v35y-torre). Medidas nuevas en scripts/pres_v35z.j (método jefe_pres_v25r, giro 35), Torre con 'zjT' si JefePres_T. Leon confirma que ya no ve los comunes que salían al morir el jefe (v35y). Leon propone Tío Quispe y Manifestante lanzapiedras como jefes (ya son comunes zcD3/zcD2 de la Torre).
- 11/12: v36a (sobre v35z, sin jugar): 1 wave por mapa; VP 3 (sus tramos), Santuario 2 (antes 3; jefes de sus waves 1 y 2 de antes: 241 de Panda Wars y 463 de Sanctuary), Torre 10. Wave única con 5 tipos. Oro de wave 450/waves en mapas de 1-2 waves. Pendiente: Torre tramos 1-4 con 2 jefes de cada mapa (los de la wave quitada) y tramo 5 a elegir entre los retirados.
- 11/12: v36b (sobre v36a, sin jugar): Torre de 15 waves (5 niveles × 3; tramo cada 3). Niveles 1-4: waves 1-2 jefes de la wave quitada de cada mapa (Ciudadela Matías/Negro Cabeza, VP Flesh Golem/Vulcanus, Costa Espectro/Behemoth, Grom Médico brujo/Wyrm, Bosque Gigante montaña/Hipogrifo, Santuario Demonio cripta/Señor del foso, Overcraft Salvaje/Dragón verde, Altar Mirmidón/Kael'thas), wave 3 memes (Chupetín/Sideral, Faraón/Gahela, Turry/Pio, bebasaurio/Susana). Nivel 5: Tío Quispe (zjT0) + Manifestante lanzapiedras (zjT2), Caníbal Torres (zjT1, voz de muerte de Aníbal) + Hulk (zjT3, modelo de Dark Citadel en modelos/memes-v36b), Pedro Castillo + Cuy. Fuera los 10 jefes criatura/Spectrum. Torre_RazaW da la raza por wave (presentación, icono, Jefe_IdK); copias zb sólo tras su jefe meme; vida por nivel 11226+419,5·nivel también en jefes de mapa; tipos 4/6/8/10 por nivel. Dark Citadel no tiene a Vizcarra; memes sin usar: Hulk (ya), Patricio, Plok, Cactuar, Billy, Diablo suelto, Bananín, Gordo Conero, Pikachu, Yoshi, Waluigi, Polish Cow, Spooky, Dan Dan, Rana, Loli. v35r no tenía Hulk (el grande era el Ogro friki).
- 11/12: v36c (sobre v36b, sin jugar): 11 memes de TD Dark Citadel como variantes en la Torre (objetos_v36c.py, modelos/memes-v36b). zv/zw nuevas: 1 Spooky Skeleton, 2 Plok (bola de fuego), 5 Pikachu (rayo), 6 Patricio, 8 Polish Cow (Raza_Variantes 13 = 511). Segunda variante zu/zy (Torre_Var2, Raza_VarId; mitad y mitad con la zv): 0 Waluigi, 1 Billy, 3 Yoshi, 4 Cactuar (aguja), 6 Loli Killer, 7 Diablo Anda Suelto. Escala ~140 de alto (élite ×1,6); comprobado: 80 campos usca/ussc tipo 1 y >0 (antes hubo escala 0 por tipo mal), texturas de cada modelo en el mapa o la 1.27b; texturas de Loli decodificadas a mano (Pillow leía alfa 0) y a 256 JPEG. Hamburguesa fuera (sin andar/ataque).
- 11/12: v36d (v36d.py + musica_v36d.py sobre v36c, sin jugar): música MMX Regenesis en orden. Los 8 mapas del menú sólo con temas de escenario: Ciudad Train (OleadaTema3, antes IntroLevelSong), Santuario Swamp (1, antes SigmaFortress3), Altar GBD (9, antes SigmaWolf); VP Fire, Bosque Air, Costa Water, Grom Desert, Overcraft Space siguen. Torre por nivel (Ronda_TemaIndice por Tramo; Tramo_Mover cambia el tema): SigmaFortress1 (14), 2 (5), 3 (11), 4 (OleadaTema15 nuevo) y nivel 5 BossBattle (OleadaTema16 nuevo, Leon «la musica de boss agregala a la 5 torre»). Sin usar en el mapa: OleadaTema2 Intro, 6 Snow, 13 SigmaWolf. SHA v36d 238f61fe…, v36d-torre 2ef96bd7…
