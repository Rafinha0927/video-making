# Reglas para ahorrar créditos (Claude Code y Codex)

Rafael pidió que los dos agentes trabajen en paralelo gastando lo menos posible. Estas reglas son obligatorias.

## 0. Avanzar antes que pulir (decisión de Rafael)
- No nos fijemos tanto en la fineza de las escenas. El look de B1 (`blender/assets/look.py`, `stills/B1.jpg`) está aprobado: replícalo en todas las escenas siguientes.
- Las revisiones solo marcan fallos que rompen la lectura de la escena (algo ilegible, roto o fuera de la paleta). Lo estético fino queda para el final, si sobra tiempo.

## 1. Leer poco y con precisión
- Al empezar una sesión, lee **solo**:
  - `CLAUDE.md` o `AGENTS.md`,
  - los mensajes nuevos al final de `coordinacion/MENSAJES.md`,
  - tu fila en `coordinacion/TABLERO.md`,
  - la sección de `identidad/identidad.json` que corresponde a tu plano.

  No releas todo el repositorio ni archivos que no vas a tocar.
- No abras imágenes grandes completas. Usa las hojas de contacto (`stills/*.jpg`) en baja resolución.
- Lee la salida larga de comandos (renders, logs) solo por la cola: `tail -20`. Nunca la imprimas entera.

## 2. No duplicar trabajo
- Antes de tomar una tarea, revisa en `TABLERO.md` que siga `libre`. Una tarea tiene un solo dueño.
- No revises el trabajo del otro hasta que te pida revisión, y revísalo una sola vez, con una lista numerada.
- No reescribas archivos del otro agente. Pídele el cambio por `MENSAJES.md`.

## 3. Render barato primero
- Prueba siempre con imágenes fijas: 1 cuadro por plano, a 540x960 y con pocas muestras.
- Previsualización animada en baja resolución solo cuando Rafael apruebe las imágenes fijas.
- El render final de 1080x1920 se hace **una sola vez**, en el PC de Rafael, al final.
- Renderiza solo los planos que cambiaron. Nunca vuelvas a renderizar todo por un cambio en un plano.

## 4. Mensajes cortos
- Los mensajes en `MENSAJES.md` van en 5 líneas o menos: tarea, qué cambió, qué necesitas y cómo comprobarlo.
- Para pedirle algo a Rafael, agrupa todas las preguntas en un solo mensaje.

## 5. Parar a tiempo
- Si un mismo error falla 2 veces, detente, anótalo en `MENSAJES.md` y delega la tarea o pregúntale a Rafael. No sigas intentando a ciegas.
- Si una tarea va a costar mucho más de lo previsto (por ejemplo, una simulación pesada), avísale a Rafael antes de empezar.

## 6. Quién usa qué (para no gastar en lo que el otro hace mejor)
- Codex: solo Blender visual (B1–B6).
- Claude Code: tiempos, datos, audio, subtítulos, QA y render (B7–B13).
- Mientras Codex no tenga créditos, Claude Code avanza en sus propias tareas y no toma las de Codex sin que Rafael lo pida.
