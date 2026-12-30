# Storyboard · Tilly Smith

Estilo aprobado por Rafael (2026-12-28): 3D en Blender, como Armero. 1080x1920, 30 fps, 75 s.
Rige `identidad/identidad.json`. **Look detallado (malla esculpida, esqueleto, SSS, niebla, etc.): `LOOK.md`, que manda en todo lo visual.** **Qué se ve en cada toma, ficha de personajes, luz y sonido: `GUION_CINEMATOGRAFICO.md`.** Este archivo solo dice cómo construirlo.
Voz del montaje: `voz/voz_v1_montada.mp3` (la original con tres pausas). Cuadros exactos: `tiempos/planos.json` (14 escenas) y `tiempos/tomas.json` (44 tomas). No copies los números a mano en los scripts.

## Identidad de esta historia
- **Objeto que abre y cierra:** la espuma.
- **Acento:** coral `#FF6F59`, solo en el traje de baño de Tilly. Nadie más lleva coral.
- **Luz:** sol de mañana. La paleta se enfría cuando el agua deja de bajar (plano 3) y vuelve a marfil en el balcón (13).
- El salón de clase (6 y 14) usa el ámbar del proyector como única fuente.

## Qué se reutiliza de Armero
El código está en la rama `claude/T7-render-final`, sin unir a `main`.
- `blender/assets/look.py`: el look aprobado, para todos los planos.
- `blender/assets/personajes_v4.py`: clase `Puppet`. Sofía sirve de base para Tilly y el papá de Armero para los adultos; cambia pelo, ropa y proporciones para que no parezcan los mismos.
- `blender/assets/movimiento_v4.py` y `actuacion_v4.py`: cámara, respiración, cabezas y parpadeo.
- `blender/assets/lahar_v4.py`: `ripple` y `turbulence` como punto de partida para el agua.
- `blender/fijas_v4.py`: imágenes fijas a 540x960.

## Escenarios
Las 44 tomas salen de pocos escenarios; construye cada uno una sola vez y mueve la cámara:
1. Orilla con agua, espuma y castillo (1, 3, 4A, 5, 7, 8).
2. Playa con hotel, bar, escalera y balcón (2, 4B, 9, 10, 11, 13).
3. Salón con proyector (6, 14).
4. Mapa del Índico (12), de Claude Code.

## Reglas de contenido
- El agua **sube y no baja**. No dibujes el mar retirándose: es lo que hace distinta esta historia.
- Nada de víctimas, cuerpos ni gente arrastrada. En el plano 11 la playa ya está vacía.

## Orden sugerido
1. Hoja de Tilly: cuerpo entero, ropa de clase y las seis expresiones de la ficha. Después los demás personajes.
2. Fijas de 1C, 3B y 11C: definen cara, agua y ola.
3. Las demás tomas, una fija por toma a 540x960, escenario por escenario.
4. Animar solo cuando Rafael apruebe la hoja de fijas.
