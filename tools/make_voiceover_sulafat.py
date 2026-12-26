"""Re-voice the Whisker Pact walkthrough in Gemini's Sulafat voice, on your own machine.

Usage (from the repo root):
    export GEMINI_API_KEY=...            # your key, never commit it
    python tools/make_voiceover_sulafat.py demo/whisker_pact_captioned_silent.mp4 demo/narration.json out.mp4

Needs: Python 3.10+, ffmpeg on PATH, internet. Uses only the standard library.
narration.json: {"segments": [{"start": seconds, "duration": seconds, "text": "..."}], "total": seconds}
Optional env: TTS_MODEL (default gemini-2.5-flash-preview-tts), TTS_VOICE (default Sulafat).
"""
import base64
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
import wave

MODEL = os.environ.get("TTS_MODEL", "gemini-2.5-flash-preview-tts")
VOICE = os.environ.get("TTS_VOICE", "Sulafat")
SR = 24000


def tts(text: str) -> bytes:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    body = {
        "contents": [{"parts": [{"text": "Say warmly and clearly, at a calm presenter's pace: " + text}]}],
        "generationConfig": {"responseModalities": ["AUDIO"],
                             "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}}},
    }
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                data = json.loads(r.read())
            return base64.b64decode(data["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
        except Exception as e:  # noqa: BLE001
            if attempt == 2:
                raise SystemExit(f"TTS failed: {e}. Check the key, the model name (TTS_MODEL) and the voice name.")
            time.sleep(3)


def main(video, narration, out):
    with open(narration, encoding="utf-8") as f:
        spec = json.load(f)
    total = spec["total"]
    track = bytearray(int(total * SR) * 2)  # 16-bit mono silence
    for i, seg in enumerate(spec["segments"], 1):
        print(f"[{i}/{len(spec['segments'])}] {seg['text'][:60]}...")
        pcm = tts(seg["text"])
        start = int((seg["start"] + 0.35) * SR) * 2
        room = int(seg["duration"] * SR) * 2 - int(0.5 * SR) * 2
        if len(pcm) > room:
            print(f"  note: segment {i} voice is {len(pcm) / 2 / SR:.1f}s, longer than its slide; it will be trimmed")
            pcm = pcm[:room]
        track[start:start + len(pcm)] = pcm
    tmp = tempfile.mkdtemp()
    wav = os.path.join(tmp, "voice.wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(bytes(track))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", out], check=True)
    print("done:", out)


if __name__ == "__main__":
    if len(sys.argv) != 4 or not os.environ.get("GEMINI_API_KEY"):
        print(__doc__)
        sys.exit(1)
    main(*sys.argv[1:])
