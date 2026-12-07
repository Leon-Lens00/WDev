# Dev Mission v29y: peso de los recursos (contenido neto sin comprimir)

Medido el 02/12/2026 sobre `TerrainDev-Titulo-v29y.w3x` (94976dd4…).

- Contenido: `wc3ctl mpq extract-all` saca 1687 archivos y **171,1 MB netos**. El MPQ comprimido pesa 83,3 MB.
- Scripts del análisis, en el temporal de la sesión: `pesos.py` y `pesos2.py`. Hacen esto:
  - leen las texturas de cada MDX (TEXS);
  - asignan los decorados del `war3map.doo` por posición dentro de `Esc_Vis`;
  - asignan los enemigos `zc`/`ze`/`zj` y la presentación `yp`/`yk`/`yi` por raza (`Raza_DeEsc`);
  - asignan la música por `Ronda_TemaIndice`;
  - clasifican el resto por nombre.
- Lo usado por varios grupos se cuenta aparte. No incluye lo que sale del juego base.
- Las cifras por nombre son aproximadas.

## Por grupo (MB)

| Grupo | MB | Qué pesa |
|---|---|---|
| Interfaz (HUD, paneles, tienda, cartas, iconos) | 28,1 | Texturas 25,2. Los 4 marcos del diálogo (Frame*) son 5,6. Hay unos 20 paneles de 0,7. |
| Presentación de jefes | 27,8 | Modelos 17,9: PresRaza 13,5, HealthJefe 2,6 y PresJefe 1,2. Texturas 9,9, sobre todo los JefeNombre*.blp de 0,09 cada uno. |
| Datos del mapa | 19,8 | `war3map.j` 10,3, wpm+shd 5,0, doo 1,8, w3e 1,1 y objetos 1,0. |
| Intro, título y menús | 19,6 | `Nebula_Radial_PlusZ.mdx` 6,3, logo 1,5, intro 1,1, nebulosas y paneles. |
| Personajes y técnicas | 11,5 | HeroBG0-7 y paneles 7. Modelos y retratos, unos 3. |
| Sonido y voces comunes | 9,4 | Fanfarria 1,1, tema de diálogo 1,1, canción de la intro 0,85. |
| Efectos y otros modelos | 7,5 | Rayos del jefe, brillos, misiles. |
| Sueltos y compartidos | 5,3 | Texturas pequeñas de menús y armas. |

## Por mapa (MB): contenido propio + presentación de jefes

| Mapa | Propio | Presentación | Total | Detalle |
|---|---|---|---|---|
| Templo Zandalari | 9,4 | 4,4 | 13,7 | Decorado 5,6 + 2,0 de texturas, música 1,7 |
| Selva Zandalari | 7,3 | 2,4 | 9,8 | Música y ambiente 4,1, decorado 3,2 |
| Selva + Templo (compartido) | 3,1 | — | 3,1 | Plantas Zerus |
| Costa del Caribe | 5,3 | 3,0 | 8,3 | Decorado 3,1, música 2,1 |
| La Ciudad | 5,0 | 1,1 | 6,2 | Música 2,0, voces de peruanos 2,4 |
| Village Protectors | 3,0 | 2,8 | 5,8 | Música 2,1, enemigos 0,9 |
| Swamped Temple | 2,1 | 2,9 | 5,0 | Sólo música (decorado y nagas del juego) |
| Gold Port | 2,1 | 2,6 | 4,7 | Sólo música |
| Base Militar | 2,1 | 2,5 | 4,5 | Sólo música |
| Campo de Yetix | 2,9 | 1,6 | 4,5 | Música 2,3, pingüinos 0,6 |
| Presentación sin mapa fijo | — | 4,4 | 4,4 | Fondo, rayos, nombres comunes, modelos de varias razas |

## Conclusiones

Lo que más pesa:

- texturas de interfaz grandes (unos 25 MB);
- la presentación de jefes (27,8 MB);
- la nebulosa del título (6,3 MB en un solo modelo);
- el decorado Zerus de Zandalari;
- la música (unos 2 MB por mapa).

MDX y TGA comprimen mucho en el MPQ; BLP JPEG y MP3 casi nada.

## Modelos de la presentación de jefes

Tabla completa por jefe: `devmission-pesos-v29y-presentacion.txt` (90 jefes `yp`, 83 modelos distintos).

- Cada PresRaza/PresJefe es el modelo de la unidad jefe (`zj`) girado 35° hacia la cámara (`jefe_pres_v23j.py`).
  Pesa lo mismo que su original: proporción 1,00 en los 90, con ±1 KB.
- Total sin repetir: originales 14,72 MB, presentación 14,73 MB. Los recortados de v27u pesaban 7,77 MB.
- De esos 14,7 MB, 9,4 MB son copias de modelos del juego (war3.mpq/War3x.mpq). El mapa no los tendría si no
  existiera la presentación. Los otros 5,35 MB duplican modelos ya importados en el mapa: dinosaurios, peruanos,
  pingüinos, elfos de sangre y demonios de VP.
- Los más pesados: PresRaza43 Cuerno Sangriento 620 KB, 49 Gran Espinosaurio 608, 40 Raptor del templo 561,
  47 Alosaurio 552, 14 Druida de la Garra 489, 45 Mago de sangre/Kael 383. Los más ligeros son los pingüinos, de
  30 a 54 KB.
- Ya se comparten 7 modelos entre jefes iguales: PresRaza06, 21, 45, 80 (×3) y PresJefe5, 10.

## Interfaz: texturas (análisis del 02/12/2026, sin cambios en el mapa)

Grupos Interfaz, Personajes (fondos HeroBG y paneles) e Intro/menús.

**Formato y cómo se cargan**
- Casi todas son BLP con paleta y alfa de 8 bits, la mayoría de 512×512 (0,68 MB sin comprimir).
- Se dibujan de tres formas:
  - como textura de destructibles `ATtc` (692 en el w3b);
  - desde modelos como `UI\Dialogue\Conversation.mdx`;
  - el HUD, por `war3mapSkin.txt` (HudTile01-03).

**Peso de las texturas con paleta: 42,4 MB sin comprimir**

| Formato | Sin comprimir | En el MPQ (zlib 4 KB, estimado) |
|---|---|---|
| Paleta actual | 42,4 MB | 9,7 MB |
| BLP JPEG calidad 85 (`blp_jpeg.py`) | 10,4 MB | 9,5 MB |
| BLP JPEG a la mitad de resolución | 3,7 MB | 3,3 MB |

- El formato JPEG apenas reduce el peso dentro del MPQ, porque la paleta ya comprime bien.
- Lo que sí cuenta es la resolución.
- Memoria decodificada estimada (RGBA con mipmaps): unos 84 MB. A la mitad de resolución serían unos 21 MB.

**Sin referencias**
- 26 texturas no aparecen en el j, los objetos, los modelos ni el skin: 4,2 MB netos.
- Entre ellas, `UI\Dialogue\FrameRed.blp` y `FrameBlue.blp` (1,4 MB cada una). `Conversation.mdx` usa sólo FrameOpenRed/Blue.
- No hay texturas idénticas byte a byte.

**Texturas del juego disponibles (peso 0)**
- `UI\Widgets\EscMenu\Human`, `UI\Widgets\ToolTips\Human`, `UI\Glues\ScoreScreen` (fondos, bordes, barras).
- `UI\Console\Human\HumanUITile01-04`, `UI\Widgets\Console\Human`.
- Los bordes del juego vienen en piezas (esquinas y lados). Un panel de un solo plano no puede usarlas como marco: hace
  falta un modelo de 9 planos o un fondo del juego con un marco propio fino.

## Aplicado en v29z

Ver `devmission-interfaz-v29z.md`.

- Fase 1: fuera 24 texturas sin uso.
- Fase 2: sólo los botones de la tienda; los paneles grandes se ven a 300-800 px y conservan 512.
- Resultado: −1,28 MB en el mapa (83,3 → 82,0 MB).
- La fase 3 (texturas del juego) espera la elección de Leon.
