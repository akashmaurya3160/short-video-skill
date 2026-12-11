"""blocky-3d-shorts / colorcheck.py: is the picture as colourful and contrasty as the references?

    python colorcheck.py --project ../../projects/NAME            # its stills/ (or frames_preview/) PNGs
    python colorcheck.py --video OUT.mp4                           # sample a finished video
    python colorcheck.py --refs                                    # measure the reference videos again

The HUD band (top 22 %) is skipped. Metrics, measured on 270 x 480 copies:
  sat        mean HSV saturation
  colourful  Hasler-Suesstrunk colourfulness
  dark5      5th-percentile luminance (lower = deeper shadows)
  bright95   95th-percentile luminance
TARGETS are what the six reference shorts measured (2026-12-08). Our first renders were sat 0.33 and dark5
0.32-0.43: washed out. The first house-style render overshot to sat 0.78 (neon), hence the upper limit. See LESSONS.md, "Materials and look".
"""
import argparse
import glob
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
WORKSPACE = os.path.dirname(os.path.dirname(HERE))
TARGETS = {'sat': (0.40, 0.65), 'colourful': (0.22, None), 'dark5': (None, 0.26), 'bright95': (0.70, None)}


def video_frames(video, times):
    for t in times:
        b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', video, '-frames:v', '1', '-vf', 'scale=270:480',
                            '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
        if b:
            yield np.asarray(Image.open(io.BytesIO(b)).convert('RGB'), np.float32) / 255


def duration(video):
    out = subprocess.run(['ffmpeg', '-i', video], capture_output=True, text=True, errors='replace').stderr
    for ln in out.splitlines():
        if 'Duration:' in ln:
            h, m, s = ln.split('Duration:')[1].split(',')[0].strip().split(':')
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 10.0


def stats(imgs):
    rows = []
    for a in imgs:
        a = a[int(a.shape[0] * 0.22):]
        mx, mn = a.max(2), a.min(2)
        rg, yb = a[..., 0] - a[..., 1], 0.5 * (a[..., 0] + a[..., 1]) - a[..., 2]
        L = a.mean(2)
        rows.append((np.mean((mx - mn) / np.maximum(mx, 1e-4)),
                     np.hypot(rg.std(), yb.std()) + 0.3 * np.hypot(rg.mean(), yb.mean()),
                     np.percentile(L, 5), np.percentile(L, 95)))
    if not rows:
        return None
    m = np.mean(rows, axis=0)
    return dict(zip(('sat', 'colourful', 'dark5', 'bright95'), (float(x) for x in m)))


def verdict(st):
    out, ok = [], True
    for k, (lo, hi) in TARGETS.items():
        v = st[k]
        good = (lo is None or v >= lo) and (hi is None or v <= hi)
        ok &= good
        want = f'{lo}-{hi}' if lo is not None and hi is not None else (f'>= {lo}' if lo is not None else f'<= {hi}')
        out.append(f'{k:10s} {v:6.3f}  target {want:8s} {"ok" if good else "OFF"}')
    return ok, out


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser()
    ap.add_argument('--project')
    ap.add_argument('--dir', help='frames folder inside the project (default stills, else frames_preview)')
    ap.add_argument('--video')
    ap.add_argument('--refs', action='store_true')
    a = ap.parse_args()
    if a.refs:
        for v in sorted(glob.glob(os.path.join(WORKSPACE, 'reference videos', '0*.mp4'))):
            d = duration(v)
            st = stats(video_frames(v, [d * k / 8 for k in range(1, 8)]))
            print(os.path.basename(v)[:30], {k: round(x, 3) for k, x in st.items()})
        return
    if a.video:
        d = duration(a.video)
        st = stats(video_frames(a.video, [d * k / 10 for k in range(1, 10)]))
        name = os.path.basename(a.video)
    else:
        proj = os.path.abspath(a.project)
        sub = a.dir or ('stills' if glob.glob(os.path.join(proj, 'stills', 'f*.png')) else 'frames_preview')
        files = sorted(glob.glob(os.path.join(proj, sub, 'f*.png')))
        files = files[::max(1, len(files) // 12)]
        st = stats(np.asarray(Image.open(p).convert('RGB').resize((270, 480)), np.float32) / 255 for p in files)
        name = f'{os.path.basename(proj)}/{sub} ({len(files)} frames)'
    if not st:
        sys.exit('no frames found')
    ok, lines = verdict(st)
    print(f'COLOUR {name}')
    for ln in lines:
        print('  ' + ln)
    print('COLOUR OK' if ok else 'COLOUR OFF: see LESSONS.md "Materials and look" and the spec "grade" block')


if __name__ == '__main__':
    main()
