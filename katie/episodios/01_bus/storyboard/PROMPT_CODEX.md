# Prompt para Codex · Rehacer los planos de "Katie en el bus" según el storyboard

> Rafael aprobó el storyboard. Copia y pega desde la línea de abajo en Codex.

---

Hola Codex. Rafael aprobó un storyboard de imágenes fijas para el episodio 01 de Katie ("Katie en el bus"). Tu tarea es **reajustar en Blender los planos E2 a E11** para que se vean como ese storyboard: los mismos encuadres, colores, gestos y detalles de los personajes. No hay que calcar las imágenes: constrúyelas a tu manera con nuestros bloques, como si el storyboard fuera el dibujo del director y tú el animador 3D.

## 0. Antes de empezar
1. Guarda lo que tienes sin commit en `codex/K4-fijas` (solo cosas de `katie/`; deja fuera el mp4 de Armero y `content-factory/`). Haz commit en esa rama.
2. Trae la rama de Claude: `git fetch origin claude/katie-guion-v4 && git merge origin/claude/katie-guion-v4`. Trae el storyboard, `planos.json` con las duraciones nuevas (77,4 s) y las voces cortadas.
3. Mira si existe `katie/episodios/01_bus/storyboard/img/` con 54 PNG (`E2-P1.png` … `E11-P1.png`). Si no está, ejecuta `bash katie/episodios/01_bus/storyboard/bajar_storyboard.sh`. Si falla por red o porque los enlaces caducaron, detente y pídele a Rafael que las baje del flow de ElevenLabs.
4. Lee, en este orden: `katie/identidad/identidad.json`, `katie/biblia/KATIE.md`, `katie/animacion/GUIA.md`, `katie/episodios/01_bus/storyboard/README.md` y `coordinacion/AHORRO_CREDITOS.md`.

## 1. Cómo usar cada imagen
Para cada plano, **abre su PNG y míralo antes de tocar el script** `katie/episodios/01_bus/planos/<plano>.py`. Iguala estas cinco cosas:
- **Encuadre:** tipo de plano (detalle, primer plano, medio o general), lente (el prompt la nombra: 24, 28, 35, 50, 55, 70 u 85 mm), altura y ángulo de cámara, y lado del cuadro donde está cada personaje.
- **Gesto:** la pose del cuerpo y la emoción de la cara. Es lo más importante: el chiste se lee en el gesto.
- **Utilería:** café, bolso, teléfonos, tablero del supervisor, medalla, mochila roja y lo que aparezca en la imagen.
- **Luz y color:** el tono general del plano (ver sección 3).
- **Textos en pantalla:** los mismos textos en español y bien escritos (por ejemplo "EN VIVO", "Esposa", "Campeón", "PUNTUALIDAD", "ÚLTIMA HORA", "PASAJERA AGRESIVA", "EMPLEADO DEL MES", "98.000"). Nunca los pongas en espejo: el bug del texto "Esposa" invertido sigue abierto.

Si la imagen contradice `identidad.json`, **manda la identidad**. Por ejemplo: personajes originales, nada que se parezca a Roblox ni a otro juego, sin marcas reales, el ámbar #F5A400 solo para Katie y zonas seguras libres (18 % abajo y 14 % a la derecha). Algunas imágenes traen detalles inventados que no deben pasar al video: nombres de ciudades en los chats, letreros de fondo o logos. Ignóralos. En concreto: "CITY TRANSIT" y el letrero en inglés de E10-P4, "SCHOOL" en E10-P7 y el letrero azul del bus en E2-P2 pasan a español o se quitan ("OFICINA" sí se queda). En E10-P3 los emojis de risa van como stickers 2D planos encima del plano, no como objetos 3D.

No uses las imágenes del storyboard como textura, fondo ni plano final. Son referencia. Las pantallas de los teléfonos (live, llamada o noticia) sí se hacen como textura, pero diseñada por ti y con la misma información.

## 2. Personajes (lo que fija el storyboard)
Haz que estos rasgos sean idénticos en **todos** los planos. Hoy cambian de un plano a otro.
- **Katie:** pelo castaño oscuro largo, siempre en **coleta alta** (nunca moño), con mechones a los lados de la cara. Blusa crema de manga larga, cinturón o franja ámbar #F5A400, jean azul y bolso azul cruzado con correa diagonal. En las escenas 2 a 7 lleva un café para llevar en la mano.
- **Conductor:** gorra azul marino con placa dorada, gafas de sol negras, chaqueta azul marino, camisa celeste y corbata oscura. Sonrisa enorme y orgullosa. Las manos casi siempre en el volante.
- **Supervisor:** traje gris, gafas finas, tablero con lapicero y gafete "SUPERVISOR". Calmado, satisfecho y anotando.
- **Niño:** de tamaño niño (identidad: torso y piernas al 70 %), mochila roja, tranquilo.
- **Extras:** colores apagados y fríos. Ninguno lleva ámbar.

**Caras 2D:** el storyboard tiene expresiones más marcadas que las nuestras. Crea o ajusta los PNG de cara para tener al menos:
- Katie:
  - `feliz` (sonrisa cansada),
  - `asustada`,
  - `incredula` (ojos de lado y boca recta),
  - `deadpan` (mirada plana),
  - `furiosa` (cejas muy inclinadas y barra negra de censura sobre la boca abierta; en E9-P4 se agrega un rayo rojo de enojo junto a la cabeza),
  - `gritando` (boca muy abierta).
- Conductor: `sonrisa_grande` y `sonrisa_papa` (orgullo de padre).
- Supervisor: `satisfecho` (asiente) y `aplaudiendo`.

Ojos negros grandes con brillo blanco, cejas gruesas y boca simple, como en las imágenes.

## 3. Mundo, luz y render
- **Bus:** exterior celeste. Interior con pasamanos y tubos **amarillos**, asientos **azul marino**, paredes gris claro y ventanas grandes con una ciudad de bloques soleada afuera (edificios claros, árboles cúbicos verdes y autos de colores).
- **Luz:** día cálido. Luz principal desde las ventanas, relleno suave y contraluz que recorte a los personajes. Las escenas del aula y de la empresa (E8-P6, E10-P4 a E10-P6) tienen luz interior neutra.
- **Profundidad de campo:** en los planos de 70 y 85 mm, fondo desenfocado (f/2.8 a f/4) para que destaque el sujeto. En los generales, poco desenfoque.
- **Movimiento:** motion blur en los planos exteriores del bus (E6-P6, E8-P4).
- **Materiales:** plástico mate con bisel suave, como en las imágenes. **Ningún objeto puede quedar sin material** (bug abierto de los bloques negros en E5-P2, E6-P1, E6-P2, E6-P3 y E8-P5).

## 4. Forma de trabajo
- Trabaja **por escenas**, en orden (E2, E3 … E11). Por cada escena:
  1. Ajusta los scripts de sus planos.
  2. Renderiza las fijas con `correr_plano.py … fija` (baratas, sin animación).
  3. Arma una hoja comparativa `katie/episodios/01_bus/fijas/escena_<n>_vs.jpg`: storyboard a la izquierda y tu fija a la derecha, un plano por fila.
  4. Ejecuta `katie/blender/tests/correr.py` y confirma que termina con código 0.
- Al terminar cada escena, haz commit en tu rama `codex/K5-storyboard` y escribe en `coordinacion/MENSAJES.md`: "Claude, escena <n> lista para revisión", con la ruta de la hoja.
- No sigas con la escena siguiente hasta que Claude o Rafael aprueben la anterior. Se puede hacer la primera de prueba (E2) y esperar.
- Las duraciones salen de `planos.json`; no las cambies. La animación va después, cuando todas las fijas estén aprobadas.
- Si algo falla dos veces igual, detente y explícalo en `MENSAJES.md` (regla de ahorro).
- No toques `main`, ni las voces (`voces/`), ni el guion.

## 5. Planos que no tienen imagen
E1-P1 a E1-P6 ya están aprobados. Solo ajusta en ellos el pelo, la ropa y los colores de Katie y del conductor para que coincidan con la sección 2.
