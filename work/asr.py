import json,sys
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8")
segs,info=m.transcribe("voice/voice.mp3",language="es",word_timestamps=True,initial_prompt=open("work/script.txt").read())
words=[]
for s in segs:
    for w in s.words: words.append({"w":w.word.strip(),"s":round(w.start,3),"e":round(w.end,3)})
json.dump(words,open("work/words.json","w"),ensure_ascii=False,indent=0)
print(len(words), words[-1])
