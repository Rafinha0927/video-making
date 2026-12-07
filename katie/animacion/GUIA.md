# Guía de animación: estilo de bloques

Cómo se anima el canal de Katie. Las medidas, colores y reglas de cámara están en `katie/identidad/identidad.json`; esta guía explica el método.

## 1. Principio

Los personajes son bloques rígidos: ninguna parte se deforma. Todo el movimiento sale de girar piezas desde sus pivotes y de cambiar la imagen de la cara. Eso permite animar casi todo con código en Blender.

## 2. Esqueleto de un personaje

| Pivote | Mueve | Rango útil |
| --- | --- | --- |
| Raíz | Todo el cuerpo (posición y giro) | Libre |
| Cadera izquierda / derecha | Pierna | −60° a 60° adelante y atrás |
| Hombro izquierdo / derecho | Brazo | −170° a 60°; ±30° hacia los lados |
| Cuello | Cabeza, pelo y cara | ±35° a los lados, ±20° arriba y abajo |

Hoy el script de prueba tiene raíz, hombros y cuello. Faltan las caderas (tarea pendiente).

## 3. Banco de movimientos base

Cada movimiento es una función que pone claves en un rango de cuadros, para reutilizarla en todas las historias.

| Movimiento | Cómo se hace | Duración |
| --- | --- | --- |
| Caminar | Piernas y brazos opuestos ±30°, el cuerpo sube 0,05 en cada paso | 16 cuadros por ciclo |
| Correr | Piernas ±55°, brazos ±70°, el cuerpo se inclina 12° adelante | 10 cuadros por ciclo |
| Hablar | Cabeza ±4° y cambio de boca cerrada o abierta cada 3–4 cuadros según el volumen de la voz | Lo que dure la frase |
| Gritar | Cara «gritando», brazos arriba, sacudida de cámara | 15–30 cuadros |
| Salir volando | Arco con giro sobre sí mismo; brazos y piernas abiertos | 20–40 cuadros (cámara lenta ×0,25) |
| Golpe de caricatura | 2 cuadros de sacudida, polvo de bloques, cara «aturdida» | 10 cuadros |
| Reacción | Empuje de cámara a la cara y cambio de expresión en el cuadro del corte | 20–40 cuadros |
| Sin reacción (extras) | Siguen con su acción en ciclo mientras pasa el caos | Todo el plano |

## 4. Caras

- Cada cara es un PNG de 1024 px con transparencia (ver `caras` en la identidad).
- Cambiar de emoción = cambiar la imagen en el cuadro del corte o en una pose clave, nunca en medio de un movimiento rápido.
- Habla: dos bocas por emoción. La boca se elige con el volumen de la voz de ElevenLabs (umbral sobre el RMS cada 3 cuadros).
- Parpadeo: cada 2–4 s, 3 cuadros con ojos cerrados.

## 5. Planos y montaje

- Un corte cada 0,6–1,8 s (1,1 s de promedio). Solo la cámara lenta y los textos para leer duran más, hasta 3 s.
- Alternar los tipos de plano: no poner dos generales seguidos.
- Primer plano de Katie en cada línea suya importante; POV uno de cada siete u ocho planos, solo donde el espectador es parte del chiste (el gancho, la llamada, el choque, cuando Katie te mira).
- Cortar en la acción: el movimiento empieza en un plano y termina en el siguiente.
- Hasta dos cámaras lentas por video: una para un golpe temprano (como el café en la historia 01) y otra en el clímax.

## 6. Flujo de producción

1. **Guion** (`katie/guiones/NN_*.md`) con la tabla plano por plano y los tiempos.
2. **Voces** con ElevenLabs, una pista por personaje. Los tiempos del guion se ajustan a la voz real.
3. **Imágenes fijas** de un cuadro por plano a 540 × 960 y 32 muestras (~10 s cada una). Hoja de contacto para que Rafael apruebe.
4. **Animación** con los movimientos base y previsualización en baja resolución.
5. **Montaje y sonido:** efectos, pitidos, música y subtítulos palabra por palabra.
6. **Render final** 1080 × 1920, una sola vez, cuando Rafael apruebe la previsualización.

## 7. Script de prueba

`katie/blender/prueba_bloques.py` crea un personaje de bloques, su cara (PNG dibujado con Pillow), un frente de casa y la luz, y renderiza una imagen fija.

```bash
# con Blender instalado
blender -b -P katie/blender/prueba_bloques.py -- salida.png 540 960 32 medio
# o con el módulo bpy de Python (pip install bpy pillow)
python katie/blender/prueba_bloques.py salida.png 540 960 32 primer
```

El último argumento elige el plano: `medio` o `primer`. El resultado aprobado como referencia es `katie/identidad/prueba_bloques_v1.jpg`.

## 8. Pendiente

- Modelo de Katie (hoy solo existe el personaje masculino de prueba).
- Pivotes de cadera y funciones de los movimientos base.
- Banco de 8 caras de Katie con boca abierta y cerrada.
- Escenarios del bus (interior y exterior) para la historia 01.
