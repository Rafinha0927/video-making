# Episodios de Doctor History

Cada episodio nuevo vive en `episodes/<slug>/` y es independiente de los demás. Para empezar uno, copia `_plantilla/`. El proceso completo está en `pipeline/ROADMAP.md` y `pipeline/AGENT_HANDOFF.md`.

Estructura: `guion.md`, `fuentes.md`, `manifest.json`, `shots.json`, `blender/`, `audio/`, `captions/`, `previews/`, `export/`, `qa.md` y `estado.json`.

## Estados
`draft` → `script_approved` → `plan_approved` → `voice_approved` → `stills_approved` → `preview_approved` → `final_approved`

Solo Rafael aprueba cada paso. No se avanza a una fase costosa sin la aprobación anterior.

| Episodio | Estado | Índice |
|---|---|---|
| La noche de Armero (piloto) | `preview_approved` | `armero/README.md` |
