"""Primer corte v4 (vista previa 540x960, 30 fps): une planos de Codex, clips de Seedance y planos 2.5D,
con la voz final, subtítulos y un sonido provisional sintetizado.
python3 work/corte_v4.py --codex <carpeta con stills/v4 de Codex> --out out/corte_v4.mp4"""
import argparse, json, subprocess
from pathlib import Path

R = Path(__file__).resolve().parents[1]
W, H, FPS = 540, 960, 30
ap = argparse.ArgumentParser()
ap.add_argument("--codex", required=True)
ap.add_argument("--out", default=str(R / "out/corte_v4.mp4"))
ap.add_argument("--render", default=str(R / "blender/render/v4"),
                help="carpeta con las secuencias animadas <id>/f####.jpg; si un plano la tiene, se usa en vez de la fija")
a = ap.parse_args()
TMP = R / "out/corte_v4_tmp"; TMP.mkdir(parents=True, exist_ok=True)
shots = json.loads((R / "work/shots_v4.json").read_text())
CODEX = Path(a.codex)
CLIPS = R / "referencias/storyboard_v4/clips"
FMT = f"fps={FPS},format=yuv420p"


def run(cmd):
    subprocess.run(cmd, check=True, capture_output=True)


def still(img, n, z0, z1, out, fade_out_from=None):
    """Imagen fija con empuje lento (zoom z0→z1) durante n cuadros."""
    zexpr = f"{z0}+({z1}-{z0})*on/{max(1, n - 1)}"
    vf = (f"scale={W*2}:{H*2},zoompan=z='{zexpr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}")
    if fade_out_from is not None:
        vf += f",fade=t=out:st={fade_out_from/FPS:.3f}:d={(n-fade_out_from)/FPS:.3f}"
    run(["ffmpeg", "-y", "-loop", "1", "-i", str(img), "-vf", vf + ",format=yuv420p", "-frames:v", str(n), "-r", str(FPS), str(out)])


def clip(src, n, out, start=0.0):
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},{FMT}"
    run(["ffmpeg", "-y", "-ss", str(start), "-i", str(src), "-an", "-vf", vf, "-frames:v", str(n), str(out)])


def seq(folder, n, out):
    run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", str(folder / "f%04d.jpg"), "-vf", FMT, "-frames:v", str(n), str(out)])


partes = []
for s in shots:
    n = s["b"] - s["a"]; sid = s["id"]; out = TMP / f"{sid}.mp4"
    anim = Path(a.render) / sid
    if sid not in ("06_glaciar", "11_huida") and (anim / "f0001.jpg").exists():
        if sid == "14_mapa_final":
            fin_voz = round(68.4 * FPS) - s["a"]
            run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", str(anim / "f%04d.jpg"), "-vf",
                 FMT + f",fade=t=out:st={(fin_voz + 6) / FPS:.3f}:d={(n - fin_voz - 6) / FPS:.3f}",
                 "-frames:v", str(n), str(out)])
        else:
            seq(anim, n, out)
    elif sid == "01_mapa":
        still(CODEX / "01_mapa.jpg", n, 1.0, 1.12, out)
    elif sid == "03_radio_calma":
        still(CODEX / "03_radio_calma.jpg", n, 1.0, 1.06, out)
    elif sid == "09_se_va_la_luz":
        # la radio sigue encendida hasta "luz" (43,60 s) y se apaga de golpe
        k = round(43.60 * FPS) - s["a"]
        still(CODEX / "03_radio_calma.jpg", k, 1.06, 1.07, TMP / "09a.mp4")
        still(CODEX / "09_se_va_la_luz.jpg", n - k, 1.07, 1.10, TMP / "09b.mp4")
        (TMP / "09.txt").write_text(f"file '{TMP/'09a.mp4'}'\nfile '{TMP/'09b.mp4'}'\n")
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(TMP / "09.txt"), "-c", "copy", str(out)])
    elif sid == "14_mapa_final":
        fin_voz = round(68.4 * FPS) - s["a"]
        still(CODEX / "14_mapa_final.jpg", n, 1.0, 1.15, out, fade_out_from=fin_voz + 6)
    elif sid == "06_glaciar":
        clip(CLIPS / "c4_lahar.mp4", n, out)
    elif sid == "11_huida":
        clip(CLIPS / "c5_huida.mp4", n, out, start=0.5)
    else:
        seq(R / "blender/render/v4" / sid, n, out)
    partes.append(out)

lista = TMP / "lista.txt"
lista.write_text("".join(f"file '{p}'\n" for p in partes))
mudo = TMP / "mudo.mp4"
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy", str(mudo)])

# Sonido provisional (gratis, sintetizado): lluvia desde 22 s, rugido del lahar en 47 s, silencio antes de "Nadie lo escuchó".
dur = shots[-1]["b"] / FPS
sfx = TMP / "sfx.wav"
run(["ffmpeg", "-y",
     "-f", "lavfi", "-i", f"anoisesrc=color=pink:amplitude=0.5:duration={dur}",
     "-f", "lavfi", "-i", f"anoisesrc=color=brown:amplitude=0.9:duration={dur}",
     "-filter_complex",
     "[0]highpass=f=900,lowpass=f=7000,volume='if(between(t,22,57),0.10,0)':eval=frame,"
     "afade=t=in:st=22:d=1.5,afade=t=out:st=55.5:d=1.5[lluvia];"
     "[1]lowpass=f=140,volume='if(between(t,47.2,57),0.9,0)':eval=frame,afade=t=in:st=47.2:d=1.2,afade=t=out:st=55.5:d=1.5[rugido];"
     "[lluvia][rugido]amix=inputs=2:normalize=0[s]",
     "-map", "[s]", "-ar", "48000", str(sfx)])

srt = R / "work/subtitulos_v4.srt"
estilo = ("FontName=Inter Display,Bold=1,FontSize=13,PrimaryColour=&H00B6E3FF,OutlineColour=&H00141521,"
          "BorderStyle=1,Outline=1.6,Shadow=0,Alignment=2,MarginV=70")
Path(a.out).parent.mkdir(parents=True, exist_ok=True)
run(["ffmpeg", "-y", "-i", str(mudo), "-i", str(R / "voice/voz_v4.mp3"), "-i", str(sfx),
     "-filter_complex", "[1]apad[v];[v][2]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5[a]",
     "-map", "0:v", "-map", "[a]",
     "-vf", f"subtitles={srt}:force_style='{estilo}'",
     "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-c:a", "aac", "-b:a", "160k", "-t", f"{dur:.3f}",
     a.out])
print("OK", a.out)
