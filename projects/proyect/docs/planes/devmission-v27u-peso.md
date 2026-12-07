# Dev Mission v27u: menos peso, música nivelada y precarga por mapa

Base: v27t (30/11/2026). Construcción: `work/titulo-devmission-20261026/scripts/hacer-v27u.sh`.

## Peticiones de Leon

- "aplica las musicas de 64, adicional dentro del juego ajustas el volumen ya que hay tema que por defecto suena bajo"
- "en las musicas hay que ver el promedio del sonido, ya que a veces son picos breves y mayoria suena poco"
- "eliminemos duplicados y adaptemos bien, tambien las texturas optimizar, las 81 copias verifica que no tengan
  animaciones inecesarias ya que para la presentacion solo usa sus stand y attack"
- "solo precargaremos la musica que es usara en el mapa y luego se borrara"

## Cambios

- **Música** (`musica_v27u.py`): 20 temas de MP3 128 kbps a 64 kbps estéreo 44,1 kHz. Nivel por la **mediana de la
  energía en ventanas de 3 s** (lo que suena la mayor parte del tiempo), no por la media del archivo. Antes iban de
  −8,6 dB (tema 13) a −9,7 dB (tema 4); ahora todos −9,3/−9,4 (IntroCancion y PresTema 1 dB menos, como en v27n).
  Limitador a −2 dB; algún pico decodificado llega a 0 dB, igual que en los originales. Muestras niveladas en
  `/home/snz/Documentos/Musicx/*-64k-nivelado.mp3`.
- **Precarga por mapa** (`v27u.py`): `Precarga_Todo` ya no precarga OleadaTema1-17. `Ronda_TemaPrecargar` precarga en
  `Dlg_Abrir` sólo los dos temas del mapa que empieza (Rush: `Ronda_TemaIndice` con `Rush_TemaB` falso y verdadero).
  Los temas ya se crean al sonar y se destruyen al pararse; JASS no puede vaciar la caché de Preload.
- **Duplicados** (`recursos_v27u.py`): 68 archivos idénticos por sha256 quitados y sus rutas cambiadas en mdx, w3u,
  w3b, w3d y j; además `NebulaRadialV3\` (sin uso) y `Kael.mdx` → `HeroBloodElf.mdx`.
- **Presentación** (`mdx_secuencias.py`): 83 modelos Pres sólo con Stand y Attack (960 → 326 secuencias, llaves fuera
  quitadas); 14,0 → 7,4 MB sin comprimir. `JefePres_Tick` pide las animaciones por nombre.
- **Texturas**: 38 JPEG de calidad 100 a 90; 24 de mundo/efectos a la mitad. No se tocan UI, HUD, textos, retratos,
  personajes ni el tile North_Snow.

## Estado

**Validated** (pJASS, reextracción por hash, bytes-diff, `mpq verify`). Sin jugar. Pendiente que Leon juegue y diga
si algún tema sigue sonando bajo (el volumen en el juego es igual para todos, 113; se ajusta por tema si hace falta)
y si alguna textura reducida se nota.

Tamaño: 117,7 MB (v27t) → 82,7 MB. `mpq verify`: 2024 entradas legibles en cada variante.

| Mapa | SHA-256 |
|---|---|
| v27u | b244346a707a25b19b3c8028dad1aeb9e8c8ecd56c8db4c5ddf2a2be90be6238 |
| v27u-intro-original | 6d8ceada809cdcb8a3fc71843a931c6aa53c0367f083c6a82ffc65b4075df0f1 |
| v27u-prueba | 2df2a6287af51034a1e61bfb472ff569c10ff7c403a8412a32bdca4242eed043 |
| v27u-lan | 833190a70d76bfff8cc61cbc4cab40c2e80c5dfc53490924d2598e7487e49eba |
| v27u-jugadores | c04b3425b9e866f5d5e9aa3b2a9d151f52f49805fec035063f13e2d92f0d79a9 |
| v27u-jugadores-registro | 15f0f667d1bd33ad86be8c01157c7e02e031d412b4b27844877705822d20bc7e |
