#!/usr/bin/env python3
"""rapier_tools.py - 3D physics adapter (React Three Rapier stack).

Upstream: pmndrs/react-three-rapier (MIT) - React bindings over Rapier
(@dimforge/rapier3d-compat, Apache-2.0) + three.js (MIT). This adapter runs
the same stack framework-free (three + Rapier directly, no React/fiber
runtime) so physics scenes render headlessly anywhere Chromium+WebGL
(SwiftShader) works - the scene graph (RigidBody + ColliderDesc) maps 1:1
to the R3F components on a desktop machine. The studio router picks this
module only for scenes that genuinely need rigid-body motion; characters,
sets and product shots stay with the lightweight three.js engine.

Dependencies are NOT vendored: the adapter looks for an existing
node_modules containing `three` and `@dimforge/rapier3d-compat`
(env RAPIER_NODE_MODULES, ./node_modules, remotion/node_modules,
/tmp/rapier_test/node_modules, /tmp/pptr/node_modules). Install on the
user machine with: npm i three @dimforge/rapier3d-compat

If the native stack is unavailable, a PIL gravity simulation renders the
same storyboard (labelled backend='pil-fallback' in every result).

Usage:
  python3 scripts/rapier_tools.py --status
  python3 scripts/rapier_tools.py out.mp4 [--seconds 6] [--backend auto|native|fallback]
"""
import argparse, glob, importlib.util, json, os, subprocess, sys, tempfile, threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PAGE = r'''<!doctype html>
<html><head><meta charset="utf-8"><title>Rapier physics test 9:16</title>
<style>
html,body{margin:0;height:100%;background:#0b0d18;overflow:hidden}
canvas{display:block;width:100vw;height:100vh}
#hud{position:fixed;top:34px;left:0;right:0;text-align:center;color:#fff;font-family:Arial,sans-serif;font-size:30px;letter-spacing:3px;text-shadow:0 2px 10px #000}
#sub{position:fixed;bottom:36px;left:0;right:0;text-align:center;color:#9fb4ff;font-family:Arial,sans-serif;font-size:22px;letter-spacing:2px}
</style>
<script type="importmap">{"imports":{"three":"/nm/three/build/three.module.js","@dimforge/rapier3d-compat":"/nm/@dimforge/rapier3d-compat/dist/rapier.mjs"}}</script>
</head><body>
<div id="hud">RAPIER PHYSICS</div><div id="sub"></div>
<script type="module">
import * as THREE from 'three';
import RAPIER from '@dimforge/rapier3d-compat';
const DUR = __DUR__;
const W = 1080, H = 1920;
try { await RAPIER.init(); } catch (e) { await RAPIER.init('/nm/@dimforge/rapier3d-compat/dist/rapier_wasm3d_bg.wasm'); }
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x141a2e);
const camera = new THREE.PerspectiveCamera(50, W / H, 0.1, 100);
camera.position.set(0, 5.4, 13.8); camera.lookAt(0, 3.1, 0);
scene.add(new THREE.HemisphereLight(0xffffff, 0x2a3352, 1.0));
const dl = new THREE.DirectionalLight(0xffffff, 1.6); dl.position.set(5, 12, 9); scene.add(dl);
const dl2 = new THREE.DirectionalLight(0x88aaff, 0.5); dl2.position.set(-6, 4, 6); scene.add(dl2);
const world = new RAPIER.World({ x: 0, y: -14, z: 0 });
world.timestep = 1 / 60;
function staticBox(hx, hy, hz, x, y, z, rz) {
  const bd = RAPIER.RigidBodyDesc.fixed().setTranslation(x, y, z);
  if (rz) bd.setRotation(new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, rz)));
  world.createCollider(RAPIER.ColliderDesc.cuboid(hx, hy, hz).setFriction(0.8).setRestitution(0.25), world.createRigidBody(bd));
}
staticBox(6, .5, 3, 0, -.5, 0);
staticBox(6, 7, .4, 0, 6, -3.4);
staticBox(.3, 7, 3, -3.45, 6, 0); staticBox(.3, 7, 3, 3.45, 6, 0);
staticBox(2.3, .22, 1.7, -1.8, 2.1, 0, -0.42);
const groundM = new THREE.Mesh(new THREE.BoxGeometry(13, 1, 8), new THREE.MeshStandardMaterial({ color: 0x1d2438, roughness: .95 }));
groundM.position.set(0, -.5, 0); scene.add(groundM);
const wallM = new THREE.Mesh(new THREE.PlaneGeometry(16, 18), new THREE.MeshStandardMaterial({ color: 0x27335c, roughness: .9 }));
wallM.position.set(0, 5, -3.6); scene.add(wallM);
const rampM = new THREE.Mesh(new THREE.BoxGeometry(4.6, .44, 3.4), new THREE.MeshStandardMaterial({ color: 0x39d98a, roughness: .6 }));
rampM.position.set(-1.8, 2.1, 0); rampM.rotation.z = -0.42; scene.add(rampM);
let seed = 1234567; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
const mats = {
  gold: new THREE.MeshStandardMaterial({ color: 0xffc83d, metalness: .55, roughness: .35 }),
  red: new THREE.MeshStandardMaterial({ color: 0xe34a3c, roughness: .5 }),
  teal: new THREE.MeshStandardMaterial({ color: 0x2ec4a6, roughness: .5 }),
  violet: new THREE.MeshStandardMaterial({ color: 0x7c5cff, roughness: .45 }),
};
const bodies = [];
function spawn(kind, x, y, z, rz) {
  const bd = RAPIER.RigidBodyDesc.dynamic().setTranslation(x, y, z)
    .setRotation(new THREE.Quaternion().setFromEuler(new THREE.Euler(0, rnd() * 3, rz)))
    .setLinearDamping(0.01).setAngularDamping(0.08);
  const body = world.createRigidBody(bd);
  const g = new THREE.Group(); let mesh;
  if (kind === 'ball') {
    world.createCollider(RAPIER.ColliderDesc.ball(0.42).setRestitution(0.55).setFriction(0.6), body);
    mesh = new THREE.Mesh(new THREE.SphereGeometry(0.42, 24, 18), rnd() > .5 ? mats.violet : mats.teal);
  } else if (kind === 'box') {
    world.createCollider(RAPIER.ColliderDesc.cuboid(0.42, 0.42, 0.42).setRestitution(0.28).setFriction(0.7), body);
    mesh = new THREE.Mesh(new THREE.BoxGeometry(0.84, 0.84, 0.84), mats.red);
  } else {
    world.createCollider(RAPIER.ColliderDesc.cuboid(0.5, 0.5, 0.08).setRestitution(0.35).setFriction(0.5), body);
    mesh = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.14, 26), mats.gold);
    mesh.rotation.x = Math.PI / 2;
  }
  g.add(mesh); scene.add(g);
  bodies.push({ body, g, kind });
}
const schedule = [];
const kinds = ['ball', 'coin', 'box', 'ball', 'box', 'coin', 'ball', 'coin'];
const totalSteps = Math.round(DUR * 60);
for (let i = 0; i < 26; i++) {
  schedule.push({ at: 10 + i * Math.max(1, Math.floor(totalSteps * 0.66 / 26)), kind: kinds[i % kinds.length],
    x: -2.3 + rnd() * 4.6, y: 9.6 + rnd() * 0.8, z: -0.9 + rnd() * 1.8, rz: (rnd() - .5) * 1.2 });
}
let curStep = 0, schedIdx = 0;
const sub = document.getElementById('sub');
window.__duration = DUR;
window.__frame = function (t) {
  const target = Math.min(totalSteps, Math.round(t * 60));
  while (curStep < target) {
    while (schedIdx < schedule.length && schedule[schedIdx].at <= curStep) {
      const s = schedule[schedIdx++]; spawn(s.kind, s.x, s.y, s.z, s.rz);
    }
    world.step(); curStep++;
  }
  for (const b of bodies) {
    const p = b.body.translation(), q = b.body.rotation();
    b.g.position.set(p.x, p.y, p.z); b.g.quaternion.set(q.x, q.y, q.z, q.w);
  }
  camera.position.x = Math.sin(t * 0.45) * 0.35; camera.lookAt(0, 3.1, 0);
  sub.textContent = 't=' + t.toFixed(2) + 's · rigid bodies: ' + bodies.length + ' · three.js + Rapier WASM · 1080x1920';
  renderer.render(scene, camera);
  return true;
};
window.__frame(0);
window.__ready = true;
</script></body></html>
'''


def _pkg_version(nm, name):
    p = os.path.join(nm, name, 'package.json')
    try:
        return json.load(open(p)).get('version')
    except Exception:
        return None


def find_nm():
    cands = []
    env = os.environ.get('RAPIER_NODE_MODULES')
    if env:
        cands.append(env)
    cands += [os.path.join(ROOT, 'node_modules'),
              os.path.join(ROOT, 'remotion', 'node_modules'),
              '/tmp/rapier_test/node_modules',
              '/tmp/pptr/node_modules']
    for c in cands:
        if (os.path.exists(os.path.join(c, 'three', 'build', 'three.module.js')) and
                os.path.exists(os.path.join(c, '@dimforge', 'rapier3d-compat', 'dist', 'rapier.mjs'))):
            return c
    return None


def _chromium():
    try:
        import common
        return common.chrome()
    except Exception:
        return None


def status():
    nm = find_nm()
    pw = importlib.util.find_spec('playwright') is not None
    exe = _chromium()
    return {'three': _pkg_version(nm, 'three') if nm else None,
            'rapier3d_compat': _pkg_version(nm, '@dimforge/rapier3d-compat') if nm else None,
            'node_modules': nm, 'playwright': pw, 'chromium': exe,
            'available': bool(nm and pw and exe),
            'upstream': 'pmndrs/react-three-rapier (MIT); @dimforge/rapier3d-compat (Apache-2.0); three (MIT)',
            'install': 'npm i three @dimforge/rapier3d-compat'}


def _render_native(nm, out, seconds, fps, W, H, exe):
    page_html = PAGE.replace('__DUR__', repr(float(seconds))).encode()
    nm_abs = os.path.abspath(nm)

    class H_(SimpleHTTPRequestHandler):
        extensions_map = {**SimpleHTTPRequestHandler.extensions_map,
                          '.mjs': 'text/javascript', '.js': 'text/javascript',
                          '.wasm': 'application/wasm'}
        def log_message(self, *a):
            pass
        def do_GET(self):
            path = self.path.split('?')[0]
            if path == '/rapier.html':
                self.send_response(200)
                self.send_header('Content-Type', 'text/html')
                self.send_header('Content-Length', str(len(page_html)))
                self.end_headers()
                self.wfile.write(page_html)
                return
            if path.startswith('/nm/'):
                rel = os.path.normpath(path[4:]).lstrip('/')
                fp = os.path.join(nm_abs, rel)
                if not fp.startswith(nm_abs) or not os.path.isfile(fp):
                    self.send_error(404)
                    return
                ext = os.path.splitext(fp)[1]
                self.send_response(200)
                self.send_header('Content-Type', self.extensions_map.get(ext, 'application/octet-stream'))
                self.send_header('Content-Length', str(os.path.getsize(fp)))
                self.end_headers()
                with open(fp, 'rb') as f:
                    self.wfile.write(f.read())
                return
            self.send_error(404)

    srv = ThreadingHTTPServer(('127.0.0.1', 0), H_)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    tmp = tempfile.mkdtemp(prefix='rapier_frames_')
    errors = []
    try:
        from playwright.sync_api import sync_playwright
        n = max(1, round(seconds * fps))
        env = dict(os.environ)
        if os.path.isdir('/tmp/al2023/lib'):
            env['LD_LIBRARY_PATH'] = '/tmp/al2023/lib' + (':' + env['LD_LIBRARY_PATH'] if env.get('LD_LIBRARY_PATH') else '')
        with sync_playwright() as pw:
            b = pw.chromium.launch(executable_path=exe, env=env, args=[
                '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
                '--ignore-gpu-blocklist', '--no-sandbox', '--disable-dev-shm-usage'])
            pg = b.new_page(viewport={'width': W, 'height': H})
            pg.on('pageerror', lambda e: errors.append(str(e)))
            pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
            pg.goto(f'http://127.0.0.1:{port}/rapier.html')
            pg.wait_for_function('window.__ready === true', timeout=120000)
            for f in range(n):
                t = f / fps
                pg.evaluate(f'window.__frame({t:.4f})')
                pg.screenshot(path=f'{tmp}/f{f:05d}.png')
                if f % 50 == 0:
                    print(f'rapier frame {f}/{n}', flush=True)
            b.close()
    finally:
        srv.shutdown()
    if errors:
        raise RuntimeError('rapier page errors: ' + '; '.join(errors[:3]))
    import media_ffmpeg
    ff = media_ffmpeg.find_ffmpeg()
    if not ff:
        raise RuntimeError('ffmpeg not found')
    cmd = [ff, '-v', 'error', '-y', '-framerate', str(fps), '-i', f'{tmp}/f%05d.png',
           '-f', 'lavfi', '-t', str(seconds), '-i', 'anullsrc=r=44100:cl=stereo',
           '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast',
           '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '96k',
           '-movflags', '+faststart', out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    import shutil
    shutil.rmtree(tmp, ignore_errors=True)
    if r.returncode != 0:
        raise RuntimeError('rapier encode failed: ' + (r.stderr or '')[-300:])
    return {'backend': 'three+rapier-wasm (native)', 'out': out, 'frames': n,
            'three': _pkg_version(nm, 'three'),
            'rapier3d_compat': _pkg_version(nm, '@dimforge/rapier3d-compat')}


def _render_fallback(out, seconds, fps=25, W=1080, H=1920):
    """PIL side-view gravity sim (same storyboard beats) when native stack missing."""
    import media_ffmpeg
    from PIL import Image, ImageDraw
    ff = media_ffmpeg.find_ffmpeg()
    if not ff:
        raise RuntimeError('ffmpeg not found for fallback render')
    S = 140.0                       # px per world unit
    GX0, GX1 = 70, W - 70           # walls
    GY = 1760                        # ground line (world y=0); gravity 14 u/s^2 matches the Rapier scene
    def X(u):
        return W / 2 + u * S
    def Y(u):
        return GY - u * S
    seed = [1234567]
    def rnd():
        seed[0] = (seed[0] * 1103515245 + 12345) % 2147483648
        return seed[0] / 2147483648
    kinds = ['ball', 'coin', 'box', 'ball', 'box', 'coin', 'ball', 'coin']
    total_steps = int(seconds * 60)
    schedule = []
    for i in range(26):
        schedule.append({'at': 10 + i * max(1, int(total_steps * 0.66 / 26)),
                         'kind': kinds[i % len(kinds)],
                         'x': -2.3 + rnd() * 4.6, 'y': 9.6 + rnd() * 0.8})
    bodies = []
    cols = {'ball': (124, 92, 255), 'coin': (255, 200, 61), 'box': (227, 74, 60)}
    rest = {'ball': 0.55, 'coin': 0.35, 'box': 0.28}
    rad_u = {'ball': 0.42, 'coin': 0.5, 'box': 0.55}
    n = max(1, round(seconds * fps))
    cmd = [ff, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
           '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-an',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
           '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    si = 0
    cur = 0
    try:
        for f in range(n):
            t = f / fps
            target = min(total_steps, round(t * 60))
            dt = 1 / 60
            tmp_im = None
            while cur < target:
                while si < len(schedule) and schedule[si]['at'] <= cur:
                    s = schedule[si]
                    si += 1
                    bodies.append({'kind': s['kind'], 'x': s['x'], 'y': s['y'],
                                   'vx': 0.0, 'vy': 0.0, 'rot': rnd() * 3, 'vr': (rnd() - .5) * 2})
                for b in bodies:
                    r = rad_u[b['kind']]
                    b['vy'] -= 14.0 * dt
                    b['x'] += b['vx'] * dt
                    b['y'] += b['vy'] * dt
                    b['rot'] += b['vr'] * dt
                    if b['y'] - r < 0:
                        b['y'] = r
                        b['vy'] = -b['vy'] * rest[b['kind']]
                        b['vx'] *= 0.9
                        b['vr'] *= 0.5
                    if b['x'] - r < -3.15:
                        b['x'] = -3.15 + r
                        b['vx'] = -b['vx'] * 0.5
                    if b['x'] + r > 3.15:
                        b['x'] = 3.15 - r
                        b['vx'] = -b['vx'] * 0.5
                # simple pairwise circle resolution (approx for all kinds)
                for i in range(len(bodies)):
                    for j in range(i + 1, len(bodies)):
                        a, bb = bodies[i], bodies[j]
                        ra, rb = rad_u[a['kind']], rad_u[bb['kind']]
                        dx, dy = bb['x'] - a['x'], bb['y'] - a['y']
                        d2 = dx * dx + dy * dy
                        mind = ra + rb
                        if 0 < d2 < mind * mind:
                            import math
                            d = math.sqrt(d2)
                            push = (mind - d) / 2
                            ux, uy = dx / d, dy / d
                            a['x'] -= ux * push; a['y'] -= uy * push
                            bb['x'] += ux * push; bb['y'] += uy * push
                            if a['y'] > bb['y']:
                                a['vy'] = max(a['vy'], 0.5)
                cur += 1
            im = Image.new('RGB', (W, H), (16, 20, 38))
            d = ImageDraw.Draw(im)
            for yy in range(0, H, 4):
                k = yy / H
                d.line([0, yy, W, yy], fill=(int(24 + 14 * k), int(30 + 10 * k), int(56 + 6 * k)), width=4)
            d.rectangle([GX0 - 60, 0, GX0, GY], fill=(52, 64, 104))
            d.rectangle([W - GX0, 0, W - GX0 + 60, GY], fill=(52, 64, 104))
            d.rectangle([0, GY, W, H], fill=(29, 36, 56))
            d.line([0, GY, W, GY], fill=(120, 140, 190), width=5)
            d.text((W / 2, 90), 'RAPIER PHYSICS (PIL FALLBACK)', fill=(255, 255, 255), anchor='mm')
            for b in bodies:
                cx, cy = X(b['x']), Y(b['y'])
                r = rad_u[b['kind']] * S
                c = cols[b['kind']]
                if b['kind'] == 'ball':
                    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
                    d.ellipse([cx - r * .35, cy - r * .45, cx + r * .05, cy - r * .1], fill=(255, 255, 255))
                elif b['kind'] == 'coin':
                    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c, outline=(180, 130, 30), width=6)
                    d.ellipse([cx - r * .55, cy - r * .55, cx + r * .55, cy + r * .55], outline=(180, 130, 30), width=5)
                else:
                    import math
                    pts = []
                    for k in range(4):
                        a = b['rot'] + k * math.pi / 2 + math.pi / 4
                        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
                    d.polygon(pts, fill=c, outline=(140, 40, 30))
            d.text((W / 2, H - 70), f"t={t:.2f}s · rigid bodies: {len(bodies)} · PIL fallback sim · 1080x1920", fill=(159, 180, 255), anchor='mm')
            p.stdin.write(im.tobytes())
    finally:
        p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError('fallback ffmpeg encode failed')
    return {'backend': 'pil-fallback (three/rapier native unavailable)', 'out': out, 'frames': n}


def render(out, seconds=6.0, fps=25, W=1080, H=1920, backend='auto'):
    st = status()
    if backend in ('auto', 'native') and st['available']:
        try:
            return _render_native(st['node_modules'], out, seconds, fps, W, H, st['chromium'])
        except Exception as e:
            if backend == 'native':
                raise
            r = _render_fallback(out, seconds, fps, W, H)
            r['native_error'] = str(e)[:400]
            return r
    if backend == 'native':
        raise RuntimeError(f'native rapier stack unavailable: {st}')
    r = _render_fallback(out, seconds, fps, W, H)
    r['native_unavailable'] = st
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out', nargs='?', default='rapier_physics.mp4')
    ap.add_argument('--seconds', type=float, default=6)
    ap.add_argument('--backend', choices=('auto', 'native', 'fallback'), default='auto')
    ap.add_argument('--status', action='store_true')
    a = ap.parse_args()
    if a.status:
        print(json.dumps(status(), indent=1))
        return 0
    print(render(a.out, a.seconds, backend=a.backend))
    return 0


if __name__ == '__main__':
    sys.exit(main())
