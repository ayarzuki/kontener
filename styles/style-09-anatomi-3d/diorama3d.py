"""Mesin 3D low-poly diorama & cutaway murni NumPy + OpenCV/PIL (v2 — sinematik & ekspresif).

Fitur v2:
- Kamera 3D penuh (eye, target, fov, roll / Dutch tilt) termasuk sudut bird's-eye top-down 90°,
  low-angle dramatis, menyelam bawah air (underwater cutaway), dan orbit 180°.
- Kabut jarak (atmospheric fog), awan 3D, perbukitan latar, hujan 3D, partikel cahaya melayang.
- Properti 3D kaya: tokoh ekspresif (hijab/rambut/seragam/tas/postur menunduk/pegang HP),
  domino 3D berjatuhan, gunung es 3D bawah air (iceberg), grafik batang 3D bertumbuh,
  tangki kaca tekanan batin (retak 3D + cairan + gelembung), smartphone 3D, perisai segi-enam.
"""
import math

import cv2
import numpy as np


# ---------------------------------------------------------------- math & easing
def ease(u):
    u = min(1.0, max(0.0, float(u)))
    return u * u * (3.0 - 2.0 * u)


def ease_out(u):
    u = min(1.0, max(0.0, float(u)))
    return 1.0 - (1.0 - u) ** 3


def ease_in(u):
    u = min(1.0, max(0.0, float(u)))
    return u * u * u


def ease_back(u, k=1.7):
    u = min(1.0, max(0.0, float(u)))
    return 1.0 + (k + 1.0) * (u - 1.0) ** 3 + k * (u - 1.0) ** 2


def lerp(a, b, u):
    return a + (b - a) * u


def rot_x(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], dtype=np.float32)


def rot_y(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], dtype=np.float32)


def rot_z(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], dtype=np.float32)


def rot_xyz(rx=0.0, ry=0.0, rz=0.0):
    M = np.eye(3, dtype=np.float32)
    if ry:
        M = rot_y(ry) @ M
    if rx:
        M = rot_x(rx) @ M
    if rz:
        M = rot_z(rz) @ M
    return M


# ---------------------------------------------------------------- camera
class Camera:
    def __init__(self, eye, target, fov=36.0, roll=0.0, up=(0.0, 1.0, 0.0), w=1080, h=1920):
        self.eye = np.asarray(eye, dtype=np.float32)
        self.target = np.asarray(target, dtype=np.float32)
        self.fov = float(fov)
        self.roll = float(roll)
        self.w = int(w)
        self.h = int(h)
        fwd = self.target - self.eye
        fwd /= np.linalg.norm(fwd) + 1e-8
        upv = np.asarray(up, dtype=np.float32)
        # Aman untuk sudut 90° top-down bird's-eye!
        if abs(float(np.dot(fwd, upv))) > 0.985:
            upv = np.array([0.0, 0.0, -1.0], dtype=np.float32)
        right = np.cross(fwd, upv)
        right /= np.linalg.norm(right) + 1e-8
        true_up = np.cross(right, fwd)
        if abs(self.roll) > 1e-3:
            a = math.radians(self.roll)
            c, s = math.cos(a), math.sin(a)
            r2 = right * c + true_up * s
            u2 = -right * s + true_up * c
            right, true_up = r2, u2
        self.fwd = fwd
        self.right = right
        self.up = true_up
        self.f = (self.w * 0.5) / math.tan(math.radians(self.fov * 0.5))

    def project_points(self, pts):
        P = np.asarray(pts, dtype=np.float32)
        rel = P - self.eye
        x = rel @ self.right
        y = rel @ self.up
        z = rel @ self.fwd
        z_safe = np.maximum(z, 0.05)
        sx = self.w * 0.5 + (x / z_safe) * self.f
        sy = self.h * 0.5 - (y / z_safe) * self.f
        return sx, sy, z

    def project_one(self, p):
        sx, sy, z = self.project_points(np.asarray([p], dtype=np.float32))
        return float(sx[0]), float(sy[0]), float(z[0])


# ---------------------------------------------------------------- scene & primitives
class Scene:
    """Kumpulan poligon 3D (quad / triangle) dengan shading low-poly, fog atmosferik, dan partikel."""

    def __init__(self, sun=(0.42, 0.72, 0.56), sky_col=(246, 250, 255), ground_col=(222, 224, 214),
                 fog_col=None, fog_near=14.0, fog_far=34.0, ambient_tint=(1.0, 1.0, 1.0)):
        self.polys = []  # (verts (K,3), rgb (3,), alpha, unlit, layer_bias, edge_rgb)
        self.decals = []  # (p_world, text, col_rgb, bg_rgb, size_px)
        self.lines3d = []  # (p0, p1, rgb, width, alpha)
        s = np.asarray(sun, dtype=np.float32)
        self.sun = s / (np.linalg.norm(s) + 1e-8)
        self.sky_col = np.asarray(sky_col, dtype=np.float32)
        self.ground_col = np.asarray(ground_col, dtype=np.float32)
        self.fog_col = np.asarray(fog_col, dtype=np.float32) if fog_col is not None else None
        self.fog_near = float(fog_near)
        self.fog_far = float(fog_far)
        self.ambient_tint = np.asarray(ambient_tint, dtype=np.float32)

    def add_poly(self, verts, color, alpha=1.0, unlit=False, layer=0.0, edge=None):
        self.polys.append((
            np.asarray(verts, dtype=np.float32),
            np.asarray(color, dtype=np.float32),
            float(alpha),
            bool(unlit),
            float(layer),
            edge,
        ))

    def add_decal(self, pos, text, color=(255, 255, 255), bg=None, size=34):
        self.decals.append((np.asarray(pos, dtype=np.float32), str(text), tuple(color), bg, int(size)))

    def add_line3d(self, p0, p1, color=(255, 255, 255), width=3, alpha=0.8):
        self.lines3d.append((np.asarray(p0, dtype=np.float32), np.asarray(p1, dtype=np.float32),
                             tuple(int(c) for c in color), int(width), float(alpha)))

    def box(self, center, size, color, rot=(0, 0, 0), alpha=1.0, unlit=False, layer=0.0,
            edge=None, open_front=False, face_colors=None, pivot_offset=(0, 0, 0)):
        cx, cy, cz = center
        sx, sy, sz = size[0] * 0.5, size[1] * 0.5, size[2] * 0.5
        px, py, pz = pivot_offset
        local = np.array([
            [-sx, -sy, -sz], [sx, -sy, -sz], [sx, sy, -sz], [-sx, sy, -sz],
            [-sx, -sy, sz],  [sx, -sy, sz],  [sx, sy, sz],  [-sx, sy, sz],
        ], dtype=np.float32)
        if any(pivot_offset):
            local += np.array([px, py, pz], dtype=np.float32)
        if any(rot):
            local = local @ rot_xyz(*rot).T
        V = local + np.array([cx - px, cy - py, cz - pz], dtype=np.float32)
        faces = [
            ("back",   [0, 3, 2, 1]),
            ("front",  [4, 5, 6, 7]),
            ("bottom", [0, 1, 5, 4]),
            ("top",    [3, 7, 6, 2]),
            ("left",   [0, 4, 7, 3]),
            ("right",  [1, 2, 6, 5]),
        ]
        fc = face_colors or {}
        for name, idx in faces:
            if open_front and name == "front":
                continue
            col = fc.get(name, color)
            self.add_poly(V[idx], col, alpha=alpha, unlit=unlit, layer=layer, edge=edge)

    def hollow_box(self, center, size, wall, color, inner_color, rot=(0, 0, 0), layer=0.0, edge=None):
        cx, cy, cz = center
        w, h, d = size
        t = wall
        parts = [
            ((0, -h * 0.5 + t * 0.5, 0), (w, t, d), inner_color),
            ((0, h * 0.5 - t * 0.5, 0), (w, t, d), color),
            ((0, 0, -d * 0.5 + t * 0.5), (w, h, t), inner_color),
            ((-w * 0.5 + t * 0.5, 0, 0), (t, h, d), color),
            ((w * 0.5 - t * 0.5, 0, 0), (t, h, d), color),
        ]
        M = rot_xyz(*rot) if any(rot) else np.eye(3, dtype=np.float32)
        c0 = np.array([cx, cy, cz], dtype=np.float32)
        for off, sz, col in parts:
            pos = c0 + np.asarray(off, dtype=np.float32) @ M.T
            self.box(pos, sz, col, rot=rot, layer=layer, edge=edge)

    def prism_roof(self, center, size, color, gable_color=None, rot=(0, 0, 0), layer=0.0, edge=None):
        cx, cy, cz = center
        w, h, d = size
        hx, hy, hz = w * 0.5, h * 0.5, d * 0.5
        rw = hx * 0.52
        local = np.array([
            [-hx, -hy, -hz], [hx, -hy, -hz], [hx, -hy, hz], [-hx, -hy, hz],
            [-rw, hy, 0.0],  [rw, hy, 0.0],
        ], dtype=np.float32)
        if any(rot):
            local = local @ rot_xyz(*rot).T
        V = local + np.array([cx, cy, cz], dtype=np.float32)
        gc = gable_color or tuple(int(c * 0.92) for c in color)
        self.add_poly(V[[3, 2, 5, 4]], color, layer=layer, edge=edge)
        self.add_poly(V[[1, 0, 4, 5]], color, layer=layer, edge=edge)
        self.add_poly(V[[0, 3, 4]], gc, layer=layer, edge=edge)
        self.add_poly(V[[2, 1, 5]], gc, layer=layer, edge=edge)
        self.add_poly(V[[0, 1, 2, 3]], gc, layer=layer)

    def cylinder(self, base, r, h, color, segs=10, r2=None, axis="y", rot=(0, 0, 0),
                 alpha=1.0, unlit=False, layer=0.0, edge=None):
        r2 = r if r2 is None else r2
        ang = np.linspace(0, 2 * math.pi, segs, endpoint=False)
        ca, sa = np.cos(ang), np.sin(ang)
        if axis == "y":
            bot = np.stack([r * ca, np.zeros(segs), r * sa], axis=1)
            top = np.stack([r2 * ca, np.full(segs, h), r2 * sa], axis=1)
        elif axis == "x":
            bot = np.stack([np.zeros(segs), r * ca, r * sa], axis=1)
            top = np.stack([np.full(segs, h), r2 * ca, r2 * sa], axis=1)
        else:
            bot = np.stack([r * ca, r * sa, np.zeros(segs)], axis=1)
            top = np.stack([r2 * ca, r2 * sa, np.full(segs, h)], axis=1)
        if any(rot):
            M = rot_xyz(*rot)
            bot = bot @ M.T
            top = top @ M.T
        b0 = np.asarray(base, dtype=np.float32)
        bot = bot + b0
        top = top + b0
        for i in range(segs):
            j = (i + 1) % segs
            self.add_poly([bot[i], bot[j], top[j], top[i]], color, alpha=alpha, unlit=unlit, layer=layer, edge=edge)
        if r2 > 1e-4:
            self.add_poly(top[::-1], color, alpha=alpha, unlit=unlit, layer=layer)
        if r > 1e-4:
            self.add_poly(bot, color, alpha=alpha, unlit=unlit, layer=layer)

    def sphere_lowpoly(self, center, r, color, rings=4, segs=8, scale=(1, 1, 1),
                       alpha=1.0, unlit=False, layer=0.0):
        cx, cy, cz = center
        sx, sy, sz = scale
        lats = np.linspace(-math.pi * 0.5, math.pi * 0.5, rings + 1)
        lons = np.linspace(0, 2 * math.pi, segs, endpoint=False)
        grid = []
        for la in lats:
            cl, sl = math.cos(la), math.sin(la)
            row = []
            for lo in lons:
                row.append([cx + r * sx * cl * math.cos(lo),
                            cy + r * sy * sl,
                            cz + r * sz * cl * math.sin(lo)])
            grid.append(row)
        for i in range(rings):
            for j in range(segs):
                jn = (j + 1) % segs
                p00, p01 = grid[i][j], grid[i][jn]
                p10, p11 = grid[i + 1][j], grid[i + 1][jn]
                if i == 0:
                    self.add_poly([p00, p11, p10], color, alpha=alpha, unlit=unlit, layer=layer)
                elif i == rings - 1:
                    self.add_poly([p00, p01, p10], color, alpha=alpha, unlit=unlit, layer=layer)
                else:
                    self.add_poly([p00, p01, p11, p10], color, alpha=alpha, unlit=unlit, layer=layer)

    def hemi_cap(self, center, r, color, rings=3, segs=10, scale=(1, 1, 1),
                 lat_min=-10.0, alpha=1.0, unlit=False, layer=0.0):
        """Kubah setengah bola atas (untuk rambut/helm agar TIDAK PERNAH menutup wajah!)."""
        cx, cy, cz = center
        sx, sy, sz = scale
        lats = np.linspace(math.radians(lat_min), math.pi * 0.5, rings + 1)
        lons = np.linspace(0, 2 * math.pi, segs, endpoint=False)
        grid = []
        for la in lats:
            cl, sl = math.cos(la), math.sin(la)
            row = []
            for lo in lons:
                row.append([cx + r * sx * cl * math.cos(lo),
                            cy + r * sy * sl,
                            cz + r * sz * cl * math.sin(lo)])
            grid.append(row)
        for i in range(rings):
            for j in range(segs):
                jn = (j + 1) % segs
                p00, p01 = grid[i][j], grid[i][jn]
                p10, p11 = grid[i + 1][j], grid[i + 1][jn]
                if i == rings - 1:
                    self.add_poly([p00, p01, p10], color, alpha=alpha, unlit=unlit, layer=layer)
                else:
                    self.add_poly([p00, p01, p11, p10], color, alpha=alpha, unlit=unlit, layer=layer)

    def disc_shadow(self, center, rx, rz=None, color=(82, 98, 86), alpha=0.30, segs=12, layer=-0.6):
        rz = rx if rz is None else rz
        ang = np.linspace(0, 2 * math.pi, segs, endpoint=False)
        pts = [[center[0] + rx * math.cos(a), center[1], center[2] + rz * math.sin(a)] for a in ang]
        self.add_poly(pts, color, alpha=alpha, unlit=True, layer=layer)

    def ring_wave(self, center, r_in, r_out, color, alpha=0.72, segs=24, layer=0.08):
        ang = np.linspace(0, 2 * math.pi, segs, endpoint=False)
        cx, cy, cz = center
        for i in range(segs):
            j = (i + 1) % segs
            p0 = [cx + r_in * math.cos(ang[i]), cy, cz + r_in * math.sin(ang[i])]
            p1 = [cx + r_out * math.cos(ang[i]), cy, cz + r_out * math.sin(ang[i])]
            p2 = [cx + r_out * math.cos(ang[j]), cy, cz + r_out * math.sin(ang[j])]
            p3 = [cx + r_in * math.cos(ang[j]), cy, cz + r_in * math.sin(ang[j])]
            self.add_poly([p0, p1, p2, p3], color, alpha=alpha, unlit=True, layer=layer)

    def beam(self, p0, p1, radius, color, segs=6, alpha=1.0, unlit=False, layer=0.0):
        a = np.asarray(p0, dtype=np.float32)
        b = np.asarray(p1, dtype=np.float32)
        v = b - a
        ln = float(np.linalg.norm(v))
        if ln < 1e-4:
            return
        d = v / ln
        up = np.array([0.0, 1.0, 0.0], dtype=np.float32)
        if abs(np.dot(d, up)) > 0.95:
            up = np.array([1.0, 0.0, 0.0], dtype=np.float32)
        u = np.cross(d, up)
        u /= np.linalg.norm(u) + 1e-8
        w = np.cross(d, u)
        ang = np.linspace(0, 2 * math.pi, segs, endpoint=False)
        c0 = [a + radius * (math.cos(t) * u + math.sin(t) * w) for t in ang]
        c1 = [b + radius * (math.cos(t) * u + math.sin(t) * w) for t in ang]
        for i in range(segs):
            j = (i + 1) % segs
            self.add_poly([c0[i], c0[j], c1[j], c1[i]], color, alpha=alpha, unlit=unlit, layer=layer)

    # ---------------------------------------------------------------- dekorasi alam & atmosfer
    def cloud(self, pos, scale=1.0, color=(248, 252, 255), alpha=0.86):
        x, y, z = pos
        for ox, oy, oz, r in ((0, 0, 0, 0.72), (-0.62, -0.1, 0.05, 0.52), (0.65, -0.08, -0.05, 0.55), (0.18, 0.28, 0, 0.48)):
            self.sphere_lowpoly((x + ox * scale, y + oy * scale, z + oz * scale), r * scale,
                                color, rings=3, segs=7, scale=(1.2, 0.78, 0.9), alpha=alpha, layer=-0.4)

    def distant_hills(self, y0=-0.7, z=-18.0, color=(158, 194, 152)):
        for hx, rx, ry, rz in ((-11.0, 7.5, 2.3, 3.5), (-3.0, 8.2, 2.8, 3.8), (6.5, 7.8, 2.5, 3.6), (14.0, 7.0, 2.1, 3.2)):
            self.hemi_cap((hx, y0, z), 1.0, color, rings=4, segs=12, scale=(rx, ry, rz), lat_min=0.0, layer=-1.8)

    def tree(self, pos, scale=1.0, leaf_col=(112, 178, 92)):
        x, y, z = pos
        self.disc_shadow((x, y + 0.02, z), 0.55 * scale, alpha=0.26, layer=-0.65)
        self.cylinder((x, y, z), 0.11 * scale, 0.72 * scale, (148, 108, 72), segs=6, layer=-0.05)
        self.sphere_lowpoly((x, y + 1.02 * scale, z), 0.48 * scale, leaf_col, rings=3, segs=6, scale=(1.0, 1.12, 1.0), layer=0.0)

    def rock(self, pos, scale=1.0, col=(142, 166, 134)):
        x, y, z = pos
        self.sphere_lowpoly((x, y + 0.12 * scale, z), 0.22 * scale, col, rings=2, segs=6, scale=(1.2, 0.75, 1.0), layer=-0.1)

    # ---------------------------------------------------------------- tokoh ekspresif 3D v2
    def person(self, pos, shirt=(42, 168, 154), pants=(66, 84, 108), skin=(248, 214, 182),
               hat=(248, 206, 72), hijab=None, hair=None, hair_col=(44, 38, 36),
               backpack=None, holding_phone=False, slump=0.0, head_pitch=0.0,
               facing=0.0, arm_l=0.0, arm_r=0.0, walk=0.0, scale=1.0, hop=0.0, layer_off=0.0):
        """Tokoh miniatur 3D ekspresif: helm/hijab/rambut, seragam, tas, postur menunduk, pegang HP."""
        x, y, z = pos
        y_b = y + hop * scale
        self.disc_shadow((x, y + 0.02, z), 0.38 * scale, alpha=0.28, layer=-0.6 + layer_off)
        M = rot_y(facing)

        def wp(lx, ly, lz):
            v = np.array([lx * scale, ly * scale, lz * scale], dtype=np.float32) @ M.T
            return (x + v[0], y_b + v[1], z + v[2])

        sw = math.sin(walk) * 18.0
        # kaki
        self.box(wp(-0.11, 0.22, 0), (0.14 * scale, 0.44 * scale, 0.16 * scale), pants,
                 rot=(sw, facing, 0), layer=0.05 + layer_off)
        self.box(wp(0.11, 0.22, 0), (0.14 * scale, 0.44 * scale, 0.16 * scale), pants,
                 rot=(-sw, facing, 0), layer=0.05 + layer_off)
        # badan (bisa menunduk lewat slump)
        sl_z = slump * 0.08
        sl_y = -slump * 0.05
        self.box(wp(0, 0.66 + sl_y, sl_z), (0.42 * scale, 0.48 * scale, 0.24 * scale), shirt,
                 rot=(slump * 18.0, facing, 0), layer=0.06 + layer_off)
        # tas ransel di punggung
        if backpack is not None:
            self.box(wp(0, 0.68 + sl_y, -0.17 + sl_z), (0.32 * scale, 0.36 * scale, 0.14 * scale),
                     backpack, rot=(slump * 18.0, facing, 0), layer=0.05 + layer_off)
        # lengan kiri & kanan
        al_y = 0.68 + sl_y + 0.16 * math.sin(math.radians(arm_l))
        ar_y = 0.68 + sl_y + 0.16 * math.sin(math.radians(arm_r))
        self.box(wp(-0.29, al_y, 0.06 * math.sin(math.radians(arm_l)) + sl_z),
                 (0.12 * scale, 0.36 * scale, 0.12 * scale), shirt, rot=(-arm_l, facing, 10), layer=0.06 + layer_off)
        self.box(wp(0.29, ar_y, 0.06 * math.sin(math.radians(arm_r)) + sl_z),
                 (0.12 * scale, 0.36 * scale, 0.12 * scale), shirt, rot=(-arm_r, facing, -10), layer=0.06 + layer_off)
        if holding_phone:
            # Pegang HP menyala di depan (merekam!)
            self.box(wp(0.26, 0.88 + sl_y, 0.32), (0.12 * scale, 0.20 * scale, 0.03 * scale),
                     (36, 42, 52), rot=(0, facing, 0), layer=0.14 + layer_off)
            self.box(wp(0.26, 0.88 + sl_y, 0.34), (0.09 * scale, 0.16 * scale, 0.01 * scale),
                     (244, 96, 86), rot=(0, facing, 0), unlit=True, layer=0.16 + layer_off)
        # kepala (layer 0.095 di depan hijab belakang, di bawah kubah rambut/helm atas)
        hy = 1.13 + sl_y - slump * 0.05
        hz = sl_z + slump * 0.08
        self.sphere_lowpoly(wp(0, hy, hz), 0.245 * scale, skin, rings=4, segs=10, layer=0.095 + layer_off)
        eye_dy = -0.04 * (head_pitch / 25.0)
        for ex in (-0.085, 0.085):
            self.sphere_lowpoly(wp(ex, hy - 0.01 + eye_dy, hz + 0.235), 0.032 * scale, (30, 34, 42),
                                rings=2, segs=6, unlit=True, layer=0.15 + layer_off)
        # Hijab / rambut / helm (pakai hemi_cap agar wajah 100% bersih tidak tertutup!)
        if hijab is not None:
            # Lapisan belakang/samping hijab sedikit lebih besar di belakang wajah
            self.sphere_lowpoly(wp(0, hy + 0.01, hz - 0.055), 0.275 * scale, hijab, rings=4, segs=10,
                                scale=(1.08, 1.06, 1.04), layer=0.075 + layer_off)
            self.hemi_cap(wp(0, hy + 0.04, hz - 0.01), 0.268 * scale, hijab, rings=3, segs=10,
                          scale=(1.04, 0.96, 1.04), lat_min=15.0, layer=0.11 + layer_off)
            self.box(wp(0, 0.86 + sl_y, hz - 0.02), (0.45 * scale, 0.16 * scale, 0.26 * scale),
                     hijab, rot=(slump * 16.0, facing, 0), layer=0.08 + layer_off)
        elif hair is not None:
            self.hemi_cap(wp(0, hy + 0.04, hz - 0.01), 0.265 * scale, hair_col, rings=3, segs=10,
                          scale=(1.05, 0.92, 1.05), lat_min=12.0, layer=0.115 + layer_off)
            if hair == "ponytail":
                self.sphere_lowpoly(wp(0, hy + 0.02, hz - 0.28), 0.13 * scale, hair_col, rings=3, segs=7,
                                    scale=(0.8, 1.35, 0.8), layer=0.07 + layer_off)
        elif hat is not None:
            self.hemi_cap(wp(0, hy + 0.07, hz - 0.01), 0.268 * scale, hat, rings=3, segs=10,
                          scale=(1.06, 0.85, 1.06), lat_min=5.0, layer=0.115 + layer_off)
            self.cylinder(wp(0, hy + 0.09, hz + 0.03), 0.29 * scale, 0.045 * scale, hat, segs=10,
                          rot=(0, facing, 0), layer=0.12 + layer_off)

    # ---------------------------------------------------------------- properti metafora 3D kreatif
    def domino(self, base_pos, w=1.0, h=2.0, d=0.24, tilt_x=0.0, tilt_z=0.0, color=(244, 240, 232),
               accent=(238, 98, 86), label=None, rot_y_deg=0.0, layer=0.0):
        """Balok domino 3D yang berputar di poros alasnya (base_pos), bisa jatuh ke +Z (tilt_x) atau +X (tilt_z)."""
        bx, by, bz = base_pos
        self.box((bx, by, bz), (w, h, d), color, rot=(tilt_x, rot_y_deg, tilt_z),
                 pivot_offset=(0.0, h * 0.5, 0.0), edge=(175, 178, 184), layer=layer)
        M = rot_xyz(tilt_x, rot_y_deg, tilt_z)
        p_mid = np.array([0, h * 0.52, d * 0.54], dtype=np.float32) @ M.T + np.array([bx, by, bz])
        self.box(p_mid, (w * 0.72, 0.07, 0.03), accent, rot=(tilt_x, rot_y_deg, tilt_z), unlit=True, layer=layer + 0.12)
        if label:
            p_lbl = np.array([0, h * 0.86, d * 0.58], dtype=np.float32) @ M.T + np.array([bx, by, bz])
            self.add_decal(p_lbl, label, color=(255, 255, 255), bg=accent, size=21)

    def iceberg(self, cx=0.0, cz=0.0, water_y=0.0, t=0.0):
        """Gunung es 3D cutaway: puncak kecil di atas permukaan air, bongkahan raksasa di bawah air!"""
        # Puncak kecil rapi di atas permukaan air (+Y)
        self.cylinder((cx, water_y - 0.05, cz), 1.35, 1.35, (238, 248, 255), segs=6, r2=0.22,
                      edge=(200, 224, 242), layer=0.05)
        self.cylinder((cx + 0.45, water_y - 0.05, cz - 0.2), 0.78, 0.85, (226, 242, 252), segs=5, r2=0.15, layer=0.04)
        # Bongkahan raksasa bergerigi di BAWAH permukaan air (-Y)
        self.cylinder((cx, water_y - 2.3, cz), 2.75, 2.28, (96, 152, 194), segs=7, r2=1.45,
                      edge=(66, 114, 154), layer=0.04)
        self.cylinder((cx - 0.15, water_y - 4.7, cz + 0.1), 1.35, 2.45, (64, 110, 152), segs=6, r2=2.70,
                      edge=(46, 84, 122), layer=0.03)
        self.cylinder((cx + 0.2, water_y - 6.1, cz), 0.25, 1.45, (48, 86, 124), segs=5, r2=1.35, layer=0.02)
        # Bidang air laut transparan + cutaway samping
        self.box((cx, water_y - 3.6, cz), (13.0, 7.2, 6.2), (38, 122, 168),
                 alpha=0.34, unlit=True, layer=0.22,
                 face_colors={"top": (112, 198, 226), "front": (32, 108, 154)})
        # Garis permukaan air berkilau
        wave = 0.05 * math.sin(t * 3.5)
        self.box((cx, water_y + wave, cz + 3.12), (13.0, 0.08, 0.08), (210, 246, 255), unlit=True, layer=0.30)

    def phone_3d(self, pos, scale=1.0, rot=(0, 0, 0), screen_col=(36, 44, 58), rec=True,
                 shield_mode=False, t=0.0, layer=0.10):
        """Smartphone 3D melayang (mode REC viral merah atau mode BUKTI RESMI teal)."""
        cx, cy, cz = pos
        w, h, d = 1.65 * scale, 3.1 * scale, 0.18 * scale
        self.box((cx, cy, cz), (w, h, d), (36, 42, 52), rot=rot, edge=(68, 76, 90), layer=layer)
        M = rot_xyz(*rot) if any(rot) else np.eye(3, dtype=np.float32)

        def lp(lx, ly, lz):
            p = np.array([lx * scale, ly * scale, lz * scale], dtype=np.float32) @ M.T
            return (cx + p[0], cy + p[1], cz + p[2])

        self.box(lp(0, 0, 0.10), (1.44 * scale, 2.75 * scale, 0.02 * scale), screen_col,
                 rot=rot, unlit=True, layer=layer + 0.08)
        if shield_mode:
            # Ikon perisai teal & tulisan BUKTI RESMI
            self.cylinder(lp(0, -0.35, 0.13), 0.48 * scale, 0.06 * scale, (36, 196, 178),
                          segs=6, axis="z", rot=rot, unlit=True, layer=layer + 0.14)
            self.add_decal(lp(0, 0.65, 0.18), "BUKTI RESMI", color=(255, 255, 255), bg=(15, 118, 110), size=24)
        elif rec:
            # Titik merah REC berkedip + lensa
            blink = (math.sin(t * 9.0) > -0.2)
            if blink:
                self.sphere_lowpoly(lp(-0.42, 1.05, 0.14), 0.11 * scale, (248, 72, 68),
                                    rings=2, segs=7, unlit=True, layer=layer + 0.16)
            self.add_decal(lp(0.15, 1.05, 0.16), "REC", color=(255, 110, 102), bg=None, size=26)
            # Baris komen / share abstrak di layar
            for ky in (-0.35, -0.75, -1.08):
                self.box(lp(0, ky, 0.13), (1.1 * scale, 0.16 * scale, 0.01 * scale),
                         (74, 86, 104), rot=rot, unlit=True, layer=layer + 0.12)

    def pressure_tank(self, pos, level=0.5, cracks=0.0, t=0.0):
        """Tangki kaca cutaway 3D yang menampung 'tekanan batin' — cairan naik, gelembung, & retakan 3D."""
        cx, cy, cz = pos
        # Pedestal logam gelap
        self.cylinder((cx, cy - 0.35, cz), 1.65, 0.35, (64, 74, 88), segs=12, layer=0.0)
        self.cylinder((cx, cy + 3.45, cz), 1.65, 0.25, (64, 74, 88), segs=12, layer=0.22)
        # Cairan tekanan di dalam (oranye -> merah menyala seiring level naik!)
        lv = max(0.05, min(0.98, float(level)))
        lh = 3.35 * lv
        liq_col = (
            int(lerp(246, 224, lv)),
            int(lerp(168, 56, lv)),
            int(lerp(92, 62, lv)),
        )
        self.cylinder((cx, cy + 0.04, cz), 1.32, lh, liq_col, segs=12, alpha=0.84, unlit=True, layer=0.06)
        # Gelembung naik di dalam cairan
        for bi in range(6):
            by = ((t * (0.7 + 0.15 * bi) + bi * 0.47) % max(0.3, lh - 0.2)) + cy + 0.15
            ang = bi * 1.1 + t * 0.8
            bx = cx + 0.72 * math.cos(ang)
            bz = cz + 0.72 * math.sin(ang)
            self.sphere_lowpoly((bx, by, bz), 0.10 + 0.03 * (bi % 2), (255, 220, 196),
                                rings=2, segs=6, alpha=0.72, unlit=True, layer=0.10)
        # Dinding kaca luar transparan
        self.cylinder((cx, cy, cz), 1.48, 3.45, (206, 232, 248), segs=12, alpha=0.24, unlit=True,
                      edge=(228, 244, 255), layer=0.18)
        # Retakan 3D menyala di kaca saat tekanan puncak!
        if cracks > 0.05:
            pts = [
                (cx - 0.1, cy + 2.4, cz + 1.50),
                (cx + 0.35, cy + 1.9, cz + 1.47),
                (cx - 0.25, cy + 1.3, cz + 1.50),
                (cx + 0.45, cy + 0.7, cz + 1.44),
            ]
            n_seg = int(math.ceil(cracks * (len(pts) - 1)))
            for a, b in zip(pts[:n_seg], pts[1:n_seg + 1]):
                self.beam(a, b, 0.045, (255, 246, 214), unlit=True, layer=0.28)
            if cracks > 0.55:
                self.beam(pts[1], (cx + 0.95, cy + 2.25, cz + 1.18), 0.035, (255, 246, 214), unlit=True, layer=0.28)
                self.beam(pts[2], (cx - 0.95, cy + 0.95, cz + 1.18), 0.035, (255, 246, 214), unlit=True, layer=0.28)

    def soil_cutaway(self, cx, cz, w, d, top_y=0.0, depth=2.6, grass=(182, 214, 142)):
        self.box((cx, top_y - 0.12, cz), (w, 0.24, d), grass,
                 face_colors={"front": (146, 178, 108), "top": grass})
        self.box((cx, top_y - 0.72, cz), (w, 0.96, d), (194, 142, 92),
                 face_colors={"front": (182, 130, 82)})
        self.box((cx, top_y - 1.85, cz), (w, depth - 1.2, d), (156, 104, 62),
                 face_colors={"front": (146, 96, 56)})
        z_f = cz + d * 0.5 + 0.04
        pebbles = [
            (-w * 0.34, top_y - 0.55, 0.14, (132, 118, 104)),
            (-w * 0.14, top_y - 1.15, 0.18, (226, 214, 198)),
            (w * 0.22, top_y - 0.78, 0.16, (124, 92, 68)),
            (w * 0.36, top_y - 1.62, 0.20, (198, 178, 152)),
            (-w * 0.28, top_y - 1.95, 0.15, (112, 82, 60)),
            (w * 0.06, top_y - 1.88, 0.13, (214, 202, 188)),
        ]
        for px, py, pr, pc in pebbles:
            self.sphere_lowpoly((cx + px, py, z_f), pr, pc, rings=2, segs=6, scale=(1.1, 0.85, 0.65))

    # ---------------------------------------------------------------- render
    def render(self, cam, bg_top=(186, 224, 246), bg_mid=(224, 242, 245), bg_bot=(210, 232, 192)):
        H, W = cam.h, cam.w
        yy = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
        t1 = np.clip(yy / 0.55, 0.0, 1.0)
        t2 = np.clip((yy - 0.55) / 0.45, 0.0, 1.0)
        c0 = np.asarray(bg_top, dtype=np.float32)
        c1 = np.asarray(bg_mid, dtype=np.float32)
        c2 = np.asarray(bg_bot, dtype=np.float32)
        grad = np.where(yy <= 0.55, c0 * (1 - t1) + c1 * t1, c1 * (1 - t2) + c2 * t2)
        img = np.broadcast_to(grad[:, None, :], (H, W, 3)).astype(np.uint8).copy()

        draw_list = []
        sun = self.sun
        sky = self.sky_col / 255.0
        gnd = self.ground_col / 255.0
        eye = cam.eye
        fog_c = self.fog_col
        fog_n, fog_f = self.fog_near, max(self.fog_near + 0.1, self.fog_far)

        for verts, base_col, alpha, unlit, layer, edge in self.polys:
            sx, sy, z = cam.project_points(verts)
            if np.any(z <= 0.12):
                continue
            if sx.max() < -60 or sx.min() > W + 60 or sy.max() < -60 or sy.min() > H + 60:
                continue
            v0, v1, v2 = verts[0], verts[1], verts[2]
            n = np.cross(v1 - v0, v2 - v0)
            nl = float(np.linalg.norm(n))
            if nl < 1e-7:
                continue
            n = n / nl
            center = verts.mean(axis=0)
            view_dir = eye - center
            facing = float(np.dot(n, view_dir))
            if alpha >= 0.99 and not unlit and facing < -1e-4:
                continue
            if facing < 0:
                n = -n

            z_mean = float(z.mean())
            if unlit:
                rgb = base_col.copy()
            else:
                ndotl = max(0.0, float(np.dot(n, sun)))
                hemi = 0.5 + 0.5 * float(n[1])
                amb = gnd * (1.0 - hemi) + sky * hemi
                light = (0.42 * amb + 0.64 * (0.52 + 0.48 * ndotl)) * self.ambient_tint
                if n[1] > 0.65:
                    light = light * 1.04
                rgb = np.clip(base_col * light, 0, 255)

            # Kabut atmosferik lembut (kedalaman diorama sinematik)
            if fog_c is not None and z_mean > fog_n:
                fu = min(0.75, (z_mean - fog_n) / (fog_f - fog_n))
                rgb = rgb * (1.0 - fu) + fog_c * fu

            depth = z_mean - layer * 1.5
            pts2d = np.stack([sx, sy], axis=1).astype(np.int32)
            draw_list.append((depth, pts2d, (int(rgb[0]), int(rgb[1]), int(rgb[2])), alpha, edge))

        draw_list.sort(key=lambda item: item[0], reverse=True)

        for _, pts2d, col, alpha, edge in draw_list:
            if alpha >= 0.995:
                cv2.fillConvexPoly(img, pts2d, col, lineType=cv2.LINE_AA)
            else:
                x0 = max(0, int(pts2d[:, 0].min()) - 2)
                y0 = max(0, int(pts2d[:, 1].min()) - 2)
                x1 = min(W, int(pts2d[:, 0].max()) + 3)
                y1 = min(H, int(pts2d[:, 1].max()) + 3)
                if x1 <= x0 or y1 <= y0:
                    continue
                roi = img[y0:y1, x0:x1]
                overlay = roi.copy()
                shifted = pts2d - np.array([x0, y0], dtype=np.int32)
                cv2.fillConvexPoly(overlay, shifted, col, lineType=cv2.LINE_AA)
                cv2.addWeighted(overlay, alpha, roi, 1.0 - alpha, 0.0, dst=roi)
            if edge is not None:
                cv2.polylines(img, [pts2d], True, tuple(int(c) for c in edge), thickness=2, lineType=cv2.LINE_AA)

        # Garis 3D (hujan, retakan halus, sinar cahaya)
        for p0, p1, col, width, alpha in self.lines3d:
            x0, y0, z0 = cam.project_one(p0)
            x1, y1, z1 = cam.project_one(p1)
            if z0 <= 0.15 or z1 <= 0.15:
                continue
            if alpha >= 0.95:
                cv2.line(img, (int(x0), int(y0)), (int(x1), int(y1)), col, width, lineType=cv2.LINE_AA)
            else:
                bx0 = max(0, int(min(x0, x1)) - width - 2)
                by0 = max(0, int(min(y0, y1)) - width - 2)
                bx1 = min(W, int(max(x0, x1)) + width + 3)
                by1 = min(H, int(max(y0, y1)) + width + 3)
                if bx1 <= bx0 or by1 <= by0:
                    continue
                roi = img[by0:by1, bx0:bx1]
                ov = roi.copy()
                cv2.line(ov, (int(x0) - bx0, int(y0) - by0), (int(x1) - bx0, int(y1) - by0),
                         col, width, lineType=cv2.LINE_AA)
                cv2.addWeighted(ov, alpha, roi, 1.0 - alpha, 0.0, dst=roi)

        return img
