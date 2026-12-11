"""blocky-3d-shorts / versus.py: put our videos next to the references and measure the differences.

    python versus.py grid   --out G.jpg  "LABEL=VIDEO@t" ...            # character close-ups, one cell each
    python versus.py strip  --out S.jpg  --range 0:2.5 --step 0.1 "LABEL=VIDEO[+offset]" ...   # one row per video
    python versus.py motion --out M.png  "LABEL=VIDEO" ...              # how much moves, frame by frame
    python versus.py sharp  "LABEL=VIDEO@t,t,t" ...                     # how crisp the characters are
    python versus.py strip ... --box 80,560,880,1260 --step 0.0333      # zoom on an effect, every 60 fps frame
    python versus.py flash  "LABEL=VIDEO@t" ...                         # brightness curve of a muzzle flash at t
VIDEO can also be a folder of rendered frames (f0081.png ..., e.g. projects/NAME/stills_ui after
`make.py stills NAME --frames 73,74,...`): effects can be checked without rendering a whole preview.

Close-ups crop the character band (x 40-1040, y 520-1620 of 1080x1920), where both characters stand in every
reference. strip rows can be shifted with +offset (seconds) to line up the same beat in two videos.

motion: mean absolute luminance change between frames 1/30 s apart inside the character band, split into the
left (hero) and right (enemy) halves. It prints, per video: how much of the time each half is still (change
below 0.6 %), mean change, and bursts per second (separate moments of big motion). A reference that holds
still between hits and then moves hard reads as "snappy"; constant small motion reads as "floaty".

sharp: variance of the Laplacian and mean gradient in the character band at full size, a pixel-level
measure of crispness. Rendering at 50 % then upscaling (our drafts) roughly halves it.
"""
import argparse
import glob
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BAND = (40, 520, 1040, 1620)


def font(size):
    for name in ('arial.ttf', 'DejaVuSans.ttf'):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


FOLDERS = {}


def folder_frame(d, t, fps=30):
    """A folder of rendered frames (f0081.png ...) stands in for a video, so effect frames rendered with
    `make.py stills --frames` can be compared without a full preview. Returns the frame at t, or None."""
    if d not in FOLDERS:
        names = (os.path.basename(p) for p in glob.glob(os.path.join(d, 'f*.png')))
        FOLDERS[d] = {int(n[1:-4]): os.path.join(d, n) for n in names if n[1:-4].isdigit()}   # skips .tmp files
    return FOLDERS[d].get(int(round(t * fps)))


def grab(video, t, size=None):
    if os.path.isdir(video):
        p = folder_frame(video, t)
        if p is None:
            return None
        im = Image.open(p).convert('RGB')
        return im.resize(size, Image.LANCZOS) if size else (
            im if im.size == (1080, 1920) else im.resize((1080, 1920), Image.LANCZOS))
    vf = ['-vf', f'scale={size[0]}:{size[1]}'] if size else []
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1', *vf,
                        '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    if not b:
        return None
    im = Image.open(io.BytesIO(b)).convert('RGB')
    return im if size else im.resize((1080, 1920), Image.LANCZOS) if im.size != (1080, 1920) else im


def duration(video):
    err = subprocess.run(['ffmpeg', '-i', video], capture_output=True, text=True, errors='replace').stderr
    for ln in err.splitlines():
        if 'Duration:' in ln:
            h, m, s = ln.split('Duration:')[1].split(',')[0].strip().split(':')
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 0.0


def parse(item):
    label, rest = item.split('=', 1)
    times, offset = None, 0.0
    if '@' in rest:
        rest, ts = rest.rsplit('@', 1)
        times = [float(x) for x in ts.split(',')]
    if '+' in rest and not os.path.exists(rest):
        head, off = rest.rsplit('+', 1)
        try:
            offset, rest = float(off), head
        except ValueError:
            pass
    if not os.path.exists(rest):                  # a glob (~/Downloads/vidssave*.mp4): emoji names survive this way
        hits = sorted(glob.glob(os.path.expanduser(rest)))
        rest = hits[0] if hits else rest
    return label, rest, times, offset


def tag(im, text, ours):
    d = ImageDraw.Draw(im)
    f = font(max(14, im.width // 18))
    d.rectangle((0, 0, im.width, f.size + 10), fill=(0, 0, 0))
    d.text((6, 4), text, fill=(255, 220, 0) if ours else (120, 220, 255), font=f)
    return im


def cmd_grid(a):
    cells = []
    for it in a.items:
        label, v, times, _ = parse(it)
        for t in times or [1.0]:
            im = grab(v, t)
            if im is None:
                continue
            c = im.crop(BAND).resize((500, 550), Image.LANCZOS)
            cells.append(tag(c, f'{label} {t:.2f}s', label.upper().startswith('OURS')))
    cols = a.cols or min(4, len(cells))
    rows = (len(cells) + cols - 1) // cols
    out = Image.new('RGB', (cols * 500, rows * 550))
    for i, c in enumerate(cells):
        out.paste(c, ((i % cols) * 500, (i // cols) * 550))
    out.save(a.out, quality=88)
    print(f'GRID {len(cells)} cells -> {a.out}')


def cmd_strip(a):
    t0, t1 = (float(x) for x in a.range.split(':'))
    ts = np.arange(t0, t1 + 1e-6, a.step)
    box = tuple(int(v) for v in a.box.split(',')) if a.box else BAND
    cw = a.cell
    ch = int(cw * (box[3] - box[1]) / (box[2] - box[0]))
    rows = []
    for it in a.items:
        label, v, _, off = parse(it)
        row = Image.new('RGB', (cw * len(ts), ch + 30), (10, 10, 10))
        d = ImageDraw.Draw(row)
        f = font(16)
        for i, t in enumerate(ts):
            im = grab(v, t + off)
            if im is not None:
                row.paste(im.crop(box).resize((cw, ch), Image.LANCZOS), (i * cw, 30))
            d.text((i * cw + 4, 6), f'{t + off:.2f}', fill=(200, 200, 200), font=f)
        d.rectangle((0, 0, 8 + 11 * len(label), 28), fill=(0, 0, 0))
        d.text((4, 4), label, fill=(255, 220, 0) if label.upper().startswith('OURS') else (120, 220, 255), font=font(20))
        rows.append(row)
    out = Image.new('RGB', (rows[0].width, sum(r.height for r in rows)))
    y = 0
    for r in rows:
        out.paste(r, (0, y))
        y += r.height
    out.save(a.out, quality=88)
    print(f'STRIP {len(rows)} rows x {len(ts)} frames -> {a.out}')


def frames_gray(video, fps=30, size=(216, 384)):
    """All frames at 30 fps, small and grey, as a (n, h, w) float array."""
    cmd = ['ffmpeg', '-v', 'error', '-i', video, '-vf', f'fps={fps},scale={size[0]}:{size[1]},format=gray',
           '-f', 'rawvideo', '-']
    raw = subprocess.run(cmd, capture_output=True).stdout
    n = len(raw) // (size[0] * size[1])
    return np.frombuffer(raw[:n * size[0] * size[1]], np.uint8).reshape(n, size[1], size[0]).astype(np.float32) / 255


def motion_stats(video):
    g = frames_gray(video)
    h, w = g.shape[1:]
    y0, y1 = int(h * BAND[1] / 1920), int(h * BAND[3] / 1920)
    band = g[:, y0:y1]
    d = np.abs(np.diff(band, axis=0))
    left, right = d[:, :, : w // 2].mean(axis=(1, 2)), d[:, :, w // 2:].mean(axis=(1, 2))
    return left, right


def bursts(x, thr):
    on = x > thr
    return int(np.sum(on[1:] & ~on[:-1]) + (1 if len(on) and on[0] else 0))


def cmd_motion(a):
    """Per-video curves drawn with PIL (no matplotlib on this machine): blue = hero half, red = enemy half."""
    W, H, pad = 1400, 150, 40
    rows = []
    print(f"{'video':28s} {'hero still':>10s} {'enemy still':>11s} {'hero mean':>9s} {'enemy mean':>10s} "
          f"{'hero bursts/s':>13s} {'enemy bursts/s':>14s}")
    still, top = 0.006, 0.06
    for it in a.items:
        label, v, _, _ = parse(it)
        L, R = motion_stats(v)
        dur = len(L) / 30.0
        print(f'{label[:28]:28s} {np.mean(L < still) * 100:9.0f}% {np.mean(R < still) * 100:10.0f}% '
              f'{L.mean() * 100:8.2f}% {R.mean() * 100:9.2f}% {bursts(L, 0.02) / dur:13.2f} {bursts(R, 0.02) / dur:14.2f}')
        im = Image.new('RGB', (W, H + 30), (18, 18, 22))
        d = ImageDraw.Draw(im)
        sx = (W - pad) / 35.0
        for s_ in range(0, 36, 5):
            d.line((pad + s_ * sx, 30, pad + s_ * sx, 30 + H), fill=(45, 45, 52))
            d.text((pad + s_ * sx + 2, 30 + H - 14), f'{s_}s', fill=(110, 110, 120), font=font(11))
        yz = lambda val: 30 + H - min(val, top) / top * (H - 4)  # noqa: E731
        d.line((pad, yz(still), W, yz(still)), fill=(90, 90, 90))
        for arr, colr in ((L, (79, 163, 230)), (R, (230, 80, 70))):
            pts = [(pad + i / 30.0 * sx, yz(x)) for i, x in enumerate(arr)]
            d.line(pts, fill=colr, width=1)
        d.text((6, 6), f'{label}   (blue hero half, red enemy half, grey = "still" line)', font=font(15),
               fill=(255, 220, 0) if label.upper().startswith('OURS') else (120, 220, 255))
        rows.append(im)
    out = Image.new('RGB', (W, sum(r.height for r in rows)))
    for i, r in enumerate(rows):
        out.paste(r, (0, i * r.height))
    out.save(a.out)
    print(f'MOTION -> {a.out}')


def cmd_flash(a):
    """Brightness of the whole frame (mean luminance) at 60 samples a second around a shot: how bright the
    flash gets, how many frames it lasts above half its peak, and how long it takes to settle."""
    print(f"{'video':30s} {'base':>6s} {'peak':>6s} {'rise ms':>8s} {'frames >half':>12s} {'settle ms':>9s}")
    for it in a.items:
        label, v, times, _ = parse(it)
        t = (times or [1.0])[0]
        if os.path.isdir(v):                       # rendered frames: 30 samples a second
            sr = 30
            ims = [grab(v, t - 0.25 + i / sr, (108, 192)) for i in range(sr)]
            g = np.array([np.asarray(im.convert('L'), np.float32).mean() / 255 for im in ims if im is not None])
        else:
            sr = 60
            cmd = ['ffmpeg', '-v', 'error', '-ss', f'{max(0, t - 0.25):.3f}', '-t', '1.0', '-i', v, '-vf',
                   'fps=60,scale=108:192,format=gray', '-f', 'rawvideo', '-']
            raw = subprocess.run(cmd, capture_output=True).stdout
            g = np.frombuffer(raw, np.uint8).reshape(-1, 192, 108).astype(np.float32).mean(axis=(1, 2)) / 255
        if len(g) < 8:
            print(f'{label[:30]:30s} not enough frames')
            continue
        base = float(np.median(g[:10]))
        k = int(np.argmax(g))
        peak = float(g[k])
        half = base + (peak - base) / 2
        above = int(np.sum(g > half))
        rise = next((i for i in range(k, -1, -1) if g[i] <= base + (peak - base) * 0.1), 0)
        settle = next((i for i in range(k, len(g)) if g[i] <= base + (peak - base) * 0.1), len(g) - 1)
        print(f'{label[:30]:30s} {base:6.3f} {peak:6.3f} {(k - rise) * 1000 / sr:8.0f} {above * 60 // sr:12d} '
              f'{(settle - k) * 1000 / sr:9.0f}')


def cmd_sharp(a):
    from scipy import ndimage
    print(f"{'video':28s} {'laplacian var':>13s} {'mean gradient':>13s}")
    for it in a.items:
        label, v, times, _ = parse(it)
        lv, gm = [], []
        for t in times or [1.0, 3.0, 5.0]:
            im = grab(v, t)
            if im is None:
                continue
            g = np.asarray(im.crop(BAND).convert('L'), np.float32) / 255
            lv.append(ndimage.laplace(g).var() * 1e4)
            gm.append(np.hypot(ndimage.sobel(g, 0), ndimage.sobel(g, 1)).mean() * 100)
        print(f'{label[:28]:28s} {np.mean(lv):13.2f} {np.mean(gm):13.2f}')


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mode', choices=['grid', 'strip', 'motion', 'sharp', 'flash'])
    ap.add_argument('items', nargs='+')
    ap.add_argument('--out', default='versus.jpg')
    ap.add_argument('--range', default='0:2')
    ap.add_argument('--step', type=float, default=0.1)
    ap.add_argument('--cell', type=int, default=150)
    ap.add_argument('--cols', type=int, default=0)
    ap.add_argument('--box', help='strip: crop x0,y0,x1,y1 in 1080x1920 pixels (default: the character band)')
    a = ap.parse_args()
    globals()['cmd_' + a.mode](a)


if __name__ == '__main__':
    main()
