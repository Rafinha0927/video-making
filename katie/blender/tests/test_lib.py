import json
import math
from pathlib import Path
import unittest

import bpy

KATIE = Path(__file__).resolve().parents[2]


def personaje(nombre="katie"):
    from lib.personaje import crear_personaje
    ficha = json.loads((KATIE / "personajes" / f"{nombre}.json").read_text())
    return crear_personaje(ficha, nombre)


class T(unittest.TestCase):
    def setUp(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)

    def test_pivotes(self):
        raiz = personaje()
        self.assertEqual(raiz.name, "katie.raiz")
        self.assertEqual({p.name for p in raiz.children if p.type == "EMPTY"},
                         {f"katie.{p}" for p in
                          ("cadera_L", "cadera_R", "hombro_L", "hombro_R", "cuello")})
        self.assertEqual(bpy.data.objects["katie.cara"].parent.name, "katie.cuello")

    def test_cadera_mueve_pierna(self):
        personaje()
        pie = bpy.data.objects["katie.zapato_L"]
        bpy.context.view_layer.update()
        z = pie.matrix_world.translation.z
        bpy.data.objects["katie.cadera_L"].rotation_euler.x = math.radians(45)
        bpy.context.view_layer.update()
        self.assertGreater(pie.matrix_world.translation.z, z)

    def test_ambar_solo_en_katie(self):
        from lib import hex_rgba
        ambar = tuple(round(c, 5) for c in hex_rgba("#F5A400"))
        for nombre, esperado in (("conductor", False), ("katie", True)):
            raiz = personaje(nombre)
            colores = {tuple(round(c, 5) for c in m.diffuse_color)
                       for o in raiz.children_recursive if o.type == "MESH"
                       for m in o.data.materials}
            self.assertEqual(ambar in colores, esperado)
        self.assertNotIn("conductor.cara", bpy.data.objects)

    def test_correr_cambia_posicion_y_piernas(self):
        from lib.movimientos import correr
        raiz = personaje()
        correr(raiz, 1, 21, (0, 0, 0), (4, 0, 0))
        escena = bpy.context.scene
        cadera = bpy.data.objects["katie.cadera_L"]
        escena.frame_set(1)
        inicial = cadera.rotation_euler.x
        escena.frame_set(6)
        self.assertAlmostEqual(inicial, -cadera.rotation_euler.x, places=5)
        escena.frame_set(21)
        self.assertEqual(tuple(raiz.location), (4, 0, 0))
        self.assertTrue(cadera.animation_data.action)

    def test_bocas_cambian_textura(self):
        from lib.caras import aplicar_bocas
        raiz = personaje()
        aplicar_bocas(raiz, "feliz", [1, 1, 1, 0, 0, 0], 1)
        nodos = bpy.data.objects["katie.cara"].active_material.node_tree.nodes
        for cuadro, sufijo in ((1, "a"), (3, "a"), (4, "c"), (6, "c")):
            bpy.context.scene.frame_set(cuadro)
            nombre = f"feliz_{sufijo}"
            selector = nodos["Expresión"].outputs[0].default_value
            self.assertEqual(selector, nodos[nombre].inputs[1].default_value)
            self.assertEqual(nodos[nombre + ".png"].image.name, nombre + ".png")

    def test_render_fija_tamano(self):
        from tempfile import TemporaryDirectory
        from lib.camara import camara
        from lib.render import render
        camara("medio", (0, 0, 1))
        with TemporaryDirectory() as tmp:
            salida = Path(tmp) / "fija.png"
            render("fija", salida)
            imagen = bpy.data.images.load(str(salida))
            self.assertEqual(tuple(imagen.size), (540, 960))

    def test_calle_bus_y_cabina(self):
        from lib.escenarios.bus import bus_exterior, cabina
        from lib.escenarios.calle import calle
        puntos = calle(charco=True)
        self.assertTrue({"inicio_carrera", "puerta_bus", "charco"} <= puntos.keys())
        bus = bus_exterior()
        interior = cabina()
        self.assertTrue({"puerta", "espejo", "cabina"} <= bus.keys())
        self.assertTrue({"volante", "palanca", "tablero", "acelerador"} <= interior.keys())
        bus["abrir_puerta"](1, 12)
        interior["mover_palanca"](1, 12)
        escena = bpy.context.scene
        escena.frame_set(1)
        cerrada = bus["puerta"].rotation_euler.z
        escena.frame_set(12)
        self.assertNotEqual(bus["puerta"].rotation_euler.z, cerrada)
        self.assertTrue(interior["palanca"].animation_data.action)
