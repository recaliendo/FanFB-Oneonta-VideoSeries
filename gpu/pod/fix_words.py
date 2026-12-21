"""Word-level alignment for a short clip (faster-whisper), in the fanfb align schema (lines split at sentence ends)."""
import json, sys, wave
from faster_whisper import WhisperModel
wav, out = sys.argv[1], sys.argv[2]
with wave.open(wav) as w:
    dur = w.getnframes() / w.getframerate()
m = WhisperModel("small.en", device="cuda", compute_type="float16")
segs, _ = m.transcribe(wav, word_timestamps=True, beam_size=5, initial_prompt="Oneonta fantasy football. Lyle, James, Josh Allen.")
words = [{"w": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)} for s in segs for w in s.words]
lines, cur = [], []
for w in words:
    cur.append(w)
    if w["w"][-1:] in ".!?":
        lines.append(cur); cur = []
if cur:
    lines.append(cur)
al = {"sample_rate": 48000, "duration": round(dur, 3), "lines": [
    {"id": f"S{i+1:02d}", "text": " ".join(x["w"] for x in l), "start": l[0]["start"], "end": l[-1]["end"], "words": l} for i, l in enumerate(lines)]}
open(out, "w").write(json.dumps(al, indent=1))
for l in al["lines"]:
    print(l["start"], l["end"], l["text"])
