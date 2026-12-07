# Arquitectura de trabajo: Doctor History

Decisión de Rafael (2026-12-07). Vale para este video y para los siguientes del canal Doctor History. En un video nuevo, copia `coordinacion/`, `CLAUDE.md`, `AGENTS.md` y las skills `delegar-tarea`, y cambia solo el nombre del proyecto y el plan.

## Roles

| Pieza | Qué hace | Cómo se usa |
|-------|----------|-------------|
| **Claude Code** | Orquestador principal: guion, tiempos, audio, subtítulos, QA, render final, y reparto de tareas | Sesión de Claude Code en este repositorio |
| **Codex** | Blender: modelado, animación, iluminación, cámaras y scripts de Blender | Claude Code lo llama con `codex exec` (no como MCP) |
| **ElevenLabs** | Narración, música, efectos de sonido, y cuando haga falta imágenes o video | MCP del plugin `elevenlabs` en Claude Code |
| **Git** | Coordinación y control de versiones entre los dos agentes | Ramas `<agente>/T<n>-<nombre>`, `coordinacion/TABLERO.md` y `MENSAJES.md` |
| **Rafael** | Aprueba hojas de imágenes fijas, gastos de créditos y uniones a `main` | — |

## Dos copias del repositorio
Cada agente tiene su propia copia del mismo repositorio de GitHub (`Rafinha0927/video-making`, que es **público**: no subas claves ni material con derechos dudosos):

| Agente | Copia local |
|---|---|
| Claude Code | `/Users/RAFA/video-making` |
| Codex | `/Users/RAFA/Documents/ChatGPT/videomaking/video-making` |

Se sincronizan con push y fetch. Para llamar a Codex, `-C` apunta siempre a **su** copia, nunca a la de Claude Code: si no, los dos cambiarían de rama en la misma carpeta. Antes del encargo, haz push de lo que Codex necesite leer.

## Cómo llama Claude Code a Codex

Codex 0.174 ya no trae `codex mcp-server`, así que no se configura como MCP. Se le llama desde la terminal:

```bash
# Consulta o revisión sin tocar archivos
codex exec --sandbox read-only --ephemeral -C /Users/RAFA/Documents/ChatGPT/videomaking/video-making -o <salida.txt> "<encargo>" </dev/null

# Tarea de Blender que sí escribe archivos (en su propia rama)
codex exec --sandbox workspace-write -C /Users/RAFA/Documents/ChatGPT/videomaking/video-making -o <salida.txt> "<encargo>" </dev/null
```

Reglas:
1. Nunca uses `--dangerously-bypass-approvals-and-sandbox` ni desactives las protecciones del entorno.
2. Antes de llamar a Codex, registra la tarea en `TABLERO.md` y deja un mensaje de tipo `delegación` en `MENSAJES.md` (skill `delegar-tarea`). El encargo de `codex exec` puede decir solo: "Lee el último mensaje para ti en coordinacion/MENSAJES.md y hazlo en la rama codex/T<n>-<nombre>".
3. Lee solo el archivo de `-o` (la respuesta final) o `tail -20` de la salida.
4. Cada llamada a Codex gasta créditos: la prueba de comunicación más simple usó unos 30.000 tokens. Agrupa los encargos y no lo llames para preguntas que puedes resolver leyendo el repositorio.
5. Después de cada llamada revisa `git status` y `git log` en su rama: el resultado se comprueba en git, no por lo que diga el texto.
6. **Lo que el sandbox de Codex no permite** (`workspace-write`, probado el 2026-12-07): no tiene red y no puede escribir en `.git`. Por eso:
   - Antes del encargo, Claude Code prepara la copia de Codex: `git -C <copia de Codex> fetch origin <rama>:refs/remotes/origin/<rama>` (esa copia solo descarga `main` por defecto) y crea la rama `codex/...`.
   - Codex trabaja y deja los archivos sin commit.
   - Claude Code revisa el trabajo (pruebas y resultado visual), hace el commit en la copia de Codex indicando en el mensaje que el trabajo es de Codex, y hace push.
   - Para Python, Codex usa el entorno de Claude Code: `/Users/RAFA/video-making/.venv/bin/python`, que tiene Pillow y pytest.

## Cómo usa Claude Code a ElevenLabs

- Procedimiento paso a paso (presupuesto, generación, descarga y procedencia): `pipeline/README.md`. Se probó el 2026-12-07: un efecto de 2 s costó unos 17 créditos y se descargó sin clave de API.
- Usa el conector del plugin `elevenlabs` (`mcp__plugin_elevenlabs_elevenlabs__*`). Trae las mismas herramientas que el conector de claude.ai y, además, las skills `elevenlabs:text-to-speech`, `elevenlabs:music` y `elevenlabs:sound-effects`, entre otras.
- Generar gasta créditos. Antes de un lote, consulta `account_get_usage` (no gasta) y avísale a Rafael si el lote es grande.
- Elige la voz solo con `creative_list_voices` o con la que indique Rafael. Una vez aprobada, anota su `voice_id` en `identidad/identidad.json` para reutilizarla.
- Nunca repitas una generación para reintentar: cada llamada cobra de nuevo.
- Guarda lo generado en `episodes/<slug>/audio/` (en Armero, en `audio/` o `elevenlabs/`) con su `.json` de procedencia y haz commit, para que Codex pueda usarlo.

## Pruebas sin gasto

- Comunicación con Codex: `codex exec --sandbox read-only --ephemeral "Responde PONG y la rama actual"`, y luego comprueba con `git status` que nada cambió.
- ElevenLabs: `account_get_usage` confirma la conexión sin gastar créditos.
