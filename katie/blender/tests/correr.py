"""Ejecuta las pruebas dentro de Blender en modo background."""
from pathlib import Path
import sys
import unittest

DIRECTORIO = Path(__file__).resolve().parent
sys.path.insert(0, str(DIRECTORIO.parent))
resultado = unittest.TextTestRunner(verbosity=2).run(
    unittest.defaultTestLoader.discover(str(DIRECTORIO))
)
sys.exit(0 if resultado.wasSuccessful() else 1)
