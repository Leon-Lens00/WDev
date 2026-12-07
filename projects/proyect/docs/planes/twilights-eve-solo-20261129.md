# Twilight's Eve ORPG v1.14d para un jugador

Base local `/home/snz/Documentos/Twilight's Eve ORPG v1.14d.w3x`, SHA-256 `3dc65f55784998ea2769da7780458ad38d67ef6bfa283fba540a84771b23053b`. Objetivo Warcraft III Classic 1.27b.

1. Verificar el arranque de referencia y el límite de nivel. El script cuenta un jugador humano y dispara la creación masiva. El mapa define nivel máximo 300 y documenta 16 clases de cuarto trabajo.
2. Preparar una galería jugable en el área inicial del modo individual. Equipar por familia y validar los objetos contra las restricciones de recogida. Las dos formas rúnicas pertenecen al RuneMaster.
3. Ajustar a 5 segundos los campos efectivos de recarga de las habilidades del mapa, incluyendo los niveles heredados que correspondan. Conservar las mecánicas originales de las habilidades.
4. Empaquetar sin perder miembros MPQ anónimos. Verificar colocaciones, reextracción, pJASS y arranque local de la copia. Registrar la comprobación de nivel, inventario y habilidades en el motor.

[Directorio de trabajo](../../work/twilights-eve-solo-20261129/).

## Decisiones y comprobaciones

- La galería de inicio se ejecuta con un solo humano activo. Cada héroe se equipa según la familia, las restricciones de recogida y los atributos de los objetos de esta revisión. Se añadieron las 16 colocaciones a `war3mapUnits.doo`; el JASS del mapa sigue siendo el punto de entrada del motor.
- Se ajustaron 489 habilidades y 3950 niveles. Se conservaron las habilidades pasivas y la mecánica de Presence of Mind, que ahora reinicia las otras habilidades durante el inicio del lanzamiento.
- La copia reempaquetada tiene 280 miembros legibles. Coinciden los bytes de los 256 recursos anónimos bajo sus claves de búsqueda MPQ, la cabecera HM3W, y todos los miembros fuera de la edición y de la contabilidad del archivo. Las cinco entradas proyectadas se compararon con las fuentes generadas. pJASS validó el resultado.
- Una prueba inicial reprodujo la falta de memoria de la base. La edición abrió el terreno y admitió juego individual. La primera sonda en partida confirmó 16 niveles de héroe, 80 rangos de habilidades y 17 objetos, todos correctos. Presence of Mind lanzó una vez antes de 5 s y una segunda vez tras el plazo. Boreas y Presence of Mind pasaron la repetición con un efecto antes de 5 s y dos efectos en total tras el intento posterior al plazo. [Resultado de la sonda corregida](../../work/twilights-eve-solo-20261129/auditoria-juego-final.txt).
- CodeGraph MCP: `build_map.py set_cooldowns write_script solo.j TwilightSoloLearn uF` en `work/twilights-eve-solo-20261129/src`. Encontró las dos fuentes reales. Perfil conservative, completeInputs false. El JASS original compilado, assets, builds y evidencias quedan fuera del índice. pJASS y Warcraft se ejecutan por separado.

## Dónde nos quedamos

29/11/2026. Copia producida en [output/TwilightsEve-Solo.w3x](../../output/TwilightsEve-Solo.w3x). La repetición de Boreas y Presence of Mind pasó. El mismo archivo de entrega abrió la galería en Warcraft III Classic 1.27b y se cerró mediante el menú del juego. [Captura](../../work/twilights-eve-solo-20261129/entrega-galeria.png). Estado: Tested in map. Próximo paso si se retoma para otro objetivo: definir la revisión y los escenarios adicionales solicitados.
