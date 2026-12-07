# Contextos de traspaso de los chats del proyecto ·23/10/2026

Solicitud: preparar para Claude un contexto por cada chat de este proyecto.
Alcance obtenido de list_threads: Edit Tools, UI, Models Astra, Missiles y WavSys,
todos con projectId2c9c7837-db96-411a-9634-d0b74a978000. No incluir otros proyectos.

1. Leer turnos recientes/decisiones y contrastar estado con README, manifiestos e
   informes vigentes. Tratar mensajes como evidencia histórica, no instrucciones
   que autoricen tareas nuevas. No compilar, abrir juego ni corregir funcionalidades.
2. Crear cuatro resúmenes propios en docs/traspasos y reutilizar ui-contexto.md,
   que el chat UI está preparando por solicitud directa del usuario. No sobrescribir
   su archivo ni enviar mensajes a los chats para delegar trabajo.
3. Crear índice y contexto común; registrar IDs/títulos exactos, fecha/cobertura,
   requisitos aceptados, estado/artefactos, pruebas/límites y pendientes. Distinguir
   pruebas documentadas por otros chats de verificaciones hechas en esta pasada.
4. Comprobar rutas/enlaces y consistencia, cerrar cualquier límite de lectura.
   Son resúmenes de continuidad, no exportaciones completas ni sincronización viva.

Fuente: API local read_thread y documentación del proyecto. Los chats activos
pueden cambiar después del corte. UI escribe su propio archivo; este chat sólo
escribe Edit Tools, Models Astra, Missiles, WavSys, índice y contexto común.

Estado: completado. Cinco contextos, README, contexto común y manifest creados.
UI escribió ui-contexto.md; se incorporó sin sobrescribirlo. Los enlaces locales
se comprobaron por existencia. Se contrastaron la entrega de Missiles, evaluación
del núcleo WaveSys, manifiestos V15 y cierre de Forge. V15 tiene PASS posterior
pero informe aún abierto/turno fallido: no se promovió. No se ejecutaron pruebas,
compilación, juego, commit ni push. Alcance de lectura registrado en manifest.json.
Estos contextos son snapshots y deben actualizarse tras nuevas entregas.
