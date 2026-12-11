"""blocky-3d-shorts / make.py: one command for the whole pipeline.

    python make.py new my-test                 # projects/my-test/spec.json from the defaults
    python make.py build my-test               # spec -> work/scene.blend (Blender, headless)
    python make.py stills my-test              # a few key frames at 50 % -> stills/ + stills_ui/ + sheet
    python make.py time my-test                # time one full-quality frame, estimate the full render
    python make.py render my-test              # every frame -> frames_raw/ (resumable: run again to continue)
    python make.py preview my-test             # fast draft: every frame at 50 %, 8 samples -> out/<name>_preview.mp4
    python make.py finish my-test              # sound + overlay + encode -> out/<name>.mp4
    python make.py all my-test                 # build, render, finish
    python make.py compare my-test --ref V.mp4 # side-by-side sheet against a reference video
    python make.py motion my-test              # how often each character stands still (no render, ~1 min)
    python make.py check my-test               # QC the finished mp4: format, loudness, glitches, phone sheet

A project is a folder name under <workspace>/projects, or any folder path. Blender is found from
--blender, the BLENDER environment variable, the spec's "blender" key, PATH, then common install
folders.
"""
import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
WORKSPACE = os.path.dirname(SKILL)
sys.path.insert(0, os.path.join(SKILL, 'shared'))
import beats as BT  # noqa: E402
import palette as PAL  # noqa: E402

BUILD = os.path.join(SKILL, 'blender', 'build_scene.py')
RENDER = os.path.join(SKILL, 'blender', 'render.py')
PY = sys.executable


def project_dir(name):
    if os.path.isdir(name) or os.sep in name or '/' in name:
        return os.path.abspath(name)
    return os.path.join(WORKSPACE, 'projects', name)


def find_blender(spec, override=None):
    cands = [override, os.environ.get('BLENDER'), spec.get('blender'), shutil.which('blender')]
    pats = [r'C:\Program Files\Blender Foundation\Blender*\blender.exe',
            os.path.expanduser(r'~\Documents\3d animation\blender\*\blender.exe'),
            os.path.expanduser(r'~\Documents\*\blender*\blender.exe'),
            '/Applications/Blender.app/Contents/MacOS/Blender', '/usr/bin/blender', '/snap/bin/blender']
    for p in pats:
        cands += sorted(glob.glob(p), reverse=True)
    for c in cands:
        if c and os.path.isfile(c):
            return c
    sys.exit('Blender not found. Install Blender 4.2 LTS or newer, then pass --blender PATH, '
             'set BLENDER, or put "blender": "PATH" in spec.json.')


def blender_running():
    """PIDs of Blender processes already running (two Blender jobs at once overload the laptop iGPU)."""
    try:
        if os.name == 'nt':
            out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq blender.exe', '/FO', 'CSV', '/NH'],
                                 capture_output=True, text=True).stdout
            return [ln.split('","')[1] for ln in out.splitlines() if ln.lower().startswith('"blender.exe"')]
        out = subprocess.run(['pgrep', '-x', 'blender'], capture_output=True, text=True).stdout
        return out.split()
    except (OSError, IndexError):
        return []


def run(cmd, cwd=None, quiet_prefixes=None):
    """Run and stream output. With quiet_prefixes, only lines starting with one of them are shown.
    Refuses to start Blender while another Blender is running (set BLOCKY_ALLOW_PARALLEL=1 to override)."""
    if 'blender' in os.path.basename(cmd[0]).lower() and not os.environ.get('BLOCKY_ALLOW_PARALLEL'):
        pids = blender_running()
        if pids:
            sys.exit(f'BLENDER BUSY: another Blender is running (PID {", ".join(pids)}). Wait for it to finish: '
                     'two jobs at once overload the GPU and both crawl (set BLOCKY_ALLOW_PARALLEL=1 to override).')
    print('>', ' '.join(f'"{c}"' if ' ' in c else c for c in cmd), flush=True)
    p = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         encoding='utf-8', errors='replace')
    tail = []
    for line in p.stdout:
        tail = (tail + [line])[-40:]
        if not quiet_prefixes or line.startswith(tuple(quiet_prefixes)) or 'Error' in line or 'Traceback' in line:
            print(line, end='', flush=True)
    if p.wait() != 0:
        print(''.join(tail))
        sys.exit(f'failed: {cmd[0]} (exit {p.returncode})')


BLENDER_LINES = ('BUILT', 'RENDER', 'FRAME', 'DONE', 'WARN', 'DROP')


def ctx(a):
    proj = project_dir(a.project)
    spec_path = os.path.join(proj, 'spec.json')
    spec = BT.load_spec(spec_path)
    return proj, spec_path, spec


def end_frame(spec):
    return int(round(BT.total(spec) * int(spec['fps'])))


def default_stills(spec):
    """One frame per beat worth checking: setup, hit, aftermath and verdict of each tier."""
    fps = int(spec['fps'])
    out = []
    for T in BT.tiers(spec):
        for rel in (0.5, 1.75, 2.5, T['length'] - 0.6):
            out.append(int(round((T['start'] + min(rel, T['length'] - 0.1)) * fps)))
    return sorted(set(out))


def cmd_new(a):
    proj = project_dir(a.project)
    os.makedirs(proj, exist_ok=True)
    p = os.path.join(proj, 'spec.json')
    if os.path.exists(p) and not a.force:
        sys.exit(f'{p} exists (use --force to overwrite)')
    src = os.path.join(SKILL, 'spec.json')
    spec = json.load(open(src, encoding='utf-8')) if os.path.exists(src) else BT.DEFAULT_SPEC
    spec = dict(spec, name=os.path.basename(proj))
    with open(p, 'w', encoding='utf-8') as fh:
        json.dump(spec, fh, indent=2)
    print(f'NEW {p}\nEdit it, then: python make.py build {a.project}')


def cmd_build(a):
    proj, spec_path, spec = ctx(a)
    for line in PAL.report(spec):          # shared/palette.py: room, figure/ground, props, game lookalikes
        print(line)
    blend = os.path.join(proj, 'work', 'scene.blend')
    os.makedirs(os.path.dirname(blend), exist_ok=True)
    args = [find_blender(spec, a.blender), '-b', '--factory-startup', '-P', BUILD, '--', '--blend', blend]
    if os.path.exists(spec_path):
        args += ['--spec', spec_path]
    run(args, quiet_prefixes=BLENDER_LINES)


def blender_render(a, out_dir, frames=None, rng=None, pct=None, samples=None, resume=True):
    proj, _, spec = ctx(a)
    blend = os.path.join(proj, 'work', 'scene.blend')
    if not os.path.exists(blend):
        cmd_build(a)
    args = [find_blender(spec, a.blender), '-b', blend, '-P', RENDER, '--', '--out', os.path.join(proj, out_dir)]
    if frames:
        args += ['--frames', ','.join(str(f) for f in frames)]
    if rng:
        args += ['--range', rng]
    if pct:
        args += ['--pct', str(pct)]
    if samples:
        args += ['--samples', str(samples)]
    if resume:
        args += ['--resume']
    run(args, quiet_prefixes=BLENDER_LINES)


def cmd_stills(a):
    proj, _, spec = ctx(a)
    frames = [int(x) for x in a.frames.split(',')] if a.frames else default_stills(spec)
    for sub in ('stills', 'stills_ui'):                 # start clean so the sheet shows only this run
        for old in glob.glob(os.path.join(proj, sub, 'f*.png')):
            os.remove(old)
    blender_render(a, 'stills', frames=frames, pct=a.pct or 50, samples=a.samples or 8, resume=False)
    run([PY, os.path.join(HERE, 'overlay.py'), '--project', proj, '--stills', 'stills', '--still-out', 'stills_ui'])
    run([PY, os.path.join(HERE, 'sheet.py'), '--project', proj, '--dir', 'stills_ui', '--frames',
         ','.join(map(str, frames)), '--out', os.path.join(proj, 'sheet.jpg')])


def cmd_time(a):
    proj, _, spec = ctx(a)
    fps = int(spec['fps'])
    T = BT.tiers(spec)[-1]
    f = int(round((T['start'] + 3.0) * fps))           # a busy frame: smoke, sparks, glow
    tmp = os.path.join(proj, 'work', 'timing')
    shutil.rmtree(tmp, ignore_errors=True)
    t0 = time.time()
    blender_render(a, os.path.join('work', 'timing'), frames=[f], pct=a.pct or 100, samples=a.samples, resume=False)
    took = time.time() - t0
    n = end_frame(spec) + 1
    print(f'TIME one frame (incl. ~10-20 s Blender start): {took:.0f} s. '
          f'Full render of {n} frames: about {took * n / 3600:.1f} h worst case '
          f'(frames after the first skip the start-up and are usually 30-60 % faster).')


def cmd_render(a):
    _, _, spec = ctx(a)
    rng = a.range or f'0:{end_frame(spec)}'
    blender_render(a, 'frames_raw', rng=rng, pct=a.pct, samples=a.samples, resume=True)


def cmd_sfx(a):
    proj, _, _ = ctx(a)
    run([PY, os.path.join(HERE, 'sfx.py'), '--project', proj])


def cmd_finish(a, frames_dir='frames_raw', out=None):
    proj, _, spec = ctx(a)
    cmd_sfx(a)
    args = [PY, os.path.join(HERE, 'overlay.py'), '--project', proj, '--frames', frames_dir]
    if out:
        args += ['--out', out]
    if getattr(a, 'hold_missing', False):
        args += ['--hold-missing']
    run(args)


def cmd_preview(a):
    proj, _, spec = ctx(a)
    blender_render(a, 'frames_preview', rng=f'0:{end_frame(spec)}', pct=a.pct or 50, samples=a.samples or 8,
                   resume=True)
    cmd_finish(a, 'frames_preview', os.path.join(proj, 'out', spec['name'] + '_preview.mp4'))


def cmd_motion(a):
    """Statue check: project every character mesh through the camera, frame by frame (blender/motion_probe.py)."""
    proj, _, spec = ctx(a)
    blend = os.path.join(proj, 'work', 'scene.blend')
    if not os.path.exists(blend):
        cmd_build(a)
    fps = int(spec['fps'])
    starts = ','.join(str(int(round(T['start'] * fps))) for T in BT.tiers(spec))
    args = [find_blender(spec, a.blender), '-b', blend, '-P', os.path.join(SKILL, 'blender', 'motion_probe.py'),
            '--', '--tiers', starts, '--csv', os.path.join(proj, 'work', 'motion.csv')]
    if a.thr:
        args += ['--thr', str(a.thr)]
    run(args, quiet_prefixes=('MOTION',))


def cmd_check(a):
    """Last gates: the finished mp4 (tools/qc.py: format, loudness, black/frozen/glitch frames, phone sheet), then
    the monetization rules (tools/monetize_check.py: gore, kids, brands, licences, variety)."""
    proj, _, spec = ctx(a)
    for line in PAL.report(spec):
        print(line)
    args = [PY, os.path.join(HERE, 'qc.py'), '--project', proj]
    if a.video:
        args += ['--video', a.video]
    subprocess.run(args)
    subprocess.run([PY, os.path.join(HERE, 'monetize_check.py'), proj])   # references/monetization.md


def cmd_all(a):
    cmd_build(a)
    cmd_render(a)
    cmd_finish(a)


def cmd_compare(a):
    proj, _, spec = ctx(a)
    ref = a.ref or spec.get('reference_video')
    if not ref:
        sys.exit('pass --ref VIDEO or set "reference_video" in spec.json')
    fr = os.path.join(proj, 'frames_raw')
    folder = 'frames_raw' if os.path.isdir(fr) and os.listdir(fr) else 'stills_ui'
    args = [PY, os.path.join(HERE, 'sheet.py'), '--project', proj, '--ref', ref, '--dir', a.dir or folder,
            '--out', os.path.join(proj, 'compare.jpg')]
    if a.times:
        args += ['--times', a.times]
    run(args)


def main():
    if hasattr(sys.stdout, 'reconfigure'):                # emoji-safe printing on Windows consoles
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('command', choices=['new', 'build', 'stills', 'time', 'render', 'sfx', 'preview',
                                        'finish', 'all', 'compare', 'motion', 'check'])
    ap.add_argument('project')
    ap.add_argument('--blender')
    ap.add_argument('--frames', help='stills: comma-separated frame numbers')
    ap.add_argument('--range', help='render: a:b')
    ap.add_argument('--pct', type=int)
    ap.add_argument('--samples', type=int)
    ap.add_argument('--hold-missing', action='store_true', help='finish: repeat frames that are not rendered yet')
    ap.add_argument('--ref', help='compare: reference video')
    ap.add_argument('--times', help='compare: comma-separated seconds')
    ap.add_argument('--dir', help='compare: frames folder (default frames_raw, else stills_ui)')
    ap.add_argument('--video', help='check: the mp4 to check (default out/<name>.mp4, else the preview)')
    ap.add_argument('--thr', type=float, help='motion: pixels a character must move per frame to count as moving')
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()
    globals()['cmd_' + a.command](a)


if __name__ == '__main__':
    main()
