"""Monta el MP4 final 1080x1920 a 60 fps desde blender/render/final60.

    python3 work/final_v4.py [--out out/Armero-v4-final.mp4]

Clips 06 y 11 (24 fps) pasan a 60 fps con interpolación de movimiento.
Luego llama a work/mezcla_v4.py: voz, efectos y subtítulos sincronizados.
"""
import argparse, json, subprocess
from pathlib import Path

R = Path(__file__).resolve().parents[1]
FPS = 60
ap = argparse.ArgumentParser()
ap.add_argument('--out', default=str(R / 'out/Armero-v4-final.mp4'))
a = ap.parse_args()
shots = json.loads((R / 'work/shots_v4.json').read_text())
TMP = R / 'out/corte_v4_tmp'
TMP.mkdir(parents=True, exist_ok=True)
FMT = 'scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p'
CLIPS = R / 'referencias/storyboard_v4/clips'


def run(cmd):
    subprocess.run(cmd, check=True)


partes = []
for s in shots:
    sid = s['id']
    n = 2 * (s['b'] - s['a'])
    out = TMP / f'f60_{sid}.mp4'
    enc = ['-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-r', str(FPS), '-frames:v', str(n)]
    if sid in ('06_glaciar', '11_huida'):
        src, start = (CLIPS / 'c4_lahar.mp4', 0) if sid == '06_glaciar' else (CLIPS / 'c5_huida.mp4', .5)
        run(['ffmpeg', '-y', '-ss', str(start), '-i', str(src), '-vf',
             'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,'
             f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,tpad=stop_mode=clone:stop=-1,setsar=1,format=yuv420p",
             *enc, str(out)])
    else:
        vf = FMT
        if sid == '14_mapa_final':
            fin = (68.4 * 30 - s['a']) / 30 + .2
            vf += f',fade=t=out:st={fin:.3f}:d={n / FPS - fin:.3f}'
        run(['ffmpeg', '-y', '-framerate', str(FPS), '-i',
             str(R / 'blender/render/final60' / sid / 'f%04d.jpg'), '-vf', vf, *enc, str(out)])
    partes.append(out)

lista = TMP / 'lista60.txt'
lista.write_text(''.join(f"file '{p}'\n" for p in partes))
run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', str(lista), '-c', 'copy', str(TMP / 'mudo.mp4')])
cuadros = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0',
                             '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', str(TMP / 'mudo.mp4')],
                            capture_output=True, text=True).stdout.strip())
assert cuadros == 4200, f'Se esperaban 4200 cuadros y hay {cuadros}'
run(['python3', str(R / 'work/mezcla_v4.py'), '--out', a.out])
print('Final:', a.out, '·', cuadros, 'cuadros a 60 fps')
