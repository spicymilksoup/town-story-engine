"""Natural narration: one take per line, each with its own speed and the pause after it.

    python audio_tools/voice_lines.py <clip_dir> [--voice en-US-BrianNeural]

Reads <clip_dir>/voice_lines.json: [["I'm Theo.", -8, 0.35], ...] = text, speed in % (0 = normal), pause after (s).
Writes script.txt, audio/vo.wav and timings.json, like vo_prep.py, but keeps the pauses. (Do not run
"make_video.py voice" afterwards: that tightens the pauses again.)
"""
import argparse
import asyncio
import json
import os
import re
import subprocess
import wave

import edge_tts
import numpy as np

SR = 48000


async def take(text, rate, voice, path):
    for attempt in range(4):
        try:
            words = []
            with open(path, "wb") as f:
                c = edge_tts.Communicate(text, voice, rate="%+d%%" % rate, boundary="WordBoundary",
                                         proxy=os.environ.get("HTTPS_PROXY"))
                async for m in c.stream():
                    if m["type"] == "audio":
                        f.write(m["data"])
                    elif m["type"] == "WordBoundary":
                        words.append((m["offset"] / 1e7, (m["offset"] + m["duration"]) / 1e7, m["text"]))
            return words
        except Exception:  # noqa: BLE001  (the free service drops a connection now and then)
            if attempt == 3:
                raise
            await asyncio.sleep(2 * (attempt + 1))


async def takes(lines, voice, d):
    sem = asyncio.Semaphore(3)

    async def one(i, ln):
        async with sem:
            return await take(ln[0], ln[1], voice, os.path.join(d, "%02d.mp3" % i))
    return await asyncio.gather(*[one(i, ln) for i, ln in enumerate(lines)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("--voice", default="en-US-BrianNeural")
    a = ap.parse_args()
    lines = json.load(open(os.path.join(a.clip, "voice_lines.json"), encoding="utf8"))
    d = os.path.join(a.clip, "audio", "lines")
    os.makedirs(d, exist_ok=True)
    marks = asyncio.run(takes(lines, a.voice, d))
    norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
    out, words, times, t = [], [], [], 0.0
    for i, ((text, _, pause), wb) in enumerate(zip(lines, marks)):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(d, "%02d.mp3" % i), "-f", "f32le", "-ar",
                              str(SR), "-ac", "1", "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32)
        hop = SR // 100
        e = np.sqrt(np.mean(x[: len(x) // hop * hop].reshape(-1, hop) ** 2, axis=1))
        loud = np.nonzero(e > max(e.max() * 0.006, 1e-4))[0]
        i0, i1 = max(0, (loud[0] - 3) * hop), min(len(x), (loud[-1] + 9) * hop)   # keep soft starts and endings
        x = x[i0:i1].copy()
        f = int(0.012 * SR)
        x[:f] *= np.linspace(0, 1, f)
        x[-f:] *= np.linspace(1, 0, f)
        toks = text.split()
        got = [w for w in wb if norm(w[2])]
        if [norm(k) for k in toks] != [norm(w[2]) for w in got]:
            raise SystemExit("word marks do not match line %d: %s / %s" % (i, toks, [w[2] for w in got]))
        for k, (s, en, _) in zip(toks, got):
            words.append(k)
            times.append([round(t + max(0, s - i0 / SR), 3), round(t + max(0, en - i0 / SR), 3)])
        gap = np.zeros(int(pause * SR), np.float32)
        out += [x, gap]
        t += (len(x) + len(gap)) / SR
    y = np.concatenate(out)
    w = wave.open(os.path.join(a.clip, "audio", "vo.wav"), "w")
    w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
    w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    w.close()
    json.dump(dict(words=words, times=times, duration=round(len(y) / SR, 3)),
              open(os.path.join(a.clip, "timings.json"), "w"), indent=0)
    open(os.path.join(a.clip, "script.txt"), "w", encoding="utf8").write(" ".join(ln[0] for ln in lines))
    print("%.1f s, %d words, %.2f words per second" % (len(y) / SR, len(words), len(words) / (len(y) / SR)))


if __name__ == "__main__":
    main()
