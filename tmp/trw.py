import sys,json,os
from faster_whisper import WhisperModel
m=WhisperModel('base.en',device='cpu',compute_type='int8')
out={}
for line in open('nc_short.txt'):
    n,f=line.split()
    if os.path.exists(f'tr/{n}.json'): continue
    segs,_=m.transcribe(f'v/{n}.mp4',word_timestamps=True)
    W=[[round(w.start,2),round(w.end,2),w.word.strip()] for s in segs for w in s.words]
    json.dump(W,open(f'tr/{n}.json','w'))
    print(n,len(W),flush=True)
