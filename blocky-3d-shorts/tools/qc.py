"""blocky-3d-shorts / qc.py: the last gate before a short goes out. Checks the finished mp4, not the scene.

    python qc.py --project ../../projects/my-test [--video out/my-test.mp4]
    python make.py check my-test                    # the same, on out/<name>.mp4 (else the preview)

Checks (FAIL stops the upload, WARN is worth a look):
  - 1080x1920, 30 fps, H.264 yuv420p, an audio stream, 13-35 s long;
  - loudness: integrated -14 LUFS +-1.5 and true peak <= -1 dBTP (YouTube plays everything at -14);
  - black frames, frozen stretches (a repeated frame for over 0.5 s: frames missing from a render);
  - single-frame glitches: a frame unlike both neighbours while they match each other, away from any sound
    cue (a muzzle flash sits on a cue; a flicker with no sound is a render glitch).
Writes <project>/check/report.md, contact_1fps.jpg (one labelled frame per second) and phone_390.jpg (hook,
every hit and every verdict at phone width: if the title, icon and stamp do not read here, they do not read).

The idea and the 1 fps / 390 px sheets come from armor-test-studio's kit/check.py (MIT licence); rewritten for
this skill's spec, sound cues and overlay.
"""
import argparse
import json
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'shared'))
import beats as BT  # noqa: E402

GUNS = {'shotgun', 'burst', 'sniper', 'minigun', 'anvil'}


def font(size):
    for p in (r'C:\Windows\Fonts\arialbd.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
              '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def probe(video):
    err = subprocess.run(['ffmpeg', '-hide_banner', '-i', video], capture_output=True, text=True,
                         encoding='utf-8', errors='replace').stderr
    m = re.search(r'Duration: (\d+):(\d+):([\d.]+)', err)
    dur = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0
    vline = next((ln for ln in err.splitlines() if 'Video:' in ln), '')
    m = re.search(r'(\d{3,5})x(\d{3,5})', vline)
    size = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
    m = re.search(r'([\d.]+) fps', vline)
    return {'dur': dur, 'size': size, 'fps': float(m.group(1)) if m else 0.0, 'h264': 'h264' in vline,
            'yuv420p': 'yuv420p' in vline, 'audio': 'Audio:' in err}


def loudness(video):
    err = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', video, '-map', '0:a:0', '-af',
                          'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True,
                         encoding='utf-8', errors='replace').stderr
    tail = err[err.rfind('Summary:'):]
    i = re.search(r'I:\s+(-?[\d.]+) LUFS', tail)
    tp = re.search(r'Peak:\s+(-?[\d.]+) dBFS', tail)
    return (float(i.group(1)) if i else None), (float(tp.group(1)) if tp else None)


def small_frames(video, w=54, h=96):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', video, '-vf', f'scale={w}:{h}', '-f', 'rawvideo',
                          '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3).astype(np.int16)


def grab(video, t, w, h):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1', '-vf',
                          f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return Image.frombytes('RGB', (w, h), raw[:w * h * 3]) if len(raw) >= w * h * 3 else None


def sheet(video, picks, w, h, cols, out):
    lh, pad = 34, 10
    rows = (len(picks) + cols - 1) // cols
    im = Image.new('RGB', (cols * w + (cols + 1) * pad, rows * (h + lh) + (rows + 1) * pad), (20, 22, 28))
    d, f = ImageDraw.Draw(im), font(20)
    for i, (label, t) in enumerate(picks):
        r, c = divmod(i, cols)
        x, y = pad + c * (w + pad), pad + r * (h + lh + pad)
        fr = grab(video, t, w, h)
        if fr is not None:
            im.paste(fr, (x, y + lh))
        d.text((x + 6, y + 7), f'{label}  {t:.2f}s', fill=(240, 244, 255), font=f)
    im.save(out, quality=90)
    return out


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser()
    ap.add_argument('--project', required=True)
    ap.add_argument('--video')
    a = ap.parse_args()
    proj = os.path.abspath(a.project)
    spec = BT.load_spec(os.path.join(proj, 'spec.json'))
    name = spec['name']
    lo_s, hi_s = 13.0, 35.0
    bp = os.path.join(proj, 'brief.json')                # a short in another style (tools/route.py)
    if os.path.exists(bp):
        with open(bp, encoding='utf-8') as fh:
            brief = json.load(fh)
        name = brief.get('name', os.path.basename(proj))
        hi_s = max(hi_s, float(brief.get('seconds', 35)) + 5.0)
    video = a.video or next((p for p in (os.path.join(proj, 'out', f'{name}.mp4'),
                                         os.path.join(proj, 'out', f'{name}_preview.mp4')) if os.path.exists(p)), None)
    if not video or not os.path.exists(video):
        sys.exit('no video: run make.py finish (or preview) first, or pass --video')
    out_dir = os.path.join(proj, 'check')
    os.makedirs(out_dir, exist_ok=True)
    fails, warns, notes = [], [], []

    p = probe(video)
    notes.append(f"{os.path.basename(video)}: {p['size'][0]}x{p['size'][1]}, {p['fps']:.2f} fps, {p['dur']:.2f} s, "
                 f"h264 {p['h264']}, yuv420p {p['yuv420p']}, audio {p['audio']}, "
                 f"{os.path.getsize(video) / 1e6:.1f} MB")
    preview = video.endswith('_preview.mp4')
    if p['size'] != (1080, 1920):
        (warns if preview else fails).append(f"size {p['size']}, expected 1080x1920")
    if abs(p['fps'] - 30) > 0.2:
        fails.append(f"{p['fps']} fps, expected 30")
    if not (p['h264'] and p['yuv420p']):
        fails.append('not H.264 yuv420p (phones and YouTube want both)')
    if not lo_s <= p['dur'] <= hi_s:
        fails.append(f"{p['dur']:.1f} s: outside {lo_s:.0f}-{hi_s:.0f} s (the references run 13-35 s; a brief may allow more)")
    if p['audio']:
        lufs, tp = loudness(video)
        notes.append(f'loudness {lufs} LUFS integrated, true peak {tp} dBFS (target -14 LUFS, peak <= -1)')
        if lufs is None or abs(lufs + 14.0) > 1.5:
            warns.append(f'loudness {lufs} LUFS: YouTube turns it to -14; finish normalises it (overlay.py)')
        if tp is not None and tp > -1.0:
            warns.append(f'true peak {tp} dBFS: may clip after YouTube encodes it')
    else:
        fails.append('no audio stream: run make.py sfx, then finish')

    arr = small_frames(video)
    fps = p['fps'] or 30.0
    lum = arr.mean(axis=(1, 2, 3))
    black = np.where(lum < 12)[0]
    if len(black):
        fails.append(f'{len(black)} black frames, first at {black[0] / fps:.2f} s')
    d = np.abs(np.diff(arr, axis=0)).mean(axis=(1, 2, 3))
    run_, worst, at = 0, 0, 0
    for i, v in enumerate(d):
        run_ = run_ + 1 if v < 0.05 else 0
        if run_ > worst:
            worst, at = run_, i
    if worst / fps > 0.5:
        warns.append(f'frozen for {worst / fps:.2f} s ending at {(at + 1) / fps:.2f} s (frames missing? '
                     f'finish --hold-missing repeats them)')
    cues = [c[1] for c in BT.sfx_cues(spec)]
    glitches = []
    for i in range(1, len(arr) - 1):
        if d[i - 1] > 18 and d[i] > 18 and np.abs(arr[i + 1] - arr[i - 1]).mean() < 6:
            t = i / fps
            if all(abs(t - c) > 0.2 for c in cues):
                glitches.append(round(t, 2))
    if glitches:
        warns.append(f'{len(glitches)} single-frame flickers away from any sound cue at {glitches[:6]} s')
    notes.append(f'luma min {lum.min():.0f} / median {np.median(lum):.0f} / max {lum.max():.0f}; '
                 f'black frames {len(black)}; longest freeze {worst / fps:.2f} s; flickers {len(glitches)}')

    secs = [(f'{s:02d}s', min(max(0.05, float(s)), p['dur'] - 0.05)) for s in range(int(np.ceil(p['dur'])))]
    sheet(video, secs, 216, 384, 6, os.path.join(out_dir, 'contact_1fps.jpg'))
    picks = [('hook', 0.05)]
    for T in BT.tiers(spec):
        guns = [c[1] for c in BT.sfx_cues(spec) if c[0] in GUNS and T['start'] <= c[1] < T['end']]
        if guns:
            picks.append((f"T{T['index'] + 1} hit", guns[0] + 0.12))
        if T['stamp']:
            picks.append((f"T{T['index'] + 1} {T['stamp'][0]}", T['start'] + T['stamp'][1] + 0.45))
        if T['poll'] is not None:
            picks.append((f"T{T['index'] + 1} poll", min(T['start'] + T['poll'] + 0.45, p['dur'] - 0.05)))
    sheet(video, picks, 390, 693, 4, os.path.join(out_dir, 'phone_390.jpg'))
    notes.append(f'sheets: {os.path.join(out_dir, "contact_1fps.jpg")}, {os.path.join(out_dir, "phone_390.jpg")}')

    verdict = 'FAIL' if fails else ('PASS with warnings' if warns else 'PASS')
    lines = [f'# QC: {name}', ''] + [f'- {n}' for n in notes] + [''] + [f'- FAIL: {f}' for f in fails] + \
            [f'- WARN: {w}' for w in warns] + ['', f'**{verdict}**']
    with open(os.path.join(out_dir, 'report.md'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines) + '\n')
    for ln in lines[2:]:
        if ln:
            print('QC', ln.lstrip('- '))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
