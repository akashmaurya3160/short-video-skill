"""blocky-3d-shorts / overlay.py: the 2D layer, the sound and the final encode.

Puts the pixel title, the chest icon, the fail X / pass check stamps and the end poll on top of
the rendered frames, at the times beats.overlay_events() gives, then streams the frames to ffmpeg
with the sound effects track.

    python overlay.py --project ../../projects/armor-test                  # -> out/<name>.mp4
    python overlay.py --project ... --stills stills --still-out stills_ui    # preview a few frames

Layout (measured on the 1080 x 1920 reference): title centred at y 170, fitted to the width at
pixel scale 11 or less; icon centred at (540, 378), 16 px art at scale 15; the X is stamped over
the icon, the check sits 55 px right and 45 px down of its centre; the poll row is X at x 270,
the icon with "or" at 540, the check at 800. Styles from the other reference shorts (spec
"overlay"): a two-line title with the material word in its colour, titles typed on, a bigger
icon pop with overshoot, and "X OR? check" / "check OR? X" polls. See POPS for the curves.
"""
import argparse
import glob
import os
import re
import subprocess
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', 'shared')))
sys.path.insert(0, HERE)
import beats as BT  # noqa: E402
import pixelart as PA  # noqa: E402

DESIGN_W = 1080
TITLE_Y, TITLE_MAX, TITLE_FIT = 170, 11, 1000
TITLE2_Y, TITLE2_MAX = (140, 254), 12          # two-line title: material word, then ARMOR
ICON_XY, ICON_SCALE = (540, 378), 15
ICON2_Y = 470                                  # icon sits lower under a two-line title
CHECK_OFFSET, STAMP_SCALE, CHECK_SCALE = (55, 45), 15, 11
POLL_X, POLL_SCALE = (270, 540, 800), 14
POLL_OR_X, POLL_OR_SCALE = (230, 540, 860), 18  # "X OR? check" rows (videos 02 and 03)
TYPEON = 0.20                                  # seconds to type a title on (video 02)
# house HUD (our own, not from the references): one blocky segment per round above the title, filling in the
# studio's accent colour as the round plays. Sits at y 54, clear of the title (two-line titles start at ~88).
BAR_Y, BAR_H, BAR_X, BAR_GAP, BAR_EDGE = 54, 12, (190, 890), 14, 4
# upgrade ladder (rung_ routines): "TRY n" under the icon, and each bar segment turns red or green at its verdict
TRY_DY, TRY_SCALE = 162, 7
HEARTS_Y, HEARTS_SCALE, ICON_HEARTS_Y, ICON_HEARTS_SCALE, TRY_HEARTS_DY = 335, 4, 472, 11, 126
COUNT_SCALE, COUNT_COLOUR = 17, '#FFE15A'      # drop rounds: the big block counter under the title
TEASE_Y, TEASE_SCALE = 610, 9                  # the last round's comment bait ("10,000 NEXT?")
VERDICT_RGBA = {'fail': (232, 64, 47, 255), 'pass': (59, 209, 111, 255)}

# pop-in curves: (seconds since appearing, scale). Measured at 60 fps on the references.
POPS = {
    'snap':  ((0.0, 0.25), (1 / 30, 0.75), (2 / 30, 1.12), (3 / 30, 0.97), (4 / 30, 1.0)),       # video 01
    'big':   ((0.0, 0.3), (0.05, 1.0), (0.10, 1.6), (0.18, 1.45), (0.26, 1.15), (0.33, 1.0)),     # 02, 03
    'stamp': ((0.0, 0.25), (0.07, 1.0), (0.14, 1.35), (0.20, 1.15), (0.27, 1.0)),                 # 02, 05
}


def pop(dt, curve='snap'):
    """Pop-in scale for something that appeared dt seconds ago."""
    if dt < 0:
        return 0.0
    keys = POPS.get(curve, POPS['snap'])
    for (t0, s0), (t1, s1) in zip(keys, keys[1:]):
        if dt < t1:
            return s0 + (s1 - s0) * (dt - t0) / (t1 - t0)
    return keys[-1][1]


def split_title(text):
    """'CHAIN MAIL ARMOR' -> ('CHAIN MAIL', 'ARMOR'): the last word goes on the second line."""
    words = text.split()
    return (' '.join(words[:-1]), words[-1]) if len(words) > 1 else (text, '')


class Overlay:
    def __init__(self, spec, width):
        self.spec = spec
        self.k = width / float(DESIGN_W)
        self.events = BT.overlay_events(spec)
        self.tiers = BT.tiers(spec)
        self.fps = int(spec['fps'])
        self.end_f = int(round(BT.total(spec) * self.fps))
        self.style = dict(BT.DEFAULT_SPEC['overlay'], **spec.get('overlay', {}))
        self._cache = {}

    def sc(self, s):
        return max(1, int(round(s * self.k)))

    def fit(self, text, s_max, width=TITLE_FIT):
        s = s_max
        while s > 2 and PA.text_width(text, s) > width:
            s -= 1
        return s

    def sprite(self, key):
        if key not in self._cache:
            kind = key[0]
            if kind == 'title':
                self._cache[key] = PA.text(key[1], self.sc(self.fit(key[1], TITLE_MAX)))
            elif kind == 'title2':                     # (kind, text, hex colour, scale)
                self._cache[key] = PA.text(key[1], self.sc(key[3]), fill=PA._rgba(key[2]))
            elif kind == 'icon':
                self._cache[key] = PA.chest_icon(key[1], self.sc(key[3] if len(key) > 3 else ICON_SCALE), key[2])
            elif kind == 'icon_dim':
                im = PA.chest_icon(key[1], self.sc(POLL_SCALE), key[2]).copy()
                a = im.getchannel('A').point(lambda v: v * 0.55)
                im.putalpha(a)
                self._cache[key] = im
            elif kind == 'poll_icon':
                self._cache[key] = PA.poll_icon(key[1], self.sc(POLL_SCALE), key[2])
            elif kind == 'or':
                self._cache[key] = PA.text('OR?', self.sc(POLL_OR_SCALE))
            elif kind == 'cross':
                self._cache[key] = PA.cross(self.sc(key[1]))
            elif kind == 'check':
                self._cache[key] = PA.check(self.sc(key[1]))
            elif kind == 'try':
                self._cache[key] = PA.text(f'TRY {key[1]}', self.sc(TRY_SCALE))
            elif kind == 'count':
                self._cache[key] = PA.text(key[1], self.sc(COUNT_SCALE), fill=PA._rgba(COUNT_COLOUR))
            elif kind == 'tease':
                self._cache[key] = PA.text(key[1], self.sc(TEASE_SCALE), fill=PA._rgba(COUNT_COLOUR))
            elif kind == 'hearts':
                self._cache[key] = PA.heart_bar(key[1], scale=self.sc(HEARTS_SCALE))
        return self._cache[key]

    def put(self, canvas, img, cx, cy, scale=1.0, crop_w=None):
        if scale <= 0.01:
            return
        if crop_w is not None:                          # type-on: show the left part only
            if crop_w <= 0:
                return
            full_w = img.width
            img = img.crop((0, 0, min(full_w, crop_w), img.height))
            cx = cx - (full_w - img.width) / 2 / self.k
        if abs(scale - 1.0) > 1e-3:
            img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.NEAREST)
        x = int(round(cx * self.k - img.width / 2))
        y = int(round(cy * self.k - img.height / 2))
        canvas.alpha_composite(img, (x, y)) if x >= 0 and y >= 0 else canvas.paste(img, (x, y), img)

    def typed(self, text, dt, scale):
        """Pixel width of the part of `text` typed after dt seconds, or None when typing is off."""
        if not self.style.get('title_typeon') or dt >= TYPEON:
            return None
        n = max(1, int(len(text) * dt / TYPEON) + 1)
        return PA.text(text[:n], self.sc(scale)).width

    def draw(self, canvas, t):
        f = int(round(t * self.fps))
        # Sync HUD cuts to the exact frame numbers Blender uses (F(s) = round(s * fps)) so no frame
        # ever draws two tiers' overlays on top of each other or lags one frame behind the 3D cut.
        tier = next((T for T in self.tiers
                     if round(T['start'] * self.fps) <= f < round(T['end'] * self.fps) + (
                         1 if round(T['end'] * self.fps) >= self.end_f else 0)), None)
        if tier is not None:
            t = max(t, tier['start'])
        live = [e for e in self.events
                if round(e['start'] * self.fps) <= f < round(e['end'] * self.fps) + (
                    1 if round(e['end'] * self.fps) >= self.end_f else 0)]
        polling = any(e['kind'] == 'poll' for e in live)
        has_hearts = any(e['kind'] == 'hearts' for e in live)
        two = self.style.get('title') == 'two_line'
        icon_y = ICON_HEARTS_Y if has_hearts else (ICON2_Y if two else ICON_XY[1])
        icon_sc = ICON_HEARTS_SCALE if has_hearts else ICON_SCALE
        try_dy = TRY_HEARTS_DY if has_hearts else TRY_DY
        curve = self.style.get('pop', 'big')
        for e in live:
            dt = t - e['start']
            if e['kind'] == 'title':
                if two:
                    top, bottom = split_title(e['text'])
                    colour = e.get('color') or PA.TITLE_COLORS.get(e.get('armor'), '#FFFFFF')
                    s1 = self.fit(top, TITLE2_MAX)
                    s2 = self.fit(bottom, TITLE2_MAX) if bottom else s1
                    self.put(canvas, self.sprite(('title2', top, colour, s1)), DESIGN_W / 2, TITLE2_Y[0],
                             crop_w=self.typed(top, dt, s1))
                    if bottom:
                        self.put(canvas, self.sprite(('title2', bottom, '#FFFFFF', s2)), DESIGN_W / 2, TITLE2_Y[1],
                                 crop_w=self.typed(bottom, dt, s2))
                else:
                    s = self.fit(e['text'], TITLE_MAX)
                    self.put(canvas, self.sprite(('title', e['text'])), DESIGN_W / 2, TITLE_Y,
                             crop_w=self.typed(e['text'], dt, s))
            elif e['kind'] == 'hearts':
                vals = e['vals']
                if t < e['t0']:
                    hv = vals[0]
                elif t <= e['t1']:
                    u = (t - e['t0']) / max(1e-3, e['t1'] - e['t0'])
                    hv = vals[0] + (vals[1] - vals[0]) * u
                elif len(vals) > 2:
                    t2 = e['t1'] + 0.30
                    if t < t2:
                        hv = vals[1]
                    else:
                        u2 = min(1.0, (t - t2) / 0.15)
                        hv = vals[1] + (vals[2] - vals[1]) * u2
                else:
                    hv = vals[1]
                hv = round(max(0.0, min(10.0, float(hv))) * 2.0) / 2.0
                jitter = (1.0 + 0.08 * max(0.0, 1.0 - (t - e['t0']) / 0.25)) if e['t0'] <= t <= e['t0'] + 0.25 else 1.0
                sc = pop(t - e['pop'], curve) * jitter if t - e['pop'] < 0.35 else jitter
                self.put(canvas, self.sprite(('hearts', hv)), DESIGN_W / 2, HEARTS_Y, sc)
            elif e['kind'] == 'icon' and not polling:
                self.put(canvas, self.sprite(('icon', e['armor'], e.get('label'), icon_sc)), ICON_XY[0], icon_y,
                         pop(t - e['pop'], curve))
            elif e['kind'] == 'stamp' and not polling:
                sc = pop(dt, 'stamp' if curve == 'big' else 'snap') * (icon_sc / float(ICON_SCALE))
                if e['stamp'] == 'fail':
                    self.put(canvas, self.sprite(('cross', STAMP_SCALE)), ICON_XY[0], icon_y, sc)
                else:
                    self.put(canvas, self.sprite(('check', CHECK_SCALE)),
                             ICON_XY[0] + CHECK_OFFSET[0] * icon_sc / ICON_SCALE,
                             icon_y + CHECK_OFFSET[1] * icon_sc / ICON_SCALE, sc)
            elif e['kind'] == 'poll':
                self.draw_poll(canvas, e, dt, icon_y, curve)
            elif e['kind'] == 'counter' and t >= e['t0']:
                # climbs with the landings (fast first, like a pile filling), then holds the exact count
                k = min(1.0, (t - e['t0']) / max(1e-3, e['t1'] - e['t0']))
                shown = e['n'] if k >= 1.0 else max(1, int(round(e['n'] * (1 - (1 - k) ** 2))))
                bump = pop(t - e['t0'], curve) if t - e['t0'] < 0.4 else (
                    1.0 + 0.12 * max(0.0, 1 - (t - e['t1']) / 0.25) if t >= e['t1'] else 1.0)
                self.put(canvas, self.sprite(('count', BT.count_text(shown))), ICON_XY[0], icon_y, bump)
            elif e['kind'] == 'tease':
                self.put(canvas, self.sprite(('tease', e['text'])), DESIGN_W / 2, TEASE_Y, pop(dt, curve))
            elif e['kind'] == 'attempt':
                self.put(canvas, self.sprite(('try', e['n'])), ICON_XY[0], icon_y + try_dy, pop(t - e['pop'], curve))
        if self.style.get('progress', True):
            self.draw_progress(canvas, t)
        return canvas

    def draw_progress(self, canvas, t):
        f = int(round(t * self.fps))
        ts = self.tiers
        n = len(ts)
        if n < 2:
            return
        d = ImageDraw.Draw(canvas)
        k = self.k
        w = (BAR_X[1] - BAR_X[0] - BAR_GAP * (n - 1)) / n
        for i, T in enumerate(ts):
            bd = dict(self.spec.get('backdrop', {}), **(T.get('backdrop') or {}))
            accent = PA._rgba(bd.get('accent', '#FFE15A'))
            x0 = BAR_X[0] + i * (w + BAR_GAP)
            box = [int(x0 * k), int((BAR_Y - BAR_H / 2) * k), int((x0 + w) * k), int((BAR_Y + BAR_H / 2) * k)]
            e = max(1, int(BAR_EDGE * k))
            d.rectangle([box[0] - e, box[1] - e, box[2] + e, box[3] + e], fill=(20, 16, 24, 255))
            d.rectangle(box, fill=(70, 62, 80, 255))          # empty track (solid: ImageDraw does not blend on RGBA)
            frac = 1.0 if f >= int(round(T['end'] * self.fps)) else min(1.0, max(0.0, (t - T['start']) / T['length']))
            if T['routine'].startswith('rung_') and T['stamp'] and t >= T['start'] + T['stamp'][1]:
                accent, frac = VERDICT_RGBA[T['stamp'][0]], 1.0      # ladder: the round's verdict colours it
            if frac > 0:
                d.rectangle([box[0], box[1], box[0] + int((box[2] - box[0]) * frac), box[3]], fill=accent)

    def draw_poll(self, canvas, e, dt, y, curve):
        style = self.style.get('poll', 'icon_or')
        sc = lambda d: pop(d, 'stamp' if curve == 'big' else 'snap')  # noqa: E731
        if style == 'icon_or':
            self.put(canvas, self.sprite(('cross', POLL_SCALE)), POLL_X[0], y, sc(dt))
            self.put(canvas, self.sprite(('poll_icon', e['armor'], e.get('label'))), POLL_X[1], y, sc(dt - 1 / 60))
            self.put(canvas, self.sprite(('check', POLL_SCALE)), POLL_X[2], y, sc(dt - 1 / 30))
            return
        first, last = (('cross', 'check') if style == 'x_or_check' else ('check', 'cross'))
        if style == 'check_or_x':                       # the icon stays, dimmed, behind "OR?"
            self.put(canvas, self.sprite(('icon_dim', e['armor'], e.get('label'))), POLL_OR_X[1], y)
        self.put(canvas, self.sprite((first, POLL_SCALE)), POLL_OR_X[0], y, sc(dt))
        self.put(canvas, self.sprite(('or',)), POLL_OR_X[1], y, sc(dt - 1 / 60))
        self.put(canvas, self.sprite((last, POLL_SCALE)), POLL_OR_X[2], y, sc(dt - 1 / 30))


def frame_files(folder):
    out = {}
    for p in glob.glob(os.path.join(folder, 'f*.png')):
        m = re.match(r'f(\d+)\.png$', os.path.basename(p))
        if m:
            out[int(m.group(1))] = p
    return out


def load_frame(path, size):
    im = Image.open(path).convert('RGBA')
    if im.size != size:
        im = im.resize(size, Image.LANCZOS)
    return im


def main():
    if hasattr(sys.stdout, 'reconfigure'):                # emoji-safe printing on Windows consoles
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser()
    ap.add_argument('--project', required=True)
    ap.add_argument('--spec', default=None, help='default: <project>/spec.json')
    ap.add_argument('--frames', default='frames_raw')
    ap.add_argument('--audio', default='audio/sfx.wav')
    ap.add_argument('--out', default=None, help='default: <project>/out/<name>.mp4')
    ap.add_argument('--stills', default=None, help='composite these frames to PNGs instead of encoding')
    ap.add_argument('--still-out', default='stills_ui')
    ap.add_argument('--hold-missing', action='store_true', help='repeat the last frame where one is missing')
    ap.add_argument('--crf', default='18')
    a = ap.parse_args()

    proj = os.path.abspath(a.project)
    spec = BT.load_spec(a.spec or os.path.join(proj, 'spec.json'))
    fps = int(spec['fps'])
    size = tuple(spec['resolution'])
    ov = Overlay(spec, size[0])

    if a.stills:
        src = frame_files(os.path.join(proj, a.stills))
        dst = os.path.join(proj, a.still_out)
        os.makedirs(dst, exist_ok=True)
        for f, p in sorted(src.items()):
            ov.draw(load_frame(p, size), f / fps).convert('RGB').save(os.path.join(dst, f'f{f:04d}.png'))
        print(f'OVERLAY {len(src)} stills -> {dst}')
        return

    files = frame_files(os.path.join(proj, a.frames))
    n = int(round(BT.total(spec) * fps)) + 1
    missing = [f for f in range(n) if f not in files]
    if missing and not a.hold_missing:
        sys.exit(f'{len(missing)} of {n} frames missing in {a.frames} (first: {missing[:5]}). '
                 f'Render them, or pass --hold-missing for a rough cut.')
    out = a.out or os.path.join(proj, 'out', spec['name'] + '.mp4')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    audio = os.path.join(proj, a.audio)
    cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{size[0]}x{size[1]}', '-r', str(fps), '-i', '-']
    if os.path.exists(audio):
        cmd += ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k', '-shortest']
    else:
        print(f'(no sound: {audio} not found; run tools/sfx.py first)')
    cmd += ['-c:v', 'libx264', '-preset', 'medium', '-crf', a.crf, '-pix_fmt', 'yuv420p',
            '-movflags', '+faststart', out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    last = None
    for f in range(n):
        p = files.get(f)
        if p:
            last = load_frame(p, size)
        if last is None:
            last = Image.new('RGBA', size, (211, 117, 142, 255))
        frame = ov.draw(last.copy(), f / fps)
        proc.stdin.write(frame.convert('RGB').tobytes())
        if f % 60 == 0:
            print(f'ENCODE {f}/{n}', flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        sys.exit('ffmpeg failed')
    print(f'WROTE {out}  ({n} frames, {n / fps:.2f} s)')


if __name__ == '__main__':
    main()
