# PISO 13

Antología vertical de misterio: en un edificio de 12 pisos, el ascensor a veces sube al 13. Animación limitada hecha por código sobre ilustraciones fijas, para gastar muy pocos créditos por episodio.

| Archivo | Qué es |
| --- | --- |
| `identidad/identidad.json` | Norma visual obligatoria: paleta (blanco, negro y verde del 13), trazo, tipografía, subtítulos, tarjeta de regla, movimiento y sonido |
| `identidad/fuentes/` | Bebas Neue y Oswald (licencia OFL) |
| `biblia/SERIE.md` | Mundo, reglas del piso 13, personajes fijos, misterio de temporada, estructura y lista de episodios |
| `guiones/01_la_entrega.md` | Episodio 1 plano por plano (67 s, 23 imágenes) |
| `prueba/estilo.py` | Genera la prueba de estilo (3 imágenes fijas y una hoja) |
| `prueba/hoja.jpg` | Hoja con las 3 imágenes de prueba |
| `prueba/dibujos.py` | Ilustraciones por código de los planos 1 a 9 del episodio 1 |
| `prueba/arranque.py` | Prueba animada de los planos 1 a 9 (zoom, temblor, parpadeo, subtítulos, sonido y mezcla a -14 LUFS). `--fijas` saca un cuadro por plano |
| `prueba/personajes.py` | Marionetas recortables de don Ernesto y Valeria: piezas con pivote, respiración, cabeceo, bigote y barbilla al ritmo de la voz, inercia de gorra, coleta y maleta |
| `prueba/voces.json`, `prueba/voces/` | Tomas de ElevenLabs y dónde se corta cada línea |
| `prueba/ia_demo.py` | Demo con ilustraciones de IA (Nano Banana Pro en ElevenLabs, 9:16, 2K) animadas por código. Las PNG viven en la carpeta del proyecto `piso13/ia/`; cópialas a `prueba/ia/` para renderizar |
| `prueba/ia_comparacion.jpg` | Antes (dibujo por código) y ahora (IA + movimiento por código) |
