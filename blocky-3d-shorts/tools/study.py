"""blocky-3d-shorts / study.py: measure a reference short so a routine can be rebuilt from it.

    python study.py VIDEO --out DIR                       # overview sheets every 0.5 s + sound map + cuts
    python study.py VIDEO --out DIR --range 4.0:7.0 --every 0.1 --tag hit    # close-up of one beat

Writes into DIR:
  sheet_NN.jpg      contact sheets, each cell labelled with its time in seconds
  <tag>_NN.jpg      close-up sheets when --range is given
  sound.png         spectrogram (0-12 kHz) with a loudness curve, second ticks and detected hits
  study.txt         duration, fps, cut times, hit (onset) times with loudness, and a speech/music hint

Hits are spectral-flux peaks: the frames where something new and loud starts (a shot, a clank, a
stamp sting). Line them up with the sheets to time every beat.
"""
import argparse
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import signal

SR = 16000


def font(size):
    for name in ('consola.ttf', 'arial.ttf', 'DejaVuSansMono.ttf'):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def probe(video):
    txt = subprocess.run(['ffmpeg', '-hide_banner', '-i', video], capture_output=True, text=True,
                         encoding='utf-8', errors='replace').stderr
    dur = re.search(r'Duration: (\d+):(\d+):([\d.]+)', txt)
    fps = re.search(r'([\d.]+) fps', txt)
    size = re.search(r', (\d{3,5})x(\d{3,5})', txt)
    d = int(dur.group(1)) * 3600 + int(dur.group(2)) * 60 + float(dur.group(3)) if dur else 0.0
    return d, float(fps.group(1)) if fps else 0.0, (int(size.group(1)), int(size.group(2))) if size else (0, 0)


def frames(video, t0, t1, every, width):
    """Yield (time, PIL image) every `every` seconds from t0 to t1, decoded in one ffmpeg pass."""
    w = width
    h = int(round(w * 16 / 9 / 2) * 2)
    cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-ss', f'{t0:.3f}', '-to', f'{t1:.3f}', '-i', video,
           '-vf', f'fps=1/{every},scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = 0
    while True:
        buf = p.stdout.read(w * h * 3)
        if len(buf) < w * h * 3:
            break
        yield t0 + n * every, Image.frombytes('RGB', (w, h), buf)
        n += 1
    p.wait()


def sheets(video, out, prefix, t0, t1, every, width, cols, rows):
    f = font(max(14, width // 14))
    cells, written = [], []

    def flush():
        if not cells:
            return
        w, h = cells[0][1].size
        sheet = Image.new('RGB', (cols * w, ((len(cells) + cols - 1) // cols) * h), (15, 15, 15))
        for i, (t, im) in enumerate(cells):
            d = ImageDraw.Draw(im)
            d.rectangle((0, 0, w, f.size + 6), fill=(0, 0, 0))
            d.text((4, 2), f'{t:.2f}s', fill=(255, 230, 0), font=f)
            sheet.paste(im, ((i % cols) * w, (i // cols) * h))
        path = os.path.join(out, f'{prefix}_{len(written) + 1:02d}.jpg')
        sheet.save(path, quality=85)
        written.append(path)
        cells.clear()

    for t, im in frames(video, t0, t1, every, width):
        cells.append((t, im))
        if len(cells) == cols * rows:
            flush()
    flush()
    return written


def audio(video):
    cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-i', video, '-ac', '1', '-ar', str(SR),
           '-f', 's16le', '-']
    raw = subprocess.run(cmd, capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


def onsets(x, hop=256):
    """Spectral-flux onset times (s) and their loudness (dBFS around the hit)."""
    f, t, Z = signal.stft(x, SR, nperseg=1024, noverlap=1024 - hop)
    mag = np.log1p(np.abs(Z) * 100)
    flux = np.maximum(0, np.diff(mag, axis=1)).sum(axis=0)
    flux = np.convolve(flux, np.ones(3) / 3, mode='same')
    thr = np.median(flux) + 2.0 * np.std(flux)
    peaks, _ = signal.find_peaks(flux, height=thr, distance=int(0.06 * SR / hop))
    times = t[1:][peaks]
    out = []
    for tt in times:
        i = int(tt * SR)
        seg = x[i:i + int(0.12 * SR)]
        db = 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9) if len(seg) else -99
        out.append((float(tt), float(db)))
    return out, flux, t[1:]


def speech_music_hint(x):
    """Rough: sustained energy in 100-4000 Hz with steady pitch suggests voice or music."""
    f, t, S = signal.spectrogram(x, SR, nperseg=1024, noverlap=512)
    band = S[(f > 100) & (f < 4000)].sum(axis=0)
    active = band > np.percentile(band, 30) * 4
    sustained = np.mean(active)
    return (f'{sustained * 100:.0f}% of the time has sustained mid-band energy '
            f'({"likely music or voice under the effects" if sustained > 0.6 else "mostly gaps between effects: SFX-led"})')


def sound_png(x, hits, dur, path, width=1800):
    f, t, S = signal.spectrogram(x, SR, nperseg=1024, noverlap=768)
    S = 10 * np.log10(S + 1e-12)
    S = S[f <= 8000]
    S = np.clip((S + 95) / 65, 0, 1)[::-1]
    spec = Image.fromarray((S * 255).astype(np.uint8)).resize((width, 260)).convert('RGB')
    img = Image.new('RGB', (width, 260 + 110), (10, 10, 10))
    img.paste(spec, (0, 0))
    d = ImageDraw.Draw(img)
    # loudness curve
    win = int(0.05 * SR)
    rms = np.sqrt(np.convolve(x ** 2, np.ones(win) / win, mode='same'))[::win // 2]
    db = np.clip((20 * np.log10(rms + 1e-9) + 60) / 60, 0, 1)
    pts = [(int(i / len(db) * width), 260 + 80 - int(v * 75)) for i, v in enumerate(db)]
    d.line(pts, fill=(80, 200, 255), width=1)
    fs = font(13)
    for s in range(int(dur) + 1):
        X = int(s / dur * width)
        d.line((X, 260, X, 270), fill=(200, 200, 200))
        d.text((X + 2, 270), f'{s}', fill=(200, 200, 200), font=fs)
    for tt, lv in hits:
        X = int(tt / dur * width)
        d.line((X, 0, X, 14), fill=(255, 60, 60), width=2)
        d.line((X, 345, X, 360), fill=(255, 60, 60), width=2)
    img.save(path)


def cuts(video, thr=0.35):
    cmd = ['ffmpeg', '-hide_banner', '-i', video, '-vf', f"scale=270:-2,select='gt(scene,{thr})',showinfo",
           '-an', '-f', 'null', '-']
    txt = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
    return [float(m) for m in re.findall(r'pts_time:([\d.]+)', txt)]


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser()
    ap.add_argument('video')
    ap.add_argument('--out', required=True)
    ap.add_argument('--every', type=float, default=0.5)
    ap.add_argument('--range', default=None, help='a:b seconds; close-up mode')
    ap.add_argument('--tag', default='close')
    ap.add_argument('--width', type=int, default=0, help='cell width (default 240, close-ups 300)')
    ap.add_argument('--cols', type=int, default=8)
    ap.add_argument('--rows', type=int, default=3)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    dur, fps, size = probe(a.video)
    if a.range:
        t0, t1 = (float(v) for v in a.range.split(':'))
        paths = sheets(a.video, a.out, a.tag, t0, t1, a.every, a.width or 300, a.cols, a.rows)
        print('\n'.join(paths))
        return
    paths = sheets(a.video, a.out, 'sheet', 0.0, dur, a.every, a.width or 240, a.cols, a.rows)
    x = audio(a.video)
    hits, _, _ = onsets(x)
    sound_png(x, hits, dur, os.path.join(a.out, 'sound.png'))
    cut_times = cuts(a.video)
    lines = [f'video  {os.path.basename(a.video)}', f'length {dur:.2f} s  fps {fps:g}  size {size[0]}x{size[1]}',
             f'cuts   {", ".join(f"{c:.2f}" for c in cut_times) or "none (locked shot)"}',
             f'sound  {speech_music_hint(x)}', f'hits   {len(hits)} (time s, loudness dBFS):']
    lines += [f'  {t:6.2f}  {db:6.1f}' for t, db in hits]
    with open(os.path.join(a.out, 'study.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines) + '\n')
    print('\n'.join(lines[:4]))
    print(f'{len(paths)} sheets, sound.png, study.txt -> {a.out}')


if __name__ == '__main__':
    main()
