import sys, json, numpy as np
from faster_whisper import WhisperModel
a = np.fromfile(sys.argv[1], np.int16).astype(np.float32) / 32768.0
m = WhisperModel('small', device='cpu', compute_type='int8')
segs, info = m.transcribe(a, language='en', word_timestamps=True, beam_size=5)
out = []
for s in segs:
    ws = [{'w': w.word, 's': round(w.start, 2), 'e': round(w.end, 2)} for w in s.words]
    out.append({'s': round(s.start, 2), 'e': round(s.end, 2), 'text': s.text, 'words': ws})
    print(f"{s.start:6.2f}-{s.end:6.2f} {s.text}")
json.dump(out, open(sys.argv[2], 'w'), indent=1)
