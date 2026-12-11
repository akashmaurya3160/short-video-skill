"""blocky-3d-shorts / sfx.py: every sound effect, synthesised with numpy + scipy, or a real clip you drop in.

Reads the cue list from shared/beats.py (the same beat times the picture uses), makes each sound,
pans and mixes them, masters the mix to -14 LUFS (what YouTube plays everything at) and writes a 48 kHz
stereo WAV, plus audio/sound_plan.md: every cue with its time, frame, what it should sound like and the
file name a real clip would use.

Real clips beat synthesis (armor-test-studio ships no synthesised audio at all for that reason). Put a clip
named after the cue in <project>/sfx/ (this short only) or <skill>/sounds/ (every short): shotgun.wav,
pump.mp3, buzzer.ogg ... (wav, mp3, ogg, flac or m4a). shotgun_1.wav, shotgun_2.wav rotate between uses.
burst_round.wav is placed once per SMG round. Free sources: Pixabay sound effects (no attribution), your
own phone recordings. Cues with no clip fall back to the synthesised sound, so a partial library is fine.

    python sfx.py --project ../../projects/armor-test          # -> <project>/audio/sfx.wav + sound_plan.md
    python sfx.py --audition C:/tmp/sfx_lab                     # one WAV per sound, to listen to

Approach after claude-animated-shorts (MIT): small DSP helpers, one function per sound, a light
room reverb on the mix and a peak limiter. Every sound is rewritten here for this format.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

import numpy as np
from scipy import signal
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', 'shared')))
import beats as BT  # noqa: E402

SR = 48000
RNG = np.random.default_rng(7)


# ---------------------------------------------------------------- helpers
def t_(dur):
    return np.arange(int(dur * SR)) / SR


def noise(dur):
    return RNG.standard_normal(int(dur * SR))


def env(dur, attack=0.002, decay=0.2, hold=0.0, curve=1.0):
    """Attack, optional hold, then exponential-ish decay to silence at dur."""
    t = t_(dur)
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    d = np.where(t < attack + hold, 1.0, np.exp(-(t - attack - hold) / max(decay, 1e-4)))
    return (a * d) ** curve


def _sos(kind, f, order=4):
    f = np.atleast_1d(f) / (SR / 2)
    f = np.clip(f, 1e-4, 0.999)
    return signal.butter(order, f if len(f) > 1 else f[0], btype=kind, output='sos')


def lp(x, f, order=4):
    return signal.sosfilt(_sos('lowpass', f, order), x)


def hp(x, f, order=4):
    return signal.sosfilt(_sos('highpass', f, order), x)


def bp(x, lo, hi, order=3):
    return signal.sosfilt(_sos('bandpass', (lo, hi), order), x)


def sweep_bp(x, f0, f1, q=3.0, steps=48):
    """Band-pass whose centre glides f0 -> f1 (log), processed in short overlapping blocks."""
    n = len(x)
    out = np.zeros(n)
    hop = max(1, n // steps)
    win = np.hanning(2 * hop)
    for i in range(0, n, hop):
        c = f0 * (f1 / f0) ** (i / max(1, n - 1))
        seg = x[max(0, i - hop):i + hop]
        y = bp(seg, c / (1 + 1 / q), c * (1 + 1 / q), 2)
        w = win[:len(y)] if len(y) == len(win) else np.hanning(len(y))
        out[max(0, i - hop):max(0, i - hop) + len(y)] += y * w
    return out


def tone(freq, dur, kind='sine'):
    """freq may be a number or an array (glide). Returns the waveform."""
    n = int(dur * SR)
    f = np.full(n, float(freq)) if np.isscalar(freq) else np.asarray(freq, float)[:n]
    ph = 2 * np.pi * np.cumsum(f) / SR
    if kind == 'sine':
        return np.sin(ph)
    if kind == 'square':
        return np.sign(np.sin(ph))
    if kind == 'saw':
        return 2 * ((ph / (2 * np.pi)) % 1.0) - 1
    if kind == 'tri':
        return 2 * np.abs(2 * ((ph / (2 * np.pi)) % 1.0) - 1) - 1
    raise ValueError(kind)


def glide(f0, f1, dur, curve='exp'):
    t = np.linspace(0, 1, int(dur * SR))
    return f0 * (f1 / f0) ** t if curve == 'exp' else f0 + (f1 - f0) * t


def ping(freq, dur=0.25, decay=0.06, partials=((1, 1.0),)):
    out = np.zeros(int(dur * SR))
    for mult, amp in partials:
        out += amp * tone(freq * mult, dur) * env(dur, 0.0005, decay / mult ** 0.5)
    return out


def norm(x, peak=1.0):
    m = np.max(np.abs(x)) or 1.0
    return x * (peak / m)


def place(dst, src, at):
    i = int(at * SR)
    if i >= len(dst) or i + len(src) <= 0:
        return
    s0 = max(0, -i)
    i = max(0, i)
    n = min(len(src) - s0, len(dst) - i)
    dst[i:i + n] += src[s0:s0 + n]


def cat(*parts_at, dur):
    out = np.zeros(int(dur * SR))
    for at, x in parts_at:
        place(out, x, at)
    return out


# ---------------------------------------------------------------- the sounds
def click(bright=3500, dur=0.05):
    x = bp(noise(dur), bright * 0.6, min(bright * 1.8, 20000)) * env(dur, 0.0003, 0.006)
    return x + 0.5 * ping(bright * 0.55, dur, 0.012)


def s_equip():                       # leather pulled on: rustle and a soft thump
    d = 0.32
    rust = bp(noise(d), 900, 4500) * env(d, 0.02, 0.07) * (0.6 + 0.4 * np.abs(np.sin(t_(d) * 70)))
    thump = tone(glide(140, 70, d), d) * env(d, 0.002, 0.05)
    return norm(rust * 0.8 + thump * 0.7)


def s_pump():                        # shotgun pump: back, then forward
    return norm(cat((0.0, click(2600)), (0.02, bp(noise(0.12), 500, 2500) * env(0.12, 0.01, 0.04) * 0.4),
                    (0.17, click(3200)), (0.19, tone(glide(180, 90, 0.08), 0.08) * env(0.08, 0.001, 0.02)),
                    dur=0.35))


def boom(dur, body=55, crack=6000, tail=0.35):
    t = t_(dur)
    bang = lp(noise(dur), crack) * env(dur, 0.0005, tail * 0.35)
    sub = tone(glide(body * 2.2, body * 0.7, dur), dur) * env(dur, 0.001, tail * 0.6)
    snap = hp(noise(dur), 2500) * env(dur, 0.0002, 0.01)
    rumble = lp(noise(dur), 180) * env(dur, 0.01, tail) * 2.5
    return norm(bang + 1.4 * sub + 0.6 * snap + rumble) * (1 - np.exp(-t * 4000))


def s_shotgun():                     # shotgun blast: a deep boom with a sharp crack on top
    return boom(1.0, 50, 5000, 0.45)


def s_rip():                         # fabric/leather tearing
    d = 0.45
    crackle = (RNG.random(int(d * SR)) < 0.02).astype(float) * RNG.uniform(0.3, 1, int(d * SR))
    crackle = lp(crackle, 6000) + 0.35 * bp(noise(d), 1200, 5000)
    shape = env(d, 0.01, 0.16) * (0.6 + 0.4 * np.sin(t_(d) * 2 * np.pi * 9) ** 2)
    return norm(crackle * shape)


def s_splat():                       # wet splat
    d = 0.4
    body = lp(noise(d), 700) * env(d, 0.001, 0.07)
    blob = tone(glide(320, 90, d), d) * env(d, 0.001, 0.05)
    drops = sum(ping(RNG.uniform(500, 900), d, 0.02) * 0.2 for _ in range(1))
    return norm(body * 1.2 + blob * 0.7 + drops)


def s_drip():                        # single drop: fast upward chirp
    d = 0.12
    return norm(tone(glide(700, 1700, d), d) * env(d, 0.001, 0.025))


def s_buzzer():                      # wrong-answer buzzer
    d = 0.7
    x = tone(110, d, 'square') + tone(117, d, 'square') + 0.4 * tone(55, d, 'saw')
    return norm(lp(x, 1800) * env(d, 0.005, 1.0, hold=0.55) * np.clip((d - t_(d)) / 0.05, 0, 1))


def metal_hit(base=520, dur=0.9, decay=0.35):
    parts = ((1, 1.0), (2.58, 0.6), (4.25, 0.45), (6.1, 0.3), (8.4, 0.18))
    x = ping(base, dur, decay, parts)
    return x + 0.6 * click(4500, dur)


def s_clank():                       # armor plates clank on
    return norm(cat((0.0, metal_hit(480, 0.8, 0.25)), (0.07, metal_hit(690, 0.7, 0.18) * 0.6), dur=0.9))


def s_cock():                        # SMG charging handle
    return norm(cat((0.0, click(3000)), (0.015, bp(noise(0.08), 700, 3000) * env(0.08, 0.005, 0.03) * 0.5),
                    (0.09, click(4200)), dur=0.2))


def s_burst(start=0.0, rounds=16, gap=0.081, **_):   # SMG burst: 16 sharp rounds 0.08 s apart
    d = rounds * gap + 0.9
    out = np.zeros(int(d * SR))
    for i in range(rounds):
        shot = boom(0.22, 85, 7000, 0.12) * 0.9
        place(out, shot, i * gap + RNG.uniform(-0.003, 0.003))
        place(out, metal_hit(RNG.uniform(900, 1500), 0.3, 0.06) * 0.25, i * gap + 0.012)   # hits the plate
        if RNG.random() < 0.35:                                                              # ricochet whine
            rd = 0.35
            ric = tone(glide(RNG.uniform(3200, 4200), RNG.uniform(1300, 1800), rd), rd) * env(rd, 0.004, 0.12)
            place(out, ric * 0.18, i * gap + 0.03)
    return norm(out)


def s_chime():                       # pass: bright two-step bell
    d = 0.9
    bell = lambda f: ping(f, d, 0.35, ((1, 1.0), (2.0, 0.35), (3.01, 0.18), (4.2, 0.08)))
    return norm(cat((0.0, bell(1046.5)), (0.09, bell(1318.5)), (0.18, bell(1568.0) * 0.9), dur=1.1))


def s_clatter():                     # spent casings / fragments on the floor
    d = 0.8
    out = np.zeros(int(d * SR))
    for i in range(9):
        place(out, ping(RNG.uniform(2500, 5200), 0.12, 0.02, ((1, 1), (2.7, 0.4))) * RNG.uniform(0.3, 1),
              RNG.uniform(0, 0.55))
    return norm(out)


def s_shimmer():                     # diamond sparkle
    d = 1.0
    out = np.zeros(int(d * SR))
    for i in range(14):
        f = RNG.uniform(2400, 6400)
        place(out, ping(f, 0.4, 0.09) * RNG.uniform(0.3, 1), RNG.uniform(0, 0.7))
    return norm(out * env(d, 0.05, 0.5) + 0.15 * hp(noise(d), 7000) * env(d, 0.2, 0.25))


def s_bolt():                        # bolt action
    return norm(cat((0.0, click(2400)), (0.03, bp(noise(0.15), 500, 2200) * env(0.15, 0.01, 0.05) * 0.5),
                    (0.2, click(3600)), dur=0.35))


def s_build():                       # tension riser before the sniper shot
    d = 0.6
    swell = sweep_bp(noise(d), 300, 3500, 2.5) * np.linspace(0.1, 1, int(d * SR)) ** 2
    pitch = tone(glide(180, 720, d), d, 'saw') * np.linspace(0, 1, int(d * SR)) ** 3 * 0.25
    return norm(swell + lp(pitch, 3000))


def s_sniper():                      # sniper shot: a huge crack with a long rolling tail
    x = boom(1.8, 40, 8000, 0.8)
    echo = np.zeros_like(x)
    place(echo, lp(x, 1500) * 0.35, 0.18)
    place(echo, lp(x, 900) * 0.18, 0.42)
    return norm(x + echo)


def s_drone():                       # slow-motion low drone
    d = 2.2
    x = tone(45, d) + 0.6 * tone(67.5, d) + 0.3 * tone(90.7, d, 'tri')
    wob = 1 + 0.15 * np.sin(2 * np.pi * 0.7 * t_(d))
    return norm(lp(x * wob, 400) * env(d, 0.35, 0.6, hold=1.0))


def s_grind():                       # metal grinding as the round pushes in
    d = 1.4
    carrier = tone(glide(380, 260, d), d, 'saw')
    gr = bp(noise(d), 800, 4000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 23 * t_(d))))
    return norm((lp(carrier, 2500) * 0.5 + gr) * env(d, 0.08, 0.6, hold=0.5))


def s_pop():                         # cork-like mouth pop
    d = 0.1
    return norm(tone(glide(420, 140, d), d) * env(d, 0.0008, 0.018) + 0.3 * click(1500, d))


def s_whoosh():                      # something flies past the camera
    d = 0.7
    shape = np.sin(np.linspace(0, np.pi, int(d * SR))) ** 2
    return norm(sweep_bp(noise(d), 350, 2800, 2.0) * shape * np.linspace(0.6, 1, int(d * SR)))


def s_boing():                       # spring wobble
    d = 0.6
    f = 230 * (1 + 0.35 * np.sin(2 * np.pi * 14 * t_(d)) * np.exp(-t_(d) * 5))
    return norm(tone(f, d) * env(d, 0.002, 0.18) + 0.3 * tone(f * 2, d) * env(d, 0.002, 0.08))


def s_shatter():                     # crystal armor bursts
    d = 1.2
    out = 0.6 * hp(noise(d), 3000) * env(d, 0.0005, 0.07)
    for i in range(36):
        f = RNG.uniform(2000, 7500)
        place(out, ping(f, 0.3, RNG.uniform(0.03, 0.09), ((1, 1), (2.76, 0.5), (5.4, 0.25))) * RNG.uniform(0.2, 1),
              RNG.exponential(0.12))
    place(out, lp(noise(0.4), 400) * env(0.4, 0.001, 0.08) * 0.8, 0.0)
    return norm(out)


def s_fart():                        # comedy beat
    d = 0.75
    t = t_(d)
    f = 78 + 12 * np.sin(2 * np.pi * 3.1 * t) + RNG.normal(0, 3, len(t)).cumsum() * 0.02
    flutter = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 26 * t + 2 * np.sin(2 * np.pi * 5 * t)))
    x = lp(tone(f, d, 'saw') * flutter, 900) + 0.15 * lp(noise(d), 500)
    return norm(x * env(d, 0.02, 0.5, hold=0.35) * np.clip((d - t) / 0.08, 0, 1))


# ---- reference 02: shred fail and minigun pass
def s_jingle():                      # chainmail settling: many tiny metal rings
    d = 0.55
    out = np.zeros(int(d * SR))
    for _ in range(28):
        place(out, ping(RNG.uniform(3000, 7500), 0.09, 0.012, ((1, 1), (2.3, 0.5))) * RNG.uniform(0.2, 1),
              RNG.uniform(0, 1) ** 1.4 * 0.38)
    return norm(out + bp(noise(d), 3000, 9000) * env(d, 0.01, 0.12) * 0.25)


def s_shred():                       # mail torn open: a falling metal tear plus scattering rings
    d = 0.45
    tear = sweep_bp(noise(d), 4200, 1100, q=4) * env(d, 0.002, 0.14) * (0.6 + 0.4 * np.abs(np.sin(t_(d) * 190)))
    return norm(cat((0.0, tear), (0.01, s_jingle() * 0.7), (0.0, s_rip() * 0.4), dur=0.65))


def s_gush():                        # blood pouring into the pool
    d = 1.1
    t = t_(d)
    flow = lp(noise(d), 850) * env(d, 0.06, 0.45) * (0.55 + 0.45 * np.abs(np.sin(t * 37 + 3 * np.sin(t * 11))))
    out = flow * 1.3
    for _ in range(7):
        bd = 0.07
        place(out, tone(glide(RNG.uniform(250, 420), RNG.uniform(600, 900), bd), bd) * env(bd, 0.002, 0.02) * 0.35,
              RNG.uniform(0.05, 0.8))
    return norm(out)


def s_gore():                        # body blown apart: crunch and a big wet splat
    d = 0.35
    crunch = lp(noise(d), 1600) * env(d, 0.0005, 0.06)
    return norm(cat((0.0, s_splat()), (0.0, crunch * 0.9), (0.06, s_splat() * 0.7), (0.12, s_splat() * 0.4), dur=0.7))


def _whine(f, dur):
    phase = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(phase) * 0.55 + 0.25 * np.sin(2 * phase) + 0.1 * np.sin(3.01 * phase)


def s_spinup():                      # minigun motor winding up, barrels rattling faster
    d = 1.5
    u = t_(d) / d
    f = 110 + 820 * u ** 1.5
    rate = 4 + 46 * u ** 1.5
    rattle = (np.sin(2 * np.pi * np.cumsum(rate) / SR) > 0.97).astype(float)
    rattle = bp(rattle, 1500, 6000) * 3
    hum = bp(noise(d), 250, 1800) * u
    return norm((_whine(f, d) * 0.55 + hum * 0.45 + rattle * 0.5) * np.clip(t_(d) / 0.05, 0, 1))


def s_minigun(dur=1.33, **_):        # continuous fire: ~25 rounds/s over the motor whine
    rate = 25
    d = dur + 0.5
    out = np.zeros(int(d * SR))
    for i in range(int(dur * rate)):
        at = i / rate + RNG.uniform(-0.002, 0.002)
        place(out, boom(0.14, 90, 7500, 0.07) * 0.8, at)
        if RNG.random() < 0.5:
            place(out, metal_hit(RNG.uniform(1200, 2400), 0.2, 0.04) * 0.2, at + 0.01)
        if RNG.random() < 0.12:
            rd = 0.3
            place(out, tone(glide(RNG.uniform(3200, 4200), RNG.uniform(1300, 1800), rd), rd) * env(rd, 0.004, 0.1) * 0.15,
                  at + 0.03)
    t = t_(d)
    out += 0.1 * _whine(np.full(len(t), 930.0), d) * (t < dur)
    return norm(out)


def s_spindown():                    # motor winding down
    d = 1.0
    u = t_(d) / d
    return norm(_whine(930 * (1 - u) ** 1.6 + 60, d) * (1 - u) ** 1.5)


def s_thud():                        # a body hitting the floor flat: a deep thump and a short slap
    out = np.zeros(int(0.4 * SR))
    place(out, lp(noise(0.35), 180) * env(0.35, 0.003, 0.09) * 3.0, 0.0)
    place(out, 0.6 * tone(glide(95, 48, 0.25), 0.25) * env(0.25, 0.002, 0.08), 0.0)
    place(out, hp(noise(0.05), 1500) * env(0.05, 0.001, 0.012) * 0.5, 0.0)
    return out


def s_dizzy():                       # cartoon dizzy: little birdy chirps wobbling round and round
    out = np.zeros(int(1.6 * SR))
    for i in range(7):
        f0 = 1900 + 500 * (i % 2)
        x = tone(glide(f0, f0 * 1.45, 0.09), 0.09) * env(0.09, 0.004, 0.08)
        x += 0.5 * tone(glide(f0 * 2, f0 * 2.9, 0.09), 0.09) * env(0.09, 0.004, 0.05)
        place(out, x * (0.8 - 0.07 * i), 0.05 + i * 0.2)
    t = t_(1.6)
    out += 0.12 * tone(620 + 90 * np.sin(2 * np.pi * 5 * t), 1.6) * np.exp(-t / 0.9)
    return out


def s_puff():                        # soot poof on the face
    d = 0.6
    thump = tone(glide(120, 50, d), d) * env(d, 0.002, 0.07)
    air = bp(noise(d), 400, 3200) * env(d, 0.006, 0.14)
    crackle = lp((RNG.random(int(d * SR)) < 0.01).astype(float), 5000) * env(d, 0.01, 0.2) * 2
    return norm(thump * 0.8 + air * 0.8 + crackle)


def s_button():                      # a big arcade button: a plastic click, then a short low beep
    out = np.zeros(int(0.35 * SR))
    place(out, click(2600, 0.04) * 1.2, 0.0)
    place(out, 0.35 * tone(440, 0.16, 'square') * env(0.16, 0.003, 0.05), 0.05)
    return norm(out)


def block_knock(f=520):
    """One toy block landing: a hollow wooden knock (two partials) with a tap of noise."""
    d = 0.18
    x = ping(f, d, 0.035, ((1, 1.0), (2.3, 0.45), (3.9, 0.15)))
    tap = hp(noise(0.02), 2500) * env(0.02, 0.0005, 0.006) * 0.4
    x[:len(tap)] += tap[:len(x)]          # the tap is shorter than the knock: add it at the start, don't broadcast
    return x


def s_block():                       # a single block hits something: one knock
    out = np.zeros(int(0.25 * SR))
    place(out, block_knock(RNG.uniform(430, 600)), 0.0)
    return norm(out)


def s_bonk():                        # a block on the head: a hollow bonk with a little upward boing
    out = np.zeros(int(0.6 * SR))
    place(out, block_knock(300) * 1.3, 0.0)
    place(out, 0.3 * tone(glide(260, 520, 0.22), 0.22) * env(0.22, 0.004, 0.12), 0.03)
    return norm(out)


def s_pour():                        # hundreds of blocks landing: a dense rattle of knocks over a low rumble
    d = 1.8
    out = np.zeros(int(d * SR))
    for i in range(140):
        at = RNG.uniform(0, 1.4) ** 1.3
        place(out, block_knock(RNG.uniform(330, 720)) * RNG.uniform(0.15, 0.6), at)
    out += lp(noise(d), 160) * env(d, 0.05, 0.6) * 1.6
    return norm(out)


def s_anvil():                       # heavy cast-iron anvil clang + deep impact thump
    sub = boom(0.75, 48, 2200, 0.4) * 1.1
    ring = metal_hit(330, 1.0, 0.34) * 0.9 + ping(940, 1.0, 0.22) * 0.45
    return norm(cat((0.0, sub), (0.005, ring), dur=1.05))


def s_heart():                       # retro pixel heart-drain ticks
    out = np.zeros(int(0.45 * SR))
    for i in range(4):
        place(out, ping(660 - i * 55, 0.08, 0.022, ((1, 1.0), (2.0, 0.3))) * (0.85 - 0.1 * i), i * 0.075)
    return norm(out)


SOUNDS = {
    'button': s_button, 'block': s_block, 'bonk': s_bonk, 'pour': s_pour,
    'anvil': s_anvil, 'heart': s_heart,
    'equip': s_equip, 'pump': s_pump, 'shotgun': s_shotgun, 'rip': s_rip, 'splat': s_splat,
    'drip': s_drip, 'buzzer': s_buzzer, 'clank': s_clank, 'cock': s_cock, 'burst': s_burst,
    'chime': s_chime, 'clatter': s_clatter, 'shimmer': s_shimmer, 'bolt': s_bolt, 'build': s_build,
    'sniper': s_sniper, 'drone': s_drone, 'grind': s_grind, 'pop': s_pop, 'whoosh': s_whoosh,
    'boing': s_boing, 'shatter': s_shatter, 'fart': s_fart,
    'jingle': s_jingle, 'shred': s_shred, 'gush': s_gush, 'gore': s_gore, 'spinup': s_spinup,
    'minigun': s_minigun, 'spindown': s_spindown, 'puff': s_puff, 'dizzy': s_dizzy, 'thud': s_thud,
}


# ---------------------------------------------------------------- mix
def room(x, mix=0.12):
    """Small-room reverb: decaying filtered noise impulse, convolved (FFT)."""
    n = int(0.6 * SR)
    ir = lp(RNG.standard_normal(n), 5000) * np.exp(-np.arange(n) / (0.12 * SR))
    ir /= np.sqrt(np.sum(ir ** 2))
    wet = signal.fftconvolve(x, ir)[:len(x)]
    return x + mix * wet


def limit(x, ceiling=0.89):
    """Soft knee peak limiter."""
    return np.tanh(x / ceiling) * ceiling


CLIP_EXT = ('wav', 'mp3', 'ogg', 'flac', 'm4a')
SKILL_SOUNDS = os.path.normpath(os.path.join(HERE, '..', 'sounds'))


def clip_files(name, dirs):
    """Real clips for a cue: <dir>/<name>.<ext> or <name>_<n>.<ext>, the project's folder first."""
    for d in dirs:
        hits = sorted(p for ext in CLIP_EXT for p in glob.glob(os.path.join(d, f'{name}.{ext}')) +
                      glob.glob(os.path.join(d, f'{name}_[0-9]*.{ext}')))
        if hits:
            return hits
    return []


def decode(path):
    """Any audio file -> mono float array at SR (ffmpeg), peak-normalised to 0.85."""
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    return norm(x, 0.85) if len(x) else x


def describe():
    """What each synthesised sound is, from the comment on its def line (for the sound plan)."""
    src = open(os.path.abspath(__file__), encoding='utf-8').read()
    return {m.group(1): m.group(2).strip() for m in re.finditer(r'^def s_(\w+)\(.*?\):\s*#\s*(.*)$', src, re.M)}


def mix(spec, dur=None, clip_dirs=(), log=None):
    dur = dur or BT.total(spec) + 1.0
    L = np.zeros(int(dur * SR))
    R = np.zeros(int(dur * SR))
    used = {}
    for name, at, pan, gain, extra in BT.sfx_cues(spec):
        fn = SOUNDS.get(name)
        clips = clip_files(name, clip_dirs)
        rounds = clip_files('burst_round', clip_dirs) if name == 'burst' else []
        src = 'synth'
        if rounds:                                      # one real shot per SMG round
            shot = decode(rounds[0])
            x = np.zeros(int((extra.get('rounds', 16) * extra.get('gap', 0.081) + 1.0) * SR))
            for i in range(int(extra.get('rounds', 16))):
                place(x, shot * (0.9 + 0.1 * RNG.random()), i * extra.get('gap', 0.081))
            x, src = x * gain, os.path.basename(rounds[0]) + ' per round'
        elif clips:
            k = used.get(name, 0)
            used[name] = k + 1
            path = clips[k % len(clips)]
            x = decode(path)
            if 'dur' in extra:                          # a held sound (minigun) is cut to the beat, with a fade
                n = int((extra['dur'] + 0.3) * SR)
                x = x[:n] * np.minimum(1.0, np.linspace(3.0, 0.0, min(n, len(x))))
            x, src = x * gain, os.path.basename(path)
        elif fn is not None:
            x = (fn(**extra) if extra else fn()) * gain
        else:
            print(f'(no sound called {name!r} and no clip for it, skipped)')
            continue
        if log is not None:
            log.append((name, at, src))
        ang = (pan + 1) * np.pi / 4                      # equal-power pan
        place(L, x * np.cos(ang), at)
        place(R, x * np.sin(ang), at)
    st = np.stack([room(L), room(R)], axis=1)
    st = limit(st / max(1e-9, np.max(np.abs(st))) * 1.5)
    return st[:int(BT.total(spec) * SR) + SR // 2]


def master(path, lufs=-14.0, tp=-1.5):
    """Gentle compression, then a two-pass linear loudness match to -14 LUFS / -1.5 dBTP (ffmpeg loudnorm).
    YouTube turns every upload to about -14 LUFS: louder only gets turned down, quieter sounds weak."""
    comp = 'acompressor=threshold=0.12:ratio=3:attack=4:release=120:makeup=1.4'
    first = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af',
                            f'{comp},loudnorm=I={lufs}:TP={tp}:LRA=11:print_format=json', '-f', 'null', '-'],
                           capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
    m = re.search(r'\{[^{}]*"input_i"[^{}]*\}', first)
    if not m:
        print('(loudness not measured; mix left as it is)')
        return None
    j = json.loads(m.group(0))
    ln = (f"loudnorm=I={lufs}:TP={tp}:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    tmp = path[:-4] + '_master.wav'
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', path, '-af', f'{comp},{ln}',
                    '-ar', str(SR), '-c:a', 'pcm_s16le', tmp], check=True)
    os.replace(tmp, path)
    return float(j['input_i'])


def sound_plan(spec, log, out):
    """audio/sound_plan.md: every cue, when, what it should sound like, and the clip name that would replace it."""
    fps, desc = int(spec['fps']), describe()
    lines = [f"# Sound plan: {spec['name']}", '',
             'Every cue the picture expects. To replace a synthesised sound with a real clip, save it as the file name '
             'shown in `<project>/sfx/` (this short) or `blocky-3d-shorts/sounds/` (every short) and run '
             '`make.py sfx` again. Free clips: Pixabay sound effects, or record your own.', '',
             '| Time (s) | Frame | Cue | Sounds like | Clip file | Now |', '|---:|---:|---|---|---|---|']
    for name, at, src in log:
        lines.append(f'| {at:.2f} | {int(round(at * fps))} | {name} | {desc.get(name, "")} | '
                     f'`{"burst_round" if name == "burst" else name}.wav` | {src} |')
    with open(out, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines) + '\n')


def main():
    if hasattr(sys.stdout, 'reconfigure'):                # emoji-safe printing on Windows consoles
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser()
    ap.add_argument('--project', default=None)
    ap.add_argument('--spec', default=None)
    ap.add_argument('--out', default=None)
    ap.add_argument('--audition', default=None, help='write each sound to its own WAV in this folder')
    a = ap.parse_args()
    if a.audition:
        os.makedirs(a.audition, exist_ok=True)
        for name, fn in SOUNDS.items():
            x = norm(fn(), 0.85)
            wavfile.write(os.path.join(a.audition, name + '.wav'), SR, (x * 32767).astype(np.int16))
        print(f'AUDITION {len(SOUNDS)} sounds -> {a.audition}')
        return
    proj = os.path.abspath(a.project or '.')
    spec = BT.load_spec(a.spec or os.path.join(proj, 'spec.json'))
    out = a.out or os.path.join(proj, 'audio', 'sfx.wav')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    log = []
    st = mix(spec, clip_dirs=(os.path.join(proj, 'sfx'), SKILL_SOUNDS), log=log)
    wavfile.write(out, SR, (st * 32767).astype(np.int16))
    before = master(out)
    sound_plan(spec, log, os.path.join(os.path.dirname(out), 'sound_plan.md'))
    real = sum(1 for _, _, s in log if s != 'synth')
    print(f'WROTE {out}  ({len(st) / SR:.2f} s, {len(log)} cues, {real} real clips; mastered from '
          f'{before} to -14 LUFS) + sound_plan.md')


if __name__ == '__main__':
    main()
