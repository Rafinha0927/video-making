# Diseño: producción automática de las historias de Katie

Fecha: 2026-12-07. Estado: **borrador para aprobación de Rafael**. Enfoque elegido: **A (librería más un script por plano)**.

## 1. Intención
Rafael quiere producir los videos del canal de Katie mucho más rápido que Armero.

**Lo que entrega Rafael:**
- El guion en `katie/guiones/NN_*.md`, con la plantilla de 8 tiempos y la tabla plano por plano. Puede seguir cambiando durante la producción.

**Lo que hace el sistema:**
- Convierte el guion en planos.
- Genera voces, bocas, animación, sonido y subtítulos.
- Le muestra el avance a Rafael **escena por escena**.

**Rafael revisa cada escena** antes de que siga la siguiente y aprueba el render final.

## 2. Objetivos, no objetivos y antigoles
**Objetivos**
- Del guion 01 v2.1 (el bus: 65 s, 11 escenas, 60 planos de 1,1 s de promedio, 8 POV) a un video final de 1080 × 1920 a 30 fps.
- Rafael revisa 11 partes (una por escena), cada una en dos pasos: hoja de imágenes fijas y escena animada.
- Si el guion cambia, se rehacen **solo los planos cuyas filas cambiaron**.
- Lo que se construya para la historia 01 (personajes, movimientos, caras, escenarios y scripts) se reutiliza en las siguientes.

**No objetivos (por ahora)**
- Video generado con IA en Katie: los bloques de Blender son baratos y consistentes.
- El generador "todo con datos" (enfoque B): se llega a él poco a poco convirtiendo en plantilla lo que se repite.
- Publicar automáticamente.
- Cambiar el pipeline de Doctor History.

**Antigoles** (sería un fracaso aunque funcione)
- Que Katie se vea distinta entre planos (cara, proporciones, ámbar).
- Que un cambio pequeño en el guion obligue a revisar de nuevo escenas ya aprobadas.
- Romper `reglas_de_contenido`: violencia que no sea de caricatura, insultos sin pitido, o que Katie se lea como menor de edad.
- Gastar créditos sin aprobación.

## 3. Restricciones
- **Norma visual obligatoria:** `katie/identidad/identidad.json` (formato, paleta, personajes, caras, cámara, subtítulos, sonido). Personaje y método: `katie/biblia/KATIE.md` y `katie/animacion/GUIA.md`.
- **Reglas de ahorro** (`coordinacion/AHORRO_CREDITOS.md`): imágenes fijas baratas primero (540 × 960, 32 muestras), vista previa en baja resolución y un solo render final.
- **Orquestación** (`coordinacion/ORQUESTACION.md`):
  - Claude Code orquesta.
  - Claude Code llama a Codex con `codex exec`, en la copia del repo de Codex.
  - ElevenLabs se usa solo desde Claude Code, por MCP.
  - Git y el tablero coordinan.
- **Mientras corre el render de Armero** en `/Users/RAFA/armero-render`, no se lanzan renders pesados en paralelo. Las imágenes fijas de 540 × 960 sí se pueden hacer.

## 4. Enfoques considerados
- **A. Librería más un script por plano** (elegido): aguanta las acciones únicas y se ve animación pronto.
- **B. Todo descrito con datos:** lo más automático a largo plazo, pero pide mucho trabajo antes de ver algo y hace rígido el guion. Es el destino gradual de A.
- **C. Cada plano a mano** (como Armero): descartado por lento.

## 5. Diseño

### 5.1 Carpetas
```
katie/
  blender/lib/            librería (Codex)
  personajes/*.json       ficha de cada personaje: medidas, colores, pelo, ropa por papel
  episodios/01_bus/
    planos.json           el guion convertido en planos (Claude Code)
    planos/<id>.py        un script por plano (Codex)
    voces/<línea>.mp3     una voz por línea de diálogo, con su .json de procedencia
    bocas/<id>.json       boca abierta o cerrada cada 3 cuadros (Claude Code)
    fijas/escena_N.jpg    hoja de contacto de cada escena
    previas/escena_N.mp4  vista previa animada de cada escena
    estado.json           estado de cada escena y créditos gastados
```

### 5.2 Del guion a la lista de planos (Claude Code)
1. Desde la v2, los planos ya vienen en `katie/guiones/NN_*_planos.json` (las tablas del markdown se generan con `tabla_planos.py`). Un script lee ese JSON y escribe `planos.json`. Por cada fila de la tabla guarda:
   - `id` con el formato `E<escena>-P<número>`,
   - la escena, el tiempo planeado, el tipo de plano y la acción,
   - los diálogos (personaje y texto), el texto en pantalla y el sonido,
   - un **hash de la fila**.
2. Cada vez que el guion cambia, se vuelve a correr. El script compara los hashes y reporta qué planos son nuevos, cuáles cambiaron y cuáles se borraron. Solo esos pasan a pendientes; las escenas aprobadas que no cambiaron siguen aprobadas.
3. Valida las reglas de la identidad:
   - planos de 0,6 a 1,8 s; solo la cámara lenta y los textos para leer llegan hasta 3 s,
   - POV uno de cada siete u ocho planos,
   - una sola cámara lenta por video,
   - no hay dos planos generales seguidos.

   Avisa si alguna no se cumple, pero no bloquea.

### 5.3 Librería de Blender (Codex, una sola vez)
Parte de `katie/blender/prueba_bloques.py`.
- **`personaje.py`**: arma cualquier personaje desde su ficha JSON. Tiene pivotes de raíz, caderas, hombros y cuello.
  - Primero se hacen Katie (adulta, con coleta, ámbar y café) y el conductor (manos, brazos y gafas).
  - Después, los extras como variantes de la misma ficha.
- **`caras.py`**: dibuja las caras con Pillow siguiendo la norma de trazo. Son 8 emociones de Katie, cada una con boca cerrada y abierta, y 2–3 caras por extra. Cambia de cara en un cuadro dado y lee `bocas/<id>.json`.
- **`movimientos.py`**: una función por movimiento de la guía (caminar, correr, hablar, gritar, salir volando, golpe de caricatura, reacción, sin reacción y parpadeo). Cada una pone claves en un rango de cuadros.
- **`camara.py`**: plantillas de primer plano, plano medio, plano general, detalle y POV según `camara.planos`, más cámara lenta y sacudida.
- **`escenarios/`**: módulos por lugar. Para la escena 1 hacen falta el interior y el exterior del bus y la calle. Los demás se agregan a medida que los pide cada escena.
- **`render.py`**: tres modos de render con los mismos parámetros para todos los planos:
  - `fija`: un cuadro a 540 × 960 y 32 muestras,
  - `previa`: 540 × 960 a 30 fps,
  - `final`: 1080 × 1920 a 30 fps.

### 5.4 Un script por plano (Codex)
`planos/<id>.py` arma su plano solo con llamadas a la librería y lee su tiempo y sus diálogos de `planos.json`.
- **Si algo se repite en 3 o más planos**, se pasa a la librería como plantilla. Así es como A se acerca a B.
- **Las acciones únicas van en su propio script:** el bus atravesando la pared, la puerta del carro.

### 5.5 Voces, bocas y tiempos (Claude Code)
- **Reparto:** Katie tiene una voz fija para todo el canal. Rafael la elige entre 3 pruebas con la misma frase. Cada extra tiene una voz distinta. Los `voice_id` aprobados se anotan en `katie/identidad/identidad.json`.
- **Una generación por línea de diálogo** (en Doctor History la narración se genera continua; aquí no). Si cambia una línea, solo se regenera esa.
- **Los tiempos reales mandan:** después de las voces, Claude Code ajusta la duración de cada plano a su voz y vuelve a escribir `planos.json`.
- **Bocas:** se calcula el volumen de cada voz cada 3 cuadros y se escribe `bocas/<id>.json` con boca abierta o cerrada.
- **Pitidos de censura:** se hacen con FFmpeg (1 kHz, sin créditos) sobre la palabra marcada `[PIII]`.

### 5.6 Revisiones por escena
Para cada escena, en este orden:
1. **Hoja de imágenes fijas:** Codex renderiza un cuadro por plano y Claude Code arma la hoja. Rafael aprueba o pide cambios, numerados por plano.
2. **Escena animada:** vista previa a 540 × 960 y 30 fps, con voces, sonido provisional y subtítulos. Rafael aprueba o pide cambios.
3. Se anota en `estado.json`: `fijas_aprobadas` y luego `previa_aprobada`.

Mientras Rafael revisa una escena, se puede ir preparando la siguiente. No se anima una escena sin aprobar sus fijas.

### 5.7 Montaje y final (Claude Code)
- Efectos de sonido con ElevenLabs, con presupuesto previo.
- Música y subtítulos palabra por palabra según la identidad (Montserrat Black, la palabra clave en amarillo).
- Mezcla y cortes en la acción.
- El final se renderiza una sola vez, a 1080 × 1920, cuando las 11 escenas estén aprobadas.

### 5.8 Coordinación
- **Ramas:** `codex/K<n>-<nombre>` y `claude/K<n>-<nombre>`.
- **Tablero:** una sección "Katie" en `coordinacion/TABLERO.md`, con tareas:
  - K0: librería base,
  - K1: guion a planos,
  - K2: reparto de voces,
  - K3–K13: escenas 1 a 11,
  - K14: montaje final.
- **Encargos a Codex:** uno por escena con `codex exec`, para gastar menos.
- **Pantallas 2D** (celular, reel, TikTok, noticiero): las hace Claude Code como imágenes por código, porque son objetos con texto y datos.

## 6. Costos estimados (ElevenLabs)
| Pieza | Créditos aprox. |
|---|---|
| 3 pruebas de voz para Katie (una frase) | ~300 |
| 28 líneas de diálogo y 11 voces (441 caracteres en el guion v2.1), con segundas tomas de algunas | ~500–1.000 |
| Unos 30 efectos de sonido | ~600–1.700 |
| Música (fondo más el tema épico de la cámara lenta) | ~3.300 |
| **Historia 01 completa** | **~5.000–6.500** |

Blender no gasta créditos. El costo real está en el tiempo de Codex y en el render.

## 7. Decisiones de Claude Code (Rafael puede corregirlas)
1. **Revisión en dos pasos por escena** (fijas y luego animada). Las fijas son baratas y evitan animar algo mal encuadrado.
2. **Se empieza por la escena 1**, con lo mínimo de la librería (Katie, conductor, bus y calle), en vez de construir toda la librería antes.
3. **El episodio vive dentro de `katie/episodios/`**, no en `episodes/` (que es de Doctor History). Cada canal queda autocontenido.
4. **Las caras se dibujan por código con Pillow**, no con IA, para que sean idénticas siempre.
5. **IDs `E<escena>-P<número>`:** si Rafael inserta un plano, se renumera solo esa escena, que de todas formas hay que revisar de nuevo.
6. **Una voz por línea de diálogo**, no una pista continua por personaje.

## 8. Pendiente para Rafael (no bloquea el arranque)
- **Elegir la voz de Katie** entre 3 pruebas (unos 300 créditos). Hace falta antes de animar la escena 1, no antes de sus fijas.
- **Autorizar el presupuesto** de la historia 01: unos 5.000–6.500 créditos.
- ~~Choque POV~~ **Resuelto (7 de diciembre de 2026):** en la v2.1, los planos POV bajan de 15 a 8, solo donde el espectador es parte del chiste. La regla de la identidad, la guía y la plantilla pasan a "uno de cada siete u ocho" (rama `claude/katie-guion-v2-pov`).

## 9. Lo que queda para quien lo construya
- La sintaxis exacta del parser y el formato interno de los JSON.
- El orden de construcción dentro de la librería.
- Las curvas de animación y la iluminación, dentro de la identidad.
- Cómo se ensambla la vista previa de cada escena.
