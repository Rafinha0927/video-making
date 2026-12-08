"""Mezcla de sonido v4 con los efectos de ElevenLabs (audio/sfx_v4) y montaje final de la vista previa.
Requiere out/corte_v4_tmp/mudo.mp4 (lo crea work/corte_v4.py).
python3 work/mezcla_v4.py [--out out/corte_v4.mp4]

Niveles: la voz manda. Golpes a -6 dB de la voz (50 %), ambientes a -12 dB o menos.
Medidos con ebur128; la voz está en -24 LUFS."""
import argparse, json, subprocess
from pathlib import Path

R = Path(__file__).resolve().parents[1]
SFX = R / "audio/sfx_v4"
TMP = R / "out/corte_v4_tmp"
VOZ_LUFS = -24.0
BAJAR_EFECTOS_DB = -7.0  # Rafael: "suenan mucho los sonidos" (2026-12-06)
# volumen integrado medido de cada archivo (LUFS)
MEDIDO = {"radio_transistor": -38.2, "lluvia_tropical": -13.0, "campanas_iglesia": -35.8, "hielo_glaciar": -30.0,
          "apagon": -37.4, "papel": -37.0, "amanecer": -55.8, "volcan_lejano": -24.0, "radio_estatica": -36.9,
          "vecinos": -37.8, "lahar": -23.4, "carrera": -38.4}
# (archivo, inicio s, duración s o None, dB respecto a la voz, fundido entrada, fundido salida, bucle)
CUES = [
    ("papel",            4.45, 1.6, -9,  0.05, 0.4, False),  # "un mapa"
    ("radio_transistor", 14.9, 3.6, -10, 0.1,  0.5, True),   # "La radio repite"
    ("lluvia_tropical",  22.0, 35.3, -14, 1.5, 2.0, True),   # cama de lluvia, 9:09 → techos
    ("volcan_lejano",    23.85, 5.0, -17, 0.3,  1.5, False),  # "El Ruiz hace erupción"
    ("hielo_glaciar",    29.7, 6.0, -12,  0.1,  1.0, False),  # "el fuego toca el hielo"
    ("lahar",            36.1, 6.9, -12,  0.8,  1.2, False),  # el cañón, la ola
    ("apagon",           43.5, 2.0, -14,  0.0,  0.6, False),  # "Se va la luz"
    ("radio_estatica",   44.3, 1.3, -10, 0.0,  0.3, False),  # "La radio se calla": corte seco
    ("lahar",            47.3, 10.0, -10, 0.4,  2.0, False),  # "Un rugido" → techos
    ("vecinos",          48.3, 5.0, -14, 0.5,  1.0, False),  # vecinos
    ("carrera",          51.9, 4.5, -10, 0.2,  1.0, False),  # "Agarra a Sofía y corre"
    ("amanecer",         57.4, 8.6, -16, 1.5,  2.5, True),   # amanecer
    ("campanas_iglesia", 58.4, 4.0, -15, 0.5,  1.5, False),  # campana lejana
    ("papel",            62.75, 1.6, -9, 0.05, 0.4, False),  # "El mapa que lo advertía"
]
DUR = json.loads((R / "work/shots_v4.json").read_text())[-1]["b"] / 30

ap = argparse.ArgumentParser(); ap.add_argument("--out", default=str(R / "out/corte_v4.mp4"))
ap.add_argument("--voz", default=str(R / "voice/voz_v4.mp3"), help="pista de voz (p. ej. la versión en inglés)")
ap.add_argument("--srt", default=str(R / "work/subtitulos_v4.srt"))
ap.add_argument("--pista", help="además, guarda la mezcla sola (voz + efectos) en este archivo .m4a")
ap.add_argument("--sin-video", action="store_true", help="solo la pista de audio, sin montar el video")
a = ap.parse_args()
ins, fil = [], []
for i, (n, t, d, rel, fi, fo, loop) in enumerate(CUES):
    if loop:
        ins += ["-stream_loop", "-1"]
    ins += ["-i", str(SFX / f"{n}.mp3")]
    gain = (VOZ_LUFS + rel) - MEDIDO[n]
    fil.append(f"[{i}]atrim=0:{d},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,"
               f"volume={gain:.1f}dB,afade=t=in:d={fi},afade=t=out:st={max(0, d - fo):.2f}:d={fo},"
               f"adelay={int(t*1000)}|{int(t*1000)}[s{i}]")
fil.append("".join(f"[s{i}]" for i in range(len(CUES))) + f"amix=inputs={len(CUES)}:normalize=0,"
           f"volume={BAJAR_EFECTOS_DB}dB,alimiter=limit=0.5,atrim=0:{DUR}[sfx]")
sfx = TMP / "sfx_eleven.wav"
subprocess.run(["ffmpeg", "-y", *ins, "-filter_complex", ";".join(fil), "-map", "[sfx]", "-ar", "48000", str(sfx)],
               check=True, capture_output=True)

srt = Path(a.srt)
estilo = ("FontName=Inter Display,Bold=1,FontSize=13,PrimaryColour=&H00B6E3FF,OutlineColour=&H00141521,"
          "BorderStyle=1,Outline=1.6,Shadow=0,Alignment=2,MarginV=70")
if not a.sin_video:
  subprocess.run(["ffmpeg", "-y", "-i", str(TMP / "mudo.mp4"), "-i", str(a.voz), "-i", str(sfx),
                "-filter_complex", "[1]aformat=sample_rates=48000:channel_layouts=stereo,apad[v];"
                "[v][2]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5[a]",
                "-map", "0:v", "-map", "[a]", "-vf", f"subtitles={srt}:force_style='{estilo}'",
                "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-c:a", "aac", "-b:a", "160k",
                "-t", f"{DUR:.3f}", a.out], check=True, capture_output=True)
if a.pista:
    subprocess.run(["ffmpeg", "-y", "-i", str(a.voz), "-i", str(sfx), "-filter_complex",
                    "[0]aformat=sample_rates=48000:channel_layouts=stereo,apad[v];"
                    "[v][1]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5[a]",
                    "-map", "[a]", "-c:a", "aac", "-b:a", "192k", "-t", f"{DUR:.3f}", a.pista],
                   check=True, capture_output=True)
    print("OK", a.pista)
print("OK", "solo pista" if a.sin_video else a.out)
