#!/usr/bin/env python3
"""Dry run by default. Generates source audio only; never publishes or mixes."""
import argparse, hashlib, json, os, re, sys, urllib.request, urllib.parse, subprocess
from pathlib import Path

def valid_id(x):
    return isinstance(x,str) and bool(re.fullmatch(r'[a-zA-Z0-9_-]+',x))

def jobs(m):
    assert valid_id(m['episode_id']), 'ID de episodio inválido'
    assert m['language'] in ('es','en','pt','fr','de'), 'Idioma no configurado'
    assert m['clips'], 'No hay clips'
    ids=set(); cues=set(); out=[]
    for c in m['clips']:
        assert valid_id(c['id']) and c['id'] not in ids, 'ID de clip inválido o duplicado'
        ids.add(c['id'])
        assert c['narration'].strip() and c['estimated_duration_s']>0, 'Narración o duración inválida'
        for s in c.get('sfx',[]):
            assert valid_id(s['id']) and s['id'] not in cues, 'ID de efecto inválido o duplicado'
            cues.add(s['id'])
            assert s['prompt'].strip() and 0.5<=s['duration_s']<=30, 'Duración de efecto fuera de rango'
            assert 0<=s['offset_s']<c['estimated_duration_s'], 'Offset fuera del clip estimado'
            assert -60<=s['gain_db']<=0 and isinstance(s['loop'],bool), 'Ganancia o loop inválido'
            out.append((f"sfx/{c['id']}/{s['id']}.mp3",'/sound-generation',dict(text=s['prompt'],duration_seconds=s['duration_s'],loop=s['loop'],model_id='eleven_text_to_sound_v2')))
    voice_id=m['voice_id']
    assert valid_id(voice_id), 'Voice ID inválido'
    out.insert(0,(f"voice/{m['language']}.mp3",f"/text-to-speech/{voice_id}",dict(text='\n\n'.join(c['narration'] for c in m['clips']),model_id=m.get('voice_model','eleven_multilingual_v2'))))
    if m.get('music'):
        music=m['music']
        assert music['prompt'].strip() and 3<=music['duration_s']<=600, 'Música fuera de rango'
        out.append(('music/score.mp3','/music',dict(prompt=music['prompt'],music_length_ms=round(music['duration_s']*1000),force_instrumental=True)))
    return out

def fingerprint(endpoint, payload):
    return hashlib.sha256(json.dumps([endpoint,payload,'mp3_44100_128'],sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def existing(p, digest):
    meta=p.with_suffix('.json')
    try:
        return p.stat().st_size>0 and json.loads(meta.read_text())['hash']==digest
    except (OSError,ValueError,KeyError): return False

def main():
    a=argparse.ArgumentParser()
    a.add_argument('manifest',type=Path)
    a.add_argument('--execute',action='store_true')
    a.add_argument('--max-requests',type=int,default=0)
    args=a.parse_args()
    m=json.loads(args.manifest.read_text())
    root=args.manifest.resolve().parent/'audio'
    work=[(root/rel,ep,data,fingerprint(ep,data)) for rel,ep,data in jobs(m)]
    pending=[j for j in work if not existing(j[0],j[3])]
    for p,ep,data,d in work:
        print(('CACHE' if existing(p,d) else 'PENDIENTE'),p.relative_to(root), len(data.get('text','')) if ep.startswith('/text-to-speech/') else data.get('duration_seconds',data.get('music_length_ms',0)))
    print(f'{len(pending)} solicitudes nuevas; {len(work)-len(pending)} reutilizadas. No es una estimación de créditos.')
    if not args.execute: return
    if len(pending)>args.max_requests: raise SystemExit('Límite de solicitudes excedido; no se generó audio.')
    if not pending: return
    if m['voice_id'].startswith('REPLACE_'): raise SystemExit('Configura una voz aprobada.')
    key=os.environ.get('ELEVENLABS_API_KEY')
    if not key: raise SystemExit('Falta ELEVENLABS_API_KEY.')
    for p,ep,data,d in pending:
        if p.exists(): raise SystemExit(f'{p} existe con otro hash. Usa un nuevo directorio de versión; no se sobrescribe.')
    for p,ep,data,d in pending:
        req=urllib.request.Request('https://api.elevenlabs.io/v1'+ep+'?output_format=mp3_44100_128',data=json.dumps(data).encode(),headers={'xi-api-key':key,'Content-Type':'application/json','Accept':'audio/mpeg'})
        try:
            with urllib.request.urlopen(req,timeout=240) as response:
                audio=response.read()
                content_type=response.headers.get('Content-Type','')
                receipt={k:response.headers.get(k) for k in ('request-id','character-cost','x-character-count','song-id')}
            if not audio or not content_type.startswith(('audio/','application/octet-stream')): raise ValueError('Respuesta no es audio')
            p.parent.mkdir(parents=True,exist_ok=True)
            temp=p.with_suffix('.partial.mp3')
            temp.write_bytes(audio)
            subprocess.run(['ffprobe','-v','error','-show_entries','format=duration',str(temp)],check=True,stdout=subprocess.DEVNULL)
            p.with_suffix('.json').write_text(json.dumps({'hash':d,'endpoint':ep,'receipt':receipt},indent=2))
            temp.replace(p)
            print('OK',p.relative_to(root))
        except Exception as e:
            raise SystemExit(f'Error en {p.name}: {type(e).__name__}. Detenido; verifica el cargo antes de reintentar.')
if __name__=='__main__': main()
