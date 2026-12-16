# Plantilla "¿Se desbordará?" (videos de bolas)

Todo se genera en código: física, dibujo y sonido. No gasta créditos de ElevenLabs ni de ningún servicio.

Un círculo, un obstáculo que gira en el centro y una bola. Cada vez que una bola golpea
el obstáculo (o la pared, según la regla) se divide en dos. Las bolas crecen hasta llenar
el círculo, aparece "¡LLENO!" y en los últimos segundos todas se recogen en una sola bola
en el punto de partida: el final empalma con el inicio (bucle perfecto).

## Instalar (una vez)

Necesitas Python 3.10+ y ffmpeg.

```
pip install -r bolas/requirements.txt
```

## Hacer un video

```
python bolas/bolas.py bolas/configs/ejemplo.json            # 1080x1920, 60 fps (~1,5 min de render)
python bolas/bolas.py bolas/configs/ejemplo.json --rapido   # prueba barata: 540x960, 30 fps
python bolas/bolas.py bolas/configs/ejemplo.json --cuadro 20  # solo una imagen del segundo 20
python bolas/bolas.py --variar 7                            # variante aleatoria con semilla 7
```

El video sale en `out/`. Cada semilla de `--variar` cambia título, obstáculo, giro, regla,
tamaño de bola, paleta, fondo, escala musical y duración, así que no hay dos videos iguales.
La misma semilla siempre da el mismo video.

## Parámetros principales (en el JSON)

| Clave | Qué hace | Valores |
|---|---|---|
| `titulo`, `subtitulo`, `texto_final` | textos en pantalla | texto |
| `duracion` | segundos del video | 45–60 |
| `fraccion_llenado` | en qué punto del video se llena | 0.6–0.85 |
| `radio_bola` | tamaño de las bolas (más pequeñas = más bolas) | 8–20 |
| `llenado` | qué tanto del círculo ocupan al final | 0.3–0.6 |
| `obstaculo` | forma que gira | `barra`, `cruz`, `aspas`, `triangulo`, `rampa`, `anillo_roto` |
| `giro` | cómo gira | `constante`, `acelera`, `vaiven` |
| `vueltas_por_segundo`, `sentido` | velocidad y dirección (1 / -1) | |
| `cara_activa`, `color_cara` | con `una`, solo la cara de color del obstáculo duplica, y destella al hacerlo; con `ambas`, cualquier lado | `una`, `ambas`; hex |
| `regla` | qué divide una bola | `obstaculo`, `pared`, `ambos` |
| `paleta`, `fondo`, `color_*` | colores | hex |
| `escala`, `nota_base` | música de los choques | `pentatonica`, `mayor`, `menor`; MIDI |

Todos los valores por defecto están en `DEFECTO`, al principio de `bolas.py`.

## Añadir otros modos (retos)

`comun.py` tiene lo que comparte cualquier video: escritura del mp4 (`Video`), audio
sintetizado (`Pista`), fuentes y textos. Un modo nuevo, como "sigue el punto",
"toca al ritmo" o "test yourself", es un archivo nuevo que dibuja cada cuadro con PIL,
lo pasa a `Video.escribir` y pone sus sonidos en una `Pista`.

## Minijuego "Will it escape?" (`escapa.py`)

Una pelota dentro de un anillo que gira con una abertura. Cada rebote la agranda, así que
cada vez le cuesta más salir. Hay un temporizador, un "uhhh" de público en cada casi-escape,
una pausa de "Will it get out? Comment YES or NO" justo antes del desenlace y, al final,
"ESCAPED!" con el anillo explotando o "TRAPPED!". Termina en bucle. Los textos están en inglés
y se cambian en `DEFECTO`, al principio del archivo.

```
python bolas/escapa.py --buscar sale        # busca la semilla con escape más dramático (cerca del final)
python bolas/escapa.py --buscar atrapada    # busca una semilla donde no sale y casi lo logra
python bolas/escapa.py --semilla 92         # renderiza esa semilla
python bolas/escapa.py --semilla 92 --cuadro 27.6   # imagen fija
```

Parámetros útiles: `limite` (segundos del reto), `abertura_grados`, `vueltas_por_segundo`,
`radio_inicial`, `crece_por_rebote`, colores y textos.

## Retos de Testron

Todos usan el estilo común de `comun.py` (fondo oscuro, marca TESTRON, carteles y sonidos
sintetizados). Cada uno acepta `--cuadro SEG` para una imagen fija y, cuando aplica, `--semilla N`.

| Archivo | Video | Cómo variar |
|---|---|---|
| `vasos.py` | Follow the ball: 3 vasos, niveles Human / Expert / Robot | `--semilla N` cambia la mezcla |
| `ojo.py` | Only 1% can see it: bola de tono distinto, 5 niveles | `--semilla N` cambia colores y posición |
| `ritmo.py` | Predict the hit: la bola se apaga, ¿en qué número toca la línea? | edita `RONDAS` |
| `carrera.py` | Ball race: 4 bolas, rampas y aspas | `--buscar` y luego `--semilla N` |
| `anillos.py` | Will it escape? Level 2: 3 anillos | `--buscar` y luego `--semilla N` |
| `rebotes.py` | Count the bounces: contar los rebotes de la bola amarilla | `--semilla N` |
