"""Felinos 3D con esqueleto: el mismo gato de `gato3d.py` / `michi3d.py`, pero con familia (razas, crías, león, tigre), cara
de malo, y un cuerpo que camina, se agacha, mira, respira y mueve la cola.

Cada pose de reposo es una lista de volúmenes; cada volumen cuelga de un hueso. La malla y las raíces del pelo guardan cuánto
pesa cada hueso (por cercanía) y siguen al esqueleto (`postura`). 1 unidad = 10 cm, mira a +x, piso z = 0.

  F = Felino("parado", INVASOR, forma=F_INVASOR, dens=0.6, pos=(0, 0, 0), giro=180)
  F.marcha(fase=0.3, agache=0.3, cabeza=...); F.cara(enojo=1, abre=0.5, pupila=0.1); F.mirar_a((3, 0, 1))
"""
import numpy as np, bpy
from mathutils import Matrix
import gato3d as g, estudio as e, michi3d
from gato3d import A, suave

rad = np.radians


# ---------- pelajes ----------
def pelaje(base, raya, claro, patron=None, **k):
    p = g.Pelaje(base, raya, claro, **k)
    p.patron = patron
    return p


def manchas(blanco, a, b, esc=1.15, corte=(0.10, 0.55), semilla=3.0):
    """Calicó: blanco con manchas de dos colores."""
    ca, cb, cw = A(*a), A(*b), A(*blanco)

    def f(P, zona):
        cab = zona == "cabeza"
        q = P + semilla * A(1.0, 0.0, 0.6)
        y = P[:, 1]
        if cab:  # antifaz: naranja de un lado, negro del otro, con borde irregular y la línea blanca de la nariz
            n1 = 0.55 * g.ruido3(q, 2.2) + 1.5 * (y - 0.10)
            n2 = 0.55 * g.ruido3(q + 5.1, 2.2) + 1.5 * (-y - 0.14)
            alto = suave(P[:, 2] - 0.35 * np.clip(P[:, 0], 0, 1), -0.30, -0.12)
        else:
            n1 = g.ruido3(q, esc) + 0.12
            n2 = g.ruido3(q + 7.3, esc * 0.9) - 0.12
            alto = suave(P[:, 2], 0.40, 0.75)
        m1 = (suave(n1, corte[0], corte[0] + 0.12) * alto)[:, None]
        m2 = (suave(n2, corte[1] * 0.4, corte[1] * 0.4 + 0.12) * alto)[:, None]
        c = cw * (1 - m1) + ca * m1
        return c * (1 - m2) + cb * m2

    return f


INVASOR = pelaje((0.135, 0.150, 0.180), (0.014, 0.016, 0.022), (0.40, 0.42, 0.46), claro_cara=0.75, raya_fuerza=1.2, nariz=(0.20, 0.085, 0.08), iris=(0.95, 0.52, 0.03))
MAMA = pelaje((0.90, 0.86, 0.80), (0.60, 0.50, 0.40), (0.96, 0.93, 0.88), patron=manchas((0.92, 0.88, 0.82), (0.74, 0.27, 0.055), (0.030, 0.024, 0.022)), raya_fuerza=0.0, iris=(0.30, 0.52, 0.16))
NEGRO = pelaje((0.020, 0.019, 0.022), (0.012, 0.012, 0.014), (0.035, 0.033, 0.036), claro_cara=0.6, raya_fuerza=0.0, nariz=(0.05, 0.035, 0.035), iris=(0.80, 0.55, 0.05))
CREMA = pelaje((0.78, 0.55, 0.32), (0.52, 0.30, 0.13), (0.96, 0.90, 0.80), iris=(0.25, 0.45, 0.60))
GRIS = pelaje((0.34, 0.33, 0.32), (0.055, 0.050, 0.048), (0.86, 0.84, 0.80), iris=(0.40, 0.55, 0.15))
NARANJA = g.MICHI_3D
BLANCO = pelaje((0.90, 0.88, 0.85), (0.8, 0.8, 0.8), (0.95, 0.93, 0.90), raya_fuerza=0.0, iris=(0.20, 0.45, 0.70))
LEON = pelaje((0.62, 0.345, 0.125), (0.42, 0.21, 0.07), (0.90, 0.78, 0.58), raya_fuerza=0.10, nariz=(0.13, 0.06, 0.05), iris=(0.72, 0.40, 0.06))
TIGRE = g.TIGRE_3D
OSO = pelaje((0.150, 0.070, 0.030), (0.10, 0.045, 0.02), (0.42, 0.26, 0.14), raya_fuerza=0.0, claro_cara=0.8, nariz=(0.02, 0.016, 0.015), iris=(0.16, 0.075, 0.025))

# ---------- formas de cabeza ----------
F_ADULTO = {}
F_INVASOR = dict(cachete=1.10, ceno=1.0, colmillo=1.45, oreja=dict(abre=12, atras=6, giro=16, mella=1, alto=0.82, ancho=0.46))
F_MAMA = dict(cachete=0.92, oreja=dict(alto=0.90))
F_CRIA = dict(cachete=0.93, ojo_r=0.352, oreja=dict(alto=0.66, ancho=0.40, abre=8))
F_LEON = dict(cachete=1.05, ceno=0.75, ojo_r=0.255, hocico=0.26, colmillo=1.5, oreja=dict(alto=0.50, ancho=0.36, punta=0.42, abre=14, base=(0.0, 0.60, 0.60)))
F_LEONA = dict(cachete=1.0, ceno=0.5, ojo_r=0.262, hocico=0.24, oreja=dict(alto=0.52, ancho=0.37, punta=0.42, abre=12, base=(0.0, 0.60, 0.60)))
F_CACHORRO_LEON = dict(cachete=0.95, ojo_r=0.330, oreja=dict(alto=0.48, ancho=0.38, punta=0.42, abre=16, base=(0.0, 0.62, 0.55)))
F_OSO = dict(cachete=1.02, ceno=0.12, ojo_r=0.250, hocico=0.42, colmillo=0.4, oreja=dict(alto=0.40, ancho=0.34, punta=0.36, abre=20, base=(-0.12, 0.62, 0.58)))
F_TIGRE = dict(cachete=1.10, ceno=0.7, ojo_r=0.262, hocico=0.22, colmillo=1.4, oreja=dict(alto=0.50, ancho=0.36, punta=0.42, abre=14, base=(0.0, 0.60, 0.60)))


# ---------- poses de reposo: volúmenes con hueso ----------
class PoseH(g.Pose):
    """`vol`: (hueso, tipo, datos, flujo, largo, unión). `huesos`: nombre → (a, b) en reposo."""

    def __init__(self, cab, cabeceo, vol, cola, huesos, r_cab=0.48, giro=0.0, ladeo=0.0, cola_r=0.135):
        super().__init__(cab, cabeceo, [v[1:] for v in vol], cola, giro=giro, r_cab=r_cab, ladeo=ladeo)
        self.de = [v[0] for v in vol]
        self.huesos = {k: (A(*a), A(*b)) for k, (a, b) in huesos.items()}
        for i in range(len(cola) - 1):
            self.huesos[f"cola{i}"] = (cola[i], cola[i + 1])


LADOS = (("I", 1), ("D", -1))


def _par(v):
    out = []
    for n, s in LADOS:
        for h, tipo, dat, fl, L, k in v:
            if tipo == "e":
                c, r = dat[0], dat[1]
                dat2 = ((c[0], s * c[1], c[2]), r, *dat[2:])
            else:
                a, b, ra, rb = dat
                dat2 = ((a[0], s * a[1], a[2]), (b[0], s * b[1], b[2]), ra, rb)
            out.append((h + n, tipo, dat2, (fl[0], s * fl[1], fl[2]), L, k))
    return out


def _dedos(h, x, y, z, r=0.062, abre=0.075):
    return [(h, "e", ((x, y + d * abre, z - 0.012 * abs(d)), (r * 1.25, r * 0.92, r)), (1, 0, -0.25), 0.035, 0.035) for d in (-1.4, -0.48, 0.48, 1.4)]


# articulaciones de la pose parada (x adelante, y izquierda = +)
J = dict(
    pel=(-2.90, 0, 1.45), lum=(-2.15, 0, 1.47), pec=(-1.42, 0, 1.43), nuca=(-1.02, 0, 1.70), cab=(-0.60, 0, 2.08),
    esc=(-1.42, 0.25, 1.80), hom=(-1.18, 0.27, 1.22), cod=(-1.46, 0.29, 0.86), mun=(-1.26, 0.27, 0.27), man=(-1.06, 0.27, 0.105),
    cad=(-2.92, 0.25, 1.42), rod=(-2.62, 0.33, 0.93), tob=(-3.12, 0.28, 0.47), met=(-2.98, 0.28, 0.125), pie=(-2.78, 0.28, 0.105),
)
HUESOS_PAR = [("esc", "esc", "hom"), ("bra", "hom", "cod"), ("ant", "cod", "mun"), ("man", "mun", "man"), ("mus", "cad", "rod"), ("pan", "rod", "tob"), ("met", "tob", "met"), ("pie", "met", "pie")]
HUESOS_EJE = [("grupa", "pel", "lum"), ("lomo", "lum", "pec"), ("pecho", "pec", "nuca"), ("cuello", "nuca", "cab")]


def _huesos_de(j):
    h = {n: (A(*j[a]), A(*j[b])) for n, a, b in HUESOS_EJE}
    for n, s in LADOS:
        for hn, a, b in HUESOS_PAR:
            pa, pb = (j.get(a + n), j.get(b + n))
            pa = A(*j[a]) * A(1, s, 1) if pa is None else A(*pa)
            pb = A(*j[b]) * A(1, s, 1) if pb is None else A(*pb)
            h[hn + n] = (pa, pb)
    return h


def cola_curva(base, n=12, largo=2.0, ang=-150.0, curva=70.0, onda=0.0, lado=0.0):
    """Cola desde `base`: `ang` = dirección inicial en el plano (180 = hacia atrás, >180 baja), `curva` = cuánto gira hasta la punta."""
    P = [A(*base)]
    for i in range(n):
        u = (i + 0.5) / n
        a = rad(ang + curva * u**1.5)
        la = rad(lado * u + onda * np.sin(u * 4.2))
        P.append(P[-1] + largo / n * A(np.cos(a) * np.cos(la), np.sin(la), np.sin(a)))
    return np.array(P)


def pose_parado(largo=1.0, grueso=1.0, pelo=1.0, r_cab=0.48, cola_largo=2.0):
    ATR, ABJ = (-1, 0, -0.35), (-0.25, 0, -1)
    G = grueso
    vol = [
        ("cuello", "c", ((-0.70, 0, 1.98), (-1.12, 0, 1.58), 0.36 * G, 0.43 * G), ATR, 0.17, 0.10),
        ("pecho", "e", ((-1.36, 0, 1.36), (0.55, 0.42 * G, 0.55)), ATR, 0.18, 0.22),
        ("lomo", "e", ((-2.08, 0, 1.40), (0.92, 0.43 * G, 0.46 * G)), ATR, 0.17, 0.28),
        ("grupa", "e", ((-2.82, 0, 1.42), (0.56, 0.41 * G, 0.48)), ATR, 0.17, 0.28),
        *_par([
            ("esc", "e", ((-1.32, 0.27, 1.45), (0.28, 0.16, 0.44)), ATR, 0.15, 0.18),
            ("bra", "c", ((-1.20, 0.27, 1.20), (-1.44, 0.29, 0.88), 0.21, 0.165), ABJ, 0.12, 0.14),
            ("ant", "c", ((-1.44, 0.29, 0.86), (-1.26, 0.27, 0.27), 0.158, 0.118), ABJ, 0.09, 0.08),
            ("man", "c", ((-1.25, 0.27, 0.20), (-1.12, 0.27, 0.115), 0.122, 0.118), (1, 0, -0.3), 0.055, 0.06),
            *_dedos("man", -1.02, 0.27, 0.088),
            ("mus", "e", ((-2.80, 0.28, 1.14), (0.44, 0.22, 0.52), g.rot_y(-24)), ATR, 0.16, 0.18),
            ("pan", "c", ((-2.66, 0.32, 0.92), (-3.08, 0.285, 0.50), 0.185, 0.098), ABJ, 0.10, 0.10),
            ("met", "c", ((-3.10, 0.28, 0.46), (-2.99, 0.28, 0.15), 0.094, 0.098), ABJ, 0.07, 0.06),
            ("pie", "c", ((-2.98, 0.28, 0.125), (-2.86, 0.28, 0.11), 0.108, 0.112), (1, 0, -0.3), 0.055, 0.05),
            *_dedos("pie", -2.76, 0.28, 0.085),
        ]),
    ]
    vol = [(h, t, d, f, L * pelo, k) for h, t, d, f, L, k in vol]
    cola = cola_curva((-3.28, 0, 1.60), ang=-155, curva=60, largo=cola_largo)
    P = PoseH(J["cab"], 6, vol, cola, _huesos_de(J), r_cab=r_cab)
    P.nombre, P.cola_largo = "parado", cola_largo
    return P


def pose_echado(cria=False, cabeza=(-0.78, 0, 1.36), cabeceo=6, r_cab=0.48, lado=1, largo=1.0, grueso=1.0, cola_a="delante", pelo=1.0):
    """Echado sobre la panza («esfinge» con la cadera volcada a un costado). `cria` = más corto y redondo."""
    k0 = 0.70 if cria else 1.0
    X = lambda x: -1.05 + (x + 1.05) * k0
    G = grueso * (0.92 if cria else 1.0)
    ATR, ABJ = (-1, 0, -0.35), (-0.3, 0, -1)
    cx, cz = cabeza[0], cabeza[2]
    vol = [
        ("cuello", "c", ((cx - 0.12, cabeza[1], cz - 0.16), (X(-1.30), 0, 0.80), 0.35 * G, 0.44 * G), ATR, 0.17, 0.12),
        ("cuerpo", "e", ((X(-1.36), 0, 0.64), (0.54, 0.46 * G, 0.56)), ATR, 0.18, 0.25),
        ("cuerpo", "e", ((X(-2.05), 0, 0.58), (0.92 * k0, 0.52 * G, 0.52 * G)), ATR, 0.17, 0.30),
        ("cuerpo", "e", ((X(-2.80), 0.04 * lado, 0.55), (0.60 * k0**0.5, 0.56 * G, 0.53)), ATR, 0.17, 0.30),
        ("cuerpo", "e", ((X(-2.66), 0.42 * lado, 0.46), (0.54 * k0**0.5, 0.24, 0.44)), ATR, 0.16, 0.16),
        ("cuerpo", "e", ((X(-2.66), -0.42 * lado, 0.40), (0.50 * k0**0.5, 0.22, 0.38)), ATR, 0.16, 0.16),
        ("cuerpo", "c", ((X(-2.45), 0.60 * lado, 0.125), (X(-2.02), 0.62 * lado, 0.11), 0.115, 0.120), (1, 0, -0.2), 0.06, 0.06),
        *[(h, t, d, f, L, k) for s in (1, -1) for h, t, d, f, L, k in (
            ("cuerpo", "c", ((X(-1.28), s * 0.33, 0.46), (-0.98, s * 0.30, 0.13), 0.20, 0.13), ABJ, 0.11, 0.12),
            ("cuerpo", "c", ((-0.98, s * 0.30, 0.125), (-0.62, s * 0.26, 0.11), 0.125, 0.118), (1, 0, -0.2), 0.06, 0.06),
            *_dedos("cuerpo", -0.53, s * 0.26, 0.088),
        )],
    ]
    vol = [(h, t, d, f, L * pelo, k) for h, t, d, f, L, k in vol]
    t = np.linspace(0, 1, 13)
    xb = X(-3.22)
    if cola_a == "delante":  # la cola rodea la cadera y termina al costado
        cola = np.stack([xb - 0.28 * np.sin(t * 2.4) + 1.55 * k0 * t**1.7, lado * (0.10 + 0.86 * np.sin(np.clip(t * 1.15, 0, 1) * 1.75)), 0.34 * (1 - t) ** 2 + 0.125], 1)
    else:
        cola = np.stack([xb - 1.7 * k0 * t, lado * 0.35 * np.sin(t * 3), 0.34 * (1 - t) ** 2 + 0.125], 1)
    P = PoseH(cabeza, cabeceo, vol, cola, {"cuerpo": ((X(-2.9), 0, 0.6), (X(-1.3), 0, 0.6)), "cuello": ((X(-1.25), 0, 0.85), cabeza)}, r_cab=r_cab)
    P.nombre = "echado"
    return P


def pose_sentado(cria=False, cabeceo=4, r_cab=0.48):
    p = g.pose_sentado(0, cabeceo, 0)
    vol = [("cuello" if i == 0 else "cuerpo", *v) for i, v in enumerate(p.cuerpo)]
    for s in (1, -1):
        vol += _dedos("cuerpo", -0.63, s * 0.21, 0.088) + _dedos("cuerpo", -0.84, s * 0.55, 0.085)
    P = PoseH(p.cab, cabeceo, vol, p.cola, {"cuerpo": ((-1.7, 0, 0.5), (-1.1, 0, 1.2)), "cuello": ((-1.05, 0, 1.25), p.cab)}, r_cab=r_cab)
    P.nombre = "sentado"
    return P


def pose_ovillo(lado=1, r_cab=0.52):
    """Cría dormida: bolita echada con la cabeza apoyada en el piso, sobre las manos."""
    P = pose_echado(cria=True, cabeza=(-0.62, 0.10 * lado, 0.50), cabeceo=16, r_cab=r_cab, lado=lado)
    P.nombre = "ovillo"
    return P


POSES = {"parado": pose_parado, "echado": pose_echado, "sentado": pose_sentado, "ovillo": pose_ovillo}


# ---------- matemática de huesos ----------
def _marco(d, lat=A(0, 1, 0)):
    d = d / (np.linalg.norm(d) + 1e-9)
    l = lat - d * (lat @ d)
    l /= np.linalg.norm(l) + 1e-9
    return np.stack([d, l, np.cross(d, l)], 1)


def ik2(a, c, l1, l2, signo, lat=A(0, 1, 0)):
    """Codo/rodilla entre `a` y `c`. signo +1 = se dobla hacia adelante."""
    v = c - a
    d = np.linalg.norm(v)
    d2 = np.clip(d, abs(l1 - l2) + 1e-3, l1 + l2 - 1e-3)
    u = v / d
    h = (l1 * l1 - l2 * l2 + d2 * d2) / (2 * d2)
    n = np.cross(u, lat)
    n /= np.linalg.norm(n)
    if n[0] * signo < 0:
        n = -n
    return a + u * h + n * np.sqrt(max(l1 * l1 - h * h, 0)), a + u * d2


class Felino(michi3d.Gato3D):
    def __init__(self, pose="parado", pel=INVASOR, forma=None, dens=0.6, detalle=1.0, pos=(0, 0, 0), giro=0.0, escala=1.0, collar=None, melena=None, sigma=None):
        self.forma = forma or {}
        g.activar(self.forma)
        self.raiz = e.colgar(bpy.data.objects.new("raiz", None))
        self.Mr = np.eye(4)
        P = POSES[pose]() if isinstance(pose, str) else pose
        self.sigma, self.dens = sigma or (0.055 if P.nombre == "parado" else 0.13), dens
        self.boca_ang = 0
        super().__init__(P, pel, densidad=dens, detalle=detalle, cuerpo=True, collar=collar)
        for o in (self.cab, self.ob_cuerpo, self.ob_pelo):
            o.parent = self.raiz
        if collar:
            for o in bpy.context.scene.objects:
                if o.name.startswith(("collar", "chapita")) and o.parent is None:
                    o.parent = self.raiz
        self._hocico(self.forma.get("hocico", 0))
        if melena is not None:
            self._melena(**melena)
        self.poner(pos, giro, escala)
        self.j = None

    def collar_a_cabeza(self):
        """El collar y la chapita siguen a la cabeza (para gatos que caminan o bajan el cuello)."""
        inv = Matrix(self.Ml.tolist()).inverted()
        for o in bpy.context.scene.objects:
            if o.name.startswith(("collar", "chapita")) and o.parent == self.raiz:
                o.parent, o.matrix_parent_inverse = self.cab, inv

    # ---- ubicación ----
    def poner(self, pos=(0, 0, 0), giro=0.0, escala=1.0):
        M = np.eye(4)
        M[:3, :3] = g.rot_z(giro) * escala
        M[:3, 3] = pos
        self.Mr = M
        self.raiz.matrix_world = Matrix(M.tolist())
        self._cab()

    def mover(self, dpos=(0, 0, 0), dcab=0.0, giro=0.0, ladeo=0.0):
        """Cabeza relativa a la pose de reposo."""
        self.cabeza(self.pose.cab + A(*dpos), self.cabeceo0() + dcab, giro, ladeo)

    def cabeceo0(self):
        return np.degrees(np.arctan2(self.pose.R[0, 2], self.pose.R[0, 0]))

    def cabeza(self, pos, cabeceo=0.0, giro=0.0, ladeo=0.0):
        R = g.rot_z(giro) @ g.rot_y(cabeceo) @ g.rot_x(ladeo)
        M = np.eye(4)
        M[:3, :3] = R * self.pose.r_cab
        M[:3, 3] = pos
        self.Ml = M
        self.pos_cab = A(*pos)
        self._cab()

    def _cab(self):
        if hasattr(self, "Ml"):
            self.cab.matrix_basis = Matrix(self.Ml.tolist())
            self.M = self.Mr @ self.Ml

    def mundo(self, p):
        return self.Mr[:3, :3] @ A(*p) + self.Mr[:3, 3]

    def mirar_a(self, punto, fuerza=0.55):
        g.activar(self.forma)
        esc = np.linalg.norm(self.M[:3, 0])
        M = self.M.copy()
        self.M = M.copy()
        self.M[:3, :3] = M[:3, :3] / esc * 1.0
        # `mirar_a` usa M para rotar y ubicar: se le pasa rotación pura y centros ya en el mundo
        self.mirar = {}
        for L in (1, -1):
            cen = M[:3, :3] @ (g.OJO_C * A(1, L, 1)) + M[:3, 3]
            d = self.eje_ojo[L].T @ (self.M[:3, :3].T @ (A(*punto) - cen))
            d = d / np.linalg.norm(d)
            self.mirar[L] = (np.clip(d[0] * fuerza, -0.62, 0.62), np.clip(d[1] * fuerza, -0.5, 0.5))
        self.M = M

    # ---- cara ----
    def cara(self, abre=0.6, pupila=0.5, enojo=0.0, sonrisa=0.0, boca=0.0, brillo=0.0, pena=0.0):
        g.activar(self.forma)
        self.parpados(abre, sonrisa, enojo, pena)
        self.pupila(pupila)
        self.boca(boca)
        self.brillo_ojos(brillo)

    def brillo_ojos(self, k):
        b = self.m_ojo.node_tree.nodes["Principled BSDF"]
        if not b.inputs["Emission Color"].is_linked:
            at = next(n for n in self.m_ojo.node_tree.nodes if n.type == "ATTRIBUTE")
            self.m_ojo.node_tree.links.new(at.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = k

    def _hocico(self, h):
        """Hocico más largo: corre hacia adelante todo lo que está delante de los ojos (malla, pelo, nariz, bigotes, dientes)."""
        if not h:
            return

        def corre(P):
            x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]
            k = suave(x, 0.66, 1.08) * np.maximum(1 - suave(y, 0.14, 0.32), suave(-z, 0.04, 0.24))
            P = P.copy()
            P[:, 0] += h * k
            P[:, 1] *= 1 + 0.22 * k * (h > 0.1)
            return P

        for o in [*self.cab.children, *self.man.children]:
            if o.name.startswith(("ojo", "parpado", "pelo_parpado", "oreja", "pelo_oreja", "mechon")) or o.data is None:
                continue
            if o.type == "MESH":
                v = np.empty(len(o.data.vertices) * 3, np.float32)
                o.data.vertices.foreach_get("co", v)
                o.data.vertices.foreach_set("co", corre(v.reshape(-1, 3)).astype(np.float32).ravel())
                o.data.update()
            else:
                a = o.data.attributes["position"].data
                v = np.empty(len(a) * 3, np.float32)
                a.foreach_get("vector", v)
                a.foreach_set("vector", corre(v.reshape(-1, 3)).astype(np.float32).ravel())

    # ---- cuerpo con huesos ----
    def _cuerpo(self, dens, det):
        pose, pel, r = self.pose, self.pel, self.r
        f = lambda p: g.sdf_cuerpo(p, pose)
        lo, hi = pose.cola.min(0), pose.cola.max(0)
        for t, d, *_ in pose.cuerpo:
            c = A(*d[0])
            m = max(d[1]) if t == "e" else max(d[2], d[3])
            lo, hi = np.minimum(lo, c - m), np.maximum(hi, c + m)
            if t == "c":
                lo, hi = np.minimum(lo, A(*d[1]) - m), np.maximum(hi, A(*d[1]) + m)
        v, c, n = g.malla(f, lo - 0.2, hi + 0.2, 0.040 / det)
        v[:, 2] = np.maximum(v[:, 2], 0.0)
        self.ob_cuerpo = e.malla_ob("cuerpo", v, c, self.m_piel, g.color_cuerpo(v, pose, pel) * 0.55)
        cu = pose.cab
        P, N = g.sembrar(v, c, n, int(400000 * dens), lambda p: np.where(p[:, 2] < 0.03, 0, 1) * np.where(np.linalg.norm(p - cu, axis=1) < pose.r_cab * 0.80, 0.08, 1), r)
        D, L = g.flujo_cuerpo(P, pose)
        H = g.hebras(P, N, D, L, 5, parado=0.42, caida=0.22, desorden=0.16, r=r)
        H[..., 2] = np.maximum(H[..., 2], 0.004)
        col = g.color_cuerpo(P, pose, pel) * r.uniform(0.78, 1.16, (len(P), 1))
        ancho = 0.0029 * r.uniform(0.7, 1.3, len(P)) * min(2.2, (1 / max(dens, 0.05)) ** 0.5)
        self.ob_pelo = e.pelo_ob("pelo_cuerpo", H, col, ancho, self.m_pelo)
        self.v0, self.H0, self.N0 = v, H, N
        self.nombres = list(pose.huesos)
        self.Wv, self.Wh = self._pesos(v), self._pesos(P)

    def _pesos(self, P):
        pose = self.pose
        W = np.zeros((len(P), len(self.nombres)), np.float32)
        ix = {n: i for i, n in enumerate(self.nombres)}
        for h, (t, d, *_) in zip(pose.de, pose.cuerpo):
            dist = g.elip(P, *d) if t == "e" else g.caps(P, *d)
            W[:, ix[h]] = np.maximum(W[:, ix[h]], np.exp(-np.clip(dist + 0.02, 0, 3) / self.sigma))
        for i in range(len(pose.cola) - 1):
            dist = g.caps(P, pose.cola[i], pose.cola[i + 1], 0.13, 0.13)
            W[:, ix[f"cola{i}"]] = np.exp(-np.clip(dist + 0.02, 0, 3) / (self.sigma * 0.7))
        return W / (W.sum(1, keepdims=True) + 1e-9)

    def aplicar(self, huesos, respira=0.0):
        """Lleva cada hueso de su lugar de reposo a (a, b) y arrastra malla y pelo."""
        T = np.zeros((len(self.nombres), 3, 4), np.float64)
        for i, n in enumerate(self.nombres):
            a0, b0 = self.pose.huesos[n]
            a, b = huesos.get(n, (a0, b0))[:2]
            a, b = A(*a), A(*b)
            F0, F1 = _marco(b0 - a0), _marco(b - a)
            s = np.linalg.norm(b - a) / np.linalg.norm(b0 - a0)
            R = F1 @ np.diag([s, 1, 1]) @ F0.T
            T[i, :, :3], T[i, :, 3] = R, a - R @ a0
        for W, P, ob, pelo in ((self.Wv, self.v0, self.ob_cuerpo, False), (self.Wh, self.H0, self.ob_pelo, True)):
            Mb = (W @ T.reshape(len(T), 12)).reshape(-1, 3, 4)
            if pelo:
                Q = np.einsum("nij,nkj->nki", Mb[:, :, :3], P) + Mb[:, None, :, 3]
                if respira:
                    Q = Q + (self.N0 * self._pecho(self.H0[:, 0])[:, None] * respira)[:, None]
                Q[..., 2] = np.maximum(Q[..., 2], 0.004)
                ob.data.attributes["position"].data.foreach_set("vector", Q.astype(np.float32).ravel())
                ob.data.update_tag()
            else:
                Q = np.einsum("nij,nj->ni", Mb[:, :, :3], P) + Mb[:, :, 3]
                ob.data.vertices.foreach_set("co", Q.astype(np.float32).ravel())
                ob.data.update()

    def _pecho(self, P):
        x = P[:, 0]
        return suave(x, -3.2, -2.3) * suave(-x, 0.9, 1.5) * suave(P[:, 2], 0.2, 0.5)

    def quieto(self, cab=None, cabeceo=None, giro=0.0, ladeo=0.0, respira=0.0, cola=None):
        """Poses echado / sentado / ovillo: mueve la cabeza (el cuello la sigue), respira y mueve la cola."""
        p = self.pose
        pos = p.cab if cab is None else A(*cab)
        self.cabeza(pos, self.cabeceo0() if cabeceo is None else cabeceo, giro, ladeo)
        h = {"cuello": (p.huesos["cuello"][0], pos)}
        if cola is not None:
            for i in range(12):
                h[f"cola{i}"] = (cola[i], cola[i + 1])
        self.aplicar(h, respira)

    # ---- marcha ----
    def marcha(self, fase=0.0, paso=1.15, agache=0.0, cab=(0, 0, 0), cabeceo=6.0, giro=0.0, ladeo=0.0, cola=None, alza=0.26, quieto=0.0, manos=None):
        """Caminata de cuatro tiempos. `fase` en ciclos; por ciclo el cuerpo avanza `paso / 0.64` (ver `avance_ciclo`).
        `agache` 0..1 = acecho (cuerpo bajo). `quieto` 0..1 = patas a su lugar (se detiene)."""
        duty = 0.64
        j = {k: A(*v) for k, v in J.items()}
        baja = A(0, 0, -0.42 * agache)
        w = 2 * np.pi * fase
        k = 1 - quieto
        bal = A(0, 0.028 * np.sin(w) * k, 0.026 * np.cos(2 * w) * k)
        for n in ("pel", "lum", "pec", "nuca"):
            j[n] = j[n] + baja + bal * (1 if n != "pel" else -0.8)
        j["lum"] = j["lum"] + A(0, 0.03 * np.sin(w + 0.6) * k, 0.02 * np.sin(2 * w) * k - 0.02 * agache)
        j["nuca"] = j["nuca"] + A(0.05, 0, -0.16) * agache
        base = A(-0.60, 0, 2.08) * (1 - agache) + A(-0.34, 0, 1.32) * agache
        j["cab"] = base + A(*cab) + A(0, 0, 0.016 * np.cos(2 * w - 0.9) * k)
        for n, s in LADOS:
            for del_, f0 in ((False, 0.0 if s > 0 else 0.5), (True, 0.25 if s > 0 else 0.75)):
                u = (fase + 1 - f0) % 1.0
                if u < duty:  # apoyo
                    x, z, vuelo = paso * (0.5 - u / duty), 0.0, 0.0
                else:
                    v = (u - duty) / (1 - duty)
                    sv = v * v * (3 - 2 * v)
                    x, z, vuelo = paso * (sv - 0.5), alza * np.sin(np.pi * v) ** 1.2, np.sin(np.pi * v)
                x, z, vuelo = x * k, z * k, vuelo * k
                L = A(1, s, 1)
                if del_:
                    apoyo = np.cos(np.pi * (x / paso)) if paso else 1
                    esc = A(*J["esc"]) * L + baja + bal + A(0.10 * x, 0, (0.10 * agache + 0.03) * (1 if vuelo == 0 else 0.2) * apoyo + 0.10 * agache)
                    hom = A(*J["hom"]) * L + baja + bal + A(0.16 * x, 0, 0)
                    man = A(*J["man"]) * L + A(x + 0.10 * agache, -s * 0.05, z)
                    if manos and n in manos:
                        man = man + A(*manos[n])
                    flex = rad(62 * vuelo)
                    d0 = A(*J["mun"]) - A(*J["man"])
                    mun = man + g.rot_y(-np.degrees(flex) * 0.0) @ (g.rot_y(np.degrees(flex)) @ (d0 * L)) * 1.0
                    mun = man + g.rot_y(18 * x / paso * k) @ (d0 * L) + A(-0.05, 0, 0.05) * vuelo
                    l1 = np.linalg.norm(A(*J["hom"]) - A(*J["cod"]))
                    l2 = np.linalg.norm(A(*J["cod"]) - A(*J["mun"]))
                    cod, mun = ik2(hom, mun, l1, l2, -1)
                    if vuelo > 0:  # la mano cuelga al avanzar
                        man = mun + g.rot_y(55 * vuelo) @ (-d0 * L)
                    j.update({"esc" + n: esc, "hom" + n: hom, "cod" + n: cod, "mun" + n: mun, "man" + n: man})
                else:
                    cad = A(*J["cad"]) * L + baja + bal * -0.8 + A(0.10 * x, 0, 0)
                    met = A(*J["met"]) * L + A(x + 0.05 * agache, -s * 0.05, z)
                    d0 = (A(*J["tob"]) - A(*J["met"])) * L
                    giro_t = -26 * x / paso * k + 14 * vuelo + 10 * agache  # talón: se levanta al empujar
                    if x < 0 and vuelo == 0:
                        giro_t = 30 * (-x / paso) * k * 1.4 + 10 * agache
                    tob = met + g.rot_y(giro_t) @ d0
                    l1 = np.linalg.norm(A(*J["cad"]) - A(*J["rod"]))
                    l2 = np.linalg.norm(A(*J["rod"]) - A(*J["tob"]))
                    rod, tob = ik2(cad, tob, l1, l2, 1)
                    pie = met + g.rot_y(38 * vuelo) @ ((A(*J["pie"]) - A(*J["met"])) * L)
                    j.update({"cad" + n: cad, "rod" + n: rod, "tob" + n: tob, "met" + n: met, "pie" + n: pie})
        h = _huesos_de(j)
        if cola is None:
            cola = cola_curva(j["pel"] + A(-0.38, 0, 0.15), ang=-168 - 14 * agache, curva=52, onda=9 * np.sin(w), lado=6 * np.sin(w - 0.8), largo=getattr(self.pose, "cola_largo", 2.0))
        for i in range(12):
            h[f"cola{i}"] = (cola[i], cola[i + 1])
        self.j = j
        self.cabeza(j["cab"], cabeceo, giro, ladeo)
        self.aplicar(h)

    # ---- melena ----
    def _melena(self, n=26000, largo=0.95, raiz=(0.30, 0.13, 0.04), punta=(0.09, 0.035, 0.015), claro=(0.62, 0.33, 0.10)):
        """Melena de león: mechones largos alrededor de la cara y sobre el cuello y el pecho (cuelga de la cabeza y del cuerpo)."""
        r = self.r
        v, c, nn = g.malla(g.sdf_cabeza, (-1.15, -1.35, -0.95), (1.5, 1.35, 1.1), 0.05)

        def peso(p):
            x, y, z = p[:, 0], np.abs(p[:, 1]), p[:, 2]
            cara = suave(-x + 0.30 * (z > 0.4), -0.22, 0.02)
            return cara * (0.25 + suave(-x, -0.1, 0.5))

        P, N = g.sembrar(v, c, nn, int(n * self.dens / 0.6), peso, r)
        D = N * 0.7 + A(-0.62, 0, -0.12)
        L = largo * (0.62 + 0.30 * suave(-P[:, 0], -0.2, 0.6) + 0.25 * suave(-P[:, 2], 0.0, 0.7)) / self.pose.r_cab * 0.62
        self.mel_k = r.uniform(0, 1, len(P))
        H = g.hebras(P, N, D, L, 9, parado=1.35, caida=0.55, desorden=0.24, r=r)
        t = r.uniform(0, 1, (len(P), 1))
        fr = suave(P[:, 0], -0.15, 0.25)[:, None]
        col = (A(*raiz) * (1 - t) + A(*punta) * t) * (1 - fr * 0.8) + A(*claro) * fr * 0.8
        self.ob_mel = e.pelo_ob("melena", H, col * r.uniform(0.7, 1.25, (len(P), 1)), 0.0085, self.m_pelo, self.cab)
        self.Hmel = H
        # cuello y pecho
        sel = r.permutation(len(self.H0))[: int(n * 1.3 * self.dens / 0.6)]
        P2, N2 = self.H0[sel, 0], self.N0[sel]
        w = suave(P2[:, 0], -1.75, -1.25) * suave(P2[:, 2], 0.75, 1.15)
        ok = r.random(len(sel)) < w
        P2, N2 = P2[ok], N2[ok]
        H2 = g.hebras(P2, N2, N2 * 0.5 + A(-0.55, 0, -0.55), 0.62 * largo, 8, parado=1.0, caida=0.55, desorden=0.24, r=r)
        t = r.uniform(0, 1, (len(P2), 1))
        col2 = A(*raiz) * (1 - t) + A(*punta) * t
        ob = e.pelo_ob("melena_cuello", H2, col2 * r.uniform(0.7, 1.2, (len(P2), 1)), 0.0045, self.m_pelo)
        ob.parent = self.raiz
        self.ob_mel2, self.Hmel2, self.Wmel2 = ob, H2, self._pesos(P2)
        base = self.aplicar

        def aplicar(huesos, respira=0.0):
            base(huesos, respira)
            sv = self.Wv, self.v0, self.ob_cuerpo, self.Wh, self.H0, self.ob_pelo, self.N0
            self.Wh, self.H0, self.ob_pelo, self.N0 = self.Wmel2, self.Hmel2[:, :1] + (self.Hmel2 - self.Hmel2[:, :1]) * getattr(self, "kmel", 1.0), self.ob_mel2, N2
            self.Wv, self.v0 = self.Wv, self.v0
            base(huesos, respira)
            self.Wv, self.v0, self.ob_cuerpo, self.Wh, self.H0, self.ob_pelo, self.N0 = sv

        self.aplicar = aplicar

    def melena_k(self, k):
        """Largo de la melena de 0 (nada) a 1 (completa)."""
        for ob, H in ((self.ob_mel, self.Hmel), (self.ob_mel2, self.Hmel2)):
            Q = H[:, :1] + (H - H[:, :1]) * k
            if ob is self.ob_mel:
                ob.data.attributes["position"].data.foreach_set("vector", Q.astype(np.float32).ravel())
                ob.data.update_tag()
            else:
                self.kmel = k
            ob.hide_render = k < 0.02

    def viento_melena(self, t, fuerza=0.06):
        H = self.Hmel
        u = np.linspace(0, 1, H.shape[1])[None, :, None] ** 1.6
        f = self.mel_k[:, None, None] * 1.6
        d = np.concatenate([-0.8 * np.ones_like(f), 0.7 * np.sin(t * 2.1 + f + H[:, :1, 2:3] * 2), 0.35 * np.sin(t * 2.9 + f * 2)], 2)
        Q = H + d * u * fuerza * (1 + 0.5 * np.sin(t * 1.3 + H[:, :1, 1:2] * 1.5)) / self.pose.r_cab
        self.ob_mel.data.attributes["position"].data.foreach_set("vector", Q.astype(np.float32).ravel())
        self.ob_mel.data.update_tag()


def avance_ciclo(paso=1.15, escala=1.0):
    return paso / 0.64 * escala
PERSA = pelaje((0.86, 0.66, 0.44), (0.74, 0.46, 0.24), (0.97, 0.92, 0.82), raya_fuerza=0.12, claro_cara=0.7, iris=(0.72, 0.34, 0.05))
F_PERSA = dict(cachete=1.16, ojo_r=0.345, hocico=-0.25, oreja=dict(alto=0.66, ancho=0.42, abre=18, base=(0.0, 0.58, 0.55)))
