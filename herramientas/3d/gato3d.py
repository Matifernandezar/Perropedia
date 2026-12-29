"""Gato 3D de Gatopedia (Blender/Cycles por código): cuerpo con campos de distancia (SDF) → malla, pelo hebra por hebra,
ojos, nariz, orejas, bigotes, boca que se abre y lengua que sale. 1 unidad = 10 cm. El gato mira hacia +x, el piso es z = 0.
Uso: ver README.md de esta carpeta (corre con el Python de un venv que tenga `bpy`)."""
import numpy as np
from skimage.measure import marching_cubes

rng = np.random.default_rng(7)
A = lambda *v: np.array(v, dtype=np.float64)


# ---------- campos de distancia ----------
def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def elip(p, c, r, R=None):
    q = p - A(*c)
    if R is not None:
        q = q @ R
    r = A(*r)
    k0 = np.linalg.norm(q / r, axis=-1)
    k1 = np.linalg.norm(q / (r * r), axis=-1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)


def caps(p, a, b, ra, rb):
    a, b = A(*a), A(*b)
    ab = b - a
    t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)


def rot_y(g):  # cabeceo: positivo = mira hacia abajo
    c, s = np.cos(np.radians(g)), np.sin(np.radians(g))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rot_z(g):
    c, s = np.cos(np.radians(g)), np.sin(np.radians(g))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def rot_x(g):
    c, s = np.cos(np.radians(g)), np.sin(np.radians(g))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def suave(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------- ruido suave barato (suma de senos) ----------
_K = rng.normal(size=(10, 3))
_F = rng.uniform(0, 6.28, 10)


def ruido3(p, esc):
    v = np.zeros(p.shape[:-1])
    for k, f in zip(_K, _F):
        v += np.sin(p @ (k * esc) + f)
    return v / 4.0


# ---------- cabeza (coordenadas locales: +x nariz, +z arriba, radio del cráneo = 1) ----------
OJO_C = A(0.60, 0.395, 0.085)
OJO_R = 0.328
# Rasgos que cambian de un felino a otro (ver felinos.py): cada gato activa los suyos antes de armarse o moverse.
FORMA_BASE = dict(cachete=1.0, ceno=0.0, hocico=0.0, hocico_ancho=1.0, colmillo=1.0, oreja={}, ojo_r=0.328, frente=0.0)
FORMA = dict(FORMA_BASE)


def activar(forma):
    global OJO_R
    FORMA.clear()
    FORMA.update({**FORMA_BASE, **(forma or {})})
    OJO_R = FORMA["ojo_r"]


def sdf_cabeza(p):
    q = p.copy()
    q[..., 1] = np.abs(q[..., 1])
    d = elip(q, (-0.02, 0, 0.06), (0.96, 0.96, 0.90))
    F = FORMA
    ca, ce = F["cachete"], F["ceno"]
    d = smin(d, elip(q, (0.10, 0.56 * ca, -0.30), (0.62, 0.47 * ca, 0.48)), 0.24)  # cachete
    d = smin(d, elip(q, (0.74, 0, -0.06), (0.56, 0.30, 0.34), rot_y(14)), 0.20)  # puente de la nariz
    d = smin(d, elip(q, (1.04, 0.165, -0.325), (0.255, 0.215, 0.180)), 0.09)  # almohadilla del bigote
    d = smin(d, elip(q, (0.56, 0.42, 0.37), (0.30, 0.30, 0.15)), 0.18)  # arco de la ceja
    if ce:  # ceño fruncido: la ceja baja hacia la nariz y sobresale
        d = smin(d, caps(q, (0.86, 0.17, 0.22), (0.60, 0.60, 0.47), 0.105 * ce, 0.085 * ce), 0.10)
    # hueco del ojo
    d = smax(d, -(np.linalg.norm(q - OJO_C, axis=-1) - OJO_R * 1.02), 0.04)
    # corte de la boca: por debajo del labio de arriba queda lugar para la mandíbula
    boca = elip(q, (0.98, 0, -0.66), (0.46, 0.25, 0.155), rot_y(6))
    d = smax(d, -boca, 0.05)
    return d


def sdf_mandibula(p):
    q = p.copy()
    q[..., 1] = np.abs(q[..., 1])
    d = elip(q, (0.93, 0, -0.625), (0.29, 0.150, 0.110), rot_y(4))
    d = smin(d, caps(q, (0.74, 0.06, -0.66), (0.22, 0.30, -0.56), 0.105, 0.22), 0.12)
    cav = elip(q, (0.88, 0, -0.54), (0.30, 0.128, 0.10), rot_y(4))  # cuenco de la lengua
    return smax(d, -cav, 0.03)


BISAGRA = A(0.10, 0, -0.42)  # bisagra de la mandíbula


# ---------- malla desde SDF ----------
def malla(f, mn, mx, paso):
    mn, mx = A(*mn), A(*mx)
    ejes = [np.arange(mn[i], mx[i] + paso, paso) for i in range(3)]
    G = np.stack(np.meshgrid(*ejes, indexing="ij"), -1)
    D = np.empty(G.shape[:3])
    for i in range(0, G.shape[0], 16):
        D[i : i + 16] = f(G[i : i + 16])
    v, c, _, _ = marching_cubes(D, 0.0, spacing=(paso,) * 3)
    v = v + mn
    e = paso * 0.5
    n = np.stack([f(v + e * d) - f(v - e * d) for d in np.eye(3)], -1)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    # orientar las caras hacia afuera
    fn = np.cross(v[c[:, 1]] - v[c[:, 0]], v[c[:, 2]] - v[c[:, 0]])
    if np.mean(np.sum(fn * n[c[:, 0]], 1)) < 0:
        c = c[:, ::-1]
    return v, c, n


def sembrar(v, c, n, cuantos, peso=None, r=rng):
    """Puntos al azar sobre la malla, con densidad `peso(centro)`."""
    a = np.linalg.norm(np.cross(v[c[:, 1]] - v[c[:, 0]], v[c[:, 2]] - v[c[:, 0]]), axis=1) / 2
    w = a * (peso(v[c].mean(1)) if peso else 1)
    k = r.choice(len(c), cuantos, p=w / w.sum())
    u = r.random((cuantos, 2))
    m = u.sum(1) > 1
    u[m] = 1 - u[m]
    b = np.stack([1 - u.sum(1), u[:, 0], u[:, 1]], 1)
    P = np.einsum("ij,ijk->ik", b, v[c[k]])
    N = np.einsum("ij,ijk->ik", b, n[c[k]])
    return P, N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)


# ---------- pelaje: colores (lineales) ----------
class Pelaje:
    def __init__(self, base, raya, claro, claro_cara=1.0, raya_fuerza=1.0, nariz=(0.72, 0.27, 0.22), iris=(0.55, 0.62, 0.10)):
        self.base, self.raya, self.claro = A(*base), A(*raya), A(*claro)
        self.claro_cara, self.raya_fuerza, self.nariz, self.iris = claro_cara, raya_fuerza, nariz, iris


MICHI_3D = Pelaje((0.74, 0.30, 0.075), (0.42, 0.115, 0.022), (0.98, 0.90, 0.76), iris=(0.36, 0.50, 0.09))
TIGRE_3D = Pelaje((0.78, 0.27, 0.045), (0.018, 0.012, 0.010), (0.92, 0.86, 0.76), raya_fuerza=1.25, nariz=(0.62, 0.25, 0.22), iris=(0.75, 0.50, 0.08))


def color_cabeza(p, pel, zigzag=True):
    x, y, z = p[:, 0], np.abs(p[:, 1]), p[:, 2]
    n = ruido3(p, 2.3) * 0.05
    # rayas: «M» de la frente, líneas de la coronilla y del cachete
    fre = suave(z, 0.30, 0.48)
    lin = np.zeros(len(p))
    for y0, a in ((0.0, 0.035), (0.20, 0.045), (0.40, 0.05)):
        cen = y0 + 0.22 * suave(-x, -0.55, 0.6) * (y0 > 0) + n
        lin = np.maximum(lin, np.exp(-(((y - cen) / a) ** 2)))
    lin *= fre
    ang = np.arctan2(z + 0.15, -(x - 0.72))  # líneas desde el rabillo del ojo hacia atrás
    cach = np.maximum(np.exp(-(((ang - 0.10 + n) / 0.085) ** 2)), np.exp(-(((ang + 0.42 + n) / 0.10) ** 2)))
    cach *= suave(y, 0.60, 0.74) * suave(-x, -0.50, -0.30)
    raya = np.clip(np.maximum(lin, cach) * pel.raya_fuerza, 0, 1)
    # claro: hocico, mentón, garganta y alrededor del ojo
    hoc = suave(x, 0.72, 0.98) * suave(-z, 0.06, 0.24)
    hoc = np.maximum(hoc, suave(-z, 0.50, 0.66) * np.maximum(suave(-y, -0.34, -0.16), suave(-z, 0.74, 0.86)))
    do = np.linalg.norm(p * A(1, 0, 1) + np.stack([0 * y, y, 0 * y], 1) - (OJO_C + A(0.05, 0.0, -0.04)), axis=1)
    hoc = np.maximum(hoc, 0.42 * (1 - suave(do, 0.32, 0.42)))
    hoc = np.clip(hoc * pel.claro_cara, 0, 1)
    base = pel.patron(p, "cabeza") if getattr(pel, "patron", None) else pel.base
    c = base * (1 - raya[:, None]) + pel.raya * raya[:, None]
    c = c * (1 - hoc[:, None]) + pel.claro * hoc[:, None]
    # línea de la boca y surco debajo de la nariz
    q = np.stack([x, y, z], 1)
    lab = np.exp(-((elip(q, (0.98, 0, -0.66), (0.46, 0.25, 0.155), rot_y(6)) / 0.016) ** 2)) * suave(x, 0.80, 0.98)
    lab = np.maximum(lab, np.exp(-((y / 0.013) ** 2)) * suave(x, 1.02, 1.10) * suave(-z, 0.16, 0.24))
    pun = 0  # puntitos de donde salen los bigotes
    for zz in (-0.26, -0.33, -0.40):
        for yy in (0.17, 0.235, 0.30):
            pun = pun + np.exp(-(((y - yy) / 0.014) ** 2) - ((z - zz - 0.12 * (yy - 0.2)) / 0.014) ** 2)
    osc = np.clip(0.80 * lab + 0.55 * np.clip(pun, 0, 1) * suave(x, 0.95, 1.05), 0, 0.85)[:, None]
    return c * (1 - osc) + A(0.10, 0.035, 0.02) * osc


# ---------- gato completo ----------
class Pose:
    """Cabeza (posición y cabeceo) + lista de volúmenes del cuerpo: (tipo, datos, flujo del pelo, largo, unión)."""

    def __init__(self, cab, cabeceo, cuerpo, cola, giro=0.0, r_cab=0.48, ladeo=0.0):
        self.cab, self.R, self.r_cab, self.cuerpo, self.cola = A(*cab), rot_z(giro) @ rot_y(cabeceo) @ rot_x(ladeo), r_cab, cuerpo, cola

    def a_mundo(self, p):
        return (p * self.r_cab) @ self.R.T + self.cab

    def a_local(self, p):
        return ((p - self.cab) @ self.R) / self.r_cab

    def dir_mundo(self, d):
        return d @ self.R.T


ATRAS = (-1, 0, -0.30)
ABAJO = (-0.25, 0, -1)


def pose_toma():
    par = lambda c, r, fl, L, k: [("e", ((c[0], s * c[1], c[2]), r), fl, L, k) for s in (1, -1)]
    pat = lambda a, b, ra, rb, fl, L, k: [("c", ((a[0], s * a[1], a[2]), (b[0], s * b[1], b[2]), ra, rb), fl, L, k) for s in (1, -1)]
    cuerpo = [
        ("c", ((-0.50, 0, 1.10), (-1.18, 0, 1.02), 0.37, 0.47), ATRAS, 0.17, 0.1),  # cuello
        ("e", ((-1.36, 0, 0.84), (0.62, 0.50, 0.58)), ATRAS, 0.18, 0.25),  # pecho
        ("e", ((-2.05, 0, 0.90), (0.98, 0.56, 0.58)), ATRAS, 0.17, 0.30),  # lomo
        ("e", ((-2.86, 0, 0.80), (0.60, 0.52, 0.60)), ATRAS, 0.17, 0.30),  # grupa
        *par((-1.34, 0.31, 1.20), (0.30, 0.17, 0.32), ATRAS, 0.16, 0.18),  # omóplatos
        *par((-2.72, 0.36, 0.66), (0.60, 0.27, 0.56), ATRAS, 0.16, 0.16),  # muslos
        *pat((-1.28, 0.38, 0.62), (-1.12, 0.36, 0.16), 0.20, 0.13, ABAJO, 0.10, 0.12),  # brazos
        *pat((-1.12, 0.36, 0.13), (-0.93, 0.36, 0.105), 0.125, 0.125, (1, 0, -0.2), 0.06, 0.06),  # manos
        *pat((-2.55, 0.52, 0.12), (-2.10, 0.54, 0.105), 0.115, 0.125, (1, 0, -0.2), 0.07, 0.06),  # pies
    ]
    t = np.linspace(0, 1, 13)
    cola = np.stack([-3.30 - 0.42 * np.sin(t * 2.6), -0.05 - 1.25 * t**1.15, 0.52 * (1 - t) ** 2.2 + 0.13], 1)
    cola[:, 0] += 1.05 * t**2
    return Pose((-0.30, 0, 1.115), 33, cuerpo, cola)


def pose_sentado(giro=0.0, cabeceo=4, ladeo=0.0):
    par = lambda c, r, fl, L, k: [("e", ((c[0], s * c[1], c[2]), r), fl, L, k) for s in (1, -1)]
    pat = lambda a, b, ra, rb, fl, L, k: [("c", ((a[0], s * a[1], a[2]), (b[0], s * b[1], b[2]), ra, rb), fl, L, k) for s in (1, -1)]
    cuerpo = [
        ("c", ((-0.92, 0, 1.68), (-1.05, 0, 1.22), 0.36, 0.42), ABAJO, 0.18, 0.1),
        ("e", ((-1.10, 0, 1.05), (0.44, 0.44, 0.58)), ABAJO, 0.20, 0.25),
        ("e", ((-1.42, 0, 0.86), (0.56, 0.50, 0.72)), (-0.5, 0, -1), 0.17, 0.30),
        ("e", ((-1.72, 0, 0.55), (0.60, 0.56, 0.54)), (-0.6, 0, -1), 0.17, 0.30),
        *par((-1.52, 0.44, 0.42), (0.52, 0.24, 0.42), (-0.4, 0, -1), 0.16, 0.16),
        *pat((-0.98, 0.21, 0.80), (-0.86, 0.20, 0.17), 0.19, 0.125, ABAJO, 0.09, 0.10),
        *pat((-0.86, 0.20, 0.12), (-0.72, 0.21, 0.105), 0.125, 0.125, (1, 0, -0.2), 0.055, 0.06),
        *pat((-1.25, 0.56, 0.11), (-0.92, 0.55, 0.105), 0.11, 0.12, (1, 0, -0.2), 0.06, 0.06),
    ]
    t = np.linspace(0, 1, 13)
    cola = np.stack([-2.20 + 1.55 * t**1.4, -0.25 - 0.95 * np.sin(np.clip(t * 1.25, 0, 1) * np.pi * 0.62), 0.30 * (1 - t) ** 2 + 0.125], 1)
    return Pose((-0.80, 0, 2.02), cabeceo, cuerpo, cola, giro=giro, ladeo=ladeo)


def sdf_cuerpo(p, pose):
    d = np.full(p.shape[:-1], 9.0)
    for tipo, dat, _, _, k in pose.cuerpo:
        e = elip(p, *dat) if tipo == "e" else caps(p, *dat)
        d = smin(d, e, k)
    for i in range(len(pose.cola) - 1):
        ra, rb = 0.135 - 0.0035 * i, 0.135 - 0.0035 * (i + 1)
        d = smin(d, caps(p, pose.cola[i], pose.cola[i + 1], ra, rb), 0.05)
    return d


def flujo_cuerpo(P, pose):
    """Dirección del pelo y largo en cada raíz: mezcla por cercanía a cada volumen."""
    W, F, L = 0, 0, 0
    for tipo, dat, fl, lar, _ in pose.cuerpo:
        e = elip(P, *dat) if tipo == "e" else caps(P, *dat)
        w = np.exp(-np.clip(e, 0, 2) / 0.035)[:, None]
        W, F, L = W + w, F + w * A(*fl), L + w * lar
    for i in range(len(pose.cola) - 1):
        e = caps(P, pose.cola[i], pose.cola[i + 1], 0.13, 0.13)
        w = 2 * np.exp(-np.clip(e, 0, 2) / 0.02)[:, None]
        d = pose.cola[i + 1] - pose.cola[i]
        W, F, L = W + w, F + w * d / np.linalg.norm(d), L + w * 0.15
    return F / (W + 1e-9), (L / (W + 1e-9))[:, 0]


def color_cuerpo(P, pose, pel):
    x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]
    n = ruido3(P, 1.6)
    onda = np.sin(x * 13.0 + 1.6 * np.sin(z * 2.2) + n * 1.3)
    raya = suave(onda, 0.15, 0.75) * suave(z, 0.28, 0.65)
    espina = np.exp(-((y / 0.075) ** 2)) * suave(z, 0.9, 1.2)
    raya = np.maximum(raya, espina * 0.9)
    # aros de la cola y de las patas
    di = np.stack([np.linalg.norm(P - (pose.cola[i] + pose.cola[i + 1]) / 2, axis=1) for i in range(len(pose.cola) - 1)], 1)
    ic, dc = di.argmin(1), di.min(1)
    ec = dc < 0.24
    aro = suave(np.sin(ic * 1.9 + n * 0.6), 0.0, 0.5)
    raya = np.where(ec, np.maximum(aro, ic >= len(pose.cola) - 3), raya)
    pata = (z < 0.55) & ~ec
    raya = np.where(pata, suave(np.sin(z * 34 + n), 0.55, 0.9) * suave(z, 0.20, 0.30) * 0.8, raya)
    claro = np.maximum(suave(-z, -0.62, -0.36) * suave(-y, -0.42, -0.2) * (x > -2.4), 0.0)
    claro = np.maximum(claro, suave(x, -1.10, -0.80) * suave(-z, -1.0, -0.72))
    if pose.cab[2] > 1.8:  # sentado: babero claro de la garganta a la panza
        claro = np.maximum(claro * 0, suave(x, -1.02, -0.80) * suave(-y, -0.30, -0.12) * suave(z, 0.35, 0.6))
    claro = np.where(ec, 0, np.maximum(claro, suave(-z, -0.24, -0.14)))
    raya = np.clip(raya * pel.raya_fuerza, 0, 1)[:, None]
    base = pel.patron(P, "cuerpo") if getattr(pel, "patron", None) else pel.base
    c = base * (1 - raya) + pel.raya * raya
    return c * (1 - claro[:, None]) + pel.claro * claro[:, None]


def hebras(P, N, D, largo, puntos=6, parado=0.35, caida=0.25, desorden=0.18, r=rng):
    """Hebras curvas: salen con algo de normal y se acuestan en la dirección `D`."""
    m = len(P)
    T = D - np.sum(D * N, 1, keepdims=True) * N
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    T += r.normal(size=(m, 3)) * desorden
    T -= np.sum(T * N, 1, keepdims=True) * N
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    par = np.clip(parado + r.normal(size=(m, 1)) * 0.08, 0.05, 1.5)
    largo = np.asarray(largo).reshape(-1, 1) * r.uniform(0.72, 1.15, (m, 1))
    out = np.empty((m, puntos, 3))
    pos = P - N * 0.004
    out[:, 0] = pos
    for i in range(1, puntos):
        u = i / (puntos - 1)
        d = T + N * par * (1.35 - 1.5 * u) + A(0, 0, -caida * u)
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        pos = pos + d * largo / (puntos - 1)
        out[:, i] = pos
    return out


# ---------- oreja (superficie curva con espesor) ----------
def oreja(lado, nu=26, nv=30, alto=0.88, ancho=0.45, cierre=0.42, giro=0.0, punta=0.72, atras=0.0, abre=0.0, mella=0, base=(0.04, 0.54, 0.62)):
    s = np.linspace(-1, 1, nu)
    t = np.linspace(0, 1, nv)
    S, Tt = np.meshgrid(s, t, indexing="ij")
    w = ancho * np.clip(1 - Tt**1.7, 0, 1) ** punta * (1 + 0.10 * np.sin(Tt * 3.14))
    if mella == lado:  # oreja con un pedacito menos (gato peleador)
        w = w * (1 - 0.62 * np.exp(-(((Tt - 0.60) / 0.075) ** 2)) * suave(S * lado, 0.15, 0.55))
    a = S * 1.15
    X = -np.cos(a) * cierre * w / ancho * 0.9 + cierre * 0.55 * w / ancho  # hondura
    Y = np.sin(a) * w
    Z = Tt * alto
    P = np.stack([X, Y, Z], -1).reshape(-1, 3)
    R = rot_z(lado * (24 + giro)) @ rot_x(-lado * (17 + abre)) @ rot_y(-4 - atras)
    P = P @ R.T + A(base[0], lado * base[1], base[2])
    idx = np.arange(nu * nv).reshape(nu, nv)
    q = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
    G = P.reshape(nu, nv, 3)
    n = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)).reshape(-1, 3)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    fuera = A(-1, 0, 0) @ R.T
    if np.mean(n @ fuera) < 0:
        n = -n
    return P, q, n, Tt.reshape(-1), S.reshape(-1), (A(0, 0, 1) @ R.T)
