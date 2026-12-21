"""Render-Durchsatz-Messung (Ticket: Wie schnell rendert der Desktop einen 4K-Clip des Referenz-Rigs?).

blender -b abstoss_433_vs_442raute.blend -P bench.py -- variante.json AUSGABE LABEL BREITE HOEHE SAMPLES MB(0/1) FRAMES
Baut das Referenz-Rig (3 Kameras, Rollei-Profil als Blender-Fisheye-Polynom, Stativ + Schiene),
fuegt 23 Zusatzfiguren hinzu (Schiri, 2 Linienrichter, 20 Randpersonen als Kopien der Spieler)
und rendert FRAMES Frames je Kamera. Schreibt Zeiten nach AUSGABE/LABEL.json. Speichert die .blend nicht.
"""
import bpy, sys, json, math, os, time
import numpy as np
from mathutils import Euler, Matrix, Vector

argv = sys.argv[sys.argv.index('--') + 1:]
VARIANTE, AUS, LABEL = argv[0], argv[1], argv[2]
W, H, SAMPLES, MB, NFR = int(argv[3]), int(argv[4]), int(argv[5]), argv[6] == '1', int(argv[7])
START = 100
SENSOR = 36.0
os.makedirs(AUS, exist_ok=True)
V = json.load(open(VARIANTE, encoding='utf-8'))
T0 = time.time()


def thd(k, t):
    t2 = t * t
    return t * (1 + t2 * (k[0] + t2 * (k[1] + t2 * (k[2] + t2 * k[3]))))


def theta_ecke(L):
    rr = max(math.hypot((u - L['cx']) / L['fx'], (v - L['cy']) / L['fy']) for u in (0, L['w'] - 1) for v in (0, L['h'] - 1))
    grenze = next((t for t in np.arange(0, math.pi, 0.002) if (thd(L['k'], t + 1e-5) - thd(L['k'], t)) / 1e-5 < 0.5), math.pi)
    if thd(L['k'], grenze) <= rr:
        return grenze
    a, b = 0.0, grenze
    for _ in range(60):
        m = (a + b) / 2
        a, b = (m, b) if thd(L['k'], m) < rr else (a, m)
    return (a + b) / 2


def fit_polynom(L):
    tmax = theta_ecke(L)
    th = np.linspace(0, tmax, 400)
    r_px = L['fx'] * thd(L['k'], th); r_mm = r_px * SENSOR / L['w']
    w = np.gradient(r_px, th)
    A = np.c_[r_mm, r_mm ** 2, r_mm ** 3, r_mm ** 4]
    c, *_ = np.linalg.lstsq(A * w[:, None], -th * w, rcond=None)
    return c, tmax


def material(n, rgb):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n)
    m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*rgb, 1)
    return m


def zylinder(name, a, b, r, col, mat):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=r, depth=(b - a).length, location=(a + b) / 2)
    o = bpy.context.active_object; o.name = name
    o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    for c in o.users_collection: c.objects.unlink(o)
    col.objects.link(o); o.data.materials.append(mat)
    return o


def rig_bauen(sc):
    col = bpy.data.collections.new('Rig_Bench'); sc.collection.children.link(col)
    for o in bpy.data.objects:
        if o.name.startswith(('Kamera_', 'Stativ')):
            o.hide_render = True
    rig = V['rig']; kams = V['kameras']
    schwarz = material('Rig_Schwarz', (.02, .02, .022))
    mast = Vector((0, kams[0]['position'][1], 0)); top = rig['stativhoehe']
    zylinder('Rig_Stativ', mast, mast + Vector((0, 0, top)), .02, col, schwarz)
    for a in range(3):  # Stativbeine
        ang = a * 2 * math.pi / 3
        fuss = mast + Vector((1.6 * math.cos(ang), 1.6 * math.sin(ang), 0))
        zylinder(f'Rig_Bein_{a}', fuss, mast + Vector((0, 0, 2.2)), .015, col, schwarz)
    xs = [k['position'][0] for k in kams]
    zylinder('Rig_Querschiene', (min(xs) - .05, mast.y, top + .03), (max(xs) + .05, mast.y, top + .03), .012, col, schwarz)
    cams = []
    for k in kams:
        L = k['linse']; c, tmax = fit_polynom(L)
        cd = bpy.data.cameras.new(k['name']); cam = bpy.data.objects.new(k['name'], cd); col.objects.link(cam)
        cd.type = 'PANO'; cd.panorama_type = 'FISHEYE_LENS_POLYNOMIAL'
        cd.fisheye_polynomial_k0 = 0
        cd.fisheye_polynomial_k1, cd.fisheye_polynomial_k2, cd.fisheye_polynomial_k3, cd.fisheye_polynomial_k4 = map(float, c)
        cd.fisheye_fov = min(math.pi * 1.99, 2 * tmax + 0.1)
        cd.sensor_fit = 'AUTO'; cd.sensor_width = SENSOR; cd.clip_start = .05; cd.clip_end = 2000
        cd.shift_x = ((L['w'] - 1) / 2 - L['cx']) / L['w']; cd.shift_y = (L['cy'] - (L['h'] - 1) / 2) / L['h']
        rx, ry, rz = (math.radians(v) for v in k['blender_rotation_euler_grad'])
        cam.matrix_world = Matrix.Translation(k['position']) @ Euler((rx, ry, rz)).to_matrix().to_4x4() @ Matrix.Rotation(math.radians(-k['roll']), 4, 'Z')
        cams.append(cam)
    return cams


def figuren_kopieren(sc, n=23):
    """Kopiert Spieler-Armatures samt Kind-Meshes; versetzt sie per Eltern-Empty um 3 m in x."""
    arms = sorted([o for o in bpy.data.objects if o.type == 'ARMATURE' and o.children], key=lambda o: o.name)
    col = bpy.data.collections.new('Zusatzfiguren'); sc.collection.children.link(col)
    n_mesh = 0
    for i in range(n):
        src = arms[i % len(arms)]
        e = bpy.data.objects.new(f'Versatz_{i}', None); col.objects.link(e)
        e.location = (3.0 if i % 2 else -3.0, 1.5 * ((i % 5) - 2), 0)
        a = src.copy(); col.objects.link(a); a.name = f'Sonst_{i:02d}'
        a.parent = e
        for ch in src.children:
            m = ch.copy(); col.objects.link(m); m.parent = a; m.matrix_parent_inverse = ch.matrix_parent_inverse.copy()
            for md in m.modifiers:
                if md.type == 'ARMATURE' and md.object == src:
                    md.object = a
            n_mesh += 1
    return len(arms), n_mesh


def main():
    sc = bpy.context.scene
    cams = rig_bauen(sc)
    n_spieler, n_mesh = figuren_kopieren(sc)
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
    ee = sc.eevee
    samples_alt = ee.taa_render_samples
    ee.taa_render_samples = SAMPLES
    sc.render.use_motion_blur = MB
    im = sc.render.image_settings
    if hasattr(im, 'media_type'): im.media_type = 'IMAGE'
    im.file_format = 'PNG'; im.color_mode = 'RGB'; im.color_depth = '8'; im.compression = 15
    info = {'label': LABEL, 'aufloesung': [W, H], 'samples': SAMPLES, 'samples_in_blend': samples_alt,
            'motion_blur': MB, 'mb_steps': getattr(sc.render, 'motion_blur_steps', None),
            'spieler_original': n_spieler, 'zusatzfiguren': 23, 'kopierte_meshes': n_mesh,
            'eevee': {p: str(getattr(ee, p)) for p in ('use_shadows', 'use_raytracing', 'shadow_ray_count', 'shadow_step_count', 'use_gtao', 'use_volumetric_shadows') if hasattr(ee, p)},
            'setup_s': round(time.time() - T0, 2), 'frames': []}
    print('BENCH_SETUP', json.dumps(info), flush=True)
    for cam in cams:
        sc.camera = cam
        for f in range(START, START + NFR):
            sc.frame_set(f)
            t = time.time(); bpy.ops.render.render(write_still=False); tr = time.time() - t
            pfad = os.path.join(AUS, f'{LABEL}_{cam.name}_{f:04d}.png')
            t = time.time(); bpy.data.images['Render Result'].save_render(pfad); tw = time.time() - t
            info['frames'].append({'kamera': cam.name, 'frame': f, 'render_s': round(tr, 3), 'schreiben_s': round(tw, 3)})
            print('BENCH_FRAME', cam.name, f, round(tr, 2), round(tw, 2), flush=True)
    info['gesamt_s'] = round(time.time() - T0, 2)
    json.dump(info, open(os.path.join(AUS, f'{LABEL}.json'), 'w'), indent=1)


main()
