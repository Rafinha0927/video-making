# Render final v4 · selección por plano (Claude Code, 2026-12-07)

Base: actuación de Codex (`blender/assets/actuacion_v4.py`, rama T3 @ d2e0602) + arreglos de geometría de Claude Code.

| Plano | Versión elegida | Motivo |
|---|---|---|
| 01 mapa | Codex | El mapa se pinta de rojo mientras habla la voz: mejor gancho. |
| 02 ceniza | Codex | Parpadeos y gesto de sacudir; dibujo en el cuaderno. |
| 03 radio | Codex | Aguja y dial vivos. |
| 04 papá | Codex | Risa con más actuación. |
| 05 erupción | Codex + arreglo Claude | Actuación de Codex (pulso de luz, chispas) sobre el cono del Ruiz rehecho por Claude, que ahora se ve al fondo de la calle. |
| 06 glaciar | Clip c4 | Decisión de Rafael. |
| 07, 08, 12 lahar | Codex | Mismo código en ambas versiones. |
| 09 apagón | Codex | Corte en "luz" (cuadro 1308). |
| 10 vecinos | Codex | Linternas que barren y cabezas que giran. |
| 11 huida | Clip c5 | Decisión de Rafael. |
| 13 amanecer | Codex + arreglo Claude | Abrazo de Codex; cabezas de espaldas en castaño con orejas (antes discos negros). |
| 14 mapa final | Codex | Papel que ondula en el lodo. |

60 fps reales: `blender/render_final60.py` evalúa cada plano en los subcuadros 0 y 0,5 de la línea de 30 fps (4.200 cuadros). Clips 06 y 11: de 24 a 60 fps con interpolación de movimiento. Montaje: `work/final_v4.py` (verifica 4.200 cuadros y llama a `work/mezcla_v4.py`).
