"""Convierte el guion JSON de una historia de Katie en planos.json, con un hash por plano.

Uso: python katie/pipeline/planos.py <guion_planos.json> <salida/planos.json>
Imprime qué planos son nuevos, cuáles cambiaron y cuáles se borraron, y los avisos de las
reglas de la identidad (katie/identidad/identidad.json).
"""
import hashlib
import json
import os
import re
import sys

PITIDO = "[PIII]"
CELDA = re.compile(r"^([^:(]+?)(?: \(([^)]*)\))?: (.*)$")
CITA = re.compile(r"«(.*?)»")


def _lineas_y_textos(celda, id_plano):
    """Una celda puede juntar texto en pantalla y una voz separados por « | »."""
    if " | " in celda:
        lineas, textos = [], []
        for parte in celda.split(" | "):
            l, t = _lineas_y_textos(parte, id_plano)
            for x in l:
                x["id"] = f"{id_plano}-L{len(lineas) + 1}"
                lineas.append(x)
            textos += t
        return lineas, textos
    lineas, textos = [], []
    celda = celda.strip()
    m = CELDA.match(celda)
    if not m:
        return lineas, textos
    quien, acotacion, resto = m.group(1).strip(), m.group(2), m.group(3)
    citas = CITA.findall(resto)
    if quien == "Texto":
        return lineas, citas
    for k, cita in enumerate(citas, 1):
        texto, pitidos = "", []
        partes = cita.split(PITIDO)
        for i, parte in enumerate(partes):
            texto += parte
            if i < len(partes) - 1:
                pitidos.append([len(texto), len(texto) + 1])
                texto += "…"
        lineas.append({"id": f"{id_plano}-L{k}", "personaje": quien, "acotacion": acotacion,
                       "texto_voz": texto, "pitidos": pitidos})
    return lineas, textos


def cargar(ruta_guion_json):
    datos = json.load(open(ruta_guion_json, encoding="utf-8"))
    fps = datos.get("fps", 30)
    planos, t, n_global = [], 0.0, 0
    for e, escena in enumerate(datos["escenas"], 1):
        for n, fila in enumerate(escena["planos"], 1):
            dur, tipo, accion, dialogo, sonido = fila
            n_global += 1
            id_plano = f"E{e}-P{n}"
            lineas, textos = _lineas_y_textos(dialogo, id_plano)
            t1 = round(t + dur, 3)
            planos.append({
                "id": id_plano, "escena": e, "nombre_escena": escena["nombre"], "n_global": n_global,
                "t0": round(t, 3), "t1": t1, "cuadros": round(dur * fps), "tipo": tipo,
                "pov": tipo.startswith("POV"), "accion": accion, "sonido": sonido,
                "lineas": lineas, "textos_pantalla": textos,
                "hash": hashlib.sha256(json.dumps(fila, ensure_ascii=False).encode()).hexdigest(),
            })
            t = t1
    return planos


def actualizar(ruta_guion_json, ruta_planos):
    nuevos_planos = cargar(ruta_guion_json)
    antes = {}
    if os.path.exists(ruta_planos):
        antes = {p["id"]: p["hash"] for p in json.load(open(ruta_planos, encoding="utf-8"))["planos"]}
    ahora = {p["id"]: p["hash"] for p in nuevos_planos}
    cambios = {
        "nuevos": [i for i in ahora if i not in antes],
        "cambiados": [i for i in ahora if i in antes and antes[i] != ahora[i]],
        "borrados": [i for i in antes if i not in ahora],
    }
    fps = json.load(open(ruta_guion_json, encoding="utf-8")).get("fps", 30)
    os.makedirs(os.path.dirname(os.path.abspath(ruta_planos)), exist_ok=True)
    with open(ruta_planos, "w", encoding="utf-8") as f:
        json.dump({"fuente": ruta_guion_json, "fps": fps, "planos": nuevos_planos}, f, ensure_ascii=False, indent=1)
    return cambios


def validar(planos):
    avisos = []
    for p in planos:
        dur = round(p["t1"] - p["t0"], 3)
        largo_permitido = "cámara lenta" in p["tipo"].lower() or p["textos_pantalla"]
        maximo = 3.0 if largo_permitido else 1.8
        if dur < 0.6 or dur > maximo:
            avisos.append(f"Duración: {p['id']} dura {dur} s (rango 0,6–{maximo} s)")
    pov = sum(p["pov"] for p in planos)
    if pov > len(planos) // 7:
        avisos.append(f"POV: {pov} de {len(planos)} planos; el máximo es uno de cada siete")
    lentas = [p["id"] for p in planos if "cámara lenta" in p["tipo"].lower()]
    if len(lentas) > 2:
        avisos.append(f"Cámara lenta: hay {len(lentas)} ({', '.join(lentas)}); se permiten hasta dos")
    for a, b in zip(planos, planos[1:]):
        if a["tipo"].startswith("General") and b["tipo"].startswith("General"):
            avisos.append(f"Generales seguidos: {a['id']} y {b['id']}")
    return avisos


if __name__ == "__main__":
    guion, salida = sys.argv[1], sys.argv[2]
    resultado = actualizar(guion, salida)
    planos = cargar(guion)
    print(f"{len(planos)} planos · nuevos {len(resultado['nuevos'])} · cambiados {resultado['cambiados']} · "
          f"borrados {resultado['borrados']}")
    for aviso in validar(planos):
        print("AVISO", aviso)
