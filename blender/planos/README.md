# Scripts de Blender por plano

Un archivo `<id>.py` por plano, con el mismo id de `work/shots.json` (y de `identidad.json` → `planos`).
Cada archivo define `build(scene)`: recibe la escena vacía del plano (fotograma 1 hasta la duración del plano, 1080x1920, 30 fps), la llena cargando recursos de `../assets/` y deja `scene.camera` asignada.

```python
def build(scene):
    ...  # cargar recursos, luces, cámara y animación
    scene.camera = cam
```

`blender/build_timeline.py` arma el montaje completo. Los planos que todavía no tienen script salen como cartel provisional con su nombre, para revisar el ritmo con la voz.
Prueba: `python3 tests/test_timeline.py` (requiere `pip install bpy` o Blender 5.x).
