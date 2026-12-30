"""Comprueba que v3.txt, sin marcas de voz, dice lo mismo que HISTORIA.md.
python3 tilly/guion/comprobar_texto.py"""
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
NUMEROS = {"26": "veintiséis", "2004": "dos mil cuatro", "220": "doscientas veinte"}


def palabras(texto):
    for cifra, letras in NUMEROS.items():
        texto = re.sub(rf"\b{cifra}\b", letras, texto)
    return re.findall(r"[\wáéíóúñü]+", texto.lower())


voz = AQUI / "v3.txt"
if not voz.exists():
    sys.exit("No existe v3.txt")
historia = (AQUI.parent / "HISTORIA.md").read_text().split("---")[1]
historia = re.sub(r"\*\(.*?\)\*", "", historia)
a = palabras(historia)
b = palabras(re.sub(r"\[[^\]]*\]", "", voz.read_text()))
for i, (x, y) in enumerate(zip(a, b)):
    if x != y:
        sys.exit(f"Diferencia en la palabra {i}: HISTORIA «{' '.join(a[i:i + 6])}» / v3 «{' '.join(b[i:i + 6])}»")
if len(a) != len(b):
    sys.exit(f"Largo distinto: HISTORIA {len(a)} palabras, v3 {len(b)}")
print(f"OK: {len(a)} palabras iguales")
