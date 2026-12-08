"""Vista previa de una escena de Katie: cuadros de Blender + voces + subtítulos, con FFmpeg.

Uso: python katie/pipeline/previa.py <dir_episodio> <escena> <salida.mp4>

- Concatena render/previa/<id>/*.png en el orden de planos.json (30 fps, 540 × 960).
  Si un plano tiene menos PNG que cuadros, repite el último; si tiene más, corta.
- Cada voz (voces/<id_linea>.mp3) entra en el t0 de su plano + `desfase_s` de su .json,
  y NO se recorta al final del plano: sigue sonando sobre los cortes siguientes.
- Subtítulos palabra por palabra según identidad.json → subtitulos (palabra clave = la última,
  en amarillo, que es donde va el remate). Solo las voces con palabras (el narrador y los extras);
  los sonidos de Katie no llevan subtítulo.
- El título POV (textos_pantalla) va los primeros 2 s, arriba, en caja blanca.
- Devuelve la duración en segundos.
"""
import glob
import json
import os
import subprocess
import sys
import tempfile

FPS = 30
ANCHO, ALTO = 540, 960
ESCALA = ANCHO / 1080            # identidad en px de 1080 × 1920
FUENTE = "Arial Black"           # pendiente: Montserrat Black (identidad) no está instalada
AMARILLO, TINTA = "&H004DE1FF", "&H00141521"   # BGR de #FFE14D y #211514


def _t(s):
    s = max(0.0, s)
    return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"


def _ass(eventos, titulos):
    tam, borde = round(76 * ESCALA), round(8 * ESCALA)
    cab = (f"[Script Info]\nScriptType: v4.00+\nPlayResX: {ANCHO}\nPlayResY: {ALTO}\n\n"
           "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, "
           "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV\n"
           f"Style: Sub,{FUENTE},{tam},&H00FFFFFF,{TINTA},&H00000000,-1,1,{borde},0,5,30,30,0\n"
           f"Style: Titulo,{FUENTE},{round(64 * ESCALA)},{TINTA},&H00FFFFFF,&H00FFFFFF,-1,3,{round(14 * ESCALA)},0,8,40,40,"
           f"{round(ALTO * 0.15)}\n\n[Events]\nFormat: Layer, Start, End, Style, Text\n")
    y = round(ALTO * 0.62)
    filas = [f"Dialogue: 0,{_t(a)},{_t(b)},Sub,{{\\an5\\pos({ANCHO // 2},{y})}}{txt}" for a, b, txt in eventos]
    filas += [f"Dialogue: 1,{_t(0)},{_t(2.0)},Titulo,{{\\q0}}{txt}" for txt in titulos]
    return cab + "\n".join(filas) + "\n"


def _palabras(linea_json, dur):
    j = json.load(open(linea_json, encoding="utf-8")) if os.path.exists(linea_json) else {}
    return j.get("desfase_s", 0.0), j.get("palabras")


def montar(dir_episodio, escena, salida_mp4):
    dir_episodio = os.path.abspath(dir_episodio)
    datos = json.load(open(os.path.join(dir_episodio, "planos.json"), encoding="utf-8"))
    planos = [p for p in datos["planos"] if p["escena"] == escena]
    t_escena = planos[0]["t0"]
    total_cuadros = sum(p["cuadros"] for p in planos)
    dur = total_cuadros / FPS
    tmp = tempfile.mkdtemp(prefix="previa_")

    # 1. Video: lista de cuadros con el conteo exacto de cada plano.
    lista = os.path.join(tmp, "cuadros.txt")
    with open(lista, "w") as f:
        for p in planos:
            pngs = sorted(glob.glob(os.path.join(dir_episodio, "render", "previa", p["id"], "*.png")))
            if not pngs:
                raise FileNotFoundError(f"faltan los PNG de previa de {p['id']}")
            for c in range(p["cuadros"]):
                f.write(f"file '{pngs[min(c, len(pngs) - 1)]}'\nduration {1 / FPS:.6f}\n")
        f.write(f"file '{pngs[min(p['cuadros'], len(pngs)) - 1]}'\n")

    # 2. Voces en su sitio + subtítulos.
    entradas, filtros, eventos, titulos = [], [], [], []
    for p in planos:
        titulos += p.get("textos_pantalla", [])
        for l in p["lineas"]:
            mp3 = os.path.join(dir_episodio, "voces", f"{l['id']}.mp3")
            if not os.path.exists(mp3):
                continue
            desfase, palabras = _palabras(mp3[:-4] + ".json", dur)
            inicio = p["t0"] - t_escena + desfase
            k = len(entradas) // 2
            entradas += ["-i", mp3]
            filtros.append(f"[{k + 1}:a]aresample=48000,adelay={round(inicio * 1000)}:all=1[v{k}]")
            for i, (w, a, b) in enumerate(palabras or []):
                txt = w.upper().strip(".,;:…")
                if i == len(palabras) - 1:
                    txt = f"{{\\c{AMARILLO}}}{txt}"
                eventos.append((inicio + a, inicio + max(b, a + 0.12), txt))
    ass = os.path.join(tmp, "subs.ass")
    open(ass, "w", encoding="utf-8").write(_ass(eventos, titulos))

    n = len(entradas) // 2
    mezcla = ";".join(filtros)
    if n:
        mezcla += ";" + "".join(f"[v{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0,alimiter=limit=0.89,apad[a]"
    else:
        mezcla = "anullsrc=r=48000:cl=stereo[a]"
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, *entradas,
           "-filter_complex", f"[0:v]fps={FPS},scale={ANCHO}:{ALTO},subtitles='{ass}'[vid];{mezcla}",
           "-map", "[vid]", "-map", "[a]", "-t", f"{dur:.3f}",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-c:a", "aac", "-b:a", "160k", salida_mp4]
    subprocess.run(cmd, check=True)
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", salida_mp4]))


if __name__ == "__main__":
    print(round(montar(sys.argv[1], int(sys.argv[2]), sys.argv[3]), 3))
