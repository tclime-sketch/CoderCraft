#!/usr/bin/env python3
"""Author 'Quiet Orbit': original, melody-free ambient pads for Codercraft.

Build-time only: numpy and ffmpeg. No recorded source material or music samples.
All notes below were chosen for this project, not transcribed from another work.
The checked-in Ogg is decoded locally; users never run this synthesis script.
"""
from pathlib import Path
import subprocess
import tempfile
import wave
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RATE, DURATION = 22050, 96


def compose():
    time = np.arange(RATE * DURATION, dtype=np.float64) / RATE
    result = np.zeros((len(time), 2), dtype=np.float64)
    # Slow, overlapping extended harmonies; no tune, beat, vocals or percussion.
    voicings = [(52, 59, 63, 66, 68), (49, 56, 59, 63, 66),
                (45, 52, 56, 59, 61), (47, 54, 56, 61, 64)]
    for chord, notes in enumerate(voicings):
        distance = (time - chord * 24 + DURATION / 2) % DURATION - DURATION / 2
        envelope = np.where(np.abs(distance) < 24, .5 + .5 * np.cos(np.pi * distance / 24), 0)
        for voice, midi in enumerate(notes):
            frequency = 440 * 2 ** ((midi - 69) / 12)
            for channel, detune in enumerate((-.0018, .0018)):
                # Integer cycle counts keep oscillators continuous at the loop.
                base = round(frequency * (1 + detune) * DURATION) / DURATION
                phase = voice * .83 + chord * .31 + channel * .17
                drift = .12 * np.sin(2 * np.pi * time / DURATION + phase)
                tone = (np.sin(2 * np.pi * base * time + drift + phase)
                        + .18 * np.sin(4 * np.pi * base * time + phase)
                        + .035 * np.sin(6 * np.pi * base * time + phase))
                breath = .88 + .12 * np.cos(2 * np.pi * time / 48 + voice)
                result[:, channel] += tone * envelope * breath * (.052 if voice else .065)
    # Circular, filtered delay tails: both the waveform and the ambience loop.
    dry = result.copy()
    for seconds, gain in ((.37, .16), (.73, .10), (1.19, .06), (1.83, .035)):
        result += np.roll(dry[:, ::-1], round(seconds * RATE), axis=0) * gain
    result -= result.mean(axis=0)
    result *= .62 / max(.62, np.max(np.abs(result)))
    return (result * 32767).astype("<i2")


def build():
    destination = ROOT / "assets/music/quiet-orbit.ogg"
    destination.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        source = Path(temporary) / "quiet-orbit.wav"
        with wave.open(str(source), "wb") as stream:
            stream.setnchannels(2)
            stream.setsampwidth(2)
            stream.setframerate(RATE)
            stream.writeframes(compose().tobytes())
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(source),
                        "-c:a", "libvorbis", "-q:a", "4", "-metadata",
                        "title=Quiet Orbit", "-metadata", "artist=Codercraft",
                        str(destination)], check=True)
    print(destination)


if __name__ == "__main__":
    build()
