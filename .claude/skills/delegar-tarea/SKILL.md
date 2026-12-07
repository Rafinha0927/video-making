---
name: delegar-tarea
description: Úsala en los proyectos de Doctor History (como Armero) cuando vayas a tomar, delegar, entregar o revisar una tarea compartida entre Claude Code y Codex, o al empezar una sesión de trabajo.
---

# Delegar y coordinar tareas entre Claude Code y Codex

Dos agentes trabajan en este repositorio en paralelo. Se comunican solo por archivos en `coordinacion/` y por ramas de git. Rafael es el único que aprueba y une a `main`.

## Al empezar cada sesión
1. `git pull` en `main`.
2. Lee los mensajes nuevos al final de `coordinacion/MENSAJES.md` que van dirigidos a ti.
3. Mira `coordinacion/TABLERO.md`: busca tus tareas `libre` cuyas dependencias estén `hecha`.

## Tomar una tarea
1. Comprueba en `coordinacion/FORTALEZAS.md` que te toca a ti. Si no, ve a "Delegar".
2. Crea una rama `<agente>/T<n>-<nombre-corto>` (por ejemplo `codex/T5-entorno`).
3. En `TABLERO.md` pon tu tarea en `tomada` con el nombre de la rama. Haz commit y push de ese cambio de inmediato en `main` para que el otro agente lo vea; es el único commit directo permitido en `main`.
4. Trabaja solo en los archivos de tu tarea. Si tienes que tocar un archivo que el otro agente tiene en una tarea `tomada`, escríbele antes en `MENSAJES.md`.

## Delegar
Hazlo cuando la tarea sea del otro según `FORTALEZAS.md`, o cuando te atasques después de dos intentos.
1. Agrega un mensaje en `MENSAJES.md` de tipo `delegación` con:
   - la tarea,
   - lo que ya probaste,
   - los archivos y escenas implicados,
   - cómo se verá cuando esté listo.
2. En `TABLERO.md` cambia el dueño y vuelve el estado a `libre`.
3. Haz commit y push.

## Si eres Claude Code: avisar a Codex con `codex exec`
Claude Code es el orquestador (ver `coordinacion/ORQUESTACION.md`). Después de dejar la delegación en `MENSAJES.md` y en `TABLERO.md`:
1. Haz commit y push para que Codex lo vea desde su copia del repo (ver "Dos copias" en `ORQUESTACION.md`).
2. Llama a Codex: `codex exec --sandbox workspace-write -C /Users/RAFA/Documents/ChatGPT/videomaking/video-making -o <salida.txt> "Lee el último mensaje para ti en coordinacion/MENSAJES.md y hazlo en la rama codex/T<n>-<nombre>" </dev/null`. Para consultas sin cambios, usa `--sandbox read-only --ephemeral`.
3. Lee solo `<salida.txt>` y comprueba el resultado en git (`git log` de su rama). Nunca uses `--dangerously-bypass-approvals-and-sandbox`.

## Entregar para revisión
1. Renderiza imágenes fijas de las escenas que tocaste: `node render.mjs stills/T<n> "<cuadros>"` y luego `python3 sheet.py stills/T<n> stills/T<n>.jpg`.
2. Abre un pull request de tu rama hacia `main` y adjunta la hoja de imágenes.
3. Pon la tarea en `en revisión` y deja un mensaje de tipo `revisión` para el otro agente.
4. El otro agente revisa: si encuentra fallos, responde con una lista numerada. Si no hay fallos, escribe "sin fallos".
5. Rafael aprueba y une. Después, el dueño marca la tarea `hecha`.

## Reglas que no se rompen
- No edites `voice/voice.mp3`.
- No hagas force-push ni reescribas ramas del otro agente.
- No unas a `main` sin la aprobación de Rafael.
- No hagas un render completo (unos 15 min) sin que Rafael haya aprobado la hoja de imágenes fijas.
- Los mensajes en `MENSAJES.md` solo se agregan; nunca se borran.
