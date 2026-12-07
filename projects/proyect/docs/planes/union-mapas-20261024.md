# Unión de los avances individuales · 24/10/2026

## Estado y objetivo

Preparación completada: se leyeron las últimas novedades de los cinco chats del proyecto (Edit Tools mediante el historial activo; otros cuatro mediante API) y se contrastaron artefactos y contratos actuales. **Todavía no se ha construido ni probado un mapa unificado.** Esta pasada no cambia código/mapas ni lanza partidas.

Objetivo: reunir misiles, UI de diálogo/barras, apariencia X3 V15 y núcleo de oleadas en una nueva copia reproducible, conservando las variantes originales y sus evidencias. No fusionar scripts compilados ni copiar todos los imports de cualquier laboratorio.

[Inventario del corte](/home/snz/Documentos/ChatGPT/Proyect/work/union-20261024-011703/inventario.json): hashes actuales de mapas, fuentes, manifiestos, verificación de 67 archivos V15 y comparación de las once bibliotecas base. No es una copia de seguridad de esos archivos: permite detectar cambios antes de continuar.

## Última novedad por chat

| Chat | Fuente elegida | Estado y evidencia |
|---|---|---|
| Missiles | TerrainDev/TerrainDev.w3x, SHA f087047b… | W cargado USA, E fusión USA, R Zero Project, Q Rapid Fire. Informe de entrega:192 controles y5259valores/0fallos. Hash actual coincide. Física32Hz; sin carga mantenida ni certificación MP. |
| UI | dialogue-system/TerrainDev-Dialogue.w3x, SHA94ca3ebf… | Diálogo animado, barras horizontales/iconos nativos y propietarioP10 compartido haciaP0, avanzadofalse. Hash actual coincide. Prueba registradaSP1920×1080; último turno sólo produjo el traspaso. |
| Models Astra | ModelEditor/exports/megaman-x3-buster-v15 | Nueva entrega V15 terminada:953629bytes por imports únicos,15724triángulos,14texturas32–128. Verificación estructural/superficie y prueba nativa registradas;67archivos contrastados por hash en esta pasada. Incidente superficial cerrado. |
| WavSys | WaveSys/src y evaluación del núcleo23/10 | Sin entrega posterior de fixes: siete defectos reproducidos siguen abiertos; E09 pausa exige definir contrato. WavePlayerUtils ya existe, independiente de User de UI. |
| Edit Tools | AGENTS, herramientas y docs compartidos | Entorno/CodeGraph y contextos disponibles. Forge recuperado a nivel de rutas. Este chat prepara la unión; no aporta otro mapa de gameplay. |

Las pruebas anteriores son históricas: no son resultados de esta unión.

## Bases y dependencias elegidas

Elección técnica para continuar: partir del **TerrainDev principal** en una carpeta nueva de integración, preservando terreno/pathing, Q/W/E/R y núcleos acreditados. Incorporar funciones y recursos de UI desde sus fuentes; no usar su mapa entero como sustituto de la base principal. Una única rutina de bootstrap debe crear/conectar la partida.

Las once bibliotecas de foundation-src usadas por UI son idénticas byte a byte a las correspondientes de TerrainDev: WorldBounds, ErrorMessage, TimerUtils, Table, RegisterPlayerUnitEvent, SpellEffectEvent, IsDestructableTree, DummyCaster, MissileDiagnostics, MissileRecycler y Missile. Incluirlas una sola vez desde la base elegida.

WaveSys contiene bibliotecas con nombres iguales pero bytes diferentes: Table, TimerUtils y Missile frente al principal; UserInterface, UnitDex y PlayerUtils frente a UI. La diferencia **no demuestra incompatibilidad**, pero impide deduplicar a ciegas. Resolver el cierre mínimo del núcleo, contrastar APIs usadas y compilar con una sola implementación seleccionada por nombre. No importar IA, armas, tienda y selección heredadas para aparentar una unión completa.

## Conflictos que resolver

1. **Apariencia atrasada:** assets/x3-buster/manifest.json aún apunta al packV1, cinco modelos/cuatroBLP. V15 no está integrado por existir en ModelEditor. Preparar manifiesto explícito de los seis modelos y catorce texturas únicas con sus rutas internas X3BusterV15. El builder principal restringe actualmente prefijos a ShotsTeam/X3Buster; adaptarlo en la nueva variante para las texturas V15. Comparar escalas, pivotes y secuencias sin alterar radio/física por apariencia.
2. **Dos unidades/dos cámaras de demo:** RapidDemo crea actor rfex y controller rfct; X3BusterDemo obtiene el actor mediante RapidPair.fromController. ConversationUI crea su Hpal y tiene seguimiento propio. No mantener las dos demos creando personajes/cámaras por separado. Conectar ConversationBindUnit al actor vivo y HealthBarsBind a la cámara/unidad acordadas, preservando el par actor/controller necesario para Q/W/E/R. Elegir cómo presentar el personaje final sin eliminar mecánicas existentes por accidente.
3. **Control y propietario:** UI usa propietarioP10, controladorP0, control básico y colorP0; RapidBolt asigna owner desde GetOwningPlayer(caster). Reservar slots, configurar alianzas/filtros para actor/controlador/enemigos y separar jugador humano de dueño auxiliar. Comprobar órdenes, color, daño/atribución, hostilidad, selección y cámara; cambiar sólo color no cambia owner. El alcanceSP actual no se convierte en multijugador al agregar WavePlayer.
4. **Interfaz limitada al prototipo:** eventos de selección y diagnóstico apuntan aP0; HealthBarsTarget reconoce Hpal/otau. El actor rfex y unidades de oleada requieren registro de iconos/modelos y fallback explícito. Un target no soportado debe dejar estado coherente. Revisar presupuesto global de texttags, dummies proyectados y recursos compartidos.
5. **Userdata:** UnitDex excluye dumi/dcst actualmente. Preservar propiedad de SetUnitUserData del recycler/indexador. No introducir un segundo indexador ni copiar la versión de WaveSys sin demostrar el contrato.
6. **Oleadas inestables:** cerrar E13(reservas/ID reciclado), E03(RemoveUnit), E02(muerte externa), E06(contexto anidado), E07(Table handles), E08(retorno puntos), E14(prioridad negativa). TheEnd es dependencia real; un stub endF de laboratorio no sirve para entrega. Conectar cierre real de la partida y separar la lógica de UI heredada.
7. **Recursos/objetos:** verificar rawcodes por tipo de objeto y rutaMPQ. Importar sólo recursos requeridos por el núcleo seleccionado y remapear colisiones con consumidores. DevMission sigue siendo fuente de recursos, nunca mapa de trabajo. Faltan U0AF/U0C1/U0C2/pRSN para armas heredadas, fuera del alcance del núcleo: no inventarlas ni hacerlas requisito de la primera unión.
8. **Candidatos separados:** la UI actual conserva panel/retratos anteriores. No introducir simultáneamente los candidatos de optimización de retratos ni la alternativa512 como si estuvieran aprobados nativamente en la entrega actual.

## Condición actual de ejecución gráfica

La entregaV15 registra desajuste entre controlador NVIDIA kernel615.71.09 y NVML615.78. La prueba funcionó con Intel/Vulkan mediante alternativa por proceso `--integrated`; no se reparó NVIDIA globalmente. Antes de ensayar la unión, comprobar el estado actual y elegir un perfil gráfico acreditado. No reiniciar/cambiar controladores como efecto de preparar esta unión. Fuente: `ModelEditor/evidence/x3-v15/native-validation.json` y el informe GLX resuelto mediante alternativa.

## Ejecución por fases

### 1 · Base reproducible y mapa de integración

Comprobar que los hashes del inventario siguen vigentes. Crear una raíz mínima nueva dentro del proyecto con instrucciones/manifiesto propios, base original de sólo lectura y salida distinta. Un solo escritor. Congelar versiones de entradas, generar las primeras fuentes y configurar su índice CodeGraph según AGENTS; no usar índice vacío como cobertura.

El builder de integración debe consumir los inputs seleccionados y conservar HM3W, terreno, pathing, miembros ajenos y fuentes editables WCT/WTG. No ejecutar sin cambios los builders individuales: están diseñados para sus propias bases y salidas.

### 2 · Misiles + V15

Registrar modelos/texturas y objetos en la variante nueva; conservar Q/W/E/R, perfiles USA/Zero y API GIF. Compilar JassHelper release y pJASS; reextraerJASS/WCT/imports y comparar hashes. Verificar todas las referencias de texturas y no duplicar rutas idénticas. Ensayar formación, unión, impacto, Death, escala y limpieza. La pruebaV15 independiente no valida este consumidor.

### 3 · Diálogo + barras sobre el personaje de partida

Separar inicialización de demo de las APIs de UI; conectar una sola cámara/actor/controller, slots y selección. Conservar UI Studio como fuente de layout/generación. Ensayar simultáneamente movimiento, Q/W/E/R, daño/vida real, iconos, diálogo/paginación/transiciones y cierre. Evitar dosseguimientos que se sobrescriban.

### 4 · Estabilización y entrada de WaveSys

Trabajar con el cierre mínimo del núcleo y WavePlayerUtils. Corregir los siete defectos con regresión frente a los casos existentes; definir pausa y coordinador final. No transportar las adaptaciones diagnósticas InitTrig/stubs como producto. Después conectar puntos, enemigos, cupos, efectos y progresión a la partida unificada; comprobar daño de los misiles, retiro/muerte y cierre de oleada. Dejar fuera las armas/IA/tienda no requeridas.

### 5 · Comprobación conjunta y entrega

Toolchain/hash documentados; compilación y pJASS limpios; empaquetado reextraído; fuentes editables coherentes. Pruebas nativas de escenarios combinados y rutas excepcionales, cierre de procesos propios. Añadir rendimiento medido y clientes reales sólo si se pretende acreditarlos; mientras tanto etiquetar límitesSP/1920×1080/32Hz. Guardado/reapertura de editor requiere su comprobación propia antes de afirmarlo.

Criterio observable: un mismo mapa permite mover/controlar el personaje, usarQ/W/E/R conV15, abrir/cerrar diálogo, mostrar vida/objetivo y completar oleadas sin contadoresfantasma, callbacks de instanciasrecicladas ni pérdida de contexto. Ninguna fase se marcaPASS por documentación o compilación solamente.

## Evidencia consultada y siguiente paso

- [Missiles](../../TerrainDev/reports/x3-rom-port-20261023-143455/README.md), verification.json y latest-build.json.
- [UI](../../TerrainDev/dialogue-system/latest-healthbar-test.json), latest-build.json y traspaso vigente.
- [V15](../../ModelEditor/exports/megaman-x3-buster-v15/LEEME.txt), manifest/verification/weight-summary y cierre del incidente.
- [NúcleoWaveSys](../../WaveSys/docs/evaluacion-nucleo-oleadas-2026-10-23.md), informes abiertos y final-audit-verification.json.
- ConsultasCodeGraph: TerrainDev/src, scripts, inventory-integration, dialogue-system y WaveSys. Cobertura parcial; sin aristas automáticas entre raíces, candidatos/proyecciones y fragmentos omitidos. Se contrastaron también manifiestos y hashes, no una compilación nueva.

Siguiente paso de implementación: crear la variante de integración y su builder/manifiesto (fase1), después incorporarV15 sin cambiar la física (fase2). La preparación no autoriza sobrescribir los mapas individuales ni certifica que el mapa completo ya exista.
