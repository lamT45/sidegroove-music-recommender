"""Render synthesized performances of the 1903 O'Neill score melodies.

The music21 O'Neill corpus is a machine-readable transcription aid for the
historical score. No modern performance or arrangement is used.
"""
import json
import math
import re
import subprocess
from pathlib import Path
import numpy as np
import music21
from music21 import converter

ROOT = Path(__file__).resolve().parent
TUNES = [
    ("enchanted", "The Enchanted Valley", "Dreamy", 76),
    ("fare", "Fare You Well", "Warm", 82),
    ("heathy", "The Little Heathy Hill", "Bright", 108),
    ("heart", "The Little Girl of My Heart", "Tender", 78),
    ("fun", "The Fun at Donnybrook", "Bright", 112),
    ("dark", "The Dark Woman of the Glen", "Dreamy", 74),
    ("fair1", "The Little Fair Child · 1st setting", "Tender", 88),
    ("fair2", "The Little Fair Child · 2nd setting", "Tender", 90),
    ("could", "I Could But I Won't", "Warm", 80),
    ("friars", "The Friars’ Hill", "Bright", 104),
]


def main():
    folder = Path(music21.__file__).parent / "corpus" / "oneills1850"
    text = (folder / "0001-0050.abc").read_text(encoding="utf-8")
    entries = re.split(r"(?m)^X:\s*(\d+)\s*\n", text)
    tunes = {int(entries[i]): entries[i+1] for i in range(1, len(entries), 2)}
    out = ROOT / "audio"
    out.mkdir(exist_ok=True)
    catalog = []
    rate = 22050
    for number, (id, title, mood, tempo) in enumerate(TUNES, 1):
        score = converter.parseData("X:"+str(number)+"\n"+tunes[number], format="abc")
        notes = list(score.flatten().notes)
        # Play the printed melody once, without added harmony.
        end = float(score.highestTime)
        audio = np.zeros(int((end * 60/tempo + .5)*rate), dtype=np.float64)
        for note in notes:
            start = float(note.offset)
            if start >= end:
                continue
            duration = min(float(note.duration.quarterLength), end-start)*60/tempo
            if duration <= 0:
                continue
            pitches = note.pitches if note.isChord else [note.pitch]
            n = max(1, int(duration*rate))
            t = np.arange(n)/rate
            envelope = np.minimum(1, t/.018) * np.minimum(1, (n/rate-t)/.045)
            sound = np.zeros(n)
            for pitch in pitches:
                freq = 440 * 2**((pitch.midi-69)/12)
                sound += np.sin(2*np.pi*freq*t) + .22*np.sin(4*np.pi*freq*t) + .07*np.sin(6*np.pi*freq*t)
            pos = int(start*60/tempo*rate)
            length = min(n, len(audio)-pos)
            audio[pos:pos+length] += sound[:length]*envelope[:length]*.32
        peak = np.max(np.abs(audio))
        if peak:
            audio *= .8/peak
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(rate),
                        "-ac", "1", "-i", "pipe:0", "-codec:a", "libmp3lame", "-b:a", "64k",
                        str(out / (id+".mp3"))], input=(audio*32767).astype("<i2").tobytes(), check=True)
        catalog.append({"id": id, "title": title, "genre": "Irish folk", "mood": mood,
                        "instrument": "Synth flute", "tempo": tempo,
                        "energy": round((tempo-60)/100, 2), "score_number": number})
    (ROOT / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
