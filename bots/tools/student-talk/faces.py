"""faces.py proxy.mp4 out.json: YuNet faces every 0.25 s on the 720x1280 SDR proxy (boxes in proxy px)."""
import sys, json, cv2
cap = cv2.VideoCapture(sys.argv[1]); fps = cap.get(cv2.CAP_PROP_FPS); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
det = cv2.FaceDetectorYN.create('models/yunet.onnx', '', (720, 1280), 0.6, 0.3, 50)
out = []; step = max(1, round(fps / 4)); k = 0
while True:
    ok = cap.grab()
    if not ok: break
    if k % step == 0:
        ok, im = cap.retrieve()
        _, f = det.detect(im)
        out.append({'t': round(k / fps, 3), 'faces': [[round(float(v), 1) for v in r[:4]] + [round(float(r[14]), 2)] for r in (f if f is not None else [])]})
    k += 1
json.dump(out, open(sys.argv[2], 'w')); print(len(out), 'samples', fps)
