"""Natural narration: one take per line, each with its own speed and the pause after it.

    python audio_tools/voice_lines.py <clip_dir> [--voice en-US-BrianNeural]
    python audio_tools/voice_lines.py <clip_dir> --elevenlabs [--voice <voice id>] [--speed 0.95]

Reads <clip_dir>/voice_lines.json: [["I'm Theo.", -8, 0.35], ...] = text, speed in % (0 = normal), pause after (s).
Writes script.txt, audio/vo.wav and timings.json, like vo_prep.py, but keeps the pauses. (Do not run
"make_video.py voice" afterwards: that tightens the pauses again.)
"""
import argparse
import asyncio
import base64
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
import wave

import edge_tts
import numpy as np

SR = 48000
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import settings  # noqa: E402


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


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def eleven_takes(lines, voice, speed, d, stability=0.45, style=0.15):
    """Lines are read together in short paragraphs (a pause of 0.55 s or more ends one) so they flow, then cut apart
    at the silences. Returns [(audio, [(start, end, word)])] per line, times relative to that audio."""
    paras, cur = [], []
    for i, ln in enumerate(lines):
        cur.append(i)
        if ln[2] >= 0.55 or i == len(lines) - 1:
            paras.append(cur)
            cur = []
    texts = [" ".join(lines[i][0] for i in p) for p in paras]
    # in a cloud session the network adds the real key; elsewhere it comes from keys.env
    key = settings.key("ELEVENLABS_API_KEY") or "proxy-injected"
    out = []
    for n, (p, text) in enumerate(zip(paras, texts)):
        body = dict(text=text, model_id="eleven_multilingual_v2",
                    voice_settings=dict(stability=stability, similarity_boost=0.8, style=style, speed=speed))
        if n:
            body["previous_text"] = texts[n - 1]
        if n + 1 < len(texts):
            body["next_text"] = texts[n + 1]
        req = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/%s/with-timestamps" % voice,
                                     data=json.dumps(body).encode(),
                                     headers={"xi-api-key": key, "Content-Type": "application/json"})
        try:
            r = json.load(urllib.request.urlopen(req, timeout=60))
        except urllib.error.HTTPError as e:
            raise SystemExit("ElevenLabs said no (HTTP %d): %s" % (e.code, e.read()[:400].decode("utf8", "replace")))
        path = os.path.join(d, "eleven_%02d.mp3" % n)
        open(path, "wb").write(base64.b64decode(r["audio_base64"]))
        x, al = decode(path), r["alignment"]
        assert "".join(al["characters"]) == text, "ElevenLabs changed the text"
        cs, ce = al["character_start_times_seconds"], al["character_end_times_seconds"]
        spans, c = [], 0
        for i in p:
            words = []
            for w in lines[i][0].split():
                c = text.index(w, c)
                words.append((cs[c], ce[c + len(w) - 1], w))
                c += len(w)
            spans.append(words)
        for k, words in enumerate(spans):
            lo = 0.0 if k == 0 else (spans[k - 1][-1][1] + words[0][0]) / 2
            hi = len(x) / SR if k == len(spans) - 1 else (words[-1][1] + spans[k + 1][0][0]) / 2
            out.append((x[int(lo * SR):int(hi * SR)], [(s - lo, e - lo, w) for s, e, w in words]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("--voice")
    ap.add_argument("--elevenlabs", action="store_true")
    ap.add_argument("--speed", type=float, default=0.95, help="ElevenLabs only: 0.7 to 1.2")
    ap.add_argument("--stability", type=float, default=0.45, help="ElevenLabs only: lower = livelier")
    ap.add_argument("--style", type=float, default=0.15, help="ElevenLabs only: higher = more expressive")
    ap.add_argument("--pauses", type=float, default=1.0, help="scale every pause, 0.85 = a bit shorter")
    a = ap.parse_args()
    lines = json.load(open(os.path.join(a.clip, "voice_lines.json"), encoding="utf8"))
    d = os.path.join(a.clip, "audio", "lines")
    os.makedirs(d, exist_ok=True)
    if a.elevenlabs:
        parts = eleven_takes(lines, a.voice or settings.load()["voice"]["elevenlabs_voice"], a.speed, d,
                             a.stability, a.style)
    else:
        marks = asyncio.run(takes(lines, a.voice or "en-US-BrianNeural", d))
        parts = [(decode(os.path.join(d, "%02d.mp3" % i)), m) for i, m in enumerate(marks)]
    norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
    out, words, times, t = [], [], [], 0.0
    for i, ((text, _, pause), (x, wb)) in enumerate(zip(lines, parts)):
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
            times.append([round(t + min(len(x) / SR, max(0, v - i0 / SR)), 3) for v in (s, en)])
        gap = np.zeros(int(pause * a.pauses * SR), np.float32)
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
