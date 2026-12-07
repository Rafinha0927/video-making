"""Ensambla los 14 planos y conserva la mezcla aprobada de Armero-v4.mp4.

Ejecutar con Python y Pillow después de movimiento_v4.py y preview_lahar.py.
"""
import json
import re
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SHOTS = json.loads((ROOT / "work/shots_v4.json").read_text())
PREVIEWS = ROOT / "blender/previas/v4"
SIZE = (540, 960)
FPS = 30


def frame(timecode):
    hours, minutes, seconds, ms = map(int, re.split("[:,]", timecode))
    return round((hours * 3600 + minutes * 60 + seconds + ms / 1000) * FPS)


def captions():
    font_path = Path("/System/Library/Fonts/Supplemental/Arial Black.ttf")
    font = ImageFont.truetype(str(font_path) if font_path.exists() else "DejaVuSans-Bold.ttf", 32)
    cues = {}
    for block in (ROOT / "work/subtitulos_v4.srt").read_text().strip().split("\n\n"):
        lines = block.splitlines()
        start, end = map(frame, lines[1].split(" --> "))
        rows = [""]
        for word in " ".join(lines[2:]).split():
            candidate = (rows[-1] + " " + word).strip()
            if font.getlength(candidate) > 458:
                rows.append(word)
            else:
                rows[-1] = candidate
        overlay = Image.new("RGBA", (540, 160))
        draw = ImageDraw.Draw(overlay)
        for index, row in enumerate(rows):
            y = 80 + (index - (len(rows)-1)/2) * 44
            draw.text((257, y), row, font=font, anchor="mm", fill="#ffe3b6",
                      stroke_width=4, stroke_fill="#211514")
        for f in range(start, end):
            cues[f] = overlay
    return cues


def clip_frames(number, count):
    clip = "c4_lahar.mp4" if number == 6 else "c5_huida.mp4"
    src = ROOT / "referencias/storyboard_v4/clips" / clip
    cmd = ["ffmpeg", "-v", "error", "-ss", "0" if number == 6 else "0.5",
           "-i", str(src), "-vf", "fps=30,scale=540:960:force_original_aspect_ratio=increase,crop=540:960",
           "-frames:v", str(count), "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1"]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        for _ in range(count):
            yield Image.frombytes("RGB", SIZE, proc.stdout.read(540*960*3))
        if proc.wait():
            raise RuntimeError(clip)


def shot_frames(number, shot):
    count = shot["b"] - shot["a"]
    if number in (6, 11):
        yield from clip_frames(number, count)
        return
    step = 1 if number in (7, 8, 12) else 2
    folder = ROOT / "blender/render" / ("v4" if step == 1 else "movimiento") / shot["id"]
    for i in range(0, count, step):
        with Image.open(folder / f"f{i+1:04}.jpg") as src:
            pose = src.convert("RGB")
        if pose.size != SIZE:
            pose = pose.resize(SIZE, Image.Resampling.LANCZOS)
        for _ in range(min(step, count-i)):
            yield pose.copy()


def assemble():
    cues = captions()
    output = PREVIEWS / "Armero-animado.mp4"
    temporary = output.with_suffix(".partial.mp4")
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", "540x960", "-r", str(FPS), "-i", "pipe:0", "-i", str(PREVIEWS / "Armero-v4.mp4"),
           "-map", "0:v", "-map", "1:a:0", "-c:a", "copy", "-c:v", "libx264",
           "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(temporary)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
        for number, shot in enumerate(SHOTS, 1):
            for f, image in enumerate(shot_frames(number, shot), shot["a"]):
                if f in cues:
                    # Dejar visibles el cuaderno y el abrazo.
                    center = {2: 742, 13: 741}.get(number, 670)
                    image.paste(cues[f], (0, center-80), cues[f])
                if number == 14 and f >= 2058:
                    image = Image.blend(image, Image.new("RGB", SIZE), (f-2058)/41)
                encoder.stdin.write(image.tobytes())
            print(shot["id"], f+1, flush=True)
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Error de codificación")
    temporary.replace(output)


if __name__ == "__main__":
    assemble()
