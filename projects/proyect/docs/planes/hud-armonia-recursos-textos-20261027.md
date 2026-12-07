# Armonía HUD: recursos y textos · 27/10/2026

Objetivo autorizado: ocultar botones juntoaminimapa, adaptar oro/madera y barrarecursos aHUD oscuro, investigar coloramarillo/fuente. Base menu-alpha (P140Extendida material0,36)preservada; destino Classic1.27b vanilla.

Inspección: clavesRoCnoequivalenTFT (Active/Inactive). Fuentesnativas extraídas conprioridadWar3xlocal/war3. MiniMapTerrain/Ally/Creep/Formation yestados iránalfa0yaimportada. Iconos pequeños geométricos generadosporcódigo siguiendoHUDexistente, ceniza/cian/violeta. No cambiar contadores ni semánticadeacciones. Sóloocultarimagen no desactivarhitbox.

Texto: [FrameDef] acepta etiquetas/markupsegún fuentesprimariasHive153264/199531 yarchivosGlobalStrings/InfoPanelStrings locales. Probar colorazulgrisáceo92ABC8, atajosA68CC8. Fontslots Master/InfoPanel/EscMenu constan ennativo; investigarTTFsinseleccionar unafamilia distinta todavía. NoBlz/FrameAPI. LasFDFsnormalestienenamarillobase; no asumir queimportarFDFfuncioneenmapa.

Fases: generar3iconos yskin/imports en copia limpia/demo; MPQvalidate/reextraer; SP1920x1080enClassic ycapturarHUD/F10. SiFrameDefnomodificauntexto, separar hallazgodepruebanegativay conservar loquefuncione. Estado: implementacióninicial en curso. NoLANNiFPS.

## Resultado · completado 27/10/2026

Implementado en scripts/hud_harmony.py, final en work/hud-nebula-20261026/armonia-v2. MPQ/validación/reextracción correctas, clean/demo sólo difieren en JASS y metadatos. Dos pruebas nativas: se verificaron controles ocultos, tres recursos, etiquetas, menú F10 transparente y pregunta de salida azul grisácea. Fuente conservada; TTF sólo investigada. Evidencias y límites en native-validation.json e Investigacion.md. Lanzador final retornó 0 y proceso propio ausente al finalizar. Paquete HudNebula-Armonia.zip. Incidencia resuelta: informes/errores/resueltos/2026-10-27-133603-hud-botones-tft-claves.md. No integrado en TerrainDev.
