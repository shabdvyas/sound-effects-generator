#!/usr/bin/env python3
"""Sound Effects Generator - synthesise classic sound effects as WAV files.

Laser, explosion, beep, doorbell, sweep, coin and alarm sounds, all
synthesised with stdlib wave + math. No recordings or downloads.
"""
import argparse
import math
import random
import struct
import wave

EFFECTS = ["laser", "explosion", "beep", "doorbell", "sweep", "coin", "alarm"]


def _write(path, samples, sample_rate=44100):
    data = b"".join(struct.pack("<h", max(-32768, min(32767, int(s * 32767)))) for s in samples)
    with wave.open(path, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(data)
    return path


def _tone(freq_fn, duration, volume=0.6, sample_rate=44100):
    frames = int(duration * sample_rate)
    out = []
    for i in range(frames):
        t = i / sample_rate
        env = 1.0 - (i / frames) * 0.7
        out.append(volume * env * math.sin(2 * math.pi * freq_fn(t, duration) * t))
    return out


def generate(effect, path):
    sr = 44100
    if effect == "laser":
        samples = _tone(lambda t, d: 1800 - 1600 * (t / d), 0.4)
    elif effect == "explosion":
        rng = random.Random(7)
        frames = int(1.2 * sr)
        samples = [(rng.uniform(-1, 1) * 0.8 * (1 - i / frames) ** 2) for i in range(frames)]
    elif effect == "beep":
        samples = _tone(lambda t, d: 880, 0.3)
    elif effect == "doorbell":
        first = _tone(lambda t, d: 659.25, 0.5)
        second = _tone(lambda t, d: 523.25, 0.8)
        samples = first + second
    elif effect == "sweep":
        samples = _tone(lambda t, d: 200 + 1800 * (t / d), 0.8)
    elif effect == "coin":
        first = _tone(lambda t, d: 988, 0.12)
        second = _tone(lambda t, d: 1319, 0.4)
        samples = first + second
    elif effect == "alarm":
        samples = []
        for cycle in range(3):
            samples += _tone(lambda t, d: 700, 0.25)
            samples += [0.0] * int(0.15 * sr)
    else:
        raise ValueError(f"Unknown effect: {effect}")
    return _write(path, samples, sr)


def main():
    p = argparse.ArgumentParser(description="Sound Effects Generator - synthesise SFX as WAV.")
    p.add_argument("--effect", default="laser", choices=EFFECTS, help="Sound effect (default: laser)")
    p.add_argument("--output", default="effect.wav", help="Output WAV file (default: effect.wav)")
    p.add_argument("--list", action="store_true", help="List available effects")
    args = p.parse_args()

    if args.list:
        print("Available effects: " + ", ".join(EFFECTS))
        return
    generate(args.effect, args.output)
    print(f"Generated '{args.effect}' sound effect -> {args.output}")


if __name__ == "__main__":
    main()
