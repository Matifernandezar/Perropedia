"""Utilería para salud y casa: lengua que jadea, encías, baba, mano con manga, paño, toalla sobre el gato, ventilador, celular, hielera,
jeringa, cuarto fresco con baldosas, consultorio y puerta de auto. 1 unidad = 10 cm."""
import numpy as np, bpy
from mathutils import Matrix
import estudio as e, gato3d as g, agua3d as w, escenarios3d as X
from gato3d import A, elip, caps, smin, smax, suave


def vacio(nombre, pos=(0, 0, 0), padre=None):
    o = e.colgar(bpy.data.objects.new(nombre, None), padre)
    o.location = pos
    return o


# ---------- boca: jadeo, encías, baba ----------
class Boca:
    """Lengua que cuelga por delante del labio + encías que se ponen rojas. `jadeo(i, k)` = boca abierta que sube y baja."""

    def __init__(self, G, baba=False, retiro=0.0):
        """`retiro` = cuánto se meten hacia adentro lengua, encías y dientes (caras chatas ≈ 0.2; si no, asoman por fuera del labio)."""
        self.G = G
        self.ob = e.malla_ob("lengua", np.zeros((3, 3)), np.array([[0, 1, 2]]), e.mat("lengua", (0.8, 0.25, 0.24), 0.26, "col", Subsurface_Weight=0.4, Subsurface_Scale=0.03, Coat_Weight=0.9, Coat_Roughness=0.08), padre=G.man)
        self.m = e.mat("encia", (0.74, 0.27, 0.27), 0.22, Coat_Weight=0.8, Coat_Roughness=0.06, Subsurface_Weight=0.3, Subsurface_Scale=0.02)
        t = np.linspace(-1.25, 1.25, 26)
        arco = np.stack([0.76 + 0.375 * np.cos(t), 0.185 * np.sin(t), -0.500 + 0 * t], 1)
        o = X.tubo(arco, 0.042, self.m, 10, "encia")
        o.parent = G.cab
        piezas = [self.ob, o]
        di = e.mat("diente2", (0.95, 0.92, 0.82), 0.15, Coat_Weight=0.5)
        u = np.linspace(0, 1, 9)
        for a, la, ra in [(x, 0.050, 0.017) for x in np.linspace(-0.42, 0.42, 6)] + [(-0.74, 0.185, 0.030), (0.74, 0.185, 0.030)] + [(x * s_, 0.085, 0.028) for x in (1.02, 1.22) for s_ in (-1, 1)]:
            P, q = e.torno([(ra * (1 - x) ** 0.55 + 0.001, -x * la) for x in u], 12)
            o = e.malla_ob("diente2", P + A(0.765 + 0.375 * np.cos(a), 0.185 * np.sin(a), -0.525), q, di, padre=G.cab)
            piezas.append(o)
        arco2 = np.stack([0.78 + 0.330 * np.cos(t), 0.135 * np.sin(t), -0.575 + 0 * t], 1)
        o = X.tubo(arco2, 0.026, self.m, 10, "encia")
        o.parent = G.man
        for o in piezas + [o]:
            o.location = (-retiro, 0, 0)
        self.baba = baba
        if baba:
            self.ob_b = e.malla_ob("baba", np.zeros((3, 3)), np.array([[0, 1, 2]]), e.mat_agua("baba", (0.97, 0.99, 1.0)))

    def rojo(self, k):
        c = A(0.74, 0.27, 0.27) * (1 - k) + A(0.78, 0.012, 0.018) * k
        b = self.m.node_tree.nodes["Principled BSDF"].inputs
        b["Base Color"].default_value = (*c, 1)
        b["Emission Color"].default_value = (0.9, 0.02, 0.02, 1)
        b["Emission Strength"].default_value = 0.35 * k

    def lengua(self, k, largo=1.0):
        """k = 0 adentro … 1 colgando."""
        self.ob.hide_render = bool(k < 0.03)
        if k < 0.03:
            return
        n = 40
        t = np.linspace(0, 1, n)
        L = 0.30 + (0.42 * largo) * k
        F = -np.pi * 0.44 * suave(t, 0.42, 0.80) * k + 0.16 * (1 - suave(t, 0.0, 0.45))
        d = np.stack([np.cos(F), 0 * t, np.sin(F)], 1) * (L / (n - 1))
        C = A(0.82, 0, -0.545) + np.concatenate([np.zeros((1, 3)), np.cumsum(d, 0)[:-1]])
        V, q, col, *_ = w.malla_lengua(C, F, ancho=0.128, grosor=0.030)
        e.poner_malla(self.ob.data, V, q, col)

    def jadeo(self, i, k=1.0, rapido=2.3):
        """Devuelve el ángulo de la boca para `cara(boca=…)` y mueve la lengua."""
        v = 0.5 + 0.5 * np.sin(i / rapido)
        self.lengua(k * (0.80 + 0.20 * v))
        return k * (15.5 + 4.5 * v)

    def hilo(self, k, i=0):
        """Hilo de baba desde la punta del mentón: k = largo (0..1), con gota abajo. Llamar después de `cara`."""
        if not self.baba:
            return
        self.ob_b.hide_render = bool(k < 0.03)
        if k < 0.03:
            return
        p = self.G.punto((1.13, 0.10, -0.70), self.G.ang_boca)
        n = 30
        t = np.linspace(0, 1, n)
        L = 0.62 * k
        r = 0.013 * (1 - 0.55 * np.sin(np.pi * np.clip(t * 1.1, 0, 1))) + 0.036 * np.exp(-(((t - 0.93) / 0.062) ** 2))
        r *= np.sqrt(np.clip((1.0 - t) / 0.05, 0, 1)) * 0.98 + 0.02
        P = p + np.stack([0.02 * np.sin(i / 7) * t**2, 0.03 * np.sin(i / 5 + 1) * t**2, -L * t], 1)
        a = np.linspace(0, 2 * np.pi, 14, endpoint=False)
        V = (P[:, None] + np.stack([np.cos(a), np.sin(a), 0 * a], 1)[None] * r[:, None, None]).reshape(-1, 3)
        k_ = np.arange(n * 14).reshape(n, 14)
        q = np.stack([k_[:-1], np.roll(k_, -1, 1)[:-1], np.roll(k_, -1, 1)[1:], k_[1:]], -1).reshape(-1, 4)[:, ::-1]
        e.poner_malla(self.ob_b.data, V, q)


# ---------- mano ----------
def _sdf_mano(p):
    d = elip(p, (0, 0, 0), (0.47, 0.42, 0.165))
    for y in (-0.30, -0.10, 0.10, 0.29):
        k = 1 - 0.9 * abs(y - 0.03) ** 1.5
        a, b, c = A(0.30, y, 0.03), A(0.30 + 0.34 * k, y * 1.10, 0.035), A(0.30 + 0.62 * k, y * 1.08, -0.13)
        d = smin(d, np.minimum(caps(p, a, b, 0.100, 0.090), caps(p, b, c, 0.090, 0.074)), 0.055)
    a, b, c = A(-0.16, -0.30, -0.03), A(0.16, -0.58, -0.09), A(0.42, -0.60, -0.17)
    d = smin(d, np.minimum(caps(p, a, b, 0.140, 0.100), caps(p, b, c, 0.100, 0.082)), 0.07)
    return smin(d, caps(p, A(-0.30, 0, 0.01), A(-3.6, 0.05, 0.30), 0.225, 0.36), 0.16)


class Mano:
    """Mano con manga: dedos hacia +x, palma hacia −z. `poner(pos, giro, cabeceo, rolido)`: `pos` = debajo de los dedos (donde toca)."""

    def __init__(self, piel=(0.72, 0.42, 0.29), manga=(0.10, 0.38, 0.40), pano=None, escala=1.12, largo=2.6):
        self.r = vacio("mano")
        self.e = escala
        v, c, n = g.malla(_sdf_mano, (-3.7, -1.0, -0.6), (1.2, 0.8, 0.9), 0.030)
        e.malla_ob("mano", v, c, e.mat("piel_h", piel, 0.45, Subsurface_Weight=0.35, Subsurface_Scale=0.06), padre=self.r)
        mu = e.mat("una", tuple(min(1, x * 1.25 + 0.05) for x in piel), 0.25, Coat_Weight=0.5)
        for y in (-0.30, -0.10, 0.10, 0.29):
            k = 1 - 0.9 * abs(y - 0.03) ** 1.5
            P, q = e.esfera(16, 10)
            e.malla_ob("una", (P * A(0.075, 0.052, 0.022)) @ g.rot_y(26).T + A(0.30 + 0.585 * k, y * 1.08, -0.045), q, mu, padre=self.r)
        mm = X._tela("manga", manga)
        t = np.linspace(0, 1, 30)  # `largo` de la manga: subirlo si el hombro queda en cuadro
        o = X.tubo(np.stack([-1.15 - largo * t, 0.02 + 0.03 * t * largo / 2.6, 0.08 + 0.22 * t * largo / 2.6], 1), 0.35 + 0.10 * np.minimum(1, t * largo / 2.6) + 0.018 * np.sin(t * 40), mm, 28, "manga")
        o.parent = self.r
        o = X.tubo(np.stack([-1.13 + 0 * t[:2], 0 * t[:2] + 0.02, 0.08 + 0 * t[:2]], 1) + np.array([[0, 0, 0], [-0.16, 0, 0.013]]), 0.385, mm, 28, "manga")
        o.parent = self.r
        if pano:
            P, q = e.esfera(110, 64)
            n_ = g.ruido3(P * 1.3 + 2, 2.2)[:, None]
            V = P * (1 + 0.20 * n_ + 0.07 * g.ruido3(P + 5, 6.5)[:, None]) * A(0.56, 0.66, 0.20)
            V[:, 2] -= 0.42 * np.clip(np.hypot(P[:, 0], P[:, 1]) - 0.62, 0, 1) * (1 + 0.6 * np.sin(np.arctan2(P[:, 1], P[:, 0]) * 7))
            self.pano = e.malla_ob("pano", V + A(0.56, -0.02, -0.17), q, X.mat_ruido("pano", tuple(x * 0.8 for x in pano), pano, 40, 0.55, 0.35, Coat_Weight=0.25, Sheen_Weight=0.4), padre=self.r)

    def poner(self, pos, giro=180.0, cabeceo=0.0, rolido=0.0):
        R = g.rot_z(giro) @ g.rot_y(cabeceo) @ g.rot_x(rolido)
        M = np.eye(4)
        M[:3, :3] = R * self.e
        M[:3, 3] = A(*pos) - R @ (A(0.62, 0, -0.30) * self.e)
        self.r.matrix_world = Matrix(M.tolist())


# ---------- toalla ----------
class Toalla:
    """Toalla mojada que envuelve a un gato echado (`F.pose_echado`). `color(k)`: 0 = fresca celeste, 1 = roja caliente."""

    def __init__(self, G, grosor=0.12):
        P = G.pose

        def f(p):
            d = g.sdf_cuerpo(p, P) - grosor
            d = smax(d, -(np.linalg.norm(p - (P.cab + A(0.10, 0, 0.02)), axis=-1) - P.r_cab * 1.02), 0.05)
            d = smax(d, p[..., 0] + 0.80 - 0.30 * np.clip(p[..., 2] - 0.4, 0, 1), 0.06)
            return smax(d, -(p[..., 0] + 3.20), 0.08)

        v, c, n = g.malla(f, (-3.6, -1.3, -0.05), (-0.4, 1.3, 1.9), 0.034)
        pl = g.ruido3(v * A(1.0, 0.5, 0.5) + 3, 2.4) * 0.085 + 0.045 * np.sin(v[:, 0] * 9 + 3.0 * g.ruido3(v, 1.4)) + 0.02 * g.ruido3(v, 9.0)
        v = v + n * pl[:, None] * suave(v[:, 2], 0.05, 0.35)[:, None]
        v[:, 2] = np.maximum(v[:, 2], 0.012)
        self.m = X.mat_ruido("toalla", (0.28, 0.62, 0.72), (0.42, 0.78, 0.86), 60, 0.85, 0.55, Sheen_Weight=0.5)
        self.ob = e.malla_ob("toalla", v, c, self.m, padre=G.raiz)
        # rollo de tela alrededor del cuello
        a = np.linspace(0, 2 * np.pi, 60)
        cen = A(-0.92, 0, 0.98)
        R = g.rot_y(-38)
        an = np.stack([0.04 * np.sin(3 * a), 0.50 * np.cos(a), 0.50 * np.sin(a)], 1) @ R.T + cen
        an[:, 2] = np.maximum(an[:, 2], 0.10)
        o = X.tubo(an, 0.105 + 0.02 * np.sin(a * 5), self.m, 14, "toalla")
        o.parent = G.raiz
        self.nodos = [n_ for n_ in self.m.node_tree.nodes if n_.type in ("VALTORGB", "MIX", "MIX_RGB")]

    def color(self, k):
        b = self.m.node_tree.nodes["Principled BSDF"].inputs
        frio, cal = (A(0.26, 0.60, 0.70), A(0.42, 0.80, 0.88)), (A(0.50, 0.030, 0.012), A(0.85, 0.12, 0.03))
        c0, c1 = (frio[j] * (1 - k) + cal[j] * k for j in (0, 1))
        for n_ in self.nodos:
            if n_.type == "VALTORGB":
                n_.color_ramp.elements[0].color = (*c0, 1)
                n_.color_ramp.elements[-1].color = (*c1, 1)
        b["Emission Color"].default_value = (1.0, 0.13, 0.02, 1)
        b["Emission Strength"].default_value = 0.16 * k


# ---------- objetos ----------
def ventilador(c, giro=0.0, alto=4.2):
    """Ventilador de pie. Devuelve el vacío de las aspas (girarlo en su eje x)."""
    bl = e.mat("vent_b", (0.62, 0.68, 0.70), 0.3, Coat_Weight=0.4)
    me = e.mat("vent_m", (0.65, 0.68, 0.70), 0.25, Metallic=1.0)
    X.torno(c, [(0, 0.14), (0.85, 0.10), (0.92, 0.0)], bl)
    X.tubo([(c[0], c[1], 0.1), (c[0], c[1], alto - 0.3)], 0.07, bl)
    r = vacio("vent", (c[0], c[1], c[2] + alto))
    r.rotation_euler = (0, 0, np.radians(giro))
    a = np.linspace(0, 2 * np.pi, 49)

    def hijo(P, ra, m, nu=8):
        o = X.tubo(P, ra, m, nu, "vent")
        o.parent = r

    P, q = e.esfera(24, 16)
    e.malla_ob("vent", P * A(0.42, 0.26, 0.26) + A(-0.40, 0, 0), q, bl, padre=r)
    for x, R in ((0.30, 1.05), (0.10, 1.12), (-0.12, 1.12), (-0.28, 1.02)):
        hijo(np.stack([x + 0 * a, R * np.cos(a), R * np.sin(a)], 1), 0.026, me)
    for k in range(30):
        t = 2 * np.pi * k / 30
        rr = A(0.20, 0.62, 1.05, 1.12, 1.12, 1.02, 0.5)
        hijo(np.stack([A(0.36, 0.37, 0.30, 0.10, -0.12, -0.28, -0.36), rr * np.cos(t), rr * np.sin(t)], 1), 0.010, me, 6)
    e.malla_ob("vent", P * A(0.05, 0.22, 0.22) + A(0.37, 0, 0), q, bl, padre=r)
    asp = vacio("aspas", (0.06, 0, 0), r)
    ma = e.mat("aspa", (0.12, 0.52, 0.60), 0.25, Coat_Weight=0.4)
    for k in range(4):
        u, v = np.meshgrid(np.linspace(0, 1, 14), np.linspace(-1, 1, 10), indexing="ij")
        ancho = 0.40 * np.sin(np.pi * (0.16 + 0.70 * u)) ** 0.8
        an = 2 * np.pi * k / 4 + v * ancho + 0.25 * u
        R = 0.12 + 0.82 * u
        V = np.stack([0.14 * v * (1 - 0.3 * u), R * np.cos(an), R * np.sin(an)], -1).reshape(-1, 3)
        i = np.arange(140).reshape(14, 10)
        e.malla_ob("aspa", V, np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), ma, padre=asp)
    return asp


def caja_red(c, t, r, m, padre=None, nombre="caja_r"):
    """Placa redondeada parada (cara hacia −y): c centro, t = (ancho, espesor, alto)."""
    n = 10
    a = np.linspace(0, np.pi / 2, n)
    w_, h_ = t[0] / 2 - r, t[2] / 2 - r
    b = np.concatenate([np.stack([sx * w_ + r * np.cos(a + k), sz * h_ + r * np.sin(a + k)], 1) for k, sx, sz in ((0, 1, 1), (np.pi / 2, -1, 1), (np.pi, -1, -1), (1.5 * np.pi, 1, -1))])
    N = len(b)
    V = np.concatenate([np.stack([b[:, 0], np.full(N, y), b[:, 1]], 1) for y in (-t[1] / 2, t[1] / 2)] + [A(0, -t[1] / 2, 0)[None], A(0, t[1] / 2, 0)[None]]) + A(*c)
    i = np.arange(N)
    j = (i + 1) % N
    F_ = np.concatenate([np.stack([i, j, j + N], 1), np.stack([i, j + N, i + N], 1), np.stack([j, i, np.full(N, 2 * N)], 1), np.stack([i + N, j + N, np.full(N, 2 * N + 1)], 1)])
    return e.malla_ob(nombre, V, F_, m, padre=padre, suave=False)


class Celular:
    """Celular parado con una búsqueda que no termina nunca; `guardar(k)`: aparece el marcador dorado. Pantalla hacia −y."""

    def __init__(self, c, alto=3.0, giro=0.0, inclina=8.0):
        self.r = vacio("celular", c)
        self.r.rotation_euler = (np.radians(-inclina), 0, np.radians(giro))
        W = alto * 0.49
        caja_red((0, 0, 0), (W, 0.16, alto), 0.24, e.mat("cel", (0.012, 0.014, 0.02), 0.18, Metallic=0.7, Coat_Weight=0.6), self.r)
        caja_red((0, -0.085, 0), (W * 0.93, 0.01, alto * 0.965), 0.20, e.mat_luz("pant", (0.055, 0.085, 0.14), 1.0), self.r)
        lz = lambda n, c_, f: e.mat_luz(n, c_, f)
        caja_red((0, -0.097, alto * 0.29), (W * 0.80, 0.012, 0.30), 0.14, lz("busca", (0.85, 0.90, 0.95), 1.0), self.r)
        a = np.linspace(0, 2 * np.pi, 30)
        gr = e.mat_luz("lupa", (0.10, 0.16, 0.26), 1.0)
        for P, ra in ((np.stack([-W * 0.31 + 0.062 * np.cos(a), 0 * a - 0.112, alto * 0.295 + 0.062 * np.sin(a)], 1), 0.013), (A([-W * 0.31 + 0.045, -0.112, alto * 0.295 - 0.045], [-W * 0.31 + 0.10, -0.112, alto * 0.295 - 0.10]), 0.015)):
            X.tubo(P, ra, gr, 8, "lupa").parent = self.r
        self.letras = [caja_red((-W * 0.17 + 0.105 * k, -0.110, alto * 0.29), (0.075, 0.01, 0.11), 0.03, gr, self.r) for k in range(7)]
        self.lineas = [caja_red((-W * 0.06 * (k % 2), -0.095, alto * (0.03 - 0.085 * k)), (W * (0.74 - 0.12 * (k % 2)), 0.01, 0.10), 0.045, lz(f"li{k}", (0.12, 0.17, 0.25), 1.0), self.r) for k in range(4)]
        self.rueda = vacio("rueda", (0, -0.11, alto * -0.02), self.r)
        for k in range(10):
            t = 2 * np.pi * k / 10
            P, q = e.esfera(14, 10)
            e.malla_ob("punto", P * (0.030 + 0.0042 * k) + A(0.24 * np.cos(t), 0, 0.24 * np.sin(t)), q, lz(f"ru{k}", (0.25, 0.80, 1.0), 0.4 + 0.22 * k), padre=self.rueda)
        self.marca = vacio("marca", (0, -0.30, alto * 0.02), self.r)
        s, h = 0.32, 0.48
        b = A([-s, 0, h], [s, 0, h], [s, 0, -h], [0, 0, -h + 0.34], [-s, 0, -h])
        V = np.concatenate([b + A(0, -0.10, 0), b + A(0, 0.10, 0)])
        F_ = [[0, 1, 3], [1, 2, 3], [0, 3, 4], [6, 5, 8], [7, 6, 8], [8, 5, 9]] + [x for i in range(5) for x in ([i, (i + 5), (i + 1) % 5], [(i + 1) % 5, i + 5, (i + 1) % 5 + 5])]
        e.malla_ob("marca", V, np.array(F_), e.mat("oro_m", (1.0, 0.60, 0.10), 0.22, Metallic=0.8, Emission_Color=(1.0, 0.42, 0.04, 1), Emission_Strength=0.35), padre=self.marca, suave=False)

    def cuadro(self, i, guardar=0.0, letras=7):
        for k, o in enumerate(self.letras):
            o.hide_render = bool(k >= letras)
        self.rueda.rotation_euler = (0, i / 5.5, 0)
        self.rueda.scale = [max(0.001, 1 - guardar)] * 3
        for o in self.lineas:
            o.hide_render = True
        k = guardar
        self.marca.scale = [max(0.001, k * (1 + 0.25 * np.sin(np.pi * k)))] * 3
        self.marca.rotation_euler = (0, 0, 2.4 * np.pi * (1 - k) + 0.32 * np.sin(i / 9) + 0.25)


def hielera(c, r=1.15, n=16, semilla=3):
    """Bol de vidrio con agua helada y cubitos."""
    rn = np.random.default_rng(semilla)
    X.torno(c, [(0.0, 0.06), (r * 0.55, 0.06), (r * 0.9, 0.42), (r, 0.95), (r * 1.05, 0.95), (r * 0.96, 0.38), (r * 0.6, 0.0), (0, 0.0)], e.mat("bol", (0.80, 0.93, 1.0), 0.03, Transmission_Weight=0.92, IOR=1.3), 72)
    h = e.mat("hielo", (0.82, 0.94, 1.0), 0.10, Transmission_Weight=0.72, IOR=1.31, Coat_Weight=0.5, Emission_Color=(0.25, 0.65, 1.0, 1), Emission_Strength=0.10)
    P0, q = e.esfera(26, 18)
    cu = np.sign(P0) * np.abs(P0) ** 0.36
    obs = []
    for k in range(n):
        a, d = rn.uniform(0, 6.28), r * 0.74 * np.sqrt(rn.random())
        R = g.rot_z(rn.uniform(0, 90)) @ g.rot_y(rn.uniform(-40, 40)) @ g.rot_x(rn.uniform(-40, 40))
        o = e.malla_ob("hielo", (cu * 0.25) @ R.T, q, h)
        o.location = (c[0] + d * np.cos(a), c[1] + d * np.sin(a), c[2] + 0.62 + 0.42 * (k % 3) * 0.6 * (1 - d / r) + rn.uniform(0, 0.12))
        obs.append(o)
    P, q2 = e.torno([(0, 0.0), (r * 0.93, 0.0)], 60)
    e.malla_ob("agua_h", P + A(c[0], c[1], c[2] + 0.66), q2, e.mat("agua_h", (0.35, 0.72, 0.90), 0.03, Transmission_Weight=0.6, IOR=1.33))
    return obs


def jeringa(largo=1.5):
    """Jeringa sin aguja, pico hacia +x (el origen está en el pico). Devuelve (raíz, émbolo)."""
    r = vacio("jeringa")
    v = e.mat("jer", (0.86, 0.94, 0.98), 0.06, Transmission_Weight=0.75, IOR=1.2, Coat_Weight=0.5)
    b = e.mat("jer_b", (0.80, 0.84, 0.88), 0.3)
    li = e.mat("liq", (0.25, 0.66, 0.90), 0.08, Coat_Weight=0.6)

    def cil(x0, x1, ra, m, p=r):
        o = X.tubo([(x0, 0, 0), (x1, 0, 0)], ra, m, 28, "jer")
        o.parent = p
        for x in (x0, x1):
            P, q = e.esfera(24, 8)
            e.malla_ob("jer", P * A(0.004, ra, ra) + A(x, 0, 0), q, m, padre=p)

    cil(-0.20, 0.0, 0.040, b)
    cil(-0.24 - largo, -0.20, 0.185, v)
    cil(-0.24 - largo * 0.55, -0.23, 0.150, li)
    cil(-0.28 - largo, -0.22 - largo, 0.30, b)
    for k in range(6):
        cil(-0.50 - 0.16 * k, -0.485 - 0.16 * k, 0.188, e.mat("ray", (0.05, 0.10, 0.2), 0.5))
    em = vacio("embolo", padre=r)
    cil(-0.24 - largo * 0.60, -0.24 - largo * 0.55, 0.155, e.mat("goma", (0.03, 0.03, 0.035), 0.5), em)
    cil(-0.50 - largo * 1.35, -0.24 - largo * 0.60, 0.060, b, em)
    cil(-0.56 - largo * 1.35, -0.50 - largo * 1.35, 0.24, b, em)
    return r, em


# ---------- lugares ----------
def baldosas(c1=(0.42, 0.60, 0.66), c2=(0.50, 0.68, 0.73), t=1.5, nx=9, ny=9, y0=-6.0):
    X.plano((0, y0 + ny * t / 2, -0.03), (nx * t * 1.6, 0, 0), (0, ny * t * 1.6, 0), e.mat("junta", (0.20, 0.27, 0.30), 0.8), "piso")
    m = [e.mat(f"bald{k}", tuple(A(*c1) * (1 - k / 3) + A(*c2) * k / 3), 0.13, Coat_Weight=0.35) for k in range(4)]
    r = np.random.default_rng(2)
    for i in range(nx):
        for j in range(ny):
            X.caja(((i - nx / 2 + 0.5) * t, y0 + (j + 0.5) * t, -0.05), (t - 0.05, t - 0.05, 0.1), m[r.integers(0, 4)], 0.018)


def cuarto_fresco(ventil=(2.6, 4.2, 0), giro_v=-125):
    """Cuarto fresco: baldosas, pared celeste, persiana casi cerrada con hilitos de luz, planta y ventilador. Devuelve las aspas."""
    e.mundo((0.34, 0.50, 0.60), (0.12, 0.18, 0.21), 0.55)
    baldosas()
    pa = X.mat_ruido("pared_f", (0.20, 0.40, 0.45), (0.24, 0.45, 0.50), 3, 0.85, 0.06)
    X.plano((0, 6.4, 5), (40, 0, 0), (0, 0, 12), pa, "pared")
    bl = e.mat("zoc", (0.70, 0.78, 0.80), 0.4)
    X.caja((0, 6.35, 0.22), (40, 0.1, 0.44), bl, 0.02)
    # persiana americana
    X.plano((-1.5, 6.36, 5.0), (3.6, 0, 0), (0, 0, 4.0), e.mat_luz("sol_f", (1.0, 0.86, 0.60), 1.5), "vidrio")
    for k in range(17):
        X.caja((-1.5, 6.28, 3.1 + k * 0.24), (3.7, 0.045, 0.225), bl, 0.01, inclina=0)
    for s in (-1, 1):
        X.caja((-1.5 + s * 1.92, 6.28, 5.0), (0.16, 0.16, 4.2), bl, 0.02)
    X.caja((-1.5, 6.26, 7.15), (4.0, 0.22, 0.24), bl, 0.02)
    asp = ventilador(ventil, giro_v) if ventil else None
    e.luz_area((-3.5, -5.5, 6.5), (0, 0.5, 0.8), 3.6, 520, (0.80, 0.93, 1.0), visible=False).visible_glossy = False
    e.luz_area((4.5, 1.5, 5.5), (0, 0.5, 0.8), 2.0, 330, (0.50, 0.86, 1.0), visible=False)
    return asp


def consultorio():
    """Veterinaria: camilla de acero (tapa en z = 0), cruz verde con huella, estante con frascos, lámpara."""
    e.mundo((0.42, 0.55, 0.58), (0.14, 0.18, 0.19), 0.6)
    X.plano((0, 5.2, 0), (40, 0, 0), (0, 0, 20), X.mat_ruido("pared_v", (0.40, 0.56, 0.55), (0.46, 0.62, 0.60), 3, 0.8, 0.05), "pared")
    X.plano((0, 0, -7.5), (40, 0, 0), (0, 40, 0), e.mat("piso_v", (0.36, 0.42, 0.42), 0.3), "piso")
    ac = X.mat_ruido("acero", (0.42, 0.46, 0.48), (0.54, 0.58, 0.60), 5, 0.24, 0.05, (14, 1, 1), Metallic=0.95)
    X.caja((0, 0.4, -0.10), (9.0, 4.4, 0.20), ac, 0.06)
    X.caja((0, 0.4, -0.02), (8.9, 4.3, 0.05), ac, 0.02)
    X.caja((0, 0.4, -4.0), (0.8, 0.8, 7.4), ac, 0.05)
    ve = e.mat_luz("cruz", (0.10, 0.85, 0.42), 1.5)
    caja_red((0.55, 5.10, 4.35), (3.0, 0.14, 3.0), 0.5, e.mat("placa", (0.86, 0.92, 0.90), 0.4))
    for t in ((0.70, 0.12, 2.1), (2.1, 0.12, 0.70)):
        caja_red((0.55, 5.00, 4.35), t, 0.10, ve)
    bl = e.mat("placa_b", (0.92, 0.97, 0.95), 0.4)
    for x, z, r in ((0, -0.09, 0.20), (-0.23, 0.13, 0.085), (-0.08, 0.27, 0.09), (0.09, 0.27, 0.09), (0.24, 0.13, 0.085)):
        X.bola((0.55 + x, 4.93, 4.35 + z), (r, 0.02, r * 0.9), bl)
    X.caja((-3.4, 4.8, 3.0), (3.0, 0.9, 0.12), e.mat("est", (0.80, 0.86, 0.85), 0.4), 0.02)
    for k, c in enumerate(((0.12, 0.45, 0.50), (0.75, 0.35, 0.18), (0.80, 0.78, 0.70), (0.20, 0.55, 0.38))):
        x = -4.5 + 0.68 * k
        X.torno((x, 4.7, 3.06), [(0, 0.95), (0.13, 0.95), (0.15, 0.80), (0.24, 0.70), (0.25, 0.0)], e.mat(f"fr{k}", c, 0.25, Coat_Weight=0.5), 28)
        X.torno((x, 4.7, 3.98), [(0, 0.14), (0.15, 0.14), (0.15, 0)], e.mat(f"ta{k}", (0.9, 0.92, 0.92), 0.4), 24)
    e.luz_area((-2.5, -5.5, 6.0), (0, 0.3, 1), 3.0, 620, (1.0, 0.96, 0.90), visible=False).visible_glossy = False
    e.luz_area((4.5, 2.5, 5.0), (0, 0.3, 1), 1.8, 330, (0.55, 0.92, 0.95), visible=False)


def mat_vidrio(nombre="vidrio", refleja=0.10, tinte=(0.75, 0.90, 0.95)):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o, mx, t, b = (nt.nodes.new(x) for x in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy"))
    t.inputs[0].default_value = (*tinte, 1)
    b.inputs["Roughness"].default_value = 0.03
    mx.inputs[0].default_value = refleja
    for a, c in ((t.outputs[0], mx.inputs[1]), (b.outputs[0], mx.inputs[2]), (mx.outputs[0], o.inputs[0])):
        nt.links.new(a, c)
    return m


def puerta_auto():
    """Costado de un auto rojo visto de afuera (cámara en −y): ventanilla con vidrio, espejo y asientos. El gato va en y ≈ 1.2."""
    e.mundo((0.62, 0.70, 0.85), (0.45, 0.32, 0.22), 0.9)
    ro = e.mat("chapa", (0.52, 0.035, 0.025), 0.22, Metallic=0.35, Coat_Weight=1.0, Coat_Roughness=0.03)
    ne = e.mat("goma_a", (0.012, 0.012, 0.014), 0.5)
    X.caja((0, 0, -1.0), (16, 0.35, 3.4), ro, 0.12)
    X.caja((0, -0.16, 0.45), (16, 0.12, 0.10), ne, 0.03)
    X.caja((0, 0.05, 5.10), (16, 0.5, 0.65), ro, 0.12)
    X.caja((0, -0.14, 4.70), (16, 0.12, 0.12), ne, 0.03)
    X.caja((-3.05, 0.03, 2.7), (0.62, 0.3, 4.2), ne, 0.05)
    X.caja((3.35, 0.03, 2.7), (0.62, 0.3, 4.2), ne, 0.05, inclina=0)
    X.plano((0.15, 0.02, 2.65), (7.4, 0, 0), (0, 0, 4.4), mat_vidrio("vid", 0.09), "vidrio")
    X.caja((-0.9, -0.24, -0.35), (1.3, 0.12, 0.24), e.mat("manija", (0.62, 0.64, 0.66), 0.2, Metallic=1.0), 0.05)
    cu = X._tela("butaca", (0.16, 0.12, 0.10))
    X.almohadon((0.2, 2.3, -0.35), (7.0, 3.6, 1.5), cu)
    X.almohadon((-2.0, 2.6, 1.7), (1.1, 3.0, 3.6), cu, (0, -10, 0))
    X.almohadon((-2.25, 2.6, 3.75), (0.7, 1.5, 0.9), cu, (0, -10, 0))
    X.plano((0, 14, 5), (50, 0, 0), (0, 0, 26), e.mat_luz("afuera_a", (1.0, 0.36, 0.08), 0.85), "afuera")
    X.bola((1.7, 13.5, 6.2), 1.7, e.mat_luz("sol_a", (1.0, 0.85, 0.50), 8))
    si = e.mat("edif", (0.10, 0.030, 0.018), 0.9, Emission_Color=(0.45, 0.10, 0.03, 1), Emission_Strength=0.35)
    r = np.random.default_rng(4)
    for k in range(11):
        X.caja((-8 + 1.6 * k, 12.5 + 0.1 * (k % 3), 0), (1.45, 0.4, r.uniform(4.5, 9.0)), si)
    for x in (-2.9, 3.2):
        X.caja((x, 4.9, 2.9), (0.55, 0.3, 5.2), ne, 0.05)
    X.caja((0, 4.9, 5.15), (16, 0.4, 1.0), ne, 0.04)
    X.caja((0, 4.9, 0.6), (16, 0.35, 1.5), e.mat("int", (0.07, 0.05, 0.045), 0.7), 0.05)
    e.luz_area((3.5, -8.5, 8.5), (0.2, 0.8, 1.4), 1.6, 1900, (1.0, 0.76, 0.46), visible=False)
    e.luz_area((-2.0, 0.6, 4.6), (0.3, 1.4, 1.2), 1.2, 60, (1.0, 0.60, 0.35), visible=False)
