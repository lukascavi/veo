"""PROTOTYP (Issue #11, wegwerfen): baut eine Rig-Variante aus rig-vergleich.html in der Blender-Szene nach.

Aufruf:
  blender -b abstoss_433_vs_442raute.blend -P prototypes/referenz-rig/rig_in_blender.py -- variante.json [ausgabeordner] [frame]

- Legt die Collection 'Rig_Prototyp' an: Stativ (bis Stativhöhe), Querschiene, Kameras.
- Jede Kamera bekommt das Kannala-Brandt-Profil als Blender-Fisheye-Polynom (Fit θ(r_mm), siehe Research #6).
- Rendert je Kamera ein Standbild (EEVEE, halbe Auflösung) und legt die mit KB projizierten Feldlinien als Kontrolle darüber.
- Schreibt fit- und Abweichungswerte nach <ausgabe>/kontrolle.json.
Die .blend wird nicht gespeichert.
"""
import bpy, sys, json, math, os
import numpy as np
from mathutils import Euler, Matrix, Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
VARIANTE = argv[0]
AUS = argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(VARIANTE)), 'render')
FRAME = int(argv[2]) if len(argv) > 2 else 120
PROZENT = 50
SENSOR = 36.0
os.makedirs(AUS, exist_ok=True)
V = json.load(open(VARIANTE, encoding='utf-8'))


def thd(k, t):
    t2 = t * t
    return t * (1 + t2 * (k[0] + t2 * (k[1] + t2 * (k[2] + t2 * k[3]))))


def kb_projiziere(L, R, pos, P):
    """Weltpunkte -> Pixel (OpenCV), R: Zeilen = r, d, f im Weltsystem."""
    q = (P - pos) @ R.T
    rho = np.hypot(q[:, 0], q[:, 1]); th = np.arctan2(rho, q[:, 2])
    s = np.where(rho > 1e-12, thd(L['k'], th) / np.maximum(rho, 1e-12), 0)
    return np.c_[L['fx'] * q[:, 0] * s + L['cx'], L['fy'] * q[:, 1] * s + L['cy']], th


def theta_ecke(L):
    """Winkel der Bildecke, höchstens bis das Profil abflacht (dθd/dθ < 0,5, wie im Browser-Modell)."""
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
    """θ(r_mm) = -(k1 r + k2 r² + k3 r³ + k4 r⁴), gewichtet mit dr/dθ, damit der Pixelfehler klein bleibt."""
    tmax = theta_ecke(L)
    th = np.linspace(0, tmax, 400)
    r_px = L['fx'] * thd(L['k'], th); r_mm = r_px * SENSOR / L['w']
    w = np.gradient(r_px, th)
    A = np.c_[r_mm, r_mm ** 2, r_mm ** 3, r_mm ** 4]
    c, *_ = np.linalg.lstsq(A * w[:, None], -th * w, rcond=None)
    # Fehler in px: r aus dem Polynom per Newton zurückrechnen
    r = r_mm.copy()
    for _ in range(30):
        f = -(A_of(r) @ c) - th; df = -(np.c_[np.ones_like(r), 2 * r, 3 * r ** 2, 4 * r ** 3] @ c)
        r -= f / df
    err = np.abs(r - r_mm) * L['w'] / SENSOR
    return c, tmax, float(err.max())


def A_of(r):
    return np.c_[r, r ** 2, r ** 3, r ** 4]


def material(n, rgb):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n)
    m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*rgb, 1); m.diffuse_color = (*rgb, 1)
    return m


def zylinder(name, a, b, r, col, mat):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=r, depth=(b - a).length, location=(a + b) / 2)
    o = bpy.context.active_object; o.name = name
    o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    for c in o.users_collection: c.objects.unlink(o)
    col.objects.link(o); o.data.materials.append(mat)
    return o


def main():
    sc = bpy.context.scene; sc.frame_set(FRAME)
    alt = bpy.data.collections.get('Rig_Prototyp')
    if alt:
        for o in list(alt.objects): bpy.data.objects.remove(o, do_unlink=True)
    else:
        alt = bpy.data.collections.new('Rig_Prototyp'); sc.collection.children.link(alt)
    col = alt
    # alte Kameras/Stative aus kameras.py ausblenden, damit sie nicht im Bild stehen
    for o in bpy.data.objects:
        if o.name.startswith(('Kamera_', 'Stativ')) and o.name not in col.objects:
            o.hide_render = True

    rig = V['rig']; kams = V['kameras']
    schwarz = material('Rig_Schwarz', (.02, .02, .022))
    mast = Vector((0, kams[0]['position'][1], 0)); top = rig['stativhoehe']
    zylinder('Rig_Stativ', mast, mast + Vector((0, 0, top)), .02, col, schwarz)
    xs = [k['position'][0] for k in kams]
    zylinder('Rig_Querschiene', (min(xs) - .05, mast.y, top + .03), (max(xs) + .05, mast.y, top + .03), .012, col, schwarz)

    kontrolle = []
    for k in kams:
        L = k['linse']; c, tmax, fit_px = fit_polynom(L)
        cd = bpy.data.cameras.new(k['name']); cam = bpy.data.objects.new(k['name'], cd); col.objects.link(cam)
        cd.type = 'PANO'; cd.panorama_type = 'FISHEYE_LENS_POLYNOMIAL'
        cd.fisheye_polynomial_k0 = 0
        cd.fisheye_polynomial_k1, cd.fisheye_polynomial_k2, cd.fisheye_polynomial_k3, cd.fisheye_polynomial_k4 = map(float, c)
        cd.fisheye_fov = min(math.pi * 1.99, 2 * tmax + 0.1)
        cd.sensor_fit = 'AUTO'; cd.sensor_width = SENSOR; cd.clip_start = .05; cd.clip_end = 2000
        cd.shift_x = ((L['w'] - 1) / 2 - L['cx']) / L['w']; cd.shift_y = (L['cy'] - (L['h'] - 1) / 2) / L['h']
        cam.location = k['position']
        rx, ry, rz = (math.radians(v) for v in k['blender_rotation_euler_grad'])
        cam.matrix_world = Matrix.Translation(k['position']) @ Euler((rx, ry, rz)).to_matrix().to_4x4() @ Matrix.Rotation(math.radians(-k['roll']), 4, 'Z')
        bpy.context.view_layer.update()

        # Kontrolle 1: KB-Projektion (wie im Browser) gegen Blenders eigene Kamera-Achsen
        M = np.array(cam.matrix_world.to_3x3())
        R = np.stack([M[:, 0], -M[:, 1], -M[:, 2]])          # r = +x, d = -y, f = -z
        pos = np.array(k['position'])

        sc.camera = cam; sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items} else 'BLENDER_EEVEE_NEXT'
        sc.render.resolution_x, sc.render.resolution_y = L['w'], L['h']; sc.render.resolution_percentage = PROZENT
        im = sc.render.image_settings
        if hasattr(im, 'media_type'): im.media_type = 'IMAGE'
        im.file_format = 'PNG'
        pfad = os.path.join(AUS, f"{k['name']}.png"); sc.render.filepath = pfad
        bpy.ops.render.render(write_still=True)

        # Kontrolle 2: Feldlinien mit KB projizieren und ins Renderbild zeichnen
        img = bpy.data.images.load(pfad); W, H = img.size
        px = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)
        pts = feldlinien()
        uv, th = kb_projiziere(L, R, pos, pts)
        s = W / L['w']; u = (uv[:, 0] + .5) * s - .5; v = (uv[:, 1] + .5) * s - .5
        ok = (th < tmax) & (u >= 0) & (u < W - 1) & (v >= 0) & (v < H - 1)
        for uu, vv in zip(u[ok], v[ok]):
            px[H - 1 - int(round(vv)), int(round(uu))] = (1, 0, 0, 1)
        out = bpy.data.images.new(k['name'] + '_kontrolle', W, H, alpha=True)
        out.pixels[:] = px.ravel(); out.filepath_raw = os.path.join(AUS, f"{k['name']}_kontrolle.png"); out.file_format = 'PNG'; out.save()
        kontrolle.append({'kamera': k['name'], 'fit_max_px': round(fit_px, 3), 'polynom_k1_k4': [float(x) for x in c],
                          'shift': [cd.shift_x, cd.shift_y], 'punkte_im_bild': int(ok.sum())})
        print('RIG', kontrolle[-1], flush=True)
    json.dump(kontrolle, open(os.path.join(AUS, 'kontrolle.json'), 'w'), indent=1)


def feldlinien():
    L, B, P = 52.5, 34.0, []
    def strecke(a, b):
        n = max(2, int(math.dist(a, b) / 0.25))
        for t in np.linspace(0, 1, n): P.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0.0))
    def rechteck(x0, y0, x1, y1):
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))): strecke(a, b)
    rechteck(-L, -B, L, B); strecke((0, -B), (0, B))
    for s in (-1, 1): rechteck(s * L, -20.16, s * (L - 16.5), 20.16); rechteck(s * L, -9.16, s * (L - 5.5), 9.16)
    for a in np.linspace(0, 2 * math.pi, 240): P.append((9.15 * math.cos(a), 9.15 * math.sin(a), 0.0))
    return np.array(P)


main()
