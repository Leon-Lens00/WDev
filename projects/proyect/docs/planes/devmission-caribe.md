# Dev Mission · zona del Caribe

27/11/2026. El usuario eligió una zona jugable de The Caribbean v1.10.2 para un escenario nuevo.
El original en Documentos tiene SHA-256 `2ceb0e44428ae79cecd394b1ddda991c179ce6a337d46aa9353cbe8e3c5cef45`.
La base es v26e (copia de prueba). El candidato se construye en `work/devmission-caribbean/`.

1. Trasladar el recorte central (vértices X 8–76, Y 68–114) a un hueco al suroeste de la malla, en (18, 70).
   El hueco no tiene camino ni objetos colocados. Conservar rejilla, escala y dimensiones de v26e. La paleta ya
   está llena: usar equivalencias sin reemplazar texturas globales. Mantener sombras, bloqueo, alturas y agua.
2. Trasladar los doodads compatibles del recorte, con rawcodes propios para los objetos modificados. Resolver las
   texturas y modelos que instalan y excluir dependencias de la interfaz o el código de la fuente. Validar colisiones.
3. Preparar la entrada directa de pruebas al escenario 6. Generar sus puntos en una región conectada con espacio
   para héroes, oleadas, tienda y munición. Usar enemigos existentes para la comprobación y mantener la campaña
   existente en el mapa base. Mantener la cámara y el área jugable coherentes.
4. Validar dimensiones y área jugable, diferencia MPQ, reextracción y pJASS. Probar en Classic 1.27b si el perfil
   está libre. Entregar comando y dejar anotada la cobertura real.

## Resultado

Mapa de entrada directa `DevMission-Caribe-prueba.w3x`, SHA-256
`d901326f858a91735488ccde40ca858a323138e364118954a02433f1fd4e746b`. El escenario 6 usa enemigos humanos ya
presentes en Dev Mission para la prueba. La copia entra directamente y omite el diálogo de llegada. Queda aparte
la futura incorporación a la progresión de la campaña si el usuario la pide.

El recorte ocupa X -13056 a -4352 y Y -22784 a -16896. Se reasignaron 116 rawcodes y se trasladaron 3510 objetos.
Se reutilizó el recurso Glow de la base por colisión de ruta. Las equivalencias de suelo se aplican solo al recorte.
El pathing conserva un borde cerrado de dos casillas de terreno. El análisis juntó los ocho inicios, cinco puntos de
oleada, tres de tienda y cinco de munición dentro del componente transitable principal, con margen frente a
destructibles. La copia del verificador de v25y limitada al escenario 6, con sus imports explícitos, no marcó
correcciones. Se preservaron dimensiones, datos de otras arenas y la cabecera HM3W del mapa base.

**Validated**. pJASS con APIs Classic correcto. Ocho miembros editados, 132 imports nuevos reextraídos y verificados
por SHA-256, modelos MDX 800 y 1827 entradas legibles en el MPQ. Ningún miembro de contenido fuera del conjunto
esperado cambió o desapareció. CodeGraph comprobó `write_map write_resources locations patch_script` en
`work/devmission-caribbean/scripts`, raíz Python con datos y artefactos fuera de alcance. Bash se verificó aparte.

Queda pendiente confirmar en juego cámara, colisiones, apariencia del recorte y una oleada. World Editor tenía
abierta la base en otra sesión durante esta revisión. La imagen del recorte viene del render estático de wc3ctl.


## Variante con el Caribe completo

El usuario pidió una segunda copia con todo el terreno. Se amplió v26e-prueba 128 celdas al oeste. El mapa combinado
mide 481 × 449 vértices y tiene origen (-31744, -31744). El Caribe ocupa X -29440 a -17152 y Y -12288 a 8192.
Se cotejaron sus 15 617 vértices, los 8878 doodads/destructibles y las rejillas completas de paso y sombras. Los
datos de terreno de v26e se conservan por coordenada de mundo, incluido el corrimiento de 128 en los índices de
sus 17 doodads especiales. Se ajustó el límite oeste de w3i y de `bj_mapInitialPlayableArea` y se mantuvo el
centro de los menús. Las posiciones de los objetos se comprobaron con el redondeo de float32 del formato.

La paleta combinada usa los 16 tiles de v26e. Los índices de suelo y acantilado se adaptaron al mapa destino. El
escenario 6 sigue con entrada directa. Su cámara y visión usan los márgenes del Caribe original. Se acreditó la
conectividad de 16 puntos de oleada, 4 de tienda y 8 de munición, además de los 8 inicios.

Archivo `completo/DevMission-Caribe-Completo-prueba.w3x`, SHA-256
`925ead226010fcff95b6988ccd61ea0c849164278daa3ae97c01483f845745b0`. pJASS Classic correcto; 9 miembros editados,
189 imports comprobados por hash, MDX 800 y 1884 entradas legibles. La variante recortada conserva su SHA-256.
El builder usa `scripts/construir.sh --completo`. El ensayo en motor queda pendiente, incluida la vista vertical de
la arena completa y la carga de sus objetos.
