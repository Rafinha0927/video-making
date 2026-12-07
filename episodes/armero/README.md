# La noche de Armero (episodio piloto)

Estado: **`preview_approved`** (ver `estado.json`). Armero se hizo antes del pipeline y **no se mueve**: sus archivos siguen donde están. Este índice solo apunta a ellos.

Ojo: la v4 todavía no está unida a `main`. Las rutas de abajo existen en la rama `claude/T7-render-final`, que parte de `codex/T3-storyboard-v4`. Rafael decide cuándo se une a `main`.

| Pieza | Ruta |
|---|---|
| Identidad visual | `identidad/identidad.json` |
| Guion v4 | `guion/` |
| Storyboard | `blender/STORYBOARD_v4.md` |
| Cortes | `work/shots_v4.json` |
| Voz (no se edita ni se regenera) | `voice/voz_v4.mp3` |
| Plan y tablero | `coordinacion/PLAN.md`, `coordinacion/TABLERO.md` |
| Selección por plano para el render final | `coordinacion/revisiones/v4-final60.md`, rama `claude/T7-render-final` |
| Vista previa a 60 fps (540 × 960, fuera de git) | `blender/previas/v4/Armero-animado-60fps.mp4`, en la copia del repo de Codex |

Para llegar a `final_approved`:
1. Render maestro de 1080 × 1920 a 60 fps en el Mac de Rafael: `blender -b -P blender/render_final60.py` y luego `python3 work/final_v4.py`.
2. QA cuadro por cuadro y de sincronía.
3. Verificación histórica y de licencias. Andrés y Sofía son personajes ficticios; tratar la tragedia con respeto.
4. Aprobación de Rafael.
