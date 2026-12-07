# HUD estático con identidad de Nebulosa V8 · 27/10/2026

Objetivo autorizado: llevar polvo, filamentos cian/violeta y oscuridad de Nebulosa V8 al HUD nativo del lienzo, respetando geometría Tecno aprobada. Classic1.27b, sin Frame API ni animación de consola. Trabajar en v2 y copia nueva; conservar lienzo y V1.

Fuentes: work/hud-nebula-20261026/lienzo/HUD-CONTEXTO.md, scripts/hud_nebula.py y módulos hud-diseno-20261025/scripts; arte editable source-nebula.png del modelo V8. No se necesita generar nuevo arte: reutilizar fuente propia y generador nativo de HUD. Dependencias externas al índice: módulos de diseño y grid.py; lectura directa, sin presumir aristas entre raíces.

Fases: (1) inspeccionar molde y referencia V8; (2) crear generador variante con material estático y paleta V8, conservar máscaras/huecos; (3) exportar PNG 1600x512, cuatro tiles, atlas y XP/centro; (4) importar ocho BLP a copia del lienzo, verificar MPQ/validación/reextracción/diff; (5) revisar PNG y entregar copia con documentación. No ejecutar juego antes de la revisión del diseño.

Aceptación técnica: formatos y dimensiones Classic, misma transparencia del molde, script/skin/imports/MDX sin cambios, sólo ocho texturas sustituidas. La maqueta no acredita comportamiento del juego. Pendiente aceptación visual del usuario/prueba nativa.

Estado: inspección completada; implementación en curso.

Cierre: fases1–5 completadas; recordatorio del usuario aplicado: muy oscuro. Arte material reducido a0,36 y bordes apagados. Resultado Validated: MPQ,validate0/0,pJASS,roundtrip8BLP,huella alfa idéntica y resto del mapa preservado. Archivo 276560bytes. Vista previa inspeccionada. Incidencia lector alfa resuelta. Pendiente revisión del usuario/pruebaClassic.

Ajuste posterior del usuario aplicado enV3: negro dominante, nebulosas casi ocultas con reflejos débiles. Material0,11, base0/1/2, bordes apagados. Mismas verificaciones repetidas, PASS. Candidato vigenteV3/ZIP Negro; V2histórica. SinClassic.

V4: petición adicional aplicada a todos los bordes y estados de botones. Detectado glow del módulo original mezclando35%blanco: se sustituye sólo en proceso de este generador; sheen de comandos usa celeste oscuro. NubesV3 conservadas. ComprobacionesMPQ/roundtrip/alfa/validate repetidas PASS. ZIP con snapshots de fuentes, pendiente usuario/Classic.

V5: sólo material0,11→0,15 por petición de presencia ligera adicional. LíneasV4 intactas. MPQ/roundtrip/alfa/validate repetidos PASS, atlas/XPbytes igualesV4. ZIPfuentes/previews, sinClassic/integración.

V6/V7: alcance ampliado por usuario a botones/todoHUD y foto en juego. Atlas con material tenue, fondosEsc/quest y11piezas de decoraciónClassic por claves reales, imports persistentes. Reemplazado minimapa heredado porJPEG+alphaV1. PruebaSPenClassic1920x1080HDMI-A-1, dos partidas, paladín sólo en demo. Assets de demo iguales al limpio. HUD/F10/salida comprobados y cierre observado. Fotos reales enV7, ZIPreextraído conforme. Incidencias compilador/imagen/bordes resueltas; recuadro de cámara y arte de iconos nativos se conservan como límite declarado. Próximo paso revisión del usuario; no integrar ni afirmarFPS/multijugador.

27/10/2026: autorizado generar tres variantes adicionales de presencia. Se interpreta +10/+20/+30% respecto a V7actual (coeficientes0,165/0,18/0,195), sin aumentar bordes ni negrobase. Generador recibe factor opcional; nuevo hud_presence_variants.py construye copias desdeV7sustituyendo sólo10texturas, conserva skin/imports/MDX/decoración. Plan de comprobación: MPQ/validate/roundtrip/alpha/diff, comparar cuatro previews con exposición igual y ZIP. No ejecutar juego si no se solicita una prueba nueva. Estado generación en curso.

Cierre devariantes: las3completadas; todas las comprobaciones previstasPASS y comparaciónPNG inspeccionada. OriginalV7preservada; ZIPreextracciónidéntica. Pendiente elección; no hay juego nuevo.

27/10/2026: nueva variante+60%relativoV7, material0,24; receta parametrizada hud_presence_variants.py60. Generada/MPQ/validate0/0/roundtrip10texturas/alfa/bordes/diff/ZIPconformes. Preview revisada, originales intactos, sinClassicnuevo. Pendiente revisión.

27/10/2026: variante60Extendida. Nuevo parámetrospread revela bancoslocales encentro/inventario/habilidades, sin alterar izquierda/retrato/alpha/franjasuperior, nombres/XPquedan oscuros. Secomprobaron zonas ypresencia, MPQ/validate0/0/roundtrip10texturas/ZIP. Previewrevisada; no nueva pruebaClassic. Pendiente usuario.

27/10/2026: +50%relativo aextendidaanterior, material0,24→0,36. PresenciarelativaV7=2,4 (P140interno). Distribuciónconservada, alpha/retrato/paleta/XPverificados. MPQ/validate0/0/roundtrip10texturas/diff/ZIPPASS y PNGinspeccionada. ZIPentrega HudNebula-Extendida-Aumento50.zip. No nueva pruebaClassic.

27/10/2026: ensayo autorizado P140Extendida material0,36 enClassic1.27bSP1920x1080HDMI-A-1. Sameassets, JASSdemo paladín. HUD/F10/salida ylegibilidad observados. Fotosrealessinretoque,native-validation.json, logs/diff. Partida cerrada, originalsin cambios. Incidente activaciónnavegadorrestaurado/resuelto131709. EstadoTested inmap, límitesFPS/LAN/otrasresoluciones.

27/10/2026: menúalfa pedido. Sóloskin EscMenuBackground→HudXpFillalfa0yaimportado; botones sin cambios. Diff/MPQ/validate/reextracción,pJASS ySPClassic1920x1080HDMI-A-1F10/salida comprobados. PID975923cerrado, informefalloformato132205resuelto. Mapa/ZIPmenu-alpha actual; futuras variantes deben preservar estaentrada.
