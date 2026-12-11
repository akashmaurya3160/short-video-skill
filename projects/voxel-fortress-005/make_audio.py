"""Generate synced ASMR block-build SFX (-14 LUFS) for voxel-fortress-005."""
import os
import sys

import numpy as np
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'blocky-3d-shorts', 'tools'))
import sfx as SFX  # noqa: E402


def build_cues():
    """Rhythmic ASMR block-drop clicks escalating in pitch + keystone slam + warm chime."""
    cues = []
    # Stage 1 (0.15 - 2.40 s): foundation stone + courtyard planks
    for i in range(28):
        t = 0.15 + i * (2.25 / 27)
        cues.append(('block', t, -0.35 + 0.7 * (i % 5) / 4, 0.42, 400 + i * 7))
    # Stage 2 (2.40 - 6.80 s): curtain walls & gatehouse
    for i in range(52):
        t = 2.40 + i * (4.40 / 51)
        cues.append(('block', t, -0.4 + 0.8 * (i % 7) / 6, 0.36, 440 + (i % 13) * 18))
    # Stage 3 (6.80 - 10.60 s): corner towers & merlons
    for i in range(44):
        t = 6.80 + i * (3.80 / 43)
        cues.append(('block', t, -0.45 if i % 2 == 0 else 0.45, 0.40, 500 + (i % 11) * 22))
    # Stage 4 (10.60 - 12.70 s): central keep & roof
    for i in range(26):
        t = 10.60 + i * (2.10 / 25)
        cues.append(('block', t, -0.25 + 0.5 * (i % 4) / 3, 0.45, 560 + i * 10))
    # Stage 5 & 6: spire block, keystone slam, warm ignition shimmer + chime
    cues.append(('whoosh', 12.76, 0.0, 0.55, None))
    cues.append(('thud', 13.00, 0.0, 1.0, None))
    cues.append(('anvil', 13.00, 0.0, 0.45, None))
    cues.append(('shimmer', 13.12, 0.0, 0.65, None))
    cues.append(('chime', 13.20, 0.0, 0.70, None))
    return cues


def main():
    dur = 16.0
    sr = SFX.SR
    L = np.zeros(int((dur + 0.5) * sr))
    R = np.zeros(int((dur + 0.5) * sr))
    cues = build_cues()
    lines = ['# Sound plan: voxel-fortress-005', '', '| Time (s) | Frame | Cue | Details |', '|---:|---:|---|---|']
    for name, at, pan, gain, pitch in cues:
        if name == 'block':
            x = SFX.norm(SFX.block_knock(pitch)) * gain
        else:
            x = SFX.SOUNDS[name]() * gain
        ang = (pan + 1) * np.pi / 4
        SFX.place(L, x * np.cos(ang), at)
        SFX.place(R, x * np.sin(ang), at)
        if name != 'block' or int(round(at * 30)) % 6 == 0:
            lines.append(f'| {at:.2f} | {int(round(at * 30))} | {name} | pitch={pitch or "-"} |')
    st = np.stack([SFX.room(L, 0.14), SFX.room(R, 0.14)], axis=1)
    st = SFX.limit(st / max(1e-9, np.max(np.abs(st))) * 1.4)[:int(dur * sr)]
    out_dir = os.path.join(HERE, 'audio')
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, 'sfx.wav')
    wavfile.write(out, sr, (st * 32767).astype(np.int16))
    before = SFX.master(out)
    with open(os.path.join(out_dir, 'sound_plan.md'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines) + '\n')
    print(f'WROTE {out} ({len(st) / sr:.2f} s, {len(cues)} cues, mastered from {before} to -14 LUFS)')


if __name__ == '__main__':
    main()
