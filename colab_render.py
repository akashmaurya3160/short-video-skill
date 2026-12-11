"""Google Colab / headless Linux render runner for all 4 built 100M+ short concepts.

Usage (inside Google Colab or headless Linux):
    python colab_render.py --setup                 # install Blender 4.2 LTS, xvfb, ffmpeg, Playwright + three.js
    python colab_render.py --all                   # render + finish + QC all 4 projects
    python colab_render.py --projects drop-blocks-005 anvil-ladder-005
    python colab_render.py --all --pct 50 --samples 8   # fast draft render check
"""
import argparse
import functools
import http.server
import json
import os
import shutil
import socketserver
import subprocess
import sys
import threading

ROOT = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(ROOT, 'blocky-3d-shorts', 'tools')
BLENDER_DIR = '/opt/blender-4.2'
BLENDER_URL = 'https://download.blender.org/release/Blender4.2/blender-4.2.5-linux-x64.tar.xz'

BLENDER_PROJECTS = ['drop-blocks-005', 'ladder-vs-sniper-005', 'anvil-ladder-005']
VOXEL_PROJECTS = ['voxel-fortress-005']
ALL_PROJECTS = BLENDER_PROJECTS + VOXEL_PROJECTS


def run(cmd, cwd=None, check=True, env=None):
    print('>', ' '.join(str(c) for c in cmd), flush=True)
    return subprocess.run([str(c) for c in cmd], cwd=cwd, check=check, env=env)


def find_blender():
    for cand in (
        os.environ.get('BLENDER'),
        os.path.join(BLENDER_DIR, 'blender'),
        shutil.which('blender'),
    ):
        if cand and os.path.isfile(cand):
            return cand
    return None


def setup_colab():
    """Install Linux headless deps, Blender 4.2 LTS, Python libs, and Playwright/Three.js."""
    if os.name == 'nt':
        sys.exit('colab_render.py --setup is meant for Linux / Google Colab.')
    apt_env = os.environ.copy()
    apt_env['DEBIAN_FRONTEND'] = 'noninteractive'
    run(['apt-get', 'update', '-qq'], env=apt_env)
    run([
        'apt-get', 'install', '-y', '-qq',
        'ffmpeg', 'xvfb', 'libx11-6', 'libxi6', 'libxxf86vm1', 'libxfixes3',
        'libxrender1', 'libgl1', 'libxkbcommon0', 'libsm6', 'libglu1-mesa',
        'libegl1', 'libgbm1', 'fonts-dejavu-core', 'wget', 'xz-utils', 'nodejs', 'npm'
    ], env=apt_env)
    run([sys.executable, '-m', 'pip', 'install', '-q', 'numpy', 'scipy', 'pillow', 'playwright'])
    run([sys.executable, '-m', 'playwright', 'install', 'chromium'])
    run([sys.executable, '-m', 'playwright', 'install-deps', 'chromium'], env=apt_env)
    if not find_blender():
        tar_path = '/tmp/blender42.tar.xz'
        print('Downloading Blender 4.2.5 LTS...', flush=True)
        run(['wget', '-q', BLENDER_URL, '-O', tar_path])
        os.makedirs(BLENDER_DIR, exist_ok=True)
        run(['tar', '-xf', tar_path, '-C', BLENDER_DIR, '--strip-components=1'])
        os.remove(tar_path)
    # Link Three.js into voxel-fortress-005/vendor/three
    for vp in VOXEL_PROJECTS:
        pdir = os.path.join(ROOT, 'projects', vp)
        if os.path.isdir(pdir):
            run(['npm', 'install', '--no-save', 'three@0.169.0'], cwd=pdir)
            src = os.path.join(pdir, 'node_modules', 'three')
            dst = os.path.join(pdir, 'vendor', 'three')
            os.makedirs(os.path.join(dst, 'addons'), exist_ok=True)
            shutil.copy(os.path.join(src, 'build', 'three.module.js'), os.path.join(dst, 'three.module.js'))
            env_dir = os.path.join(dst, 'addons', 'environments')
            os.makedirs(env_dir, exist_ok=True)
            shutil.copy(
                os.path.join(src, 'examples', 'jsm', 'environments', 'RoomEnvironment.js'),
                os.path.join(env_dir, 'RoomEnvironment.js'),
            )
    print('SETUP COMPLETE. Blender:', find_blender(), flush=True)


def select_blender_prefix(blender, blend, smoke_dir, render_py):
    """Find a working headless OpenGL runner for Blender 4.2 EEVEE (Colab NVIDIA EGL -> native EGL -> xvfb -> Mesa)."""
    if os.name == 'nt':
        return [], os.environ.copy()
    nv_env = {}
    if os.path.isdir('/usr/lib64-nvidia'):
        icd = '/tmp/10_nvidia.json'
        with open(icd, 'w', encoding='utf-8') as fh:
            fh.write('{"file_format_version":"1.0.0","ICD":{"library_path":"libEGL_nvidia.so.0"}}\n')
        nv_env = {
            '__EGL_VENDOR_LIBRARY_FILENAMES': icd,
            'LD_LIBRARY_PATH': '/usr/lib64-nvidia:' + os.environ.get('LD_LIBRARY_PATH', ''),
        }
    candidates = [
        ('NVIDIA T4 EGL', [], nv_env) if nv_env else (None, None, {}),
        ('native headless EGL', [], {}),
        ('xvfb-run', ['xvfb-run', '-a', '-s', '-screen 0 1280x2000x24'] if shutil.which('xvfb-run') else None, {}),
        ('xvfb-run + Mesa 4.5', ['xvfb-run', '-a', '-s', '-screen 0 1280x2000x24'] if shutil.which('xvfb-run') else None,
         {'LIBGL_ALWAYS_SOFTWARE': '1', 'MESA_GL_VERSION_OVERRIDE': '4.5'}),
    ]
    for label, pfx, extra_env in candidates:
        if pfx is None or label is None:
            continue
        env = os.environ.copy()
        env.update(extra_env)
        if pfx and 'DISPLAY' in env:
            env.pop('DISPLAY', None)
        cmd = pfx + [blender, '-b', blend, '-P', render_py, '--',
                     '--out', smoke_dir, '--frames', '0', '--pct', '50', '--samples', '4']
        print(f'Testing Blender EEVEE ({label})...', flush=True)
        r = subprocess.run(cmd, env=env, capture_output=True, text=True)
        if r.returncode == 0 and os.path.exists(os.path.join(smoke_dir, 'f0000.png')):
            print(f'Using Blender EEVEE mode: {label}', flush=True)
            if 'Mesa' in label or label == 'xvfb-run':
                print('WARNING: Running without NVIDIA GPU EGL (software Mesa is ~200+ s/frame). Use a T4 GPU runtime!', flush=True)
            return pfx, env
        print(f'Mode {label} failed (rc={r.returncode}): {r.stderr[-300:]}', flush=True)
    sys.exit('Could not initialize Blender 4.2 EEVEE on this runtime.')


def render_blender_project(name, pct=100, samples=24, rebuild=False):
    blender = find_blender()
    if not blender:
        sys.exit('Blender not found. Run: python colab_render.py --setup')
    proj = os.path.join(ROOT, 'projects', name)
    blend = os.path.join(proj, 'work', 'scene.blend')
    spec = os.path.join(proj, 'spec.json')
    if rebuild or not os.path.exists(blend):
        os.makedirs(os.path.dirname(blend), exist_ok=True)
        run([
            blender, '-b', '--factory-startup',
            '-P', os.path.join(ROOT, 'blocky-3d-shorts', 'blender', 'build_scene.py'),
            '--', '--blend', blend, '--spec', spec,
        ])
    out_frames = 'frames_preview' if pct < 100 else 'frames_raw'
    render_py = os.path.join(ROOT, 'blocky-3d-shorts', 'blender', 'render.py')
    smoke_dir = os.path.join(proj, 'work', 'smoke_test')
    pfx, env = select_blender_prefix(blender, blend, smoke_dir, render_py)
    sys.path.insert(0, os.path.join(ROOT, 'blocky-3d-shorts', 'shared'))
    import beats as BT
    sp = BT.load_spec(spec)
    end_f = int(round(BT.total(sp) * int(sp['fps'])))
    cmd = pfx + [
        blender, '-b', blend, '-P', render_py, '--',
        '--out', os.path.join(proj, out_frames), '--range', f'0:{end_f}',
        '--pct', str(pct), '--samples', str(samples), '--resume'
    ]
    print('>', ' '.join(str(c) for c in cmd), flush=True)
    subprocess.run(cmd, env=env, check=True)
    # Synthesize audio if missing, composite HUD + audio, then QC
    audio = os.path.join(proj, 'audio', 'sfx.wav')
    if not os.path.exists(audio):
        run([sys.executable, os.path.join(TOOLS, 'sfx.py'), '--project', proj])
    out_mp4 = os.path.join(proj, 'out', f"{name}{'_preview' if pct < 100 else ''}.mp4")
    run([sys.executable, os.path.join(TOOLS, 'overlay.py'), '--project', proj, '--frames', out_frames, '--out', out_mp4])
    run([sys.executable, os.path.join(TOOLS, 'qc.py'), '--project', proj, '--video', out_mp4])
    run([sys.executable, os.path.join(TOOLS, 'monetize_check.py'), proj])


def render_voxel_project(name, pct=100):
    from playwright.sync_api import sync_playwright
    proj = os.path.join(ROOT, 'projects', name)
    spec = json.load(open(os.path.join(proj, 'spec.json'), encoding='utf-8'))
    fps = int(spec.get('fps', 30))
    dur = float(spec.get('duration', 16.0))
    n_frames = int(round(dur * fps)) + 1
    html = open(os.path.join(proj, 'template.html'), encoding='utf-8').read()
    html = html.replace('__SPEC__', json.dumps(spec, ensure_ascii=False).replace('</', '<\\/'))
    index_path = os.path.join(proj, 'index.html')
    with open(index_path, 'w', encoding='utf-8') as fh:
        fh.write(html)

    # Ensure vendor/three exists
    if not os.path.exists(os.path.join(proj, 'vendor', 'three', 'three.module.js')):
        sys.exit(f'Missing {proj}/vendor/three/three.module.js — run: python colab_render.py --setup')

    frames_dir = os.path.join(proj, 'frames_preview' if pct < 100 else 'frames_raw')
    os.makedirs(frames_dir, exist_ok=True)
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=proj)
    httpd = socketserver.TCPServer(('127.0.0.1', 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']
            )
            page = browser.new_page(viewport={'width': 1080, 'height': 1920}, device_scale_factor=1)
            page.goto(f'http://127.0.0.1:{port}/index.html', wait_until='load')
            page.evaluate('document.fonts.ready')
            for f in range(n_frames):
                fpath = os.path.join(frames_dir, f'f{f:04d}.png')
                if os.path.exists(fpath):
                    continue
                page.evaluate(f'window.renderAt({f / fps:.6f})')
                page.screenshot(path=fpath, type='png')
                if f % 30 == 0:
                    print(f'VOXEL {name} frame {f}/{n_frames - 1}', flush=True)
            browser.close()
    finally:
        httpd.shutdown()

    audio = os.path.join(proj, 'audio', 'sfx.wav')
    if not os.path.exists(audio):
        run([sys.executable, os.path.join(proj, 'make_audio.py')])
    out_mp4 = os.path.join(proj, 'out', f"{name}{'_preview' if pct < 100 else ''}.mp4")
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    scale_f = 'scale=540:960,' if pct == 50 else ''
    run([
        'ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
        '-framerate', str(fps), '-i', os.path.join(frames_dir, 'f%04d.png'),
        '-i', audio, '-map', '0:v', '-map', '1:a',
        '-vf', f'{scale_f}format=yuv420p',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
        '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out_mp4
    ])
    run([sys.executable, os.path.join(TOOLS, 'qc.py'), '--project', proj, '--video', out_mp4])
    run([sys.executable, os.path.join(TOOLS, 'monetize_check.py'), proj])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--setup', action='store_true')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--projects', nargs='+', choices=ALL_PROJECTS)
    ap.add_argument('--pct', type=int, default=100)
    ap.add_argument('--samples', type=int, default=24)
    ap.add_argument('--rebuild', action='store_true')
    a = ap.parse_args()
    if a.setup:
        setup_colab()
    targets = ALL_PROJECTS if a.all else (a.projects or [])
    for name in targets:
        print(f'\n========== RENDERING {name} ==========', flush=True)
        if name in BLENDER_PROJECTS:
            render_blender_project(name, pct=a.pct, samples=a.samples, rebuild=a.rebuild)
        else:
            render_voxel_project(name, pct=a.pct)


if __name__ == '__main__':
    main()
