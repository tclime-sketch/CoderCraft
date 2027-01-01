#!/usr/bin/env python3
"""Reproduce original, non-musical UI textures: filtered noise, no pitched notes."""
from array import array
import math
from pathlib import Path
import random
import sys
import wave

ROOT = Path(__file__).resolve().parents[1]
RATE = 22050


def samples(kind):
    duration = {"tap": .045, "success": .18, "notice": .11}[kind]
    generator = random.Random({"tap": 17, "success": 41, "notice": 63}[kind])
    output = array("h")
    smooth, previous = 0.0, 0.0
    for index in range(round(RATE * duration)):
        t = index / RATE
        noise = generator.uniform(-1, 1)
        smooth += (.16 if kind == "tap" else .05) * (noise - smooth)
        if kind == "tap":
            envelope = min(1, t / .002) * math.exp(-t * 115)
            value = smooth - previous * .45
        else:
            envelope = math.sin(math.pi * t / duration) ** 2
            value = smooth
        previous = smooth
        output.append(round(max(-1, min(1, value * envelope * .65)) * 32767))
    if sys.byteorder != "little":
        output.byteswap()
    return output.tobytes()


def build():
    directory = ROOT / "assets/sounds"
    directory.mkdir(exist_ok=True)
    for name in ("tap", "success", "notice"):
        with wave.open(str(directory / f"{name}.wav"), "wb") as stream:
            stream.setnchannels(1)
            stream.setsampwidth(2)
            stream.setframerate(RATE)
            stream.writeframes(samples(name))


if __name__ == "__main__":
    build()
