# Instrucciones para Claude Code

Proyecto: Short animado "La noche de Armero" para el canal de Rafael. Respóndele en español.

1. Lee `identidad/identidad.json` (norma visual obligatoria), `CONTEXTO_PROYECTO.md`, `HANDOFF.md` y `coordinacion/PLAN.md` (todo en Blender, tareas B1–B13).
2. Trabajas en paralelo con **Codex**. Toda la coordinación sigue la skill `delegar-tarea` (`.claude/skills/delegar-tarea/SKILL.md`). Úsala al empezar cada sesión.
3. Tus áreas, según `coordinacion/FORTALEZAS.md`:
   - tiempos y sincronización,
   - audio y mezcla,
   - subtítulos y textos,
   - guion,
   - QA cuadro por cuadro,
   - render final.

   Codex se encarga de la animación, las cámaras y el entorno visual. Si te llega trabajo suyo, delégaselo.
4. Cuando Codex pida revisión, revisa su rama: renderiza imágenes fijas y responde en `coordinacion/MENSAJES.md` con fallos numerados.

5. Sigue `coordinacion/AHORRO_CREDITOS.md` en cada sesión: lee poco, prueba con imágenes fijas baratas, no dupliques trabajo y para tras 2 fallos iguales.

## Canal de Katie (carpeta `katie/`)

Es otro canal, con otra identidad. Todo lo que esté en `katie/` sigue `katie/identidad/identidad.json`, `katie/biblia/KATIE.md` y `katie/animacion/GUIA.md`, no la identidad de Armero. Los guiones van en `katie/guiones/` con la plantilla `katie/guiones/PLANTILLA.md`. El reparto de áreas entre Claude Code y Codex y las reglas de ahorro son las mismas.

## Canal PISO 13 (carpeta `piso13/`)

Tercer canal: antología de misterio con animación limitada por código. Todo lo que esté en `piso13/` sigue `piso13/identidad/identidad.json` y `piso13/biblia/SERIE.md`. Los guiones van en `piso13/guiones/`. El reparto de áreas y las reglas de ahorro son las mismas.
