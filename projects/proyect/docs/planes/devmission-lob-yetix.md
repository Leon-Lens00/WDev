# Lob y Yetix para Dev Mission (v29e, 01/12/2026)

Leon: "iras a /home/snz/Descargas/Dev Us Dimensional v0.76a.w3x ubicaras los personajes de lob y yetix(pinguino) y me
propondras habilidades para ello, Lob lidera un efecto ahi de araniazo rojo en su kit, y el pinguino lideras poderes
de stun y hielo poderosos". Estado: **Validated** en v29e (sin jugar); ver «Implementado en v29e». Mapa fuente sólo leído
(SHA-256 14e28aa2…, 88,4 MB); extracción en /tmp/claude-1000/dud/x.

## Lo que hay en Dev Us Dimensional

**Mr Lob** (H00B, base Hmgd, icono BTNDireWolf, modelo `war3mapImported\Lobo.mdx` 196 KB con `Lobo.blp`; secuencias
Stand ×4, Attack -1/-2, Walk, Spell, Spell 2, Stand Ready, Stand Victory, Death; sin Portrait). Todo su kit usa el
zarpazo rojo `Reaper's Claws Red.mdx` (17 KB, Stand 1 s) por el proyectil SemiUniversal, sangre BloodElfSpellThiefBlood:
- A (A009 LobFun): zarpazo en el área elegida, alcance 150+75·nivel.
- Q (A00G LobBlink): se lanza al punto con estela de garras; garras ×2.
- W (A00A LobFunGun): abanico de 8 garras a 12,5° (−50°..+37,5°), con lentitud ACsw.
- E (A00I LobArea): garras acumulativas a la espalda (6 zarpazos detrás, 90°..240°).
- Voces: LobUp01, LobUp02, Lob Slec, Lobo Prese.

**Yetix** (H006, pingüino nativo `units\critters\Penguin\Penguin.mdl` ×2,25, icono BTNPenguin):
- A (A00O Yetix Fun): escarcha FreezingBreathMissile en arco; al final Nova de hielo (A00H, ACfn, 2 s).
- Q (A00P Yetix Two): rayo de 1000 que congela lo que cruza (A00U, ACcb, aturde 2 s).
- W (A00V FunnyFun, AOwk): se vuelve invisible y deja una copia falsa que al morir suelta una nova.
- E (A010 Yetix Doll, h012 pingüino ×3 con Atau): muñeco que provoca a 750 cada segundo durante 5,5 s con la voz
  "Kcharte" y al acabar o morir congela/daña en 1000 (A00U).
- Voces: YetixUp01, Yetix02Up, YetixGemi, By_Yeti_Kcharte_vos.
- Efectos de hielo importados y sin usar en su script: Winter Blast SD (96 KB), Ice Shard (33 KB), FrostBoltV1 y
  FrostBoltRainV (45/44 KB), Crystal Beartrap SD (136 KB), Ubershield Azure (79 KB).

## Propuesta

Huecos libres: técnicas 48-62 y 103 → Lob 48-55 (celda 6), Yetix 56-62 + 103 (celda 7). Q W E R como los demás,
4 pasivas por personaje y regla de Leon: pasivas sólo por disparo (Prc_Golpe). Daños y recargas al nivel del Soldado.

### Lob: zarpazo rojo
- **Q Embestida**: salta hasta 750 hacia el punto dejando una fila de zarpazos rojos; al llegar, zarpazo doble en 250
  (×2 como el original). Si mata, la recarga baja a la mitad.
- **W Abanico de garras**: 8 zarpazos en abanico de 100° que avanzan 600 (el FunGun original) y frenan.
- **E Garras a la espalda**: Lob gira y deja 6 zarpazos a su espalda y lados; acumulables: cada uso en 6 s suma uno más
  (hasta 3 capas).
- **R Cacería**: 8 s; salta de enemigo en enemigo (hasta 8) dejando una cruz de zarpazos en cada uno y vuelve al
  punto de partida; los jefes reciben el doble de zarpazos.
- Pasivas por disparo: **Desgarro** (marca acumulable; a 5 marcas estalla un zarpazo grande), **Eco de garras**
  (20 %: zarpazo extra detrás del blanco), **Sed de sangre** (cura un poco por zarpazo que acierta tras un disparo),
  **Manada** (10 %: un lobo fantasma rojo, Lobo.mdx translúcido, carga en línea con garras).

### Yetix: hielo y aturdimiento
Congelar = aturdir con copia dummy (Storm Bolt/Frost Nova como en el original) + tinte azul y animación detenida;
en jefes, la mitad de duración.
- **Q Escarcha**: bola en arco que estalla al final con Winter Blast: congela 1,5 s en 400.
- **W Rayo glacial**: rayo recto de 1000 que atraviesa y congela 2 s a todos (Ice Shard sobre cada uno).
- **E Muñeco Yetix**: pingüino ×3 que provoca en 750 cada segundo durante 5,5 s con la voz Kcharte; al terminar o morir
  estalla y congela 2,5 s en 1000 (FrostBoltRain sobre los blancos).
- **R Era de hielo**: Yetix se vuelve intocable 1 s y deja su copia; 8 s de lluvia de FrostBoltRain en 900 (cada
  impacto aturde 0,5 s); al final un anillo de Crystal Beartrap encierra y congela 3 s a todo el área.
- Pasivas por disparo: **Congelación** (cada disparo suma escarcha; a 5 congela 1,5 s), **Fragmentos** (15 %: 3 Ice
  Shard en abanico detrás del blanco), **Ventisca** (10 %: nova de hielo en el blanco), **Señuelo** (8 %: copia
  pingüino que provoca 3 s y estalla congelando, la W original).

## Por decidir con Leon
- Retratos: Lobo.mdx no tiene Portrait (usar Stand con el método de retrato ligero) y el pingüino nativo sí.
- Cuerpo de Yetix: pingüino nativo ×2,25 o YetixM/YetixAni (son planos de 2 KB para la selección del mapa original).
- Si el congelado debe detener también a jefes o sólo frenarlos.

## Implementado en v29e (01/12/2026)

Leon: "Aplica esa recomendación y habilidades, el modelo de yetix tómalo y súbelo la escala en el mismo modelo antes
que el juego, así efectos en el yetix no salen con escalas grande". Decisiones: retrato de Lob con su Stand (método de
retrato ligero, `retrato_v29e.cjs`, zoom 0,85), Yetix = pingüino del juego con ×2,25 horneado (`hornear_escala_v29e.cjs`,
error de pose 5,7e-5) y usca 1; congelar dura la mitad en DevJefe/DevJefeB.

- Numeración final: Lob 48-54 (celda 6, 7 técnicas), Yetix 55-62 (celda 7, 8 técnicas); Sed de sangre va dentro de
  Desgarro. Puentes ALq1-4 / AYq1-4 con las recargas del Soldado (13,16 / 19,74 / 19,74 / 36,45).
- Lob: Q Embestida (copia hasta 750, zarpazos 250 a 150, final 2×600 a 250), W Abanico (8 zarpazos, 300 una vez,
  frena 2 s), E Garras a la espalda (6 por capa, hasta 3 en 6 s), R Cacería (8 presas, cruz 700 a 250, jefes ×2).
  Pasivas: Desgarro (5 marcas → 600 a 250 y cura 3 %), Eco de garras (c, 1 s), Manada (c/2,5, 6 s).
- Yetix: Q Escarcha (600 a 400, congela 1,5 s), W Rayo glacial (1000, 500, congela 2 s), E Muñeco (provoca 5,5 s a
  750, 800 a 1000, congela 2,5 s), R Era de hielo (8 s de lluvia 300 a 200 + 0,5 s; final 1000 a 900, congela 3 s).
  Pasivas: Congelación (5 marcas → 1,5 s), Fragmentos (c), Ventisca (c/2,5, 4 s), Señuelo (c/3, 10 s).
- Sin la "recarga a la mitad si mata" (1.27b no tiene recarga parcial). Winter Blast SD y Crystal Beartrap SD
  sustituidos por FrostNova/FreezingBreath del juego (piden texturas de Reforged).
- Corrección: Ink_Tick arranca el reloj de Cop cuando hay frenados/aturdidos (afectaba también al Soldado).
- Fuentes: `scripts/v29e.py`, `objetos_v29e.py`, `modelos_v29e.py`, `hornear_escala_v29e.cjs`, `retrato_v29e.cjs`,
  `hacer-v29e.sh`, `fuentes/v29e/` (SHA256SUMS). pJASS correcto, j/objetos/modelos iguales en dos pasadas,
  reextracción y verify (1668 legibles), 28 imports nuevos.

| Mapa | SHA-256 |
|---|---|
| v29e | 49ccc94c… |
| v29e-intro-original | dd2feb24… |
| v29e-prueba | cf62ff9f… |
| v29e-lan | a4a739e3… |
| v29e-jugadores | 5b256109… |
| v29e-jugadores-registro | 2b804360… |

Sin comprobar: todo en juego (encuadre de retratos, tamaño de zarpazos, momento del golpe de la lluvia supuesto a
0,45 s, sonidos, daños, MVP y barras de vida).

## v29f: Yetix rehecho (01/12/2026)

Leon pidió habilidades más llamativas: Q con 3 misiles en cono (10°) que levantan un cubo de hielo que crece al área,
toma impulso y cae con aturdimiento; W según mi recomendación; E con la copia de Yetix volando y girando (animación
por índice: la vuelta está en su Stand 3, índice 2, como dijo Leon), cubo creciendo dentro, misiles de hielo por
tierra desde cada baja que la alimentan (+50 de área) y caída sobre el enemigo más cercano o desde arriba, con
YetixGemi al impactar; R con pingüino girando en el centro, lo de antes, mis recomendaciones y varias instancias de la
E que se alimentan de la baja más cercana; Señuelo deslizante; camino de hielo con el efecto de la W de Jakiro.

- Tipos de Ink: 30 bola, 31 rayo, 32 Yetix volador, 33 Era de hielo, 34 golpe de lluvia, 35 cubo de Q, 36 misil de
  baja, 37 pingüino deslizante, 38 Señuelo. Bajas: `Ytx_Muerte` desde `Oro_Muerte`.
- Q: 3 × (350 a 250, aturde 1,2 s). W: muro de picos y abanico de 5 (300 a 150, congela 1 s). E: 450 + 50 por baja
  (tope 1500), 900, congela 2,5 s, carga 5 s. R: lluvia/ventisca, 7 deslizantes (250 a 110, 1 s), 3 instancias
  (350, 600, caen a los ~7,5 s), anillos 300/600/900 con 1000 y 3 s; temblor de cámara local (sólo visual).
- Aturdir de las técnicas: la mitad en jefes, como congelar.
- Recursos: IcePath.mdx de DotA 6.83d (`fuentes/v29f`, textura del juego `Textures\snowflake2.blp`) como
  `war3mapImported\YtxSenda.mdx`; bloque del aliento de escarcha del juego como pieza hYk4; YetixGemi en WAV mono
  22050 (`YtxGemi.wav`) para el sonido 3D.
- Fuentes: `scripts/v29f.py`, `objetos_v29f.py`, `hacer-v29f.sh`, `entrar-v29f*.sh`.

Sin comprobar en juego: tamaño del cubo respecto al área (escala r/135 medida en el modelo), altura del cubo alrededor
del pingüino, que el giro del Stand 3 se repita bien a timescale 1,6, el temblor de cámara (toca lo local: LAN).

Construido (Validated, sin jugar): pJASS correcto, dos pasadas iguales, reextracción, verify 1670 legibles.

| Mapa | SHA-256 |
|---|---|
| v29f | a941367d… |
| v29f-intro-original | 7567392c… |
| v29f-prueba | 82530dc7… |
| v29f-lan | 5065cfb8… |
| v29f-jugadores | 870a702c… |
| v29f-jugadores-registro | 768a47c4… |

## v29g: ajustes de Yetix tras la prueba de v29f (01/12/2026)

Pedido de Leon: Q con más vuelo; R con pingüino más grande y su sonido en cada giro, deslizantes cada 0,5 s, impactos
de la lluvia al doble de área que curan a Yetix, y al final el pingüino forrado de hielo que se lanza a un enemigo;
temblor que no descuadre la interfaz; voz de Yetix más alta; música −35 %; E sin provocar, con bolas de la Q en cada
giro; la pasiva de ataque con pingüino deslizante o bola de la Q. Sólo 2 mapas (normal y prueba); la prueba empieza
en el mapa 1.

- Q: cubo hasta 450 (antes 180), caída acelerada; impacto en el paso 32.
- E: `Ytx_VolBola` en cada giro (k > 17): bola desde el pingüino (altura + 100, arco 400) al enemigo más cercano del
  área o a un punto de ella. Bolas con altura de salida en `Ink_A` (`Ytx_Bola`).
- R: pingüino ×2,4; sonido en cada giro (35 pasos); deslizantes cada 17 pasos; lluvia 400 de área y escala ×2, cura
  1 % por impacto (`Ytx_Curar`); tras el anillo 3, cubo 600 alrededor del pingüino, sube a 300 (0,6 s), se lanza al
  enemigo más cercano a 2000 o sube a 750 y cae: 1500 a 600, congela 3 s (`Ytx_EraImpacto`).
- Temblor: `Ytx_Temblor` pone `Sacude_Mag` (el de Goku, que `FollowCamera` aplica a cámara e interfaz juntas) y
  `Ytx_SacFin`; `FollowCamera` lo quita al pasar el tiempo. El ruido nativo EQ descuadraba el HUD. La R de Ivan
  sigue con ruido nativo (`Ivan_Ruido`), sin tocar.
- Pasiva Fragmentos: la mitad de las veces, además, pingüino deslizante (`Ytx_DeslizaDe`) o bola de la Q.
- Voces: `Ytx_Voz` = `Racha_Sonar` (2D a 127, para todos), precalentadas con `Son_Cero`; WAV con limitador:
  Kcharte +12 dB (media −12,3 dB), YetixGemi +8 dB (−10,3 dB).
- Temas: volumen 113 → 73.
- Prueba: `Esc_Elegido = 0`, registro `lat\v29g-1.txt` (antes seguía con el nombre de v27w), líneas «ytx» (tope 600).

| Mapa | SHA-256 |
|---|---|
| v29g | e60edf94… |
| v29g-prueba | 98b7fd50… |

Validated (pJASS, dos pasadas, reextracción, verify 1670), sin jugar.

## v29h: más daño en la E y sus instancias (01/12/2026)

Registro de v29g-prueba (6 min, mapa 1, nagas): la W lanzó el abanico las 15 veces (5 fragmentos siempre; golpes 0-3,
porque estalla a 1000, donde a menudo no hay nadie). Q 285 cubos, E 37 caídas con 157 alimentaciones (una llegó a
1500), R 8 veces con anillos y pingüino grande (siempre encontró blanco). Pedido de Leon: más daño en la E y en sus
instancias de la R, y que crezca al crecer.

- Daño = base × área / área de salida (`Ytx_Alimentar`); E 1300 a 450 (antes 900), instancias de la R 900 a 350
  (antes 600). Con el tope de área 1500: E hasta ~4330, instancias hasta ~3860.
- Prueba: «E cae … dano N», registro `lat\v29h-1.txt`.

| Mapa | SHA-256 |
|---|---|
| v29h | e7b4eed6… |
| v29h-prueba | aafa232d… |

Validated, sin jugar.

## v29i: W con rayos que cargan, R más abierta, voz 3D con alcance (01/12/2026)

- W: 5 rayos (tipo 39, `Ytx_PasoRayoB`) en abanico de 5° desde donde se lanzó; crecen 0,45 s (escala 0,4 → 1,8)
  mientras avanza el principal, retroceden 140 (0,21 s) al estallar éste y salen a 130 por paso hasta 1300: 800 a 130
  una vez y congelan 2 s, con fragmento y camino de hielo.
- R: instancias a 700-1500 del centro (antes 350-750).
- Voz: `Ytx_Voz(f, x, y)` en 3D con su grupo (SonP_Toma 17), distancias 2500/10000 y corte a 5000; en v29g/v29h era
  2D y se oía en todo el mapa.

| Mapa | SHA-256 |
|---|---|
| v29i | 5091d1a1… |
| v29i-prueba | 285df889… |

Validated, sin jugar.

## v29j: ajustes de Q, W, R y volúmenes (01/12/2026)

v29i jugada: «quedó bien». Ajustes pedidos:
- Cubo de la Escarcha (Q, bolas de la E/instancias, pasiva): golpe a 2 × S (500); el cubo conserva su tamaño.
- W: principal a 13,3 por paso (20 %) hasta 2000 (estalla a 4,5 s), pico cada 6 pasos y camino cada 9; rayos que
  cargan a 15° y crecen hasta el paso 150.
- R: pingüino final 4000 a 600 (antes 1500): suma de media lo de una R completa por enemigo.
- Voz de Yetix 102 (−20 %); temas de música 84 (+15 %).

| Mapa | SHA-256 |
|---|---|
| v29j | d413b4ee… |
| v29j-prueba | 7232b763… |

Validated, sin jugar.

## v29k: W más rápida y larga (01/12/2026)

v29j jugada: «quedó bien». W principal a 18 por paso (+35 %) hasta 3000 (+50 %), estalla en el paso 167 (5 s); los
rayos que cargan crecen hasta ese paso y recorren 3000 (antes 1300).

| Mapa | SHA-256 |
|---|---|
| v29k | 3bba297f… |
| v29k-prueba | bef43243… |

Validated, sin jugar.

## Shinigami: propuesta (01/12/2026, sin implementar)

Leon pide pasar a Lob con el modelo Hero_Shinigami de DevMission v0.96 y una R como su vídeo
(`~/Vídeos/recording_2026-12-01_13.25.02.mp4`: cadenas que caen, pozo oscuro con borde púrpura, mano gigante que
golpea). Recursos y créditos en `fuentes/shinigami/LEEME.txt`.
- El pozo con cadenas del vídeo es Chain Prison («Hell Bound»). Su aviso del validador: la capa 1 del material 2
  apuntaba a una animación de textura que no existe; se corrigió en `fuentes/shinigami/ChainPrison.mdx`.
- La mano es nativa: AIsoTarget.mdx (Gema de almas, HandSoulGem.blp).
- El retrato actual (`Camera "Portrait"`) está a ~370 de distancia y apunta al pecho (84 de altura): sale lejos.
  Encuadrarlo a la cara como en v28m. Hero_Shinigami no tiene animaciones Portrait ni Spell (Stand -1/-2,
  Attack -1/-2, Death, Dissipate, Walk).
- Q, W, E, R y pasivas: propuestas en el chat del 01/12; pendiente de la elección de Leon.

## v29l: Shinigami implementado (01/12/2026)

Leon: "shinigami entra como nuevo pj, luego trabajaremos las habilidades de lob / tus recomendaciones ... aplicalas,
solo a la R, ... area ... 1500"; Cosecha amplifica daño (sin recargas parciales en 1.27b). Lob queda igual.
- Celda 8, `hShi` (Hero_Shinigami tal cual, BTNBanshee), técnicas 160-166, puentes AKq1-AKq4 (copias de ASq1-4),
  cartas DK60-DK66, icono DT8K, retrato dpk8 (retrato_v29l.cjs: cámara a la cabeza, CA −10, CD 160, CZ 10, CE 7),
  MVP hMfK, barra hbiK, voces 24-26 (Banshee del juego).
- Piezas: hKk1 Grim Reaper (ShiSegador), hKk2 garras azules (ShiGarra), hKk3 prisión (ShiPrision: Hell Bound sin el
  disco de sombra a z 500 y alturas ×0,3, prision_v29l.cjs), hKk4 mano AIsoTarget del juego.
- Rayo SHCH en `Splats\LightningData.slk` (fila Y30, Chains.blp del juego, relampago_v29l.py).
- Ink tipos 40 Q, 41 W, 42 Segador, 43 R, 44 alma. Marcas Mrk_* clase 2 (8 s). Cosecha: hasta 6 almas en órbita,
  2,5 % de daño cada una (7 % en T7) sumado en `Her_Dano` (`Shi_Amp`); se van una cada 1,5 s tras 12 s sin almas.
- R a 1500 × área: cadenas 0-30 pasos, prisión a escala r/165 en el paso 12, arrastre 14/paso hasta 90 y 5/paso
  hasta 240, 90 cada 10 pasos, mano a escala r/300 en 70/130/190 (golpe a +36 pasos: se cierra en 2700 de 3667 de su
  Birth, a velocidad 2,2), 2 Segadores en el paso 40, cierre con 600 en el 240.
- **Sin deformación de terreno**: Missile y GroundCollision usan GetLocationZ en el juego; un cráter podría cambiar
  esa altura (riesgo de desincronización no medido). El hundimiento es el anillo de la prisión.
- Sonidos de interfaz estéreo (puertas, nacimiento, muerte, ráfaga, terremoto): en 3D no suenan; `Shi_Son2D` los
  toca en 2D sólo donde la cámara local está a < 3500 (el sonido se toma fuera de la rama local).
- Desde v29l el nombre y la descripción del mapa llevan la versión (`nombre_version.py`), pedido de Leon.
- Mapas: v29l 64be5379…, v29l-prueba 59ee1d83…. **Validated** (pJASS, reextracción, verify); sin jugar.
- A vigilar al jugar: alto de la prisión a 1500 (cadenas ~1350), tamaño del Segador (escala 1), momento del golpe de
  la mano, volumen de los sonidos 2D, nombres largos en las cartas ("Cadenas del inframundo").

## v29m: Shinigami rehecho (01/12/2026)

Pedido de Leon tras ver la propuesta: Q en abanico, almas que se gastan, almas azules por empalamiento, W ×5 de área
con cadenas de 2 en 2, E con 2 Segadores, R de 10 s con empalamientos y la mano del vídeo (Demon Hand).
Fuentes: `scripts/v29m.py`, `objetos_v29m.py`, `modelos_v29m.cjs`, `hacer-v29m.sh`; modelos en
`fuentes/shinigami-v29m` (Chain Impale y Demon Hand + Hell Roots de Judash137, subidos por Khil; créditos al autor).

- Almas moradas: toda baja del Shinigami (y de sus marcados) suelta una; orbitan siempre (hasta 6, se van tras 20 s
  sin nuevas). La Cosecha sólo da la amplificación. Con 3 o más, la técnica siguiente las gasta: ×(1 + 0,15 n) de
  daño, escala y ritmo (`Shi_Gastar`, `Shi_GS`). "Suficientes almas" se interpretó como 3.
- Almas azules (hasta 3): el empalamiento de los disparos va con la Marca de la muerte (prob. del arma entera, cada
  0,8 s; la mano usa un tercio y 3 s). Si el empalado muere, una cadena del Shinigami trae el alma azul; cada una suma
  150 al radio principal de la técnica siguiente (Q 200, W 1500, E 350, R 1500).
- Q: 3 copias a ±20°, 350 cada una; las almas que recogen las agrandan y van al Shinigami al volver.
- W: puerta de 1500 (antes golpe de 300); 5 s de cadenas del centro de 2 en 2 por el suelo (450 al llegar); estalla
  600 en todo el círculo.
- E: 2 Segadores a 250 del punto; siega cada 0,6 s − 0,06 s por arma con tier (mín. 0,24 s) ÷ almas; al final mano
  demoníaca (440) y sus almas salen hacia el Shinigami.
- R: 10 s; prisión r/140 con cadenas a 0,45 de alto (antes 0,3; ~2500 a 1500); cadenas del cielo desde 2800;
  empalamientos del centro de 2 en 2 (escala 3,2, ~1360 de alto) arrastrados por el aire (700); 3 manos demoníacas de
  escala r/128 (la palma cubre el diámetro, golpe a 1,0 s).
- Piezas: 45 cadena/empalamiento (Shi_Punta sigue la punta medida del Birth), 46 alma azul con cadena, 47 mano.
  Rayos de cadena en reserva de 64 (`Shi_JL`). Los jefes no se levantan y se arrastran a la mitad.
- Demon Hand traía el límite de su secuencia a 0: se le pone el de la pose animada (radio 398).
- Mapas: v29m 044fefcf…, v29m-prueba f9a6db22…. **Validated** (pJASS, reextracción, verify); sin jugar.
- A vigilar al jugar: tamaño de la mano gigante (≈2000 de alto al subir) frente a la cámara, que el empalado quede
  sobre la punta, cuántas almas por segundo con muchas bajas, ritmo de la W y de la R, cadenas de la prisión.

## v29n: Shinigami ajustado (01/12/2026)

Pedido de Leon sobre v29m. Fuentes: `scripts/v29n.py`, `objetos_v29n.py`, `hacer-v29n.sh`.

- Almas verdes (antes moradas; modelo AvengerMissile): con 3 o más, +15 % de daño por alma a la técnica siguiente
  (ya no escala ni ritmo). Las que recogen las copias suben su daño un 10 % (hasta ×2) sin agrandarlas.
- Almas azules: hasta 5, +50 de área cada una (antes 3 y 150). Salen de: empalamiento de los disparos, empalados de
  la Q que mueren arriba y malditos que mueren (un empalamiento los levanta y la cadena trae el cadáver).
- Q nueva, Cadena maldita (AKq1 y carta DK60 renombradas): empala a todos los enemigos a 350 del punto (900 arriba)
  y los maldice 10 s (CurseTarget sobre la cabeza; hasta 64 malditos a la vez).
- Empalamientos a 0,65 de alto (escalas 1,7 y 2,1).
- W de 750 (cadenas 500, estallido 800). W y R: la cadena baja desde arriba del centro (700 y 1400) y arrastra.
- R: guadañas (la antigua Q) cruzan la prisión al azar cada 0,45 s (350); golpe final = daño completo de la R
  (Tec_Base[163] = 5800 por su factor de tier).
- E: escala fija (Segador 1, mano hasta 4,5); las almas sólo suben el daño; la siega sólo depende de las armas.
- Mapas: v29n 28bf023e…, v29n-prueba 35a03739…. **Validated** (pJASS, reextracción, verify); sin jugar.
- A vigilar al jugar: cadáveres arrastrados por la cadena (que sigan visibles y bajen), la maldición sobre la
  cabeza, si el golpe final de la R queda muy alto o bajo frente a lo que Leon esperaba ("4k o algo así").

## v29o: almas verdes visibles y pasiva que maldice (01/12/2026)

- Leon jugó v29n: "no juntaba almas verdes al matar". El registro contaba las almas; no se veían porque
  AvengerMissile (puesto en v29n) no tiene geometría. Vuelven a PossessionMissile, que ya es verde.
  Informe: `informes/errores/resueltos/2026-12-01-170500-devmission-almas-verdes-invisibles.md`.
- El empalamiento de la Marca de la muerte también maldice 10 s: si el blanco muere después, se levanta y una cadena
  trae su alma azul (además de la verde de la baja).
- Fuentes: `scripts/v29o.py`, `hacer-v29o.sh` (sólo cambian j y wts). Mapas: v29o 546a3ef4…, v29o-prueba 5ec4a274….
  **Validated**; v29n sí se jugó (el resto, aceptado por Leon: "está bueno").

## v29p: 6 almas azules (01/12/2026)

- Leon jugó v29o ("va bien") y pidió como máximo 6 almas azules (antes 5); +50 de área cada una. Lista por jugador
  `Shi_AzulU/E[p * 6 + j]`. Fuentes `scripts/v29p.py`, `hacer-v29p.sh`. Mapas: v29p 5f1d8703…, v29p-prueba
  1eceb18f…. **Validated**; sin jugar.

## v29q: Lob rehecho, sangrado y frenesí (01/12/2026)

Leon: "con esto shinigami cerrado, ahora que propones para lob para que no sea muy simple y sean muy bueno sus poderes
y pasivas" → propuesta aceptada ("suena interesante, implementa"). Decisiones mías (Leon no eligió): técnicas
desatadas con 10 de Frenesí, sin tinte rojo de pantalla en la Luna, daños y recargas ya al nivel del Shinigami
(2900/2000/2100/5800; 13,16/19,74/19,74/36,45).

- **Sangrado** (sin carta): lista `Lsg_*` (hasta 160), hasta 5 marcas por enemigo y jugador, 6 s desde la última,
  45 por marca y segundo por el factor de quien la puso (barrido cada 33 pasos de Ink_Tick, sangre HumanBloodFootman).
  `Lob_Golpe` = daño + marcas.
- **Frenesí**: muerte de un enemigo que sangra (`Lob_Muerte` desde Oro_Muerte) da 1 a Lob, hasta 10; +3 % de daño a
  Q W E R por punto (`Lob_Desata`); con 10, la técnica sale desatada y lo gasta. Zarpazos hLk1 en órbita (uno por
  punto, ×0,7 al llegar a 10); LobGarra.mdx tiene Stand sin bucle, así que se relanza cada 0,9 s. Se pierde al morir.
- Q **Embestida en cadena** (25): al llegar 600 a 250 y salto al enemigo que sangre más cercano a 600 (2 saltos más;
  desatada 4 y X carmesí 1200 a 400). Zarpazos del camino 250 a 150 con sangrado.
- W **Aullido de la manada**: HowlCaster, 300 a 700 con sangrado, frena 3 s; 2 lobos fantasma (29: LobLobo ×0,8 rojo
  translúcido) 8 s, mordisco 250 a 110 cada 0,6 s, retarget cada 8 pasos prefiriendo a los que sangran, vuelven si
  se alejan 1400 de Lob. Desatada: 4 lobos que estallan (600 a 300).
- E **Estallido de sangre** (27): 8 zarpazos en anillo a 250 (300 a 170) y estallido del sangrado a 600: 350 por
  marca, cura 0,6 % por marca (tope 12 %). Desatada: salta a los que sangran a 450 de cada estallido (tope 24).
- R **Luna de sangre** (26 + caza 28): 10 s (desatada 14) en 900; luna = planeta de Ivan (hIv4) rojo a 750 de altura;
  copia ×1,6 (desatada ×2,1) que caza 12 presas (16) con 2 marcas por cruz; 4 lobos; zarpazo de la luna cada 1,5 s
  (300 a 250); disparos con 2 marcas; final Tec_Base[51] (5800) por el factor a 900 y 3 marcas.
- Pasivas: Desgarro (disparo = 1 marca; la quinta marca de disparo estalla 600 a 250 y cura 3 %), Eco de garras
  (rebota a 2 que sangran a 500), Manada (lobo de 4 s, hasta 3, cada 5 s como mucho).
- Objetos: puentes ALq1-4 y cartas DW48-51 renombrados (`objetos_v29q.py`). Fuentes `scripts/v29q.py`,
  `hacer-v29q.sh`. Registro de la prueba: `lat/v29q-1.txt` (desatadas, estallidos, final de la luna).
- Mapas: v29q 0a856e43…, v29q-prueba 81c896ee…. **Validated** (pJASS, reextracción de j/wts/w3a/w3b, verify); sin
  jugar. A vigilar: que los zarpazos del Frenesí se vean seguidos, tamaño y altura de la luna, coste de los lobos con
  muchos enemigos sangrando.

## v29r: R de Lob que caza y Frenesí que baja (01/12/2026)

- Leon jugó v29q: "la ulti no invocaba nada, y se quedaban unos efectos de araniazos siguiendo al personaje sin
  desaparecer". Informe: `informes/errores/resueltos/2026-12-01-180000-devmission-lob-luna-sin-copia.md`.
- La copia de caza volvía en 0,24 s (`Ink_S = 1` de `Ink_Nueva` = volver; venía de v29e): ahora `Ink_S = 0` con presa
  y busca también a 1200 de Lob. Luna a 380 (antes 750) y ×3 con destello MassTeleport; lobos ×1, opacidad 200.
- Frenesí baja 1 por segundo tras 5 s sin ganarlo (los zarpazos en órbita ya no se quedan siempre).
- Del registro de v29q: el Estallido de sangre llegó a 12 marcas y hubo 4 técnicas desatadas, así que sangrado,
  frenesí y E funcionan.
- Fuentes `scripts/v29r.py`, `hacer-v29r.sh` (j y wts). Mapas: v29r 7f87c433…, v29r-prueba 65ce8f8d….
  **Validated**; sin jugar.

## v29s: Lob con efectos de sangre (01/12/2026)

- Leon jugó v29r: R correcta (5 lunas, copia que caza 12, 4 lobos) pero "se siente aun algo flojo". Eligió modelos y
  usos; informe de v29q movido a `informes/errores/resueltos/`.
- Frenesí: orbes rojos en órbita (Phoenix_Missile del juego con partículas y cintas en rojo, `hLk3`), sin zarpazos.
- Sangrado: Hemorrhage pegado (chest) a cada enemigo que sangra; se quita con la marca.
- Q: con `Lob_GotaOn` en la Embestida, cada enemigo tocado recibe una gota (BloodySplat Missile, `hLk4`) que cae de
  700 en 0,45 s y estalla (Blood Explosion `hLk7`, 200 a 150, 1 marca). Lista `Lgt_*`, hasta 64.
- E Nubes de sangre (sustituye al Estallido; tipo 48): 5 nubes (BloodCloud `hLk6`) 5 s a 320 de Lob; cada 0,5 s rayo
  de sangre (AFOD en rojo, lista de rayos de Ink) a su blanco hasta que muere o sale de 750, y explosión 260 a 150 con
  1 marca. Desatada 7 nubes 7 s.
- R Luna de sangre en 1750 (antes 900): sello de Ivan (`hIv0`) en rojo a 1750/320 y base del huevo del Fénix
  (Warmth en rojo, `LobSuelo`) ×7 bajo la luna; estampida radial de 12 lobos rojos (desatada 16; tipo 49) cada 3 s
  que muerden una vez por estampida (2 marcas, 350, Blood Explosion ×1,6); 3 nubes gigantes ×4 (desatada 4: 600 a
  350, 2 marcas); misil de sangre (Blood Missile ×2,5, `hLk5`) cada 0,45 s desde 1100 con estallido UDeathBlood
  (`hLk8`, 400 a 300, 2 marcas). Siguen la copia que caza y los 4 lobos fantasma; zarpazo final en 1750 con UDeathBlood ×5.
- Lista de piezas que se quitan solas (Fnx_Soltar) de 128 a 256; las explosiones no salen si pasa de 230.
- Colores MDX: se tomaron en orden RGB (el fuego naranja de Phoenix_Missile y RedDragonMissile se lee así); si el
  suelo o los orbes salen azules, era BGR.
- Créditos (Hive Workshop): Hemorrhage (Vinz), Blood Explosion (DeadEnd123), UDeathRetextureBlood (Vadik29),
  BloodCloud (Tirlititi), BloodySplat Missile y Blood Missile (NewbieMapper). Copias en `fuentes/v29s` (SHA256SUMS).
- Fuentes `scripts/v29s.py`, `objetos_v29s.py`, `modelos_v29s.py`, `hacer-v29s.sh`. Mapas: v29s 8216f896…,
  v29s-prueba 67edfcd0…. **Validated**; sin jugar. Pendiente ver tamaño de la nube, del suelo ×7 y la carga con
  muchas explosiones.

## v29t: nubes que se posan, lobos gigantes y aullido de la Luna (01/12/2026)

- Leon jugó v29s: "esta mucho mejor". Pidió:
- Nubes de sangre (E y gigantes de la Luna): rayo cada 0,25 s (8 pasos), 8 s (desatada 10) y se mueven hasta posarse
  sobre su blanco (14 por paso; gigantes 10); buscan blanco cada 8 pasos si no tienen.
- Estampida de la Luna: lobos ×2,5 (2,25), mordida a 300 (antes 130), explosión ×2,6.
- Aullido del anochecer nativo (`Sound\Time\DuskWolf.wav`, war3.mpq) al salir la Luna: 3D, volumen 127, plena voz a
  3000 (`Lob_Aullido`, como `Ytx_Voz`).
- Estallido final de la Luna: 4000 en 1750 (antes Tec_Base[51] = 5800); interpretación de "el promedio de 4k".
- Fuentes `scripts/v29t.py`, `objetos_v29t.py` (textos ALq3/ALq4), `hacer-v29t.sh`. Mapas: v29t 471cb3f4…,
  v29t-prueba 02e2bc14…. **Validated**; sin jugar.

## v29u: nubes que se reparten y rayo desde la nube (01/12/2026)

- Pedido de Leon sobre v29t: con un solo enemigo las nubes van todas a él rápido; con más, se reparten; rayo que salga
  de la nube; nubes ×2.
- `Lob_NubeBlanco`: distancia² (+10000), ×0,5 si sangra, ×(1 + 8 × otras nubes con ese blanco) (`Lob_NubeOcupa`); cada
  8 pasos cambia de blanco si no tiene o si lo comparte. Velocidad 40 por paso (gigantes 30).
- BloodCloud (medido): cuerpo de la nube y lluvia a z 400 del modelo (plano 200×200 centrado). Nubes de la E escala
  2,4 (antes 1,2) a altura de vuelo 0 (antes 230); gigantes siguen a ×4 y pasan de 480 a 0. Rayo desde 400 × escala ×
  0,95: 912 × AFac (gigante 1520 × AFac). No se duplicó la gigante: a ×8 el cuerpo quedaría a ~3200 de altura.
- Fuentes `scripts/v29u.py`, `hacer-v29u.sh`. Mapas: v29u 2aea3dc1…, v29u-prueba b71c4abb…. **Validated**; sin jugar.

## v29v: alcance y daño de las nubes (01/12/2026)

- Leon: v29u "queda bien"; más rango de búsqueda y daño a la medida del intervalo, más en la R.
- Búsqueda: E 1200 (antes 750); gigantes de la Luna 1750 (antes 1200).
- Daño por rayo (cada 0,25 s desde v29t, que multiplicó el daño ×6,4 sin tocarlo): E 260 → 65 (5 nubes × 4/s × 8 s =
  10400 como mucho a un solo blanco, v29s daba 13000); gigantes 600 → 180 (3 × 4/s × 9 s = 19440 como mucho). Por Fac
  y sin contar sangrado (tope 5 marcas).
- Fuentes `scripts/v29v.py`, `hacer-v29v.sh`. Mapas: v29v d2ad5cd3…, v29v-prueba ebf935b2…. **Validated**; sin jugar.
