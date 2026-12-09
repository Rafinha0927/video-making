"""Pasa el guion técnico V4 (Markdown) al JSON de planos que lee katie/pipeline/planos.py.

Uso: python3 katie/guiones/v4_a_json.py katie/guiones/01_bus_v4.md katie/guiones/01_bus_planos.json

- Cada «### Pnn — d s | t0–t1 s | tipo» es un plano; cada «## ESCENA nn — nombre (…)» una escena.
- La voz «QUIEN: [acotación] «texto»» pasa a «QUIEN (acotación): «texto»».
- Las notas de cámara, luz, ambiente y mezcla del V4 se guardan en «notas_v4» por plano
  (no entran al hash, así afinar una nota no invalida voces ni renders).
- La escena 1 está bloqueada: se conservan los tipos de plano del JSON anterior para que
  sus scripts de Blender y sus fijas sigan valiendo.
"""
import json
import re
import sys

ESCENA = re.compile(r"^## ESCENA (\d+) — (.+?)(?: — animación bloqueada)? \(([\d.]+)–([\d.]+) s\)")
PLANO = re.compile(r"^### P(\d+) — ([\d.]+) s \| ([\d.]+)–([\d.]+) s \| (.+)$")
CAMPO = re.compile(r"^- \*\*(.+?):\*\* (.*)$")
VOZ = re.compile(r"^([A-ZÁÉÍÓÚÑ]+): (?:\[([^\]]+)\] )?(«.*»)$")


def voz(celda):
    celda = celda.strip()
    if celda in ("—", "-", ""):
        return "—"
    m = VOZ.match(celda)
    if not m:
        raise ValueError(f"Voz con formato desconocido: {celda}")
    quien, acot, cita = m.groups()
    if quien == "NARRADOR" and not acot:
        acot = "en off"
    return f"{quien} ({acot}): {cita}" if acot else f"{quien}: {cita}"


def leer(md):
    escenas, ambiente = [], None
    actual = None
    for linea in open(md, encoding="utf-8").read().splitlines():
        if m := ESCENA.match(linea):
            actual = {"nombre": m.group(2).strip(), "planos": [], "ambiente": ""}
            escenas.append(actual)
            ambiente = True
            continue
        if actual is None:
            continue
        if ambiente and linea.startswith("**Ambiente y reparto:**"):
            actual["ambiente"] = linea.split(":**", 1)[1].strip()
            continue
        if m := PLANO.match(linea):
            ambiente = False
            n, dur, t0, t1, tipo = m.groups()
            actual["planos"].append({"n": int(n), "dur": float(dur), "t0": float(t0), "t1": float(t1),
                                     "tipo": tipo.strip(), "campos": {}})
            continue
        if (m := CAMPO.match(linea)) and actual["planos"]:
            actual["planos"][-1]["campos"][m.group(1)] = m.group(2).strip()
    return escenas


def convertir(md, json_anterior):
    anterior = json.load(open(json_anterior, encoding="utf-8"))
    tipos_e1 = [p[1] for p in anterior["escenas"][0]["planos"]]
    escenas = leer(md)
    salida = {
        "titulo": "01 · Katie en el bus (guion técnico V4)",
        "fps": 30,
        "nota": "Generado desde katie/guiones/01_bus_v4.md con v4_a_json.py. Campos de cada plano: "
                "segundos, plano, acción, diálogo o texto, sonido. Las notas de cámara y mezcla del V4 "
                "van en notas_v4 y no entran al hash.",
        "escenas": [],
    }
    t = 0.0
    for e, esc in enumerate(escenas, 1):
        filas, notas = [], []
        for k, p in enumerate(esc["planos"]):
            c = p["campos"]
            dialogo = voz(c.get("Voz", "—"))
            if p["n"] == 1:
                dialogo = "Texto: «POV: solo querías llegar al trabajo» | " + dialogo
            tipo = tipos_e1[k] if e == 1 else p["tipo"]
            filas.append([p["dur"], tipo, c.get("Acción / expresión", ""), dialogo,
                          c.get("Sonido / mezcla", "—")])
            notas.append({"v4": f"P{p['n']:02d}", "camara": c.get("Cámara / luz / transición", "")})
            if abs(p["t0"] - t) > 0.01:
                raise ValueError(f"P{p['n']:02d} empieza en {p['t0']} y debería empezar en {round(t, 2)}")
            t = round(t + p["dur"], 3)
        salida["escenas"].append({"nombre": esc["nombre"], "ambiente": esc["ambiente"],
                                  "planos": filas, "notas_v4": notas})
    salida["duracion_objetivo_s"] = t
    return salida


if __name__ == "__main__":
    md, destino = sys.argv[1], sys.argv[2]
    datos = convertir(md, destino)
    json.dump(datos, open(destino, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    n = sum(len(e["planos"]) for e in datos["escenas"])
    print(f"{n} planos, {len(datos['escenas'])} escenas, {datos['duracion_objetivo_s']} s")
