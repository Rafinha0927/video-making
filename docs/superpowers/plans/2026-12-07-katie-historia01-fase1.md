# Katie · Historia 01, fase 1 (cimientos y escena 1): plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Objetivo:** construir la base reutilizable y producir la escena 1 ("La carrera", planos 1–6, 0,0–5,8 s) del guion 01 v2.1 hasta que Rafael apruebe su hoja de imágenes fijas y su vista previa animada.

**Arquitectura:**
- Claude Code convierte el guion JSON en `planos.json` (con hash por plano), genera las voces por MCP, calcula las bocas y monta hojas y vistas previas con FFmpeg.
- Codex construye la librería de Blender (`katie/blender/lib/`) y un script corto por plano, que se ejecuta con un único lanzador.
- Todo se coordina por git y `coordinacion/TABLERO.md`. Claude Code le pasa cada tarea a Codex con `codex exec` en la copia del repo de Codex.

**Tecnología:**
- Blender 5.3 (`/Applications/Blender.app/Contents/MacOS/Blender`, en adelante `$BLENDER`).
- Python 3 con un entorno local `.venv` (Pillow y pytest).
- FFmpeg y ffprobe (Homebrew).
- MCP de ElevenLabs (plugin `elevenlabs`).

**Diseño:** `docs/superpowers/specs/2026-12-07-katie-produccion-automatica-design.md`, con las normas de `katie/identidad/identidad.json`, `katie/biblia/KATIE.md` y `katie/animacion/GUIA.md`.

## Restricciones globales
- Formato: vertical 1080 × 1920 a 30 fps.
  - Imágenes fijas: 540 × 960 y 32 muestras.
  - Vista previa: 540 × 960 a 30 fps.
  - El render final no entra en esta fase.
- Cuadros de un plano = `round(segundos × 30)`. La escena 1 son 6 planos con 54, 24, 30, 30, 30 y 24 cuadros (192 en total, 6,4 s). E1-P1 lleva un corte interno (POV frontal 0–1,2 s y exterior 1,2–1,8 s): en el montaje se trata como dos tomas (decisión de Rafael, 2026-12-08).
- Colores, medidas, caras, cámara y subtítulos: **solo** de `katie/identidad/identidad.json`. No se inventan valores.
- Katie: ámbar `#F5A400` en alguna prenda; ningún otro personaje lo lleva en el mismo plano. Coleta alta de bloques castaño oscuro, café para llevar, adulta (unos 25 años).
- Bloques rígidos: nada se deforma; todo el movimiento sale de girar pivotes y cambiar la cara.
- El conductor nunca muestra la cara.
- No se lanzan renders pesados mientras corra el render de Armero en `/Users/RAFA/armero-render`. Las imágenes fijas de 540 × 960 sí se pueden hacer.
- No se gasta ningún crédito de ElevenLabs sin aprobación de Rafael. Cada llamada va con `estimate_only` primero y `generations_count: 1`.
- Los IDs de plano son `E<escena>-P<n>`, con `n` contado desde 1 dentro de cada escena. Los IDs de línea de diálogo son `<id_plano>-L<k>`.
- Ramas: `claude/K<n>-<nombre>` y `codex/K<n>-<nombre>`. Codex nunca llama a ElevenLabs.

## Puntos de revisión
1. **Cambiar el texto de un plano ya aprobado** marca como pendiente **solo ese plano**. El resto de la escena sigue aprobado. Se prueba en la tarea 1.
2. **Una celda con varios textos o con una acotación** (`Texto: «A», «B»` o `KATIE (lento): «…»`): los textos en pantalla no generan voz y la acotación no forma parte del nombre del personaje. Se prueba en la tarea 1.
3. **Una línea con insultos tapados** (`[PIII]`): el texto que va a la voz no lleva la marca, y se guardan las posiciones para insertar el pitido. Se prueba en la tarea 1.
4. **Una voz más larga que su plano** (planos de 0,8 s): el audio sigue sonando sobre los cortes siguientes y no se recorta. Se prueba en la tarea 8.
5. **Una línea dicha en voz baja:** la boca se abre igual, porque el umbral es relativo al pico de esa línea y no absoluto. Se prueba en la tarea 2.

---

### Tarea 1 (Claude Code · K1): del guion a `planos.json`

**Archivos:**
- Crear: `katie/pipeline/planos.py`, `katie/pipeline/test_planos.py`, `katie/episodios/01_bus/planos.json`, `katie/episodios/01_bus/estado.json`
- Modificar: `.gitignore` (agregar `.venv/`), `coordinacion/TABLERO.md` (sección "Katie" con K0–K14)

**Interfaces que produce:**
- `cargar(ruta_guion_json: str) -> list[dict]`. Cada plano lleva:
  - `id`, `escena`, `nombre_escena`, `n_global`,
  - `t0`, `t1` (segundos) y `cuadros` (int),
  - `tipo`, `pov` (bool), `accion`, `sonido`,
  - `lineas`: lista de `{"id","personaje","acotacion","texto_voz","pitidos":[[ini,fin],...]}`,
  - `textos_pantalla` (list[str]) y `hash` (sha256 de la fila original).
- `actualizar(ruta_guion_json: str, ruta_planos: str) -> dict`: escribe `planos.json` y devuelve `{"nuevos":[ids],"cambiados":[ids],"borrados":[ids]}`.
- `validar(planos: list[dict]) -> list[str]`: devuelve avisos y no detiene nada. Reglas:
  - un plano de menos de 0,6 s o de más de 1,8 s, salvo la cámara lenta o la moraleja (hasta 3 s),
  - más de un POV de cada 7,
  - más de una cámara lenta,
  - dos planos generales seguidos.
- `estado.json`: `{"episodio":"01_bus","escenas":{"1":{"estado":"pendiente","planos_aprobados":[]},...},"creditos":{"presupuesto":null,"gastado":0}}`. Estados posibles: `pendiente`, `fijas_aprobadas`, `previa_aprobada`.

- [ ] **Paso 1: crear el entorno**
  - Ejecutar: `python3 -m venv .venv && .venv/bin/pip install pillow pytest`.
  - Se da por bueno si `.venv/bin/python -c "import PIL, pytest"` termina sin error.
- [ ] **Paso 2: escribir las pruebas (que deben fallar)** en `katie/pipeline/test_planos.py`:
```python
G = "katie/guiones/01_bus_planos.json"
def test_ids_tiempos_y_cuadros():
    p = cargar(G)
    assert len(p) == 60 and p[0]["id"] == "E1-P1" and p[5]["id"] == "E1-P6" and p[6]["id"] == "E2-P1"
    assert [x["cuadros"] for x in p[:6]] == [36, 24, 30, 30, 30, 24]
    assert p[5]["t1"] == 6.4 and sum(x["pov"] for x in p) == 9
def test_texto_en_pantalla_no_es_voz():
    p = cargar(G)
    assert p[0]["lineas"] == [] and p[0]["textos_pantalla"] == ["POV: eres el conductor y Katie quiere bajarse"]
def test_acotacion_y_pitidos(tmp_path):
    g = guion_minimo(tmp_path, [[1.0, "Primer plano, Katie", "a", "KATIE (lento): «¡Usted es un [PIII]!»", "—"]])
    l = cargar(g)[0]["lineas"][0]
    assert (l["personaje"], l["acotacion"], l["id"]) == ("KATIE", "lento", "E1-P1-L1")
    assert "[PIII]" not in l["texto_voz"] and len(l["pitidos"]) == 1
def test_varios_textos_en_una_celda(tmp_path):
    g = guion_minimo(tmp_path, [[1.0, "Detalle", "a", "Texto: «qué grosera», «cancelada»", "—"]])
    assert cargar(g)[0]["textos_pantalla"] == ["qué grosera", "cancelada"]
def test_solo_cambia_el_plano_editado(tmp_path):
    out = tmp_path / "planos.json"; actualizar(G, out)
    g2 = copia_con_cambio(tmp_path, G, escena=0, plano=2, accion="Katie aparece en el espejo, furiosa.")
    assert actualizar(g2, out) == {"nuevos": [], "cambiados": ["E1-P3"], "borrados": []}
def test_validar_guion_real_sin_avisos_de_pov():
    assert not [a for a in validar(cargar(G)) if "POV" in a]
```
  `guion_minimo` y `copia_con_cambio` son funciones auxiliares de la prueba que escriben un JSON temporal con el formato de `01_bus_planos.json`.
- [ ] **Paso 3: comprobar que fallan.** Ejecutar `.venv/bin/pytest katie/pipeline/test_planos.py -q`. Deben fallar con `ImportError`.
- [ ] **Paso 4: implementar `cargar`, `actualizar` y `validar`** en `katie/pipeline/planos.py`.
  - Los diálogos se leen con la expresión `^([^:(]+?)(?: \(([^)]*)\))?: (.*)$` y luego cada `«…»`.
  - `Texto` genera textos en pantalla; cualquier otro nombre genera una línea de diálogo.
  - El hash se calcula sobre `json.dumps(fila, ensure_ascii=False)`.
  - Uso por consola: `python katie/pipeline/planos.py <guion.json> <planos.json>` imprime el resultado de `actualizar` y los avisos.
- [ ] **Paso 5: comprobar que pasan.** Ejecutar `.venv/bin/pytest katie/pipeline/test_planos.py -q`; todas deben pasar. Después, `.venv/bin/python katie/pipeline/planos.py katie/guiones/01_bus_planos.json katie/episodios/01_bus/planos.json` debe reportar 60 planos nuevos.
- [ ] **Paso 6: escribir el estado y el tablero**
  - Crear `estado.json` con las 11 escenas en estado `pendiente`.
  - En `TABLERO.md`, agregar la sección "Katie":
    - K0, librería (Codex),
    - K1, guion a planos (Claude Code),
    - K2, reparto de voces (Claude Code),
    - K3–K13, escenas 1 a 11,
    - K14, montaje final.
- [ ] **Paso 7: commit** con el mensaje `Katie K1: del guion JSON a planos.json con hash por plano`.

### Tarea 2 (Claude Code · K2a): bocas a partir del volumen de la voz

**Archivos:** crear `katie/pipeline/bocas.py` y `katie/pipeline/test_bocas.py`

**Interfaces que produce:** `calcular(ruta_audio: str, fps: int = 30, paso: int = 3, umbral_db: float = -18.0) -> list[int]`.
- Devuelve un valor por cuadro: 1 es boca abierta y 0 es cerrada.
- Cada valor se mantiene durante `paso` cuadros.
- El umbral es relativo al pico RMS de ese archivo.
- El audio se decodifica con `ffmpeg -f s16le -ac 1 -ar 48000` y se procesa con `array`, sin numpy.

- [ ] **Paso 1: escribir las pruebas (que deben fallar).** Los audios se generan con ffmpeg en `tmp_path`:
```python
def test_silencio_cierra_y_voz_abre(tmp_path):
    a = tono_con_silencio(tmp_path, voz_s=0.5, silencio_s=0.5, db=-6)   # 30 cuadros
    b = calcular(a); assert len(b) == 30 and all(b[:12]) and not any(b[18:])
def test_voz_baja_tambien_abre(tmp_path):
    assert any(calcular(tono_con_silencio(tmp_path, voz_s=0.5, silencio_s=0.5, db=-40)))
def test_bloques_de_paso(tmp_path):
    b = calcular(tono_con_silencio(tmp_path, 0.5, 0.5, -6)); assert all(b[i] == b[i - i % 3] for i in range(len(b)))
```
- [ ] **Paso 2:** ejecutar `.venv/bin/pytest katie/pipeline/test_bocas.py -q`. Deben fallar.
- [ ] **Paso 3:** implementar `calcular`. Uso por consola: `python katie/pipeline/bocas.py <voz.mp3> <salida.json>`.
- [ ] **Paso 4:** ejecutar la misma prueba. Deben pasar.
- [ ] **Paso 5: commit** con el mensaje `Katie K2a: bocas por volumen relativo`.

### Tarea 3 (Codex · K0a): banco de caras

**Archivos:**
- Crear: `katie/caras/dibujar.py`, `katie/caras/test_caras.py` y los PNG en `katie/caras/png/katie/<emocion>_<a|c>.png`.
- Para el conductor no hacen falta caras.

**Interfaces que produce:**
- `dibujar(personaje: str, emocion: str, boca_abierta: bool, ruta: str) -> None`.
- Archivos de 1024 × 1024 RGBA con fondo transparente, con trazo, ojos y bocas según `identidad.json` → `caras`.
- Emociones: `neutra, feliz, apurada, asustada, furiosa, gritando, aturdida, ojo_temblando`.
- Uso por consola: `.venv/bin/python katie/caras/dibujar.py katie` genera las 16.

- [ ] **Paso 1: escribir la prueba (que debe fallar):**
```python
def test_banco_katie_completo():
    for e in EMOCIONES:
        for b in "ac":
            im = Image.open(f"katie/caras/png/katie/{e}_{b}.png")
            assert im.size == (1024, 1024) and im.mode == "RGBA" and im.getpixel((0, 0))[3] == 0
def test_boca_abierta_distinta_de_cerrada():
    assert Image.open(".../neutra_a.png").tobytes() != Image.open(".../neutra_c.png").tobytes()
```
- [ ] **Paso 2:** ejecutar `.venv/bin/pytest katie/caras -q`. Debe fallar.
- [ ] **Paso 3:** implementar `dibujar` partiendo de `dibujar_cara` de `katie/blender/prueba_bloques.py` y generar los 16 PNG.
- [ ] **Paso 4:** ejecutar la misma prueba. Debe pasar. Además, entregar la hoja `katie/caras/hoja_katie.jpg` con las 16 caras, hecha con `.venv/bin/python sheet.py`.
- [ ] **Paso 5: commit** con el mensaje `Katie K0a: banco de 8 caras de Katie con boca abierta y cerrada`.

### Tarea 4 (Codex · K0b): personajes desde una ficha JSON

**Archivos:**
- Crear: `katie/personajes/katie.json`, `katie/personajes/conductor.json`, `katie/blender/lib/__init__.py`, `katie/blender/lib/personaje.py`, `katie/blender/tests/test_lib.py`, `katie/blender/tests/correr.py`
- `correr.py` ejecuta con `unittest` todas las pruebas de `katie/blender/tests/` y sale con `sys.exit(1)` si alguna falla.

**Interfaces que produce:**
- `crear_personaje(ficha: dict, nombre: str) -> bpy.types.Object`.
  - Devuelve el vacío raíz `"<nombre>.raiz"`.
  - Sus hijos son los pivotes `.cadera_L`, `.cadera_R`, `.hombro_L`, `.hombro_R` y `.cuello`.
  - La cara es un plano `.cara` hijo del cuello, con un material de imagen.
- Ficha: `{"proporciones": "adulto", "colores": {...}, "pelo": "coleta", "accesorios": ["cafe", "bolso"], "ropa": {...}}`.
  - Las medidas salen de `identidad.json` → `personajes.proporciones_adulto`.
- El conductor usa la misma ficha con `"sin_cara": true`, gafas oscuras y ropa de conductor.

- [ ] **Paso 1: escribir la prueba (que debe fallar):**
```python
class T(unittest.TestCase):
    def test_pivotes(self):
        r = crear_personaje(cargar_ficha("katie"), "katie")
        for p in ("cadera_L", "cadera_R", "hombro_L", "hombro_R", "cuello"): self.assertIn(f"katie.{p}", bpy.data.objects)
    def test_cadera_mueve_pierna(self):
        crear_personaje(cargar_ficha("katie"), "katie"); c = bpy.data.objects["katie.cadera_L"]
        z0 = pie_L_world_z(); c.rotation_euler.x = math.radians(45); bpy.context.view_layer.update(); self.assertGreater(pie_L_world_z(), z0)
    def test_ambar_solo_en_katie(self):
        crear_personaje(cargar_ficha("conductor"), "conductor"); self.assertFalse(usa_color("conductor", "#F5A400"))
```
- [ ] **Paso 2:** ejecutar `$BLENDER -b --factory-startup -P katie/blender/tests/correr.py`. Debe salir con código 1.
- [ ] **Paso 3:** implementar `crear_personaje` partiendo de `bloque()`, `pivote()` y `personaje()` de `prueba_bloques.py`, y agregar las caderas.
- [ ] **Paso 4:** ejecutar el mismo comando. Debe salir con código 0.
- [ ] **Paso 5: commit** con el mensaje `Katie K0b: personajes de bloques desde ficha, con caderas`.

### Tarea 5 (Codex · K0c): movimientos, caras en el tiempo, cámara, render y lanzador

**Archivos:**
- Crear: `katie/blender/lib/movimientos.py`, `caras.py`, `camara.py`, `render.py`, `katie/blender/correr_plano.py`
- Modificar: `katie/blender/tests/test_lib.py`

**Interfaces que produce:**
- `correr(raiz, f0: int, f1: int, desde: tuple, hasta: tuple)`: piernas ±55°, brazos ±70°, inclinación de 12° y ciclos de 10 cuadros.
- `caminar(...)`: igual que `correr`, con ±30° y ciclos de 16 cuadros.
- `golpe_palma(raiz, lado: str, f0: int, golpes: int = 3)`.
- `parpadeo(raiz, f0: int, f1: int)`: cada 2–4 s, 3 cuadros.
- `poner_cara(raiz, emocion: str, frame: int)`.
- `aplicar_bocas(raiz, emocion: str, bocas: list[int], frame_inicio: int)`: cambia entre `_a` y `_c` cuadro a cuadro.
- `camara(tipo: str, objetivo, distancia: float | None = None) -> bpy.types.Object`, con `tipo` entre `primer_plano`, `medio`, `general`, `detalle`, `pov` y `lateral`. Los encuadres salen de `identidad.json` → `camara.planos`.
- `render(modo: str, salida: str, frame: int | None = None)`:
  - `fija`: un PNG de 540 × 960 con 32 muestras, del cuadro central si `frame` es `None`,
  - `previa`: una secuencia de PNG de 540 × 960 a 30 fps,
  - `final`: queda reservado para otra fase.
- Lanzador: `$BLENDER -b -P katie/blender/correr_plano.py -- <dir_episodio> <id_plano> <fija|previa>`.
  - Lee `planos.json` y, si existe, `bocas/<id_linea>.json`.
  - Importa `<dir_episodio>/planos/<id_plano>.py` y llama a su `construir(ctx)`.
  - `ctx` tiene `plano` (dict), `fps`, `cuadros` y `bocas` (dict con el ID de línea → list[int]).
  - Escribe en `<dir_episodio>/render/<modo>/<id_plano>/`.

- [ ] **Paso 1: escribir las pruebas (que deben fallar):**
```python
    def test_correr_cambia_posicion_y_piernas(self):  # en f1 la raíz llegó a 'hasta' y la cadera tiene claves
    def test_bocas_cambian_textura(self):  # aplicar_bocas([1,1,1,0,0,0]) → imagen *_a en el cuadro 1 y *_c en el cuadro 4
    def test_render_fija_tamano(self):  # render("fija", tmp) crea un PNG de 540×960
```
- [ ] **Paso 2:** ejecutar `$BLENDER -b --factory-startup -P katie/blender/tests/correr.py`. Debe salir con código 1.
- [ ] **Paso 3:** implementar. Los valores de cada movimiento salen de la tabla 3 de `katie/animacion/GUIA.md`.
- [ ] **Paso 4:** ejecutar el mismo comando. Debe salir con código 0.
- [ ] **Paso 5: commit** con el mensaje `Katie K0c: movimientos, caras en el tiempo, cámara, render y lanzador`.

### Tarea 6 (Codex · K0d): escenarios de la escena 1

**Archivos:** crear `katie/blender/lib/escenarios/calle.py` y `katie/blender/lib/escenarios/bus.py`

**Interfaces que produce:**
- `calle(charco: bool = False) -> dict`: acera, calle y fachadas. Devuelve los puntos `"inicio_carrera"`, `"puerta_bus"` y `"charco"`.
- `bus_exterior() -> dict`: un bus de bloques con puerta abatible animable (`abrir_puerta(f0, f1)`) y espejo lateral con material reflectante. Devuelve `"puerta"`, `"espejo"` y `"cabina"`.
- `cabina() -> dict`: volante, palanca (`mover_palanca(f0, f1)`), tablero y acelerador. Las manos y los pies son los del personaje `conductor`.
- La luz y el cielo siguen `identidad.json` → `escenarios.luz`.

- [ ] **Paso 1:** agregar una prueba en `test_lib.py` que arme `calle` + `bus_exterior` + `cabina` y compruebe que los puntos existen y que `abrir_puerta` deja claves.
- [ ] **Paso 2:** ejecutar el runner de pruebas. Debe salir con código 1.
- [ ] **Paso 3:** implementar.
- [ ] **Paso 4:** ejecutar el runner de pruebas. Debe salir con código 0.
- [ ] **Paso 5: commit** con el mensaje `Katie K0d: calle y bus para la escena 1`.

### Tarea 7 (Codex arma los planos, Claude Code arma la hoja · K3a): fijas de la escena 1 → **revisión 1 de Rafael**

**Archivos:** crear `katie/episodios/01_bus/planos/E1-P1.py` … `E1-P6.py`, cada uno con `def construir(ctx) -> None`.

| ID | Plano | Lo que tiene que construir |
|---|---|---|
| E1-P1 | General, calle | Katie corre tras el bus con el café y el bolso; texto en pantalla, que lo pone Claude Code en el montaje y no Blender |
| E1-P2 | Detalle, tacones | Pies saltando el charco |
| E1-P3 | POV, espejo lateral | Katie en el espejo, acercándose (POV desde la cabina) |
| E1-P4 | Primer plano, Katie | Cara `apurada`, jadeando |
| E1-P5 | Detalle, puerta | Palma golpeando el vidrio (`golpe_palma`) |
| E1-P6 | Detalle, palanca | La mano del conductor abre la puerta sin ganas (`mover_palanca`) |

- [ ] **Paso 1 (Codex):** escribir los 6 scripts usando solo la librería. Si algo se repite en 3 o más planos, se lleva a la librería.
- [ ] **Paso 2 (Codex):** renderizar cada plano con `$BLENDER -b -P katie/blender/correr_plano.py -- katie/episodios/01_bus E1-P<n> fija`, para n de 1 a 6. Deben salir 6 PNG de 540 × 960.
- [ ] **Paso 3 (Claude Code):** pasar los PNG a JPG en `katie/episodios/01_bus/fijas/escena_1/` y armar la hoja con `.venv/bin/python sheet.py katie/episodios/01_bus/fijas/escena_1 katie/episodios/01_bus/fijas/escena_1.jpg`.
- [ ] **Paso 4 (Claude Code):** revisar contra la identidad antes de enseñarla:
  - el ámbar está solo en Katie,
  - no se ve la cara del conductor,
  - Katie se lee adulta,
  - el encuadre coincide con el tipo de plano.

  Los fallos se devuelven numerados a Codex, con un máximo de 2 rondas.
- [ ] **Paso 5: revisión 1.** Mostrarle la hoja a Rafael. Si la aprueba, `estado.json` → escena 1 = `fijas_aprobadas`. Si pide cambios, se anotan por ID de plano y se vuelve al paso 1 solo con esos planos.
- [ ] **Paso 6: commit** con el mensaje `Katie K3a: fijas de la escena 1 (aprobadas)`.

### Tarea 8 (Claude Code · K2b + K3b): voz de Katie, voces de la escena 1 y vista previa → **revisión 2 de Rafael**

**Archivos:** crear `katie/pipeline/previa.py`, `katie/pipeline/test_previa.py`, `katie/episodios/01_bus/voces/<id_linea>.mp3` con su `.json` y `katie/episodios/01_bus/bocas/<id_linea>.json`

**Interfaces que produce:**
- `montar(dir_episodio: str, escena: int, salida_mp4: str) -> float`.
  - Concatena las secuencias de `render/previa/<id>/` en el orden de `planos.json`.
  - Coloca cada voz en el `t0` de su plano, **sin recortarla al final del plano**.
  - Quema los subtítulos palabra por palabra según `identidad.json` → `subtitulos`, y los textos en pantalla.
  - Devuelve la duración en segundos.
  - En esta fase la vista previa lleva **solo voces**, sin efectos ni música, para no gastar créditos. Los efectos de sonido llegan en la fase 2, con su presupuesto aprobado.

- [ ] **Paso 1: aprobación de gasto.**
  - Pedirle a Rafael que apruebe las 3 pruebas de voz de Katie (unos 300 créditos) y las 2 líneas de la escena 1.
  - Las candidatas salen de `creative_list_voices` con `languages ["es"]` y `gender "female"`.
  - Las 3 pruebas dicen la misma frase, «¡Espere, espere!».
- [ ] **Paso 2: elección de voz.** Rafael elige la voz. Su `voice_id` se anota en `katie/identidad/identidad.json` → `sonido.voces.katie`.
- [ ] **Paso 3: generar las voces.**
  - Una llamada por línea (`E1-P3-L1` y `E1-P4-L1`), con descarga y `.json` de procedencia según `pipeline/README.md`.
  - Luego, `.venv/bin/python katie/pipeline/bocas.py` para cada línea.
- [ ] **Paso 4: escribir las pruebas (que deben fallar):**
```python
def test_duracion_escena_1(): assert abs(montar(EP, 1, out) - 6.4) < 0.04
def test_voz_larga_no_se_recorta(tmp_path):  # una voz de 1,5 s en un plano de 0,8 s sigue sonando en el plano siguiente
    assert rms_entre(out, 0.9, 1.4) > -40
```
- [ ] **Paso 5:** implementar `montar` con ffmpeg (filtros `concat`, `adelay`, `amix` y `drawtext` o `subtitles`). Ejecutar `.venv/bin/pytest katie/pipeline/test_previa.py -q`; deben pasar.
- [ ] **Paso 6 (Codex):** renderizar los 6 planos en modo `previa` con las bocas ya disponibles.
- [ ] **Paso 7 (Claude Code):**
  - Montar `katie/episodios/01_bus/previas/escena_1.mp4`.
  - Comprobar con ffprobe que dura 5,8 s, es de 540 × 960 y va a 30 fps.
  - Revisarla cuadro a cuadro en 6 cuadros, uno por plano.
- [ ] **Paso 8: revisión 2.** Mostrarle la vista previa a Rafael. Si la aprueba, `estado.json` → escena 1 = `previa_aprobada`, se anotan los créditos gastados y se marca K3 como hecha.
- [ ] **Paso 9: commit** con el mensaje `Katie K3b: vista previa de la escena 1 (aprobada)`.

---

**Siguiente plan (fase 2):** escenas 2–11 con el mismo ciclo de las tareas 7 y 8, más los escenarios, personajes y movimientos que cada escena agregue, y el montaje final (K14). Se escribe cuando la escena 1 esté aprobada, con lo aprendido.
