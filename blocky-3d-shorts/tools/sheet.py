"""blocky-3d-shorts / sheet.py: contact sheets for checking stills, and side-by-side against a reference.

    python sheet.py --project P --dir stills_ui --out P/sheet.jpg            # grid of frames, labelled
    python sheet.py --project P --ref ref.mp4 --dir frames_raw --times 1.8,5.2 --out P/compare.jpg
    python sheet.py --video OUT.mp4 --out P/video_sheet.jpg [--times 1,2.5,4]   # frames of a finished video

In compare mode each column is the reference frame at a time (top) over our nearest frame (bottom).
Default times: four beats per tier (setup, hit, aftermath, verdict). Pattern after the side-by-side
sheet in claude-animated-shorts (MIT), rewritten for this pipeline.
"""
import argparse
import glob
import io
import os
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', 'shared')))
import beats as BT  # noqa: E402

CELL_W = 300


def font(size=18):
    for name in ('consola.ttf', 'arial.ttf', 'DejaVuSansMono.ttf'):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def label(im, text, color=(255, 255, 0)):
    d = ImageDraw.Draw(im)
    f = font(16)
    d.rectangle((0, 0, im.width, 22), fill=(0, 0, 0))
    d.text((5, 2), text, fill=color, font=f)
    return im


def fit(im, w=CELL_W):
    return im.convert('RGB').resize((w, int(im.height * w / im.width)), Image.LANCZOS)


def frames_in(folder):
    out = {}
    for p in glob.glob(os.path.join(folder, 'f*.png')):
        m = re.match(r'f(\d+)\.png$', os.path.basename(p))
        if m:
            out[int(m.group(1))] = p
    return out


def ref_frame(video, t):
    cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1',
           '-f', 'image2pipe', '-vcodec', 'png', '-']
    data = subprocess.run(cmd, capture_output=True).stdout
    return Image.open(io.BytesIO(data)) if data else Image.new('RGB', (1080, 1920), (40, 40, 40))


def grid(cells, cols):
    w = max(c.width for c in cells)
    h = max(c.height for c in cells)
    rows = (len(cells) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * w, rows * h), (20, 20, 20))
    for i, c in enumerate(cells):
        sheet.paste(c, ((i % cols) * w, (i // cols) * h))
    return sheet


def default_times(spec):
    out = []
    for T in BT.tiers(spec):
        for rel in (0.5, 1.75, 2.5, T['length'] - 0.6):
            out.append(round(T['start'] + min(rel, T['length'] - 0.1), 3))
    return out


def main():
    if hasattr(sys.stdout, 'reconfigure'):                # emoji-safe printing on Windows consoles
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser()
    ap.add_argument('--project')
    ap.add_argument('--video', default=None, help='sheet of a finished mp4 (every 1.5 s, or --times)')
    ap.add_argument('--spec', default=None)
    ap.add_argument('--dir', default='stills_ui')
    ap.add_argument('--frames', default=None)
    ap.add_argument('--ref', default=None)
    ap.add_argument('--times', default=None)
    ap.add_argument('--cols', type=int, default=0)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    if a.video:
        out = subprocess.run(['ffmpeg', '-i', a.video], capture_output=True, text=True, errors='replace').stderr
        dur = 10.0
        for ln in out.splitlines():
            if 'Duration:' in ln:
                h, m, sec = ln.split('Duration:')[1].split(',')[0].strip().split(':')
                dur = int(h) * 3600 + int(m) * 60 + float(sec)
        times = [float(x) for x in a.times.split(',')] if a.times else [round(0.4 + 1.5 * k, 2) for k in
                                                                        range(int((dur - 0.4) / 1.5) + 1)]
        cells = [label(fit(ref_frame(a.video, t), 220), f'{t:.2f}s') for t in times]
        sheet = grid(cells, a.cols or min(10, len(cells)))
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        sheet.save(a.out, quality=85)
        print(f'SHEET {len(cells)} cells -> {a.out}')
        return
    if not a.project:
        sys.exit('pass --project (or --video)')
    proj = os.path.abspath(a.project)
    spec = BT.load_spec(a.spec or os.path.join(proj, 'spec.json'))
    fps = int(spec['fps'])
    have = frames_in(os.path.join(proj, a.dir))
    if not have:
        sys.exit(f'no f####.png frames in {os.path.join(proj, a.dir)}')

    if a.ref:
        times = [float(x) for x in a.times.split(',')] if a.times else default_times(spec)
        cells = []
        for t in times:
            f = min(have, key=lambda k: abs(k - t * fps))
            top = label(fit(ref_frame(a.ref, t)), f'REF {t:.2f}s', (120, 220, 255))
            bot = label(fit(Image.open(have[f])), f'OURS f{f} {f / fps:.2f}s')
            col = Image.new('RGB', (CELL_W, top.height + bot.height))
            col.paste(top, (0, 0))
            col.paste(bot, (0, top.height))
            cells.append(col)
        sheet = grid(cells, a.cols or min(6, len(cells)))
    else:
        nums = [int(x) for x in a.frames.split(',')] if a.frames else sorted(have)
        cells = [label(fit(Image.open(have[f])), f'f{f}  {f / fps:.2f}s') for f in nums if f in have]
        sheet = grid(cells, a.cols or min(8, len(cells)))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    sheet.save(a.out, quality=88)
    print(f'SHEET {len(cells)} cells -> {a.out}')


if __name__ == '__main__':
    main()
