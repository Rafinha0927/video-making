# Look de Tilly · "Tinta y ámbar" ampliado

Decisión de Rafael (2026-12-28): Tilly sigue el estilo visual de Armero, con más detalle. Este archivo dice **cómo** se consigue cada técnica en Blender y **dónde** se usa. Manda sobre la sección "Qué se reutiliza" de `STORYBOARD.md` en todo lo que sea look.

## Qué se conserva de Armero
Parte de `blender/assets/look.py` (rama `claude/T7-render-final`). Cópialo a `tilly/blender/look_tilly.py` y amplíalo ahí; no edites el de Armero.
- Motor Cycles, paleta de `identidad/identidad.json` y el coral `#FF6F59` solo en el traje de Tilly.
- Las tres bandas de tono (`toon`): la rampa sigue entrando al *Base Color* del Principled, así la luz real (AO, sombras, SSS, borde) se suma encima.
- Anchos de línea de `WIDTH`: silueta 8, rostro y objetos 4, arquitectura 1,5 (a 1080 px).
- AgX como base del mapeo tonal.

**Cambio de fondo:** en Armero los personajes son marionetas de óvalos (`Puppet`). En Tilly son mallas esculpidas con esqueleto. `Puppet` ya no sirve de base; sí sirven `movimiento_v4.py` y `actuacion_v4.py` para cámara, respiración y parpadeo, adaptados a huesos.

## Las 12 técnicas

| # | Técnica | Cómo en Blender | Dónde se nota |
|---|---|---|---|
| 1 | Malla esculpida | Esculpir con Multires sobre una base limpia. Retopología baja (unos 8–15 mil polígonos por personaje). Hornear el detalle fino a mapa de normales. Proporciones de `guion/ficha_tilly.md`: cabeza grande y redonda, pecas en textura, no en geometría. | Tilly en 1C, 2B, 5C y 13; manos con la concha |
| 2 | Esqueleto | Rigify (*Human* básico), pesos pintados a mano en hombros, cadera y cuello. Cara con *shape keys* para las seis expresiones de la ficha, más parpadeo y boca. Coleta y mechones con una cadena de 3–4 huesos y *Damped Track* o física sencilla. | Toda la actuación; caminar a saltitos (2), clavar los talones (8) |
| 3 | Ruido procedural | Noise y Voronoi para la arena (relieve y huellas), la espuma (máscara Voronoi + Noise animada con `W`), las ondas (`ripple` y `turbulence` de `lahar_v4.py`), la tela y las hojas de palma. Escala fija en metros para que no "nade" con la cámara. | Espuma: abre y cierra la historia (1A, 14C) |
| 4 | Oclusión ambiental | Nodo *Ambient Occlusion* (distancia 0,2–0,4 m) multiplicado sobre la banda de sombra, no sobre la luz. Oscurece pliegues, axilas, la unión pies-arena y las esquinas del salón. | Contacto de pies y manos (regla de `identidad.json`) |
| 5 | Sombras suaves | Sol con ángulo de 2–4° (sombras cortas y algo blandas en la escena 2); de 8–12° cuando "el sol se vela" (10–11). Luces de área grandes en interiores. | Cambio de paleta 2 → 10 → 11 |
| 6 | Contorno de tinta | Personajes: casco invertido (*Solidify* con normales volteadas y material tinta `#211514`), que se deforma con el esqueleto y no parpadea. Arquitectura y objetos: Freestyle como en Armero. La línea se pierde con la distancia. | Silueta legible a 360 px |
| 7 | Dispersión interna (SSS) | Principled con *Subsurface Weight* 0,15–0,25 en la piel, radio cargado al rojo; 0,3–0,5 en la cresta de la ola y en la espuma para que brille a contraluz. Orejas y dedos rojizos a contraluz. | 1C (espuma en los ojos), 2B (concha a contraluz), cresta en 11 |
| 8 | Reflejo plano | Arena mojada y agua quieta: rugosidad 0,05–0,15 sobre la arena húmeda; plano de agua con reflejo nítido, roto solo por el ruido de las ondas. Vidrio del hotel y gafas del vigilante. | 3 (el agua sube), 9C (reflejo en las gafas) |
| 9 | Luz de borde | Luz trasera opuesta al sol, más un *Layer Weight* (Fresnel) en el shader de piel y pelo, limitado al lado iluminado, para que se lea aunque la luz no alcance. | 1 y 8 a contraluz ("el borde de su pelo se enciende") |
| 10 | Niebla volumétrica | Cubo con *Principled Volume*, densidad 0,002–0,01 y anisotropía 0,3–0,5, solo alrededor de lo que se ve. Bruma de mar en exteriores; haz y polvo del proyector en el salón. En planos generales lejanos basta con el pase *Mist* en el compositor, que es mucho más barato. | Haz del proyector (6, 14); bruma gris verdosa (10–11) |
| 11 | Resplandor | Nodo *Glare* del compositor (*Bloom* o *Fog Glow*), umbral alrededor de 1, solo en lo que de verdad brilla: sol en el agua, espuma a contraluz, lámpara del proyector. Nunca encima de ojos, texto ni subtítulos. | Sol de la mañana (1–2), proyector (5C, 6, 14) |
| 12 | Mapeo tonal | AgX *Medium High Contrast*, exposición base 0,15 como Armero. Exposición y balance por escena: más saturado en 2, más frío desde 3, gris verdoso en 10–11, marfil en 13, ámbar en 6 y 14. Guarda los valores por escena en un JSON, no a mano en cada plano. | Toda la curva de color del video |

## Límites
- **El estilo sigue siendo ilustrado.** El detalle no lo vuelve fotorrealista: las bandas de tono y la tinta mandan. Si una técnica borra la línea o las bandas, se baja.
- **Tilly es una persona real.** Personaje estilizado y propio, sin copiar su cara de fotos (ver ficha).
- **Reglas de contenido de `STORYBOARD.md`:** el agua sube y no baja, y nada de víctimas.

## Costo de render (regla 5 de `AHORRO_CREDITOS.md`)
Esculpir, montar el esqueleto y la niebla volumétrica hacen este video bastante más caro que Armero. Para contenerlo:
- **Fijas de prueba:** 540x960, 16–32 muestras con *denoise*, volumen con *step rate* alto. Armero usaba 4 muestras; aquí no alcanzan por el SSS y el volumen.
- **Un solo personaje esculpido a fondo:** Tilly. La familia y el vigilante pueden partir de la misma base con otra cabeza y otra ropa. Los turistas, de una sola malla genérica.
- **Volumen solo donde se ve el haz o la bruma;** en el resto, el pase *Mist*.
- **Avisar a Rafael** antes de cualquier simulación (ola, espuma) que tarde más de lo previsto.

## Prueba que se entrega primero (S2)
1. Tilly esculpida, con esqueleto y sus seis expresiones: hoja de frente, tres cuartos y perfil.
2. Fijas a 540x960 de 1C, 3B y 11C con las 12 técnicas activas.
3. Una lista corta de qué técnicas se ven en cada fija y su costo (tiempo por cuadro).
