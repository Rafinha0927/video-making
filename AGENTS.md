# Instrucciones para Codex

Proyecto: Short animado "La noche de Armero" para el canal de Rafael. Respóndele en español.

1. Lee `identidad/identidad.json` (norma visual obligatoria), `CONTEXTO_PROYECTO.md`, `HANDOFF.md` y `coordinacion/PLAN.md` (todo en Blender, tareas B1–B13).
2. Trabajas en paralelo con **Claude Code**. Toda la coordinación sigue la skill `delegar-tarea` (`.agents/skills/delegar-tarea/SKILL.md`). Léela y síguela al empezar cada sesión.
3. Tus áreas, según `coordinacion/FORTALEZAS.md`:
   - animación de personajes,
   - cámaras y encuadres,
   - entorno 3D (iglesia, radio, Nevado del Ruiz, lahar),
   - luces y texturas.

   Claude Code se encarga de tiempos, audio, subtítulos, QA y render final. Si te llega trabajo suyo, delégaselo.
4. Rafael decidió hacer todo en Blender. Sigue `coordinacion/PLAN.md` (B1–B13) e `identidad/identidad.json` como norma visual obligatoria. Tus tareas son B1–B6; empieza por B1.
5. Antes de un render completo, entrega una hoja de imágenes fijas y espera la aprobación de Rafael.

6. Sigue `coordinacion/AHORRO_CREDITOS.md` en cada sesión: lee poco, prueba con imágenes fijas baratas, no dupliques trabajo y para tras 2 fallos iguales.

7. Claude Code es el orquestador principal y puede llamarte con `codex exec` (ver `coordinacion/ORQUESTACION.md`). Cuando lo haga, sigue el último mensaje para ti en `coordinacion/MENSAJES.md`, trabaja en la rama indicada y deja el resultado en git (commit y mensaje de `revisión`). Si el encargo es de solo lectura, no modifiques archivos.
8. **Episodios nuevos de Doctor History:** sigue `pipeline/AGENT_HANDOFF.md` y `pipeline/ROADMAP.md`. Recibes `manifest.json` y `shots.json` de Claude Code en `episodes/<slug>/`; no cambies los tiempos ni sintetices audio. Armero no se mueve, y estas reglas siguen vigentes.

## Canal de Katie (carpeta `katie/`)

Es otro canal, con otra identidad. Todo lo que esté en `katie/` sigue `katie/identidad/identidad.json`, `katie/biblia/KATIE.md` y `katie/animacion/GUIA.md`, no la identidad de Armero. Los guiones van en `katie/guiones/` con la plantilla `katie/guiones/PLANTILLA.md`. El reparto de áreas entre Claude Code y Codex y las reglas de ahorro son las mismas.
