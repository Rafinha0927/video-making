# Tilly Smith v3: plan de producción

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Producir el Short de Tilly Smith v3 (unos 2 minutos, 3D en Blender) desde el texto aprobado hasta el render final, coordinando a Claude Code, Codex y ElevenLabs con puntos de aprobación de Rafael.

**Architecture:** El texto (`tilly/HISTORIA.md`) genera la voz en ElevenLabs. La transcripción por palabra de esa voz alimenta `tiempos.py`, que fija los cuadros de cada escena, toma y subtítulo. `guion/tomas.json` describe qué se ve; de ahí salen el guion cinematográfico, los prompts de las imágenes de ElevenLabs y el encargo a Codex. Codex construye en Blender con esas imágenes como referencia y el look de `tilly/LOOK.md`. Claude Code hace el QA, el audio y el montaje.

**Tech Stack:** Python 3 (sin dependencias), ffmpeg/ffprobe (`/opt/homebrew/bin`), Blender (`/Applications/Blender.app/Contents/MacOS/Blender`), ElevenLabs MCP (voz Eleven v3, transcripción, Gemini 3 Pro Image, Nano Banana 2.1), Codex CLI 0.174 (`codex exec`), git.

**Spec:** `tilly/HISTORIA.md` (texto v3), `tilly/LOOK.md` (look), `tilly/guion/ficha_tilly.md` (personajes), `tilly/STORYBOARD.md` (reglas de construcción), `coordinacion/AHORRO_CREDITOS.md` (reglas de gasto).

## Global Constraints

- Formato: 1080 × 1920, 30 fps. Fijas de prueba a 540 × 960.
- Duración: unos 2 minutos. Rafael decidió no recortar el texto (30 de diciembre).
- El agua sube y no baja, según el relato de la mamá de Tilly. Nunca se ve el mar retirándose.
- Nada de víctimas, cuerpos ni gente arrastrada. El desastre del Índico va recreado en 3D, en blanco y negro con grano y rayas, como la película de la clase. Sin fotos reales.
- Tilly es una persona real: personaje estilizado y propio, sin copiar su cara de fotos.
- Coral `#FF6F59` solo en el traje de baño de Tilly. Paleta y tinta de `identidad/identidad.json`.
- Cierre: «Esa mañana, una clase de geografía reemplazó a las sirenas.» Con «sirenas», el video vuelve a la espuma (bucle).
- La espuma de la película de la clase y la de la primera toma se ven iguales: mismo encuadre, tamaño de burbuja y ritmo.
- En la ola y en el balcón, menos cortes y tomas más largas.
- Cortes: `ADELANTO = 3` cuadros antes de la primera palabra; `COLA = 1.3` s tras la última palabra; ninguna toma por debajo de 15 cuadros.
- Subtítulos de 1 a 4 palabras, sin cortar la puntuación ni dejar un artículo o una preposición al final (función `grupos` actual).
- La voz original generada (`voz/voz_v3.mp3`) no se edita; las pausas van en `voz/voz_v3_montada.mp3`.
- Gasto en ElevenLabs: `estimate_only` antes de cada lote; nunca repetir una llamada para reintentar. Tope del plan: 18.000 créditos.
- Codex: `codex exec` en segundo plano, sandbox `workspace-write`, en su propia rama. El push lo hace Claude Code.
- Coordinación: mensajes de 5 líneas o menos en `coordinacion/MENSAJES.md` (solo se agregan), estado en `coordinacion/TABLERO.md`. Nada se une a `main` sin Rafael; nunca force-push.
- Si algo falla dos veces igual, se para y se pregunta a Rafael.
- Render final 1080 × 1920 una sola vez, en el PC de Rafael.

## Review Focus

1. **Números leídos mal por la voz** («220 mil», «2004», «26»): Rafael espera oírlos como en una narración normal. Van escritos en palabras en `v3.txt` y la Tarea 2 comprueba la transcripción.
2. **Transcripción que no coincide con el texto** (palabras unidas o partidas, «tsunami» transcrito distinto): `busca()` no debe fallar en silencio. La Tarea 3 comprueba que cada escena encuentra su ancla y que el número de palabras transcritas difiere menos de un 3 % de `v3.txt`.
3. **Pausa insertada fuera de un silencio,** que corta una palabra por la mitad: la Tarea 3 comprueba con `silencedetect` que cada punto de corte cae dentro de un silencio de al menos 0,25 s.
4. **Tilly distinta de una imagen a otra:** cada imagen de la Tarea 5 lleva la hoja aprobada como referencia, y la hoja de contacto se revisa antes de pasársela a Codex.
5. **Codex sin permisos para correr Blender o escribir fuera del repo:** la Tarea 6 empieza con una ejecución corta de prueba antes del encargo grande.

---

## Puntos de aprobación de Rafael

| Punto | Después de | Qué aprueba |
|---|---|---|
| A1 | Tarea 3 | La voz v3 (escucha `voz/voz_v3_montada.mp3`) |
| A2 | Tarea 4 | El guion cinematográfico v3 |
| A3 | Tarea 5, paso 3 | La hoja de Tilly generada |
| A4 | Tarea 5, final | La hoja de contacto de las tomas |
| A5 | Tarea 6 | La hoja de Tilly esculpida y las 3 fijas de Codex |
| A6 | Tarea 7 | Todas las fijas |
| A7 | Tarea 8 | La previa animada en baja resolución |
| A8 | Tarea 10 | El corte final antes del render en 1080 × 1920 |

Ninguna tarea arranca hasta que su punto anterior esté aprobado.

## Archivos

| Archivo | Responsabilidad | Tarea |
|---|---|---|
| `tilly/guion/v3.txt` | Texto de la v3 con marcas de voz de ElevenLabs | 1 |
| `tilly/guion/comprobar_texto.py` | Comprueba que `v3.txt` sin marcas dice lo mismo que `HISTORIA.md` | 1 |
| `tilly/voz/voz_v3.mp3` | Voz generada, intacta | 2 |
| `tilly/tiempos/palabras.json` | Transcripción por palabra de `voz_v3.mp3` (reemplaza la de la v1) | 2 |
| `tilly/tiempos/tiempos.py` | Pasa a la v3: escenas, pausas y voz nuevas | 3 |
| `tilly/tiempos/comprobar.py` | Comprobaciones de tiempos, pausas y subtítulos | 3 |
| `tilly/guion/tomas.json` | Tomas de la v3 | 4 |
| `tilly/guion/guion_md.py` | Lee `v3.txt` | 4 |
| `tilly/GUION_CINEMATOGRAFICO.md` | Generado, no se edita a mano | 4 |
| `tilly/elevenlabs/prompts.py` | Prompts de imagen desde `tomas.json` | 5 |
| `tilly/referencias/tomas/<id>.png` y `hoja.jpg` | Imágenes de ElevenLabs y su hoja de contacto | 5 |
| `tilly/blender/` | Rama de Codex: look, personajes, escenarios y fijas | 6–8 |
| `tilly/audio/` y `tilly/montaje.py` | Música, efectos, mezcla y ensamblado | 10 |

`guion/v1.txt`, `voz/voz_v1*.mp3` y la rama `respaldo/tilly-42-tomas-v1` se conservan sin cambios.

---

### Tarea 0: Tablero al día

**Dueño:** Claude Code.

**Files:**
- Modify: `coordinacion/TABLERO.md` (tabla «Tilly Smith»)
- Modify: `coordinacion/MENSAJES.md` (agregar al final)

- [ ] **Paso 1:** Reemplazar las filas S1–S6 por S1–S11, con el dueño y la dependencia de cada tarea de este plan:

| # | Tarea | Dueño | Estado | Depende de |
|---|---|---|---|---|
| S1 | Texto v3 con marcas | Claude Code | tomada | – |
| S2 | Voz v3 y transcripción | Claude Code + ElevenLabs | libre | S1 |
| S3 | Tiempos y subtítulos v3 | Claude Code | libre | S2 |
| S4 | Guion cinematográfico v3 | Claude Code | libre | A1 |
| S5 | Imágenes de las tomas | Claude Code + ElevenLabs | libre | A2 |
| S6 | Hoja esculpida y 3 fijas | Codex | libre | A4 |
| S7 | Fijas de las demás tomas | Codex | libre | A5 |
| S8 | Animación | Codex | libre | A6 |
| S9 | Textos en pantalla y escena del Índico | Claude Code | libre | A2 |
| S10 | Música, efectos, mezcla y montaje | Claude Code | libre | A7 |
| S11 | Render final | Rafael (PC) | libre | A8 |

- [ ] **Paso 2:** Agregar a `MENSAJES.md` un aviso a Codex: «S2 anterior pasa a S6 y sigue en pausa hasta A4. Plan: `docs/superpowers/plans/2026-12-30-tilly-v3-produccion.md`.»
- [ ] **Paso 3:** Commit `Tilly v3: tablero S1–S11 y plan de producción` y push.

### Tarea 1: Texto v3 con marcas de voz

**Dueño:** Claude Code.

**Files:**
- Create: `tilly/guion/v3.txt`
- Create: `tilly/guion/comprobar_texto.py`

**Interfaces:**
- Produces: `v3.txt`, una frase por línea con las marcas de ElevenLabs (`[serious]`, `[calm]`, `[tense]`, `[thoughtful]`, `[softly]`, `[pause]`, `[short pause]`), igual que `v1.txt`. Los números van en palabras.

- [ ] **Paso 1: Escribir la comprobación.** `comprobar_texto.py` quita las marcas `[...]` de `v3.txt` y el texto entre `---` de `HISTORIA.md` (sin la nota en cursiva), pasa los números de `HISTORIA.md` a palabras con un diccionario fijo (`{"26": "veintiséis", "2004": "dos mil cuatro", "220": "doscientas veinte"}`), normaliza minúsculas y puntuación, y hace `assert` de que las dos secuencias de palabras son iguales. Si no, imprime la primera diferencia.
- [ ] **Paso 2:** `python3 tilly/guion/comprobar_texto.py`. Esperado: falla con «No existe v3.txt».
- [ ] **Paso 3:** Escribir `v3.txt` desde `HISTORIA.md`. Tono por bloque: gancho `[serious]`, playa `[calm]`, mar raro y padres `[tense]`, clase `[calm]`, ola y balcón `[serious]` con `[pause]` antes de «Minutos después», cifra del Índico `[thoughtful]`, cierre `[pause]` + `[softly]` como en la v1. La línea del vigilante «¡todos fuera del agua, ya!» va `[shouting]`.
- [ ] **Paso 4:** `python3 tilly/guion/comprobar_texto.py`. Esperado: `OK: 3xx palabras iguales`.
- [ ] **Paso 5:** Commit `Tilly v3: texto con marcas de voz` y push.

### Tarea 2: Voz v3 y transcripción

**Dueño:** Claude Code con ElevenLabs.

**Files:**
- Create: `tilly/voz/voz_v3.mp3`
- Modify: `tilly/tiempos/palabras.json` (formato actual: lista de `{"w", "s", "e"}` en segundos)

- [ ] **Paso 1: Elegir la voz.** `creative_list_voices` y buscar la voz de la v1 (en Armero se usó «Narrador de marca» con Eleven v3). Mostrarle a Rafael el nombre y el `voice_id` antes de generar. Si no aparece, proponer 2 voces de narrador en español y esperar su elección.
- [ ] **Paso 2:** `account_get_usage`, luego `creative_generate_speech` con `estimate_only` y el contenido de `v3.txt`. Esperado: costo muy por debajo de 2.000 créditos. Si no, parar y avisar.
- [ ] **Paso 3:** Generar una sola toma con modelo Eleven v3 y descargarla como `voz/voz_v3.mp3`.
- [ ] **Paso 4:** `ffprobe -v error -show_entries format=duration -of csv=p=0 tilly/voz/voz_v3.mp3`. Esperado: entre 110 y 135. Fuera de ese rango, parar y avisar.
- [ ] **Paso 5:** `creative_transcribe_audio` con marcas de tiempo por palabra y guardar en `tiempos/palabras.json` con el formato actual (redondeado a 3 decimales).
- [ ] **Paso 6:** Escuchar por la transcripción los números del Review Focus 1: deben aparecer «veintiséis», «dos mil cuatro», «diez» y «doscientas veinte mil». Si una palabra falta o está mal, regenerar solo esa frase sería un segundo cobro: preguntarle antes a Rafael.
- [ ] **Paso 7:** Commit `Tilly v3: voz y transcripción` y push.

### Tarea 3: Tiempos, pausas y subtítulos v3

**Dueño:** Claude Code.

**Files:**
- Modify: `tilly/tiempos/tiempos.py`
- Create: `tilly/tiempos/comprobar.py`

**Interfaces:**
- Consumes: `palabras.json` (Tarea 2), `guion/tomas.json` (en esta tarea basta con una toma por escena; la Tarea 4 la completa).
- Produces: `planos.json` (`[{"id", "a", "b", "seg"}]`, en cuadros), `tomas.json` (`[{"id", "plano", "a", "b", "seg"}]`), `subtitulos.srt` y `voz/voz_v3_montada.mp3`. Mismos formatos que en la v1.

- [ ] **Paso 1: Escribir `comprobar.py`.** Lee las salidas y comprueba:
  - las escenas y las tomas son contiguas (`b == a` siguiente) y empiezan en 0;
  - ninguna toma dura menos de 15 cuadros;
  - el último cuadro es igual a `round((última palabra + COLA) * 30)`;
  - cada subtítulo tiene de 1 a 4 palabras;
  - la diferencia de palabras entre `palabras.json` y `v3.txt` es menor del 3 % (Review Focus 2);
  - cada punto de corte de `PAUSAS` cae dentro de un silencio de `ffmpeg -af silencedetect=noise=-40dB:d=0.25` sobre `voz_v3.mp3` (Review Focus 3).

  Imprime `OK` o el primer fallo.
- [ ] **Paso 2:** `python3 tilly/tiempos/comprobar.py`. Esperado: falla (las salidas siguen siendo de la v1).
- [ ] **Paso 3: Pasar `tiempos.py` a la v3.**
  - `monta_voz()` lee `voz_v3.mp3` y escribe `voz_v3_montada.mp3`.
  - `PLANOS` lleva una entrada por párrafo de `HISTORIA.md`, con ids `01_gancho`, `02_tilly`, `03_mar_raro`, `04_adultos`, `05_clase`, `06_padres`, `07_dilema`, `08_le_cree`, `09_vigilante`, `10_playa_vacia`, `11_ola`, `12_desde_arriba`, `13_indico`, `14_sin_muertes` y `15_sirenas`; el ancla es el par de primeras palabras de cada párrafo.
  - `PAUSAS`: 3 pausas dentro de silencios. 2,5 s antes de «Minutos después»; 3,5 s después de «planta baja», en «Desde arriba»; 1,0 s antes de «Esa mañana». Se toman los índices y los puntos de corte de `palabras.json`.
  - El docstring y los nombres de archivo dicen v3.
- [ ] **Paso 4:** `python3 tilly/tiempos/tiempos.py --voz && python3 tilly/tiempos/comprobar.py`. Esperado: `OK` y total entre 120 y 145 s.
- [ ] **Paso 5:** Commit `Tilly v3: tiempos, pausas y subtítulos` y push.
- [ ] **Paso 6 (A1):** Pedirle a Rafael que escuche `tilly/voz/voz_v3_montada.mp3`. No seguir sin su aprobación.

### Tarea 4: Guion cinematográfico v3

**Dueño:** Claude Code.

**Files:**
- Modify: `tilly/guion/tomas.json` (mismo formato: escenas con `n`, `titulo`, `lugar`, `intencion`, `luz`, `sonido` y `tomas` como `[id, inicio, tamaño, qué se ve, cámara]`; `inicio` es un índice de palabra o `[índice, segundos]` después de esa palabra)
- Modify: `tilly/guion/guion_md.py` (`VOZ` lee `v3.txt`; el párrafo de introducción dice «unos 2 minutos» y nombra las 3 pausas nuevas)
- Regenerate: `tilly/GUION_CINEMATOGRAFICO.md`, `tilly/tiempos/tomas.json`
- Modify: `tilly/STORYBOARD.md` (duración, conteo de tomas y escenarios: se agrega la recreación en blanco y negro)

- [ ] **Paso 1:** Escribir las 15 escenas con 60 a 75 tomas en total y estas reglas:
  - La toma 1A y la película de la clase (escena 5) comparten encuadre de espuma.
  - Escenas 11 y 12 (ola y balcón): como mucho 3 tomas cada una, ninguna de menos de 2 s.
  - Escena 13 (Índico): recreación 3D en blanco y negro con grano y rayas; costas, pueblos y agua, sin personas.
  - Escena 15: vuelve al salón y termina en la espuma de 1A.
  - Se reutilizan las mismas ids de tomas de prueba para Codex: `1C` (Tilly), `3B` (agua que sube) y `11B` (la ola).
- [ ] **Paso 2:** `python3 tilly/tiempos/tiempos.py && python3 tilly/tiempos/comprobar.py && python3 tilly/guion/guion_md.py`. Esperado: `OK` y el `.md` regenerado sin errores.
- [ ] **Paso 3:** `grep -c "^| [0-9]*[A-Z] |" tilly/GUION_CINEMATOGRAFICO.md`. Esperado: entre 60 y 75.
- [ ] **Paso 4:** Commit `Tilly v3: guion cinematográfico` y push. Publicar el `.md` en el documento de Claude «Tilly Smith: guion cinematográfico» para que Rafael lo lea y comente.
- [ ] **Paso 5 (A2):** Esperar la aprobación de Rafael. Sus comentarios se aplican en `tomas.json`, nunca en el `.md`.

### Tarea 5: Imágenes de las tomas en ElevenLabs

**Dueño:** Claude Code con ElevenLabs.

**Files:**
- Create: `tilly/elevenlabs/prompts.py` → escribe `tilly/elevenlabs/prompts.json` (`[{"id", "prompt"}]`)
- Create: `tilly/referencias/tilly_hoja.png`, `tilly/referencias/tomas/<id>.png`, `tilly/referencias/tomas/hoja.jpg`

**Interfaces:**
- Consumes: `guion/tomas.json` (Tarea 4), `guion/ficha_tilly.md`.
- Produces: una imagen 9:16 por toma, con nombre igual al id de la toma; Codex la usa como referencia en las Tareas 6 y 7.

- [ ] **Paso 1:** `prompts.py` arma el prompt en inglés de cada toma: tamaño + qué se ve + cámara + luz de la escena + el bloque de estilo de `elevenlabs/KIT_ELEVENLABS.md`, adaptado. Se cambia «flat 2D cutout figures» por «sculpted 3D stylized characters with ink outlines and three-band toon shading», y se agrega «black and white film grain» solo en las escenas 5 y 13. Comprobación: `python3 tilly/elevenlabs/prompts.py` imprime el número de prompts, igual al de tomas, y ninguno contiene «víctima», «body» ni «corpse».
- [ ] **Paso 2:** Hoja de Tilly: `creative_generate_image` con `gemini-3-pro-image`, 1 toma, prompt desde la ficha (frente, tres cuartos, perfil, seis expresiones, ropa de playa y de clase). Primero `estimate_only`; esperado alrededor de 1.200 créditos.
- [ ] **Paso 3 (A3):** Mostrarle la hoja a Rafael. Si la rechaza, una segunda generación solo con su visto bueno.
- [ ] **Paso 4:** `account_get_usage` y `estimate_only` del lote con `gemini-nano-banana-2.1` y la hoja como referencia (`creative_add_flow_asset_node` y `connect_from`). Si la estimación supera 15.000 créditos, o el saldo menos el lote queda por debajo de 20.000, parar y avisar.
- [ ] **Paso 5:** Generar una imagen por toma en un solo flujo, sin reintentos automáticos. Descargar a `referencias/tomas/<id>.png`.
- [ ] **Paso 6:** Hoja de contacto: `ffmpeg -pattern_type glob -i 'tilly/referencias/tomas/*.png' -vf "scale=180:320,tile=10x8" -frames:v 1 tilly/referencias/tomas/hoja.jpg`. Revisar que Tilly sea reconocible, que el coral solo esté en ella y que el agua nunca se retire (Review Focus 4). Anotar las tomas fallidas.
- [ ] **Paso 7:** Commit `Tilly v3: referencias de ElevenLabs` y push.
- [ ] **Paso 8 (A4):** Rafael aprueba la hoja de contacto. Las tomas fallidas no se regeneran sin su permiso; Codex puede guiarse por el guion en esas.

### Tarea 6: Hoja esculpida y 3 fijas (Codex)

**Dueño:** Codex, lanzado y revisado por Claude Code.

**Files (rama `codex/S6-tilly-fijas`):**
- Create: `tilly/blender/look_tilly.py` (parte de `look.py` de `claude/T7-render-final`)
- Create: `tilly/blender/personajes_tilly.py`, `tilly/blender/fijas.py`
- Create: `tilly/stills/S6/*.jpg`, `tilly/stills/S6.jpg`

- [ ] **Paso 1: Prueba corta del sandbox (Review Focus 5).** En segundo plano: `codex exec -C /Users/RAFA/video-making -s workspace-write "Renderiza un cubo a 540x960 con /Applications/Blender.app/Contents/MacOS/Blender -b --python-expr y guárdalo en tilly/stills/prueba.jpg. No hagas commit."`. Esperado: el archivo existe. Si falla dos veces, avisar a Rafael con el error. No usar `danger-full-access` sin su permiso.
- [ ] **Paso 2: Encargo.** `git checkout -b codex/S6-tilly-fijas` desde `claude/project-thread-gozz08`. Luego `codex exec -C /Users/RAFA/video-making -s workspace-write -o /private/tmp/claude-502/s/343214267117/scratchpad/codex_S6.txt "<encargo>"`, en segundo plano. El encargo dice: lee solo `AGENTS.md`, `tilly/LOOK.md`, `tilly/STORYBOARD.md`, `tilly/guion/ficha_tilly.md`, `tilly/referencias/tilly_hoja.png` y las imágenes 1C, 3B y 11B; entrega la hoja de Tilly esculpida con esqueleto y seis expresiones (frente, tres cuartos y perfil) y las fijas 1C, 3B y 11B a 540x960 con las 12 técnicas, más el tiempo por cuadro de cada una en `tilly/stills/S6/costos.md`; commit en esta rama; no animes ni hagas push.
- [ ] **Paso 3:** Al terminar, leer solo la cola de `codex_S6.txt` (`tail -20`) y `git log --oneline -5`.
- [ ] **Paso 4: QA.** Mirar `tilly/stills/S6.jpg` y comprobar:
  - las 12 técnicas de `LOOK.md` se ven;
  - la línea y las bandas de tono siguen legibles a 360 px;
  - el coral solo aparece en Tilly;
  - el tiempo por cuadro es razonable para unos 3.600 cuadros.

  Responder en `MENSAJES.md` con fallos numerados o «sin fallos». Si hay fallos, una segunda ejecución con `codex exec resume --last` y esa lista.
- [ ] **Paso 5:** Push de la rama y TABLERO en «en revisión».
- [ ] **Paso 6 (A5):** Rafael aprueba la hoja y las fijas.

### Tarea 7: Fijas de las demás tomas (Codex)

**Dueño:** Codex, lanzado y revisado por Claude Code. Misma forma que la Tarea 6, en la rama `codex/S7-tilly-fijas`.

- [ ] **Paso 1:** Encargo por escenarios, en este orden: orilla, playa y hotel, salón, Índico en blanco y negro. Cada escenario se construye una vez; una fija por toma, con su imagen de referencia de la Tarea 5. Cada escenario va en un commit propio y en una ejecución de `codex exec` propia, para revisar entre medias.
- [ ] **Paso 2:** QA por escenario como en la Tarea 6, paso 4, más la continuidad entre tomas vecinas: posición del sol, ropa y la concha en la mano derecha.
- [ ] **Paso 3 (A6):** Rafael aprueba la hoja de todas las fijas.

### Tarea 8: Animación (Codex)

**Dueño:** Codex, lanzado y revisado por Claude Code. Rama `codex/S8-tilly-animacion`.

- [ ] **Paso 1:** Encargo: animar por escenario con los cuadros de `tilly/tiempos/tomas.json`, previa a 540x960 con pocas muestras y un MP4 por escena en `tilly/previas/`.
- [ ] **Paso 2:** QA cuadro por cuadro sobre la previa: que no parpadee la línea, contactos de pies, labios sin sincronía (no hay diálogo en pantalla) y que el corte caiga 3 cuadros antes de cada frase.
- [ ] **Paso 3 (A7):** Rafael aprueba la previa.

### Tarea 9: Textos en pantalla y escena del Índico

**Dueño:** Claude Code. Puede correr en paralelo desde A2.

**Files:**
- Create: `tilly/textos/textos.json` (`[{"toma", "texto", "a", "b"}]` en cuadros)
- Create: `tilly/textos/textos.py` → PNG transparentes 1080 × 1920

- [ ] **Paso 1:** Textos: «26 de diciembre de 2004» en la escena 2 y «Más de 220 000 muertos · océano Índico» en la escena 13. Montserrat Black, 76 px, contorno de tinta de 8 px, relleno marfil y una palabra en ámbar, al 70 % de la altura y fuera del 18 % inferior y del 14 % derecho (`identidad.json`).
- [ ] **Paso 2:** Comprobación: `textos.py` hace `assert` de que cada texto cae dentro de su toma y de que ninguno se cruza con un subtítulo de `subtitulos.srt`.
- [ ] **Paso 3:** Commit y push.

### Tarea 10: Música, efectos, mezcla y montaje

**Dueño:** Claude Code.

**Files:**
- Create: `tilly/audio/` (música y efectos de ElevenLabs, con `estimate_only` antes de cada uno)
- Create: `tilly/montaje.py`

- [ ] **Paso 1:** Efectos por escena según el campo `sonido` de `tomas.json`: burbujeo, olas, bar, proyector, radio y ola. Música: cuerdas pulsadas en la playa, piano en la clase y silencio en «Desde arriba».
- [ ] **Paso 2:** `montaje.py` une las previas, la voz montada, los efectos, la música, los textos y los subtítulos. La voz va a −14 LUFS integrados y la música unos 6 dB por debajo.
- [ ] **Paso 3:** Comprobación: `ffmpeg -i tilly/Tilly_v3.mp4 -af loudnorm=print_format=summary -f null - 2>&1 | tail -12` da entre −15 y −13 LUFS. `ffprobe` da 1080 × 1920 a 30 fps y la misma duración que el último cuadro de `planos.json`.
- [ ] **Paso 4 (A8):** Rafael aprueba el corte.

### Tarea 11: Render final

**Dueño:** Rafael, en su PC, una sola vez.

- [ ] **Paso 1:** Claude Code deja en `tilly/RENDER_FINAL.md` los comandos exactos de Blender por escena y el de `montaje.py`.
- [ ] **Paso 2:** Rafael renderiza; Claude Code monta y hace el QA cuadro por cuadro del MP4 final.
