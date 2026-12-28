# Storyboard · Tilly Smith

Estilo aprobado por Rafael (2026-12-28): 3D en Blender, como Armero. 1080x1920, 30 fps, 68 s.
Rige `identidad/identidad.json`. Voz: `voz/voz_v1.mp3` (PaulLP - Storyteller, eleven_v4). Guion: `guion/v1.txt`.
Duración exacta de cada plano en cuadros: `tiempos/planos.json`. No copies los números a mano en los scripts.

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

## Personajes
Tilly es una persona real: personaje estilizado y original, sin copiar su cara de fotos.
- **Tilly**, 10 años: coleta castaña clara, traje de baño coral, camiseta blanca.
- **Hermana**, menor y más baja: sombrero de sol amarillo.
- **Mamá**: sombrero de paja y vestido azul. **Papá**: camisa clara abierta y gafas de sol en la cabeza.
- **Vigilante del hotel**: camisa blanca con insignia y radio al cinto.
- **Profesor**, solo de espaldas o en silueta. **Turistas**: 4 a 6 siluetas variadas.

## Planos
| # | id | Qué se ve | Cámara |
|---|---|---|---|
| 1 | 01_espuma | Espuma burbujeando en primer plano; detrás, los pies y luego la cara seria de Tilly | Sube de la espuma a sus ojos |
| 2 | 02_playa | Playa soleada, hotel y palmeras; la familia camina. Texto «Tailandia, 2004» | Abierto, paneo suave |
| 3 | 03_agua_sube | El agua cubre un castillo de arena y no se retira | Fija, a ras de arena |
| 4 | 04_cerveza | La superficie hierve y se funde un instante con la espuma de un vaso | Cenital |
| 5 | 05_adultos | Turistas relajados en tumbonas; Tilly es la única inmóvil | Empuje lento hacia ella |
| 6 | 06_clase | Salón oscuro, proyector, tsunami en blanco y negro; la luz tiembla en la cara de Tilly | Del proyector a la pantalla y a ella |
| 7 | 07_avisa | Tilly señala; los padres miran un horizonte vacío | Por encima del hombro |
| 8 | 08_insiste | Tres gestos: insiste, grita, se planta | Tres cortes, cada vez más cerca |
| 9 | 09_vigilante | El papá habla incómodo; el vigilante mira el mar y deja de sonreír | Plano de dos, foco al mar |
| 10 | 10_evacuan | La gente corre al hotel; quedan sandalias y toallas | Seguimiento lateral |
| 11 | 11_ola | Desde el balcón, la ola cruza la playa vacía | Fija, desde arriba |
| 12 | 12_indico | Mapa del Índico al atardecer; la onda sale del norte de Sumatra | Se aleja despacio |
| 13 | 13_balcon | La familia abrazada en el balcón, entre otros huéspedes | Fija |
| 14 | 14_sirenas | Salón vacío, proyector encendido; la luz se vuelve espuma y enlaza con el 1 | Empuje lento a la pantalla |

## Reglas de contenido
- El agua **sube y no baja**. No dibujes el mar retirándose: es lo que hace distinta esta historia.
- Nada de víctimas, cuerpos ni gente arrastrada. En el plano 11 la playa ya está vacía.

## Orden sugerido
1. Hoja de personajes (Tilly, hermana, mamá, papá, vigilante) y fijas de 1, 3 y 11: definen personaje, agua y ola.
2. Los demás planos, una fija por plano a 540x960.
3. Animar solo cuando Rafael apruebe la hoja de fijas.

Los mapas (plano 12) y los textos en pantalla los prepara Claude Code.
