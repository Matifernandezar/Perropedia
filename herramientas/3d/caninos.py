"""PerroEstudio3D: perros 3D sólidos y expresivos (Blender/Cycles por código).

Un solo esqueleto para todo: la malla y el pelo se arman una vez, parados, y siguen a los huesos. Después de cada pose la piel se
acomoda sobre los volúmenes ya movidos, así los pliegues (sentado, echado, reverencia) quedan limpios y el pelo no salta.

  D = Perro(MESTIZO, dens=0.5, pos=(0, 0, 0), giro=0)
  D.postura(mezclar(POSES["parado"], POSES["reverencia"], k), cola=dict(altura=0.8, barrido=0.4))
  D.boca(abre=0.4, lengua=0.7, comisura=1); D.ojos(abre=0.8); D.orejas(0.6); D.mirar_a((8, 0, 4))

Unidades propias del perro: cruz ≈ 2,45; `tamano` lo lleva al mundo (1 unidad = 10 cm, mediano = 2,0 → ≈ 49 cm de alto).
Mira a +x, su izquierda es +y, piso en z = 0. Los gestos ya animados están en `acciones_perro.py`."""
import numpy as np, bpy
from mathutils import Matrix
import gato3d as g, estudio as e
from gato3d import A, suave, elip, caps, smin, smax, rot_x, rot_y, rot_z

rad = np.radians
LADOS = (("I", 1), ("D", -1))


# ---------- pelajes (colores lineales) ----------
class Pelaje:
    """`dibujo(P, zona, base, manto, claro)` → color por punto. `zona`: "cuerpo" (coordenadas de reposo) o "cabeza" (cráneo = 1)."""

    def __init__(self, base, manto, claro, dibujo="crema", iris=(0.15, 0.062, 0.020), trufa=(0.018, 0.015, 0.016), oreja=None):
        self.base, self.manto, self.claro, self.dibujo = A(*base), A(*manto), A(*claro), dibujo
        self.iris, self.trufa, self.oreja = iris, trufa, A(*(oreja or manto))


def _mz(c, d, k):
    k = np.clip(k, 0, 1)[:, None]
    return c * (1 - k) + d * k


def color_cuerpo(P, pel, F):
    x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]
    n = 0.10 * g.ruido3(P, 2.0)
    c = np.repeat(pel.base[None], len(P), 0)
    lomo = suave(z + n, 1.95, 2.35)
    if pel.dibujo == "liso":
        c = _mz(c, pel.manto, 0.45 * lomo)
        return _mz(c, pel.claro, 0.35 * suave(-z + n, -0.30, -0.10))
    if pel.dibujo == "fuego":  # manto oscuro con puntos color fuego
        c = np.repeat(pel.manto[None], len(P), 0)
        c = _mz(c, pel.base, suave(-z + 0.6 * n, -0.95, -0.70) * (x > -9))
        return _mz(c, pel.base, 1.15 * suave(x + n, 0.80, 1.0) * np.exp(-(((y - 0.17) / 0.11) ** 2 + ((z - 1.72 + 0.5 * y) / 0.17) ** 2) ** 1.5))
    if pel.dibujo == "manchas":  # blanco con parches
        q = P + A(3.1, 0, 1.7)
        q[:, 1] += 0.35 * P[:, 1]
        m = suave(g.ruido3(q, 1.05), 0.12, 0.24) * suave(z, 1.1, 1.4)
        c = np.repeat(pel.claro[None], len(P), 0)
        return _mz(c, pel.base, m)
    # crema: pecho, panza, medias y flecos claros; lomo apenas más oscuro
    c = _mz(c, pel.manto, 0.55 * lomo)
    pecho = suave(x + 0.35 * (2.2 - z) + n, 0.98, 1.22) * suave(-y, -0.36, -0.14) * suave(z, 0.9, 1.3)
    panza = suave(-z + n, -1.62, -1.38) * suave(-y, -0.34, -0.14) * suave(z, 0.95, 1.1)
    medias = suave(-z + n, -0.55, -0.32)
    return _mz(c, pel.claro, np.maximum(np.maximum(pecho, panza), medias))


def color_cabeza(P, pel, F):
    x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]
    n = 0.06 * g.ruido3(P, 2.6)
    c = np.repeat(pel.base[None], len(P), 0)
    xs = 0.62  # stop
    hocico = suave(x + n, xs + 0.10, xs + 0.42)
    garganta = suave(-z + n, 0.34, 0.56)
    ceja = np.exp(-(((x - 0.62) / 0.16) ** 2 + ((y - 0.22) / 0.10) ** 2 + ((z - 0.47) / 0.12) ** 2))
    if pel.dibujo == "fuego":
        c = np.repeat(pel.manto[None], len(P), 0)
        lado = suave(y - 0.10 - 0.25 * suave(x, 1.0, 1.7), 0.0, 0.10) * hocico
        c = _mz(c, pel.base, np.maximum(np.maximum(lado, garganta), 1.3 * ceja))
    elif pel.dibujo == "manchas":
        c = np.repeat(pel.claro[None], len(P), 0)
        c = _mz(c, pel.base, suave(-0.9 * P[:, 1] + 0.42 + 2 * n, 0.10, 0.22) * suave(-x, -0.80, -0.62) * suave(z, -0.34, -0.12) * (P[:, 1] < 0.45))
    elif pel.dibujo == "liso":
        c = _mz(c, pel.manto, 0.35 * suave(z, 0.3, 0.7))
        if F["mascara"]:
            c = _mz(c, A(0.022, 0.017, 0.016), F["mascara"] * suave(x + n, xs + 0.02, xs + 0.22))
    else:
        c = _mz(c, pel.manto, 0.45 * suave(z + n, 0.35, 0.72) * suave(-x, -0.55, -0.2))
        lista = np.exp(-((y / 0.085) ** 2)) * suave(x, 0.30, 0.62)
        c = _mz(c, pel.claro, np.maximum(np.maximum(hocico * suave(-z + 0.10 * (y > 9) + 0.25 * y, -0.12, 0.10), garganta), np.maximum(0.75 * ceja, 0.8 * lista)))
    if F["canas"]:
        can = np.maximum(np.maximum(suave(x + n, 0.75, 1.15), 1.1 * ceja), 0.75 * np.exp(-((np.hypot(np.hypot(x - 0.60, y - 0.35), z - 0.16) - 0.27) / 0.09) ** 2)) + 0.7 * garganta * suave(x, 0.4, 0.8)
        c = _mz(c, A(0.78, 0.75, 0.70), F["canas"] * np.clip(can, 0, 1))
    return c


DORADO = Pelaje((0.56, 0.290, 0.095), (0.40, 0.175, 0.050), (0.93, 0.81, 0.61), oreja=(0.36, 0.150, 0.043))
NEGRO_FUEGO = Pelaje((0.46, 0.175, 0.045), (0.020, 0.017, 0.017), (0.60, 0.40, 0.22), "fuego", oreja=(0.016, 0.014, 0.014))
BLANCO_MARRON = Pelaje((0.28, 0.105, 0.036), (0.24, 0.09, 0.03), (0.92, 0.88, 0.80), "manchas", oreja=(0.23, 0.085, 0.03))
CHOCOLATE = Pelaje((0.115, 0.045, 0.020), (0.075, 0.028, 0.013), (0.30, 0.15, 0.08), "liso", iris=(0.42, 0.20, 0.045), trufa=(0.060, 0.026, 0.018), oreja=(0.070, 0.026, 0.012))
BAYO = Pelaje((0.68, 0.43, 0.215), (0.50, 0.28, 0.12), (0.90, 0.76, 0.56), "liso", oreja=(0.045, 0.030, 0.025))
GRIS_CLARO = Pelaje((0.42, 0.41, 0.41), (0.13, 0.13, 0.14), (0.93, 0.92, 0.90), iris=(0.16, 0.36, 0.52), oreja=(0.11, 0.11, 0.12))
NEGRO = Pelaje((0.018, 0.016, 0.018), (0.012, 0.011, 0.012), (0.05, 0.045, 0.045), "liso", oreja=(0.012, 0.011, 0.012))

# ---------- fichas: todo lo que cambia de un perro a otro ----------
BASE = dict(
    pelaje=DORADO, tamano=2.0, hocico=1.0, hocico_ancho=1.0, orejas="semicaida", oreja_largo=1.0, cola="sable", cola_largo=1.0, patas=1.0, largo=1.0,
    grueso=1.0, pelo=1.0, cabeza=0.49, ojo=1.0, canas=0.0, mascara=0.0, belfo=1.0, collar=(0.030, 0.100, 0.200), chapita=(0.80, 0.56, 0.22),
)


def ficha(**k):
    return {**BASE, **k}


MESTIZO = ficha()  # protagonista provisorio: mediano, dorado, orejas semicaídas, collar azul acero
CACHORRO = ficha(tamano=1.05, hocico=0.62, patas=0.80, largo=0.86, grueso=1.10, cabeza=0.60, ojo=1.10, cola_largo=0.72, pelo=1.05, orejas="caida", oreja_largo=0.9, collar=(0.80, 0.30, 0.05))
GRANDE = ficha(pelaje=NEGRO_FUEGO, tamano=2.7, hocico=1.14, orejas="erguida", patas=1.06, grueso=1.04, cabeza=0.455, pelo=0.75, collar=(0.60, 0.42, 0.20))
CHICO = ficha(pelaje=BLANCO_MARRON, tamano=1.25, hocico=0.80, patas=0.86, cabeza=0.54, ojo=1.08, cola="corta", pelo=0.70, collar=(0.03, 0.36, 0.36))
CHATO = ficha(pelaje=BAYO, tamano=1.25, hocico=0.20, hocico_ancho=1.28, orejas="caida", oreja_largo=0.62, cola="enroscada", cola_largo=0.62, patas=0.74, largo=0.88, grueso=1.24, cabeza=0.58, ojo=1.10, mascara=0.95, belfo=1.25, pelo=0.55, collar=(0.03, 0.36, 0.36))
LABRADOR = ficha(pelaje=CHOCOLATE, tamano=2.3, orejas="caida", hocico_ancho=1.12, grueso=1.12, pelo=0.6, cabeza=0.49, collar=(0.80, 0.56, 0.22))
MAYOR = ficha(canas=1.0, grueso=1.07, collar=(0.030, 0.100, 0.200))
GRIS_CORTO = Pelaje((0.150, 0.140, 0.138), (0.085, 0.080, 0.082), (0.30, 0.285, 0.28), "liso", iris=(0.46, 0.30, 0.10), trufa=(0.040, 0.034, 0.034), oreja=(0.078, 0.072, 0.073))
CANELA = Pelaje((0.50, 0.215, 0.070), (0.36, 0.130, 0.038), (0.93, 0.83, 0.66), oreja=(0.36, 0.130, 0.038))
GRIS = ficha(pelaje=GRIS_CORTO, tamano=2.15, orejas="caida", pelo=0.5, cola_largo=0.95, collar=(0.80, 0.56, 0.22))
ROSCA = ficha(pelaje=CANELA, tamano=1.75, orejas="erguida", oreja_largo=0.86, cola="enroscada", hocico=0.86, grueso=1.10, patas=0.95, pelo=1.15, collar=(0.03, 0.36, 0.36))  # cola enroscada sobre el lomo
RABON = ficha(pelaje=NEGRO_FUEGO, tamano=1.7, orejas="semicaida", cola="corta", cola_largo=0.42, hocico=0.92, grueso=1.12, patas=0.92, pelo=0.7, collar=(0.60, 0.42, 0.20))  # casi sin cola
FAMILIA = dict(mestizo=MESTIZO, cachorro=CACHORRO, grande=GRANDE, chico=CHICO, chato=CHATO, labrador=LABRADOR, mayor=MAYOR, gris=GRIS, rosca=ROSCA, rabon=RABON)

# ---------- esqueleto en reposo (parado) ----------
J0 = dict(
    pel=(-0.95, 0, 2.10), cba=(-1.24, 0, 2.20), lum=(-0.32, 0, 2.18), tor=(0.35, 0, 2.18), pec=(0.80, 0, 2.10), nuca=(1.00, 0, 2.26), cab=(1.50, 0, 3.00),
    esc=(0.60, 0.20, 2.36), hom=(1.00, 0.27, 1.74), cod=(0.60, 0.285, 1.33), mun=(0.71, 0.27, 0.53), man=(0.80, 0.27, 0.165), ded=(1.00, 0.275, 0.105),
    cad=(-0.92, 0.22, 1.96), rod=(-0.60, 0.31, 1.30), tob=(-1.24, 0.28, 0.66), met=(-1.13, 0.28, 0.165), pde=(-0.93, 0.285, 0.105),
)
_PARES = ("esc", "hom", "cod", "mun", "man", "ded", "cad", "rod", "tob", "met", "pde")
_TORSO = ("pel", "cba", "lum", "tor", "pec", "nuca", "cab")
_PATA = [("esc", "esc", "hom"), ("bra", "hom", "cod"), ("ant", "cod", "mun"), ("mc", "mun", "man"), ("ma", "man", "ded"),
         ("mus", "cad", "rod"), ("pan", "rod", "tob"), ("mt", "tob", "met"), ("pi", "met", "pde")]
NC = 11  # huesos de la cola


def articulaciones(F):
    j, f = {k: A(*v) for k, v in J0.items()}, F["patas"]
    for k, v in j.items():
        v[0] *= F["largo"]
        v[2] = v[2] * f if k not in _TORSO and v[2] < 1.99 and k != "esc" else v[2] + (f - 1) * 1.86
    return j


def _marco(d, lat=A(0, 1, 0)):
    d = d / (np.linalg.norm(d) + 1e-9)
    l = lat - d * (lat @ d)
    l /= np.linalg.norm(l) + 1e-9
    return np.stack([d, l, np.cross(d, l)], 1)


def ik2(a, c, l1, l2, signo, abre=0.0):
    """Codo o rodilla entre `a` y `c` (+1 dobla hacia adelante). `abre` corre la articulación hacia afuera (en y)."""
    v = c - a
    d = np.linalg.norm(v)
    d2 = np.clip(d, abs(l1 - l2) + 1e-3, l1 + l2 - 1e-3)
    u = v / d
    h = (l1 * l1 - l2 * l2 + d2 * d2) / (2 * d2)
    n = np.cross(u, A(0, 1, 0))
    n /= np.linalg.norm(n) + 1e-9
    if n[0] * signo < 0 or (abs(n[0]) < 0.05 and n[2] < 0):
        n = -n
    n = n + A(0, abre, 0)
    n -= u * (n @ u)
    n /= np.linalg.norm(n)
    return a + u * h + n * np.sqrt(max(l1 * l1 - h * h, 0)), a + u * d2


def curva_cola(base, tipo="sable", largo=1.0, altura=0.25, barrido=0.0, rulo=None, onda=0.0, dir0=A(-1, 0, 0), arriba=A(0, 0, 1), piso=None):
    """`altura` −1 entre las patas … 0 caída relajada … 1 vertical. `barrido` −1 a SU izquierda … 1 a SU derecha. `onda`: curva lateral de la punta."""
    L = {"sable": 1.75, "enroscada": 1.85, "corta": 0.85}[tipo] * largo
    a0 = np.interp(altura, [-1, -0.4, 0, 0.5, 1], [-98, -82, -50, 8, 46])
    a1 = np.interp(altura, [-1, -0.4, 0, 0.5, 1], [-52, 20, 50, 74, 78]) if rulo is None else rulo
    if tipo == "enroscada":
        a0, a1 = np.interp(altura, [-1, 0, 1], [-80, 40, 62]), np.interp(altura, [-1, 0, 1], [40, 250, 320])
    P, lat = [A(*base)], np.cross(arriba, dir0)
    for i in range(NC):
        u = (i + 0.5) / NC
        a = rad(a0 + a1 * u**1.25)
        b = rad(66 * barrido * (0.35 + 0.65 * u) + 60 * onda * u * u)
        d = (np.cos(a) * dir0 + np.sin(a) * arriba) * np.cos(b) + lat * -np.sin(b) * -1
        if tipo == "enroscada":
            d = d + lat * 0.35 * u
        d /= np.linalg.norm(d)
        if piso is not None and P[-1][2] + L / NC * d[2] < piso:  # se acuesta en el suelo en vez de atravesarlo
            d[2] = max(-1.0, (piso - P[-1][2]) / (L / NC)) if P[-1][2] > piso else 0.0
            h = np.hypot(d[0], d[1]) or 1.0
            d[:2] *= np.sqrt(max(0, 1 - d[2] ** 2)) / h
        P.append(P[-1] + L / NC * d)
    return np.array(P)


# ---------- volúmenes: (hueso, tipo, datos, flujo del pelo, largo, unión) ----------
def _volumenes(j, F):
    G, L = F["grueso"], F["pelo"]
    ATR, ABJ = (-1, 0, -0.35), (-0.30, 0, -1)
    m = lambda n, dx=0, dy=0, dz=0: tuple(j[n] + A(dx, dy, dz))
    esp = 0.5 * (1 + G)
    v = [
        ("pecho", "e", (m("tor", 0.08, 0, -0.34), (0.74, 0.43 * G, 0.62 * esp)), ATR, 0.17, 0.1),
        ("pecho", "e", (m("pec", 0.10, 0, -0.25), (0.32, 0.33 * G, 0.45)), (-0.35, 0, -1), 0.24, 0.22),
        ("lomo", "e", (m("lum", 0.26, 0, -0.25), (0.62, 0.395 * G, 0.44 * esp)), ATR, 0.16, 0.30),
        ("flanco", "e", (m("pel", 0.32, 0, -0.17), (0.55, 0.345 * G, 0.345 * esp)), ATR, 0.16, 0.30),
        ("grupa", "e", (m("pel", 0.0, 0, -0.08), (0.43, 0.345 * G, 0.345)), ATR, 0.17, 0.26),
        ("cuello", "c", (m("nuca", -0.14, 0, -0.16), m("cab", -0.08, 0, -0.10), 0.43 * esp, 0.315 * esp), (-0.75, 0, -0.75), 0.21, 0.24),
    ]
    for n, s in LADOS:
        k = lambda q, dx=0, dy=0, dz=0: tuple((j[q] + A(dx, dy, dz)) * A(1, s, 1))
        v += [
            ("esc" + n, "e", (k("hom", -0.17, -0.02, 0.24), (0.27, 0.165, 0.50), rot_y(30)), ATR, 0.15, 0.18),
            ("bra" + n, "c", (k("hom", -0.04), k("cod", 0.02, 0, 0.02), 0.215, 0.165), ABJ, 0.13, 0.16),
            ("ant" + n, "c", (k("cod", 0.01, 0, 0.02), k("mun"), 0.160, 0.104), (-0.55, 0, -1), 0.11, 0.09),
            ("mc" + n, "c", (k("mun"), k("man"), 0.106, 0.104), (-0.2, 0, -1), 0.05, 0.06),
            ("ma" + n, "e", (k("man", 0.085, 0, -0.045), (0.185, 0.142, 0.105)), (1, 0, -0.35), 0.045, 0.06),
            ("mus" + n, "e", (tuple((0.5 * j["cad"] + 0.5 * j["rod"] + A(-0.08, -0.01, 0.06)) * A(1, s, 1)), (0.36, 0.185, 0.52), rot_y(-26)), (-0.6, 0, -1), 0.17, 0.20),
            ("pan" + n, "c", (k("rod", 0.0), k("tob", 0.02, 0, 0.02), 0.190, 0.088), (-0.8, 0, -0.8), 0.13, 0.12),
            ("mt" + n, "c", (k("tob"), k("met"), 0.090, 0.092), (-0.3, 0, -1), 0.055, 0.06),
            ("pi" + n, "e", (k("met", 0.085, 0, -0.050), (0.180, 0.132, 0.100)), (1, 0, -0.35), 0.045, 0.06),
        ]
        for h, q in (("ma", "ded"), ("pi", "pde")):
            for d in (-1.5, -0.5, 0.5, 1.5):
                v.append((h + n, "e", (k(q, 0.03 - 0.028 * abs(d), d * 0.066, -0.022), (0.096, 0.055, 0.070)), (1, 0, -0.35), 0.035, 0.032))
    return [(h, t, d, f, l * (L if l > 0.06 else 1), k) for h, t, d, f, l, k in v]


def _centro_radio(t, d):
    if t == "e":
        return A(*d[0]), max(d[1])
    a, b = A(*d[0]), A(*d[1])
    return (a + b) / 2, np.linalg.norm(b - a) / 2 + max(d[2], d[3])


def sdf(P, vols, cola, rc, margen=0.42):
    """Unión suave; cada volumen solo se evalúa cerca suyo (rápido con cientos de miles de puntos)."""
    q = P.reshape(-1, 3)
    d = np.full(len(q), 9.0)
    for t, dat, k in vols:
        c, r = _centro_radio(t, dat)
        ix = np.flatnonzero(np.sum((q - c) ** 2, 1) < (r + margen) ** 2)
        if len(ix):
            z = q[ix]
            d[ix] = smin(d[ix], elip(z, *dat) if t == "e" else caps(z, *dat), k)
    for i in range(len(cola) - 1):
        c = (cola[i] + cola[i + 1]) / 2
        ix = np.flatnonzero(np.sum((q - c) ** 2, 1) < 0.62**2)
        if len(ix):
            d[ix] = smin(d[ix], caps(q[ix], cola[i], cola[i + 1], rc[i], rc[i + 1]), 0.09 if i == 0 else 0.03)
    return d.reshape(P.shape[:-1])


# ---------- poses: dónde van la pelvis, el pecho, la cabeza y las cuatro patas ----------
# pel/tor = (x, z) y su inclinación en grados (+ = mira abajo); cab = (x, y, z), cabeceo, giro, ladeo;
# manos/pies = {I, D: (x, y, z)}; mano_a = metacarpo (0 parado, 75 apoyado), tal = metatarso (0 parado, 80 apoyado); pata_a = dedos
def _p(pel, pel_a, tor, tor_a, cab, cabeceo, manos, pies, mano_a=0, tal=0, codo=0.0, rodilla=0.12, pata_a=0, pie_a=0, giro=0, ladeo=0, cola=None):
    par = lambda v: {"I": A(*v), "D": A(v[0], -v[1], v[2])} if not isinstance(v, dict) else {k: A(*x) for k, x in v.items()}
    dos = lambda v: {"I": float(v), "D": float(v)} if not isinstance(v, dict) else {k: float(x) for k, x in v.items()}
    return dict(pel=A(*pel), pel_a=float(pel_a), tor=A(*tor), tor_a=float(tor_a), cab=A(*cab), cabeceo=float(cabeceo), giro=float(giro), ladeo=float(ladeo),
                manos=par(manos), pies=par(pies), mano_a=dos(mano_a), tal=dos(tal), codo=dos(codo), rodilla=dos(rodilla), pata_a=dos(pata_a), pie_a=dos(pie_a),
                cola={**dict(altura=0.25, barrido=0.0, onda=0.0), **(cola or {})}, respira=0.0, giro_eje=0.0)


POSES = dict(
    parado=_p((-0.95, 2.10), 0, (0.35, 2.18), 0, (1.50, 0, 3.00), 4, (0.80, 0.27, 0.165), (-1.13, 0.28, 0.165)),
    sentado=_p((-0.86, 0.66), -56, (-0.10, 1.68), -41, (0.80, 0, 2.86), 4, (0.66, 0.25, 0.165), (-0.34, 0.42, 0.150), tal=74, rodilla=0.30, cola=dict(altura=0.15, barrido=0.2)),
    echado=_p((-1.00, 0.80), 2, (0.30, 1.04), -6, (1.30, 0, 2.02), 6, (1.42, 0.30, 0.120), (-0.44, 0.50, 0.130), mano_a=72, tal=76, rodilla=0.34, cola=dict(altura=-0.02, barrido=0.25)),
    descanso=_p((-1.00, 0.78), 2, (0.30, 0.90), 10, (1.80, 0, 0.60), 3, (1.46, 0.34, 0.120), (-0.44, 0.50, 0.130), mano_a=72, tal=76, rodilla=0.34, cola=dict(altura=-0.02, barrido=-0.25)),
    reverencia=_p((-0.80, 2.00), 30, (0.30, 1.14), 26, (1.34, 0, 1.62), -6, (1.42, 0.36, 0.120), (-1.02, 0.32, 0.165), mano_a=72, tal=-6, cola=dict(altura=0.95)),
    encogido=_p((-0.78, 1.60), -16, (0.36, 1.86), 8, (1.36, 0, 2.18), 14, (0.86, 0.25, 0.165), (-0.86, 0.26, 0.165), tal=22, cola=dict(altura=-1.0)),
    alerta=_p((-0.95, 2.12), 0, (0.38, 2.22), -5, (1.52, 0, 3.24), 2, (0.84, 0.28, 0.165), (-1.18, 0.29, 0.165), cola=dict(altura=1.0)),
    olfatea=_p((-0.95, 2.12), 6, (0.36, 2.02), 16, (1.74, 0, 1.02), 40, (0.80, 0.29, 0.165), (-1.13, 0.28, 0.165), cola=dict(altura=0.45)),
    come=_p((-0.95, 2.12), 6, (0.36, 1.98), 18, (1.62, 0, 1.18), 46, (0.72, 0.31, 0.165), (-1.13, 0.28, 0.165), cola=dict(altura=0.15)),
    da_la_pata=_p((-0.86, 0.66), -56, (-0.10, 1.68), -41, (0.76, 0, 2.90), 0, {"I": (0.62, 0.27, 0.165), "D": (1.28, -0.30, 1.52)}, (-0.34, 0.42, 0.150),
                  mano_a={"I": 0, "D": 48}, pata_a={"I": 0, "D": -10}, tal=74, rodilla=0.30, cola=dict(altura=0.2, barrido=-0.2)),
    duda=_p((-0.98, 2.08), 0, (0.32, 2.14), 2, (1.44, 0, 2.84), 6, {"I": (0.78, 0.27, 0.165), "D": (0.92, -0.25, 0.80)}, (-1.13, 0.28, 0.165), mano_a={"I": 0, "D": -62}, pata_a={"I": 0, "D": 40}, cola=dict(altura=-0.45)),
    panza=_p((-0.95, 2.10), -10, (0.35, 2.18), 4, (1.66, 0.05, 2.02), -10, {"I": (1.02, 0.34, 0.98), "D": (0.92, -0.33, 1.08)}, {"I": (-0.62, 0.52, 0.86), "D": (-0.70, -0.50, 0.80)},
             mano_a=-66, tal=-20, pata_a=46, pie_a=34, rodilla=0.75, codo=0.35, ladeo=24, giro=-8, cola=dict(altura=0.1)),
)


def mezclar(p, q, k):
    """Pose intermedia. `k` 0 = p, 1 = q (puede pasarse un poco de 1 para el rebote)."""
    if isinstance(p, dict):
        return {n: mezclar(p[n], q.get(n, p[n]), k) for n in p}
    return p + (q - p) * k


def con(p, **cambios):
    """Copia de una pose con cambios. En diccionarios (manos, cola…) pisa solo lo que se pasa."""
    q = {k: ({**v} if isinstance(v, dict) else np.copy(v) if isinstance(v, np.ndarray) else v) for k, v in p.items()}
    for k, v in cambios.items():
        if isinstance(q[k], dict):
            q[k].update({a: (A(*b) if np.ndim(b) else float(b)) for a, b in v.items()} if isinstance(v, dict) else {a: float(v) for a in q[k]})
        else:
            q[k] = A(*v) if np.ndim(v) else float(v)
    return q


# ---------- marcha ----------
MARCHAS = {  # duración del apoyo, zancada de apoyo, altura del vuelo, rebote, fases (atrás I, adelante I, atrás D, adelante D)
    "paso": dict(duty=0.62, zancada=0.98, alza=0.24, rebote=0.030, fases=dict(pI=0.0, mI=0.25, pD=0.5, mD=0.75)),
    "trote": dict(duty=0.46, zancada=1.10, alza=0.36, rebote=0.085, fases=dict(pI=0.0, mD=0.0, pD=0.5, mI=0.5)),
}


def avance(tipo="paso", tamano=2.0):
    """Cuánto avanza el perro por ciclo, en unidades del mundo: `fase = distancia / avance(tipo, D.F["tamano"])` y no patina."""
    m = MARCHAS[tipo]
    return m["zancada"] / m["duty"] * tamano


def pose_marcha(fase, tipo="paso", k=1.0, base=None, **cambios):
    """`fase` en ciclos; `k` 0..1 = cuánto camina (0 = parado en su lugar, para arrancar y frenar)."""
    m, p = MARCHAS[tipo], con(base or POSES["parado"])
    w = 2 * np.pi * fase
    for n, s in LADOS:
        for grupo, ang, dedo, f in (("pies", "tal", "pie_a", "p"), ("manos", "mano_a", "pata_a", "m")):
            u = (fase + 1 - m["fases"][f + n]) % 1.0
            if u < m["duty"]:
                v = u / m["duty"]
                x, z, a, d = m["zancada"] * (0.5 - v), 0.0, 26 * suave(v, 0.55, 1.0) * (1 if grupo == "pies" else -1), 34 * suave(v, 0.72, 1.0)
            else:
                v = (u - m["duty"]) / (1 - m["duty"])
                sv = v * v * (3 - 2 * v)
                x, z = m["zancada"] * (sv - 0.5), m["alza"] * np.sin(np.pi * v) ** 1.15
                a = (26 * (1 - suave(v, 0, 0.6)) if grupo == "pies" else -26 - 52 * np.sin(np.pi * min(1, v * 1.15)) + 26 * suave(v, 0.5, 1))
                d = 34 * (1 - suave(v, 0.3, 1.0)) + 22 * np.sin(np.pi * v)
            lev = 0.10 * suave(u, 0.72 * m["duty"], m["duty"]) * (u < m["duty"]) + 0.10 * (1 - suave(u, m["duty"], m["duty"] + 0.12)) * (u >= m["duty"])
            p[grupo][n] = p[grupo][n] + A(x + (0.05 if grupo == "manos" else -0.02), -s * 0.09, z + lev) * k
            p[ang][n] += a * k
            p[dedo][n] += d * k
    reb = m["rebote"] * k * (np.cos(2 * w + 0.6) if tipo == "paso" else np.cos(2 * w - 2.0))
    p["pel"] = p["pel"] + A(0, reb)
    p["tor"] = p["tor"] + A(0, 0.8 * reb)
    p["cab"] = p["cab"] + A(0.05 * k, 0, 0.5 * reb * (1 if tipo == "trote" else 1.6))
    p["cabeceo"] += k * 1.8 * np.sin(2 * w)
    p["giro_eje"] = k * 3.0 * np.sin(w)
    return con(p, **cambios) if cambios else p


# ---------- cabeza (cráneo = 1, +x trufa) ----------
def _punta(F):
    return 0.80 + 0.90 * F["hocico"]


OJO = A(0.575, 0.335, 0.165)
BISAGRA = A(0.05, 0, -0.30)
DIR_OJO = {L: A(0.885, L * 0.455, 0.06) / np.linalg.norm(A(0.885, 0.455, 0.06)) for L in (1, -1)}


def _sim(p):
    q = p.copy()
    q[..., 1] = np.abs(q[..., 1])
    return q


def _cav(q, F):
    xn = _punta(F)
    c, r = (0.30 + xn - 0.115) / 2, (xn - 0.115 - 0.30) / 2
    return elip(q, (c, 0, -0.545), (r, 0.165 * F["hocico_ancho"], 0.165))


def sdf_cabeza(p, F):
    q, w, xn, b = _sim(p), F["hocico_ancho"], _punta(F), F["belfo"]
    d = elip(q, (-0.10, 0, 0.12), (0.84, 0.70, 0.66))
    d = smin(d, elip(q, (0.12, 0.40, -0.20), (0.56, 0.32, 0.42)), 0.22)  # cachete
    d = smin(d, elip(q, (0.42, 0.24, 0.41), (0.28, 0.24, 0.17)), 0.20)  # ceja
    d = smin(d, elip(q, (0.38, 0, 0.42), (0.27, 0.20, 0.19)), 0.16)  # frente sin surco (si no, parece enojado)
    d = smin(d, elip(q, (-0.62, 0, 0.36), (0.30, 0.16, 0.30)), 0.22)  # occipital
    d = smin(d, caps(q * A(1, 1, 1.0), (0.50, 0, -0.10), (xn - 0.20, 0, -0.165), 0.375 * w, 0.225 * w), 0.13)  # caña
    d = smin(d, caps(q, (0.64, 0.180 * w, -0.32), (xn - 0.17, 0.115 * w, -0.320), 0.215 * b, 0.185 * b), 0.09)  # belfos
    d = smin(d, elip(q, (xn - 0.16, 0, -0.375), (0.165, 0.125 * w, 0.130)), 0.05)  # labio del medio
    d = smax(d, -(np.linalg.norm(q - OJO, axis=-1) - 0.205 * F["ojo"] * 1.03), 0.04)
    return smax(d, -_cav(q, F), 0.045)


def sdf_mandibula(p, F):
    q, w, xn = _sim(p), F["hocico_ancho"], _punta(F)
    x1 = max(xn - 0.26, 0.62)
    d = caps(q * A(1, 1, 1.15), (0.22, 0.24 * w, -0.56), (0.62 * min(1, x1), 0.12 * w, -0.68), 0.155, 0.125)
    d = smin(d, caps(q * A(1, 1, 1.15), (0.55 * min(1, x1), 0.05, -0.68), (x1, 0.03, -0.655), 0.150 * w, 0.120 * w), 0.10)
    return smax(d, -elip(q, ((0.35 + x1) / 2, 0, -0.485), ((x1 - 0.30) / 2 + 0.06, 0.112 * w, 0.085)), 0.03)


GESTOS_CARA = {  # campo de deformación: centro (y simétrico), radio, desplazamiento
    "comisura": (A(0.52, 0.34, -0.44), A(0.34, 0.26, 0.24), A(-0.13, 0.05, 0.13)),
    "ceja": (A(0.60, 0.20, 0.42), A(0.20, 0.16, 0.18), A(-0.02, 0.0, 0.085)),
    "arruga": (A(1.02, 0.18, 0.00), A(0.30, 0.15, 0.15), A(-0.15, 0.03, 0.085)),
    "labio": (A(1.20, 0.26, -0.47), A(0.36, 0.17, 0.15), A(-0.03, 0.045, 0.185)),
    "cachete": (A(0.95, 0.24, -0.34), A(0.36, 0.18, 0.18), A(0.03, 0.075, 0.02)),
}

TIPOS_OREJA = {  # base, dirección de salida, hacia dónde se dobla, largo, ancho, doblez (ángulo a lo largo), dónde empieza
    "semicaida": dict(base=(-0.16, 0.45, 0.60), u=(-0.18, 0.52, 0.84), f=(0.80, 0.52, -0.12), largo=1.14, ancho=0.50, dobla=158, ini=0.20, fin=0.72, punta=1.7),
    "caida": dict(base=(-0.20, 0.52, 0.50), u=(-0.30, 0.86, 0.42), f=(0.20, 0.30, -0.93), largo=1.26, ancho=0.52, dobla=112, ini=0.00, fin=0.34, punta=2.6),
    "erguida": dict(base=(-0.16, 0.42, 0.50), u=(-0.06, 0.40, 0.92), f=(0.62, 0.62, 0.10), largo=0.98, ancho=0.50, dobla=4, ini=0.10, fin=1.0, punta=0.9),
}


class Perro:
    def __init__(self, F=MESTIZO, dens=0.5, detalle=1.0, pos=(0, 0, 0), giro=0.0, semilla=11):
        self.F, self.pel, self.dens = F, F["pelaje"], dens
        self.r, self.rc = np.random.default_rng(semilla), F["cabeza"]
        self.j0 = articulaciones(F)
        self.raiz = e.colgar(bpy.data.objects.new("perro", None))
        self.cab = e.colgar(bpy.data.objects.new("perro_cabeza", None), self.raiz)
        self.man = e.colgar(bpy.data.objects.new("perro_mandibula", None), self.cab)
        self.m_piel = e.mat("piel_perro", rug=0.62, atributo="col")
        self.m_pelo = e.mat_pelo("pelo_perro", rug=0.45, transl=0.18)
        self.m_neg = e.mat("trufa_perro", self.pel.trufa, 0.34, Coat_Weight=0.55, Coat_Roughness=0.16)
        self._cuerpo(dens, detalle)
        self._cabeza(dens, detalle)
        self._ojos()
        self._orejas(dens)
        self._lengua()
        self._collar()
        self._unas()
        self.cara_k, self.vuelo = {}, (0.0, 0.0)
        self.poner(pos, giro)
        self.postura(POSES["parado"])
        self.boca(0)
        self.orejas(0)
        self.ojos()

    # ---- ubicación ----
    def poner(self, pos=(0, 0, 0), giro=0.0, vuelta=0.0, tamano=None, eje_z=0.0):
        """`vuelta` = grados de giro sobre su propio eje largo (180 = panza arriba); `eje_z` = altura de ese eje (en unidades del perro)."""
        t = tamano or self.F["tamano"]
        M = np.eye(4)
        R = rot_z(giro) @ rot_x(vuelta)
        M[:3, :3] = R * t
        M[:3, 3] = A(*pos) + t * (A(0, 0, eje_z) - R @ A(0, 0, eje_z)) if vuelta else A(*pos)
        self.Mr, self.t, self.vuelta = M, t, vuelta
        self.raiz.matrix_world = Matrix(M.tolist())

    def mundo(self, p):
        return self.Mr[:3, :3] @ A(*p) + self.Mr[:3, 3]

    def en_cabeza(self, p, mandibula=False):
        """Punto local de la cabeza → mundo."""
        p = A(*p)
        if mandibula:
            p = rot_y(self.ang) @ (p - BISAGRA) + BISAGRA
        return self.mundo(self.Mc[:3, :3] @ p + self.Mc[:3, 3])

    def trufa(self):
        return self.en_cabeza((_punta(self.F) + 0.10, 0, -0.04))

    # ---- cuerpo ----
    def _cola_reposo(self):
        return curva_cola(self.j0["cba"], self.F["cola"], self.F["cola_largo"], 0.25)

    def _cuerpo(self, dens, det):
        F, pel, r, j = self.F, self.pel, self.r, self.j0
        self.vol = _volumenes(j, F)
        self.cola0 = self._cola_reposo()
        self.rcola = np.linspace(0.125, 0.055, NC + 1) * (0.9 if F["cola"] == "corta" else 1)
        V = [(t, d, k) for _, t, d, _, _, k in self.vol]
        f = lambda p: sdf(p, V, self.cola0, self.rcola)
        lo = np.minimum(self.cola0.min(0), A(-1.6, -0.75, 0)) - 0.2
        hi = np.maximum(self.cola0.max(0), A(1.9, 0.75, 3.25)) + 0.2
        v, c, n = g.malla(f, lo, hi, 0.036 / det)
        v[:, 2] = np.maximum(v[:, 2], 0.0)
        self.huesos0 = self._huesos({**{k: j[k] for k in _TORSO}, **{k + n: j[k] * A(1, s, 1) for k in _PARES for n, s in LADOS}}, self.cola0)
        self.nombres = list(self.huesos0)
        cv = color_cuerpo(v, pel, F) * 0.55
        plant = (v[:, 2] < 0.035)[:, None]
        cv = np.where(plant, A(0.03, 0.024, 0.024), cv)
        self.ob_cuerpo = e.malla_ob("perro_cuerpo", v, c, self.m_piel, cv, self.raiz)
        cu, cua = j["cab"], j["nuca"]
        eje = (cu - cua) / np.linalg.norm(cu - cua)
        peso = lambda p: np.where(p[:, 2] < 0.05, 0, 1) * np.where(np.linalg.norm(p - cu - A(0.02, 0, 0.03), axis=1) < self.rc * 0.62, 0.05, 1)
        P, N = g.sembrar(v, c, n, int(330000 * dens), peso, r)
        W, D, L = 0, 0, 0
        for _, t, dat, fl, la, _ in self.vol:
            w = np.exp(-np.clip(elip(P, *dat) if t == "e" else caps(P, *dat), 0, 2) / 0.035)[:, None]
            W, D, L = W + w, D + w * A(*fl), L + w * la
        fleco = {"sable": 0.30, "enroscada": 0.30, "corta": 0.12}[F["cola"]] * F["pelo"]
        for i in range(NC):
            w = 2.5 * np.exp(-np.clip(caps(P, self.cola0[i], self.cola0[i + 1], self.rcola[i], self.rcola[i + 1]), 0, 2) / 0.02)[:, None]
            d = self.cola0[i + 1] - self.cola0[i]
            d = d / np.linalg.norm(d)
            abajo = np.clip(-N[:, 2:3], 0, 1)
            W, D, L = W + w, D + w * (d - A(0, 0, 0.35) * abajo), L + w * (0.10 + fleco * np.sin(np.pi * min(1, (i + 1.5) / NC * 0.95)) * (0.35 + 0.65 * abajo))
        D, L = D / (W + 1e-9), (L / (W + 1e-9))[:, 0]
        # flecos: pecho, parte de atrás de las patas y muslos
        x, z = P[:, 0], P[:, 2]
        L = L * (1 + 0.55 * suave(-N[:, 0], 0.35, 0.9) * suave(z, 0.55, 0.9) * suave(-z, -1.75, -1.4))
        ax = (P - cua) @ eje
        self.f_collar = 0.50
        L = L * (1 - 0.72 * np.exp(-(((ax - self.f_collar * np.linalg.norm(cu - cua)) / 0.085) ** 2)) * (np.linalg.norm(P - cua - ax[:, None] * eje, axis=1) < 0.6))
        H = g.hebras(P, N, D, L, 5, parado=0.36, caida=0.20, desorden=0.17, r=r)
        H[..., 2] = np.maximum(H[..., 2], 0.004)
        col = color_cuerpo(P, pel, F) * r.uniform(0.76, 1.18, (len(P), 1))
        ancho = 0.0030 * r.uniform(0.7, 1.3, len(P)) * min(2.4, (1 / max(dens, 0.05)) ** 0.5)
        self.ob_pelo = e.pelo_ob("perro_pelo", H, col, ancho, self.m_pelo, self.raiz)
        self.v0, self.H0, self.N0 = v, H, N
        self.Wv, self.Wh = self._pesos(v), self._pesos(P)

    def _huesos(self, j, cola):
        h = dict(grupa=(j["pel"], j["cba"]), flanco=(j["pel"], j["lum"]), lomo=(j["lum"], j["tor"]), pecho=(j["tor"], j["pec"]), cuello=(j["nuca"], j["cab"]))
        for n, _ in LADOS:
            for hn, a, b in _PATA:
                h[hn + n] = (j[a + n], j[b + n])
        for i in range(NC):
            h[f"cola{i}"] = (cola[i], cola[i + 1])
        return h

    def _pesos(self, P, sg=0.060):
        W = np.zeros((len(P), len(self.nombres)), np.float32)
        ix = {n: i for i, n in enumerate(self.nombres)}
        for h, t, d, _, _, k in self.vol:
            dist = elip(P, *d) if t == "e" else caps(P, *d)
            W[:, ix[h]] = np.maximum(W[:, ix[h]], np.exp(-np.clip(dist + 0.02, 0, 3) / (sg if k > 0.05 else 0.03)))
        for i in range(NC):
            dist = caps(P, self.cola0[i], self.cola0[i + 1], self.rcola[i], self.rcola[i + 1])
            W[:, ix[f"cola{i}"]] = np.exp(-np.clip(dist + 0.02, 0, 3) / 0.035)
        # el lado contrario no arrastra
        for n, s in LADOS:
            for hn, *_ in _PATA:
                W[:, ix[hn + n]] *= suave(P[:, 1] * s, -0.06, 0.05)
        return W / (W.sum(1, keepdims=True) + 1e-9)

    # ---- pose ----
    def _articular(self, p):
        """De la pose (pelvis, pecho, cabeza y pies) a todas las articulaciones."""
        j0, F = self.j0, self.F
        f, la = F["patas"], F["largo"]
        dz = (f - 1) * 1.86
        j = {}

        def fijo(cen, ang, refs, base):
            R = rot_y(ang)
            for k in refs:
                for n, s in LADOS if k in _PARES else (("", 1),):
                    j[k + n] = cen + R @ ((j0[k] - j0[base]) * A(1, s, 1))

        esc = lambda q: A(q[0] * la, 0, q[1] * f if q[1] < 1.7 else q[1] + dz)
        pel, tor = esc(p["pel"]), esc(p["tor"])
        # el tronco no se estira: si la pose lo pide más largo o más corto, se acerca la pelvis
        d0, d = np.linalg.norm(j0["tor"] - j0["pel"]), np.linalg.norm(tor - pel)
        if abs(d / d0 - 1) > 0.08:
            pel = tor + (pel - tor) * (d0 * np.clip(d / d0, 0.92, 1.08) / d)
        fijo(pel, p["pel_a"], ("pel", "cba", "cad"), "pel")
        fijo(tor, p["tor_a"], ("tor", "pec", "nuca", "esc", "hom"), "tor")
        t0, t1 = rot_y(p["pel_a"]) @ A(1, 0, 0), rot_y(p["tor_a"]) @ A(1, 0, 0)
        m0 = (j0["pel"] + j0["tor"]) / 2
        j["lum"] = (pel + tor) / 2 + (t0 - t1) * np.linalg.norm(tor - pel) / 8 + (j0["lum"] - m0)
        cz = p["cab"]
        j["cab"] = A(cz[0] * la, cz[1], cz[2] * f if cz[2] < 2.3 else cz[2] + dz)
        baja = suave(j["nuca"][2] - j["cab"][2], -0.25, 0.75)
        j["nuca"] = j["nuca"] + A(0.10, 0, -0.26) * baja
        # el cuello no se estira: la cabeza queda a su distancia
        n0, dn = np.linalg.norm(j0["cab"] - j0["nuca"]), j["cab"] - j["nuca"]
        ln = np.linalg.norm(dn)
        j["cab"] = j["nuca"] + dn / ln * np.clip(ln, 0.80 * n0, 1.28 * n0)
        for n, s in LADOS:
            L = A(1, s, 1)
            esca = lambda q: A(q[0] * la, q[1], q[2] * (f if q[2] > 0.3 else 1))
            man = esca(p["manos"][n])
            mc = rot_y(-p["mano_a"][n]) @ ((j0["mun"] - j0["man"]) * L)
            mun = man + mc
            l1, l2 = np.linalg.norm(j0["cod"] - j0["hom"]), np.linalg.norm(j0["mun"] - j0["cod"])
            v = mun - j["hom" + n]  # el hombro acompaña si la pata queda lejos
            falta = np.linalg.norm(v) - 0.985 * (l1 + l2)
            if falta > 0:
                j["hom" + n] = j["hom" + n] + v / np.linalg.norm(v) * min(falta, 0.22)
            cod, mun2 = ik2(j["hom" + n], mun, l1, l2, -1, s * p["codo"][n])
            j["cod" + n], j["mun" + n] = cod, mun2
            j["man" + n] = mun2 - mc
            j["ded" + n] = j["man" + n] + rot_y(p["pata_a"][n]) @ ((j0["ded"] - j0["man"]) * L)
            met = esca(p["pies"][n])
            mt = rot_y(p["tal"][n] * -1) @ ((j0["tob"] - j0["met"]) * L)
            tob = met + mt
            l1, l2 = np.linalg.norm(j0["rod"] - j0["cad"]), np.linalg.norm(j0["tob"] - j0["rod"])
            rod, tob2 = ik2(j["cad" + n], tob, l1, l2, 1, s * p["rodilla"][n])
            j["rod" + n], j["tob" + n], j["met" + n] = rod, tob2, tob2 - mt
            j["pde" + n] = j["met" + n] + rot_y(p["pie_a"][n]) @ ((j0["pde"] - j0["met"]) * L)
        return j

    def postura(self, p, cola=None, sacude=0.0, torsion=None):
        """Lleva todo el perro a la pose. `cola`: dict(altura, barrido, onda, rulo) o puntos ya calculados. `torsion(x)`: grados de giro del cuerpo
        a lo largo de x (para sacudirse); `p['giro_eje']` = balanceo parejo; `p['respira']` = inflado del pecho."""
        F = self.F
        self.p = p
        j = self._articular(p)
        if isinstance(cola, np.ndarray):
            cu = cola
        else:
            k = {**p["cola"], **(cola or {})}
            R = rot_y(0.55 * p["pel_a"])
            cu = curva_cola(j["cba"], F["cola"], F["cola_largo"], k["altura"], k["barrido"], k.get("rulo"), k["onda"], R @ A(-1, 0, 0), R @ A(0, 0, 1), None if self.vuelta else 0.115)
        self.j, self.cola_p = j, cu
        h = self._huesos(j, cu)
        T = np.zeros((len(self.nombres), 3, 4))
        for i, n in enumerate(self.nombres):
            (a0, b0), (a, b) = self.huesos0[n], h[n]
            F0, F1 = _marco(b0 - a0), _marco(b - a)
            s = np.linalg.norm(b - a) / np.linalg.norm(b0 - a0)
            R = F1 @ F0.T
            T[i, :, :3], T[i, :, 3] = F1 @ np.diag([s, 1, 1]) @ F0.T, a - F1 @ np.diag([s, 1, 1]) @ F0.T @ a0
            self.T = getattr(self, "T", {})
            self.T[n] = (R, a - R @ a0, T[i].copy())
        # volúmenes ya movidos, para acomodar la piel
        V = []
        for hn, t, d, _, _, k in self.vol:
            M = self.T[hn][2]
            if t == "e":
                q = d[2] if len(d) > 2 else np.eye(3)
                V.append((t, (tuple(M[:, :3] @ A(*d[0]) + M[:, 3]), d[1], self.T[hn][0] @ q), k))
            else:
                V.append((t, (tuple(M[:, :3] @ A(*d[0]) + M[:, 3]), tuple(M[:, :3] @ A(*d[1]) + M[:, 3]), d[2], d[3]), k))
        fs = lambda q: sdf(q, V, cu, self.rcola, 0.36)
        res = p["respira"]
        for W, P, ob, pelo in ((self.Wv, self.v0, self.ob_cuerpo, False), (self.Wh, self.H0, self.ob_pelo, True)):
            Mb = (W @ T.reshape(len(T), 12)).reshape(-1, 3, 4)
            q0 = P[:, 0] if pelo else P
            q = np.einsum("nij,nj->ni", Mb[:, :, :3], q0) + Mb[:, :, 3]
            x = q
            for _ in range(2):
                d = fs(x)
                h1 = 0.012
                gr = np.stack([fs(x + h1 * u) - d for u in np.eye(3)], 1) / h1
                gr /= np.linalg.norm(gr, axis=1, keepdims=True) + 1e-6
                x = x - gr * np.clip(d, -0.10, 0.10)[:, None]
            if res:
                b = suave(q0[:, 0], -0.9, 0.0) * suave(-q0[:, 0], -1.05, -0.7) * suave(q0[:, 2], 1.0, 1.4) * suave(-np.abs(q0[:, 1]), -0.6, -0.0)
                x = x + gr * (res * b)[:, None]
            if pelo:
                Q = np.einsum("nij,nkj->nki", Mb[:, :, :3], P - P[:, :1]) + x[:, None]
            else:
                Q = x[:, None]
            Q = self._torcer(Q, p["giro_eje"], torsion)
            if not self.vuelta:
                Q[..., 2] = np.maximum(Q[..., 2], 0.004 if pelo else 0.0)
            if pelo:
                ob.data.attributes["position"].data.foreach_set("vector", Q.astype(np.float32).ravel())
                ob.data.update_tag()
            else:
                ob.data.vertices.foreach_set("co", Q.astype(np.float32).ravel())
                ob.data.update()
        self.torsion = torsion
        self._ajustar_collar(fs)
        self._cab(p["cabeceo"], p["giro"], p["ladeo"])
        self._accesorios()

    def _torcer(self, Q, balanceo, torsion):
        if not balanceo and torsion is None:
            return Q
        x = Q[..., 0]
        a = rad(balanceo * suave(Q[..., 2], 0.4, 1.8) + (torsion(x) * suave(Q[..., 2], 0.35, 1.7) if torsion else 0))
        zc = 1.95 if self.p["pel"][1] > 1.2 else 1.0
        y, z = Q[..., 1], Q[..., 2] - zc
        out = Q.copy()
        out[..., 1], out[..., 2] = y * np.cos(a) - z * np.sin(a), y * np.sin(a) + z * np.cos(a) + zc
        return out

    def _cab(self, cabeceo, giro, ladeo):
        M = np.eye(4)
        M[:3, :3] = (rot_z(giro) @ rot_y(cabeceo) @ rot_x(ladeo)) * self.rc
        M[:3, 3] = self._torcer(self.j["cab"][None], self.p["giro_eje"], self.torsion)[0] + A(0, 0, 0.02)
        self.Mc = M
        self.cab.matrix_basis = Matrix(M.tolist())

    def _accesorios(self):
        for ob, hueso, M0 in self.acc:
            R, t, _ = self.T[hueso]
            M = np.eye(4)
            M[:3, :3], M[:3, 3] = R, t
            if self.torsion or self.p["giro_eje"]:
                c = R @ M0[:3, 3] + t
                M[:3, 3] += self._torcer(c[None], self.p["giro_eje"], self.torsion)[0] - c
            M = M @ M0
            if hueso == "cuello":
                M = M @ self.M_collar
            ob.matrix_basis = Matrix(M.tolist())

    # ---- collar, chapita y uñas ----
    def _collar(self):
        self.acc, self.M_collar = [], np.eye(4)
        a, b = self.j0["nuca"], self.j0["cab"]
        c = a + (b - a) * self.f_collar + A(-0.09, 0, -0.10)
        M0 = np.eye(4)
        E = _marco(b - a)
        M0[:3, :3], M0[:3, 3] = np.stack([E[:, 1], np.cross(E[:, 0], E[:, 1]), E[:, 0]], 1), c
        self.ob_collar = e.colgar(bpy.data.objects.new("perro_collar", None), self.raiz)
        self.acc.append((self.ob_collar, "cuello", M0))
        if not self.F["collar"]:
            return
        esp = 0.5 * (1 + self.F["grueso"])
        ra, u, v = 0.405 * esp, np.linspace(0, 2 * np.pi, 72, endpoint=False), np.linspace(0, 2 * np.pi, 16, endpoint=False)
        U, Vv = np.meshgrid(u, v, indexing="ij")
        sec = lambda t: np.sign(t) * np.abs(t) ** 0.55
        rr = ra + 0.020 * sec(np.cos(Vv))
        self.aro = (np.cos(u), np.sin(u), 0.020 * sec(np.cos(Vv)), 0.048 * sec(np.sin(Vv)))
        P = np.stack([rr * np.cos(U), rr * np.sin(U), 0.048 * sec(np.sin(Vv))], -1).reshape(-1, 3)
        i = np.arange(72 * 16).reshape(72, 16)
        q = np.stack([i, np.roll(i, -1, 0), np.roll(np.roll(i, -1, 0), -1, 1), np.roll(i, -1, 1)], -1).reshape(-1, 4)
        self.ob_aro = e.malla_ob("perro_collar_m", P, q, e.mat("collar_perro", self.F["collar"], 0.55, Sheen_Weight=0.3), None, self.ob_collar)
        m = e.mat("chapita_perro", self.F["chapita"], 0.25, Metallic=1.0)
        P, q = e.torno([(0.0, 0.014), (0.080, 0.014), (0.090, 0.006), (0.090, -0.006), (0.080, -0.014), (0.0, -0.014)], 40)
        lado = -1 if (M0[:3, :3] @ A(0, 1, 0))[2] > 0 else 1  # del lado de abajo del cuello
        self.chapa = e.malla_ob("perro_chapita", P @ rot_x(90).T + A(0, lado * 0.02, 0), q, m, None, self.ob_collar)
        self.chapa_lado = lado
        self.chapa.location = (0, lado * (ra + 0.045), -0.10)

    def _ajustar_collar(self, fs):
        """El aro se apoya en el cuello de cada pose: busca la piel en 72 direcciones."""
        if not self.F["collar"]:
            return
        R, t, _ = self.T["cuello"]
        M0 = self.acc[0][2]
        E, c = R @ M0[:3, :3], R @ M0[:3, 3] + t
        cx, sx, gr, al = self.aro
        rr = np.linspace(0.16, 0.74, 30)
        D = np.stack([cx, sx, 0 * cx], 1) @ E.T
        d = fs(c + rr[None, :, None] * D[:, None])
        fuera = d > 0.012
        k = np.where(fuera.any(1), fuera.argmax(1), len(rr) - 1)
        ra = np.clip(rr[k], 0.26, 0.60)
        w = np.exp(-0.5 * (np.arange(-9, 10) / 4.0) ** 2)
        ra = np.convolve(np.r_[ra[-9:], ra, ra[:9]], w / w.sum(), "valid") + 0.022
        P = np.stack([(ra[:, None] + gr) * cx[:, None], (ra[:, None] + gr) * sx[:, None], al], -1)
        self.ob_aro.data.vertices.foreach_set("co", P.reshape(-1, 3).astype(np.float32).ravel())
        self.ob_aro.data.update()
        j = 18 if self.chapa_lado > 0 else 54
        self.chapa.location = (0, self.chapa_lado * (ra[j] + 0.045), -0.10)

    def _unas(self):
        m = e.mat("una_perro", (0.045, 0.034, 0.030), 0.35)
        u = np.linspace(0, 1, 7)
        P0, q = e.torno([(0.026 * (1 - t) ** 0.7 + 0.0015, 0.105 * t) for t in u], 10)
        P0[:, 0] -= 0.9 * P0[:, 2] ** 2 / 0.105 * 0.35
        P0 = P0 @ rot_y(112).T
        for n, s in LADOS:
            for h, k in (("ma", "ded"), ("pi", "pde")):
                Ps = [P0 + self.j0[k] * A(1, s, 1) + A(0.095 - 0.028 * abs(d), d * 0.066, -0.022) for d in (-1.5, -0.5, 0.5, 1.5)]
                ob = e.malla_ob("perro_unas", np.concatenate(Ps), np.concatenate([q + i * len(P0) for i in range(4)]), m, None, self.raiz)
                self.acc.append((ob, h + n, np.eye(4)))

    # ---- cabeza ----
    def _cabeza(self, dens, det):
        F, pel, r = self.F, self.pel, self.r
        xn, w = _punta(F), F["hocico_ancho"]
        ojo_r = 0.205 * F["ojo"]
        v, c, n = g.malla(lambda p: sdf_cabeza(p, F), (-1.15, -0.95, -0.80), (xn + 0.25, 0.95, 0.95), 0.026 / det)
        cav = lambda p: _cav(_sim(p), F)
        carne, negro = A(0.42, 0.085, 0.085), A(0.018, 0.013, 0.013)
        col = color_cabeza(v, pel, F) * 0.70
        labio = suave(-cav(v), -0.075, -0.030) * suave(v[:, 0], 0.30, 0.50)
        col = _mz(col, negro, labio)
        col[cav(v) < 0.012] = carne
        cuenca = np.linalg.norm(_sim(v) - OJO, axis=1) < ojo_r * 1.10
        col[cuenca] = negro
        self.ob_cab = e.malla_ob("perro_craneo", v, c, self.m_piel, col, self.cab)
        vm, cm, nm = g.malla(lambda p: sdf_mandibula(p, F), (0.0, -0.55, -1.0), (xn + 0.1, 0.55, -0.32), 0.020 / det)
        hueco = lambda p: elip(p, ((0.35 + max(xn - 0.26, 0.62)) / 2, 0, -0.485), ((max(xn - 0.26, 0.62) - 0.30) / 2 + 0.06, 0.112 * w, 0.085))
        colm = color_cabeza(vm, pel, F) * 0.75
        colm = _mz(colm, negro, suave(-hueco(vm), -0.060, -0.025))
        colm[hueco(vm) < 0.012] = carne
        e.malla_ob("perro_mandibula_m", vm, cm, self.m_piel, colm, self.man)

        def peso(p):
            q = _sim(p)
            k = np.linalg.norm(q - OJO, axis=1) > ojo_r * 1.115
            k = k * (cav(p) > 0.050) * (elip(p, (xn + 0.03, 0, -0.045), (0.155, 0.185, 0.135)) > 0)
            return k * (1 + 1.2 * suave(p[:, 0], 0.4, 0.8)) * np.where(p[:, 0] < -0.65, 0.4, 1)

        def pelos(v, c, n, cuantos, peso, padre, nombre):
            P, N = g.sembrar(v, c, n, cuantos, peso, r)
            ay = np.abs(P[:, 1])
            D = P - A(xn + 0.1, 0, -0.02)
            D /= np.linalg.norm(D, axis=1, keepdims=True)
            D += np.stack([-0.3 + 0 * ay, 0 * ay, np.where(P[:, 2] < -0.05, -0.55, 0.08)], 1)
            la = 0.050 + 0.13 * F["pelo"] * suave(-P[:, 0], -0.62, 0.05) + 0.10 * F["pelo"] * suave(ay, 0.40, 0.70) * suave(-P[:, 2], -0.05, 0.40) * suave(-P[:, 0], -0.5, 0.0)
            la = np.where(P[:, 0] > xn - 0.35, 0.038, la)
            la *= 0.42 + 0.58 * suave(np.linalg.norm(_sim(P) - OJO, axis=1), ojo_r * 1.12, ojo_r * 2.2)
            H = g.hebras(P, N, D, la, 5, parado=0.32, caida=0.12, desorden=0.13, r=r)
            cl = color_cabeza(P, pel, F) * r.uniform(0.80, 1.16, (len(P), 1))
            an = 0.0042 * r.uniform(0.7, 1.3, len(P)) * min(2.0, (0.5 / max(dens, 0.05)) ** 0.5)
            return e.pelo_ob(nombre, H, cl, an, self.m_pelo, padre), H

        self.ob_pcab, self.Hc0 = pelos(v, c, n, int(230000 * dens), peso, self.cab, "perro_pelo_cabeza")
        pelos(vm, cm, nm, int(45000 * dens), lambda p: (hueco(p) > 0.050) * 1.0, self.man, "perro_pelo_mandibula")
        self.vc0 = v

        # trufa
        def tr(p):
            q = _sim(p)
            d = elip(q, (xn + 0.01, 0, -0.030), (0.135, 0.185, 0.118))
            d = smin(d, elip(q, (xn + 0.06, 0, -0.115), (0.075, 0.075, 0.090)), 0.06)
            d = smax(d, -elip(q, (xn + 0.150, 0.082, -0.045), (0.060, 0.036, 0.032), rot_z(28)), 0.014)
            d = smax(d, -caps(q, (xn + 0.10, 0.130, -0.055), (xn + 0.0, 0.200, -0.085), 0.020, 0.012), 0.012)
            return smax(d, -caps(q, (xn + 0.155, 0, -0.05), (xn + 0.10, 0, -0.22), 0.010, 0.012), 0.010)

        vn, cn, _ = g.malla(tr, (xn - 0.2, -0.26, -0.26), (xn + 0.24, 0.26, 0.14), 0.009)
        nt = self.m_neg.node_tree
        tx, tc, bu = nt.nodes.new("ShaderNodeTexVoronoi"), nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeBump")
        tx.inputs["Scale"].default_value = 42
        bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 0.35, 0.010
        nt.links.new(tc.outputs["Object"], tx.inputs["Vector"])
        nt.links.new(tx.outputs["Distance"], bu.inputs["Height"])
        nt.links.new(bu.outputs[0], nt.nodes["Principled BSDF"].inputs["Normal"])
        self.ob_trufa = e.malla_ob("perro_trufa", vn, cn, self.m_neg, None, self.cab)

        # bigotes
        m_b = e.mat("bigote_perro", (0.10, 0.08, 0.07) if pel.dibujo != "manchas" else (0.75, 0.72, 0.68), 0.35)
        Hs = []
        for L in (1, -1):
            for i in range(3):
                for k in range(3):
                    b = A(xn - 0.24 - 0.10 * k, L * (0.235 + 0.03 * k) * w, -0.24 - 0.065 * i)
                    d = A(-0.05 - 0.2 * k, L, -0.15 - 0.16 * i) + r.normal(size=3) * 0.06
                    u = np.linspace(0, 1, 10)[:, None]
                    Hs.append(b + d / np.linalg.norm(d) * r.uniform(0.30, 0.46) * u + A(-0.10, 0, -0.10) * u**2)
        e.pelo_ob("perro_bigotes", np.array(Hs), np.ones((len(Hs), 3)) * 0.2, 0.0038, m_b, self.cab, punta=0.1)

        # dientes: colmillos y una fila de chiquitos
        m_d = e.mat("diente_perro", (0.90, 0.86, 0.76), 0.2, Subsurface_Weight=0.2, Subsurface_Scale=0.02)
        P0, q0 = e.torno([(0.034 * (1 - a) ** 0.6 + 0.001, a) for a in np.linspace(0, 1, 8)], 12)
        x1 = max(xn - 0.26, 0.62)
        for L in (1, -1):
            piezas = [(xn - 0.235, 0.105 * w, -0.400, 0.150, -1, self.cab), (x1 - 0.045, 0.092 * w, -0.560, 0.115, 1, self.man)]
            piezas += [(xn - 0.40 - 0.11 * i, (0.135 + 0.012 * i) * w, -0.405, 0.060, -1, self.cab) for i in range(int(4 * min(1, F["hocico"])))]
            piezas += [(x1 - 0.17 - 0.11 * i, (0.108 + 0.010 * i) * w, -0.545, 0.050, 1, self.man) for i in range(int(4 * min(1, F["hocico"])))]
            for x, y, z, la, si, pad in piezas:
                P = P0 * A(1.0, 0.8, la)
                P[:, 0] -= 0.25 * (P[:, 2] / la) ** 2 * la
                P[:, 2] *= si
                e.malla_ob("perro_diente", P + A(x, L * y, z), q0, m_d, None, pad)

    def cara(self, **k):
        """Músculos de la cara 0..1 (o negativos): comisura, ceja, arruga (hocico fruncido), labio (levanta el belfo), cachete (soplido)."""
        self.cara_k.update(k)
        Dv, Dh = np.zeros_like(self.vc0), np.zeros((len(self.Hc0), 3))
        h = self.F["hocico"]
        for n, kk in self.cara_k.items():
            if not kk:
                continue
            c, s, d = GESTOS_CARA[n]
            c = c * A(1 if c[0] < 0.7 else 0.55 + 0.45 * h, 1, 1)
            for P, out in ((self.vc0, Dv), (self.Hc0[:, 0], Dh)):
                q = _sim(P)
                w = np.exp(-np.sum(((q - c) / s) ** 2, 1))[:, None] * kk
                out += w * d * np.stack([np.ones(len(P)), np.sign(P[:, 1]), np.ones(len(P))], 1)
        self.ob_cab.data.vertices.foreach_set("co", (self.vc0 + Dv).astype(np.float32).ravel())
        self.ob_cab.data.update()
        self.ob_pcab.data.attributes["position"].data.foreach_set("vector", (self.Hc0 + Dh[:, None]).astype(np.float32).ravel())
        self.ob_pcab.data.update_tag()

    # ---- boca y lengua ----
    def _lengua(self):
        self.m_len = e.mat("lengua_perro", (0.72, 0.20, 0.21), 0.30, Subsurface_Weight=0.35, Subsurface_Scale=0.04, Coat_Weight=0.5, Coat_Roughness=0.12)
        self.ob_len = None

    def boca(self, abre=0.0, lengua=0.0, comisura=None, rizo=0.0, lado=0.0):
        """`abre` 0..1; `lengua` 0 adentro … 1 bien afuera, colgando; `comisura` −1 corta y tensa … 1 suelta; `rizo` curva la punta hacia arriba (tomar, lamerse); `lado` la corre."""
        F, xn, w = self.F, _punta(self.F), self.F["hocico_ancho"]
        self.ang = -1.6 + 38 * abre
        R, T, Ti = np.eye(4), np.eye(4), np.eye(4)
        R[:3, :3], T[:3, 3], Ti[:3, 3] = rot_y(self.ang), BISAGRA, -BISAGRA
        self.man.matrix_basis = Matrix((T @ R @ Ti).tolist())
        if comisura is not None:
            self.cara(comisura=comisura)
        # lengua en coordenadas de la mandíbula: por el surco y, si sale, cae por adelante
        x1 = max(xn - 0.26, 0.62)
        n, largo_in, fuera = 34, x1 - 0.38, 0.95 * lengua * (0.6 + 0.4 * F["hocico"])
        total = largo_in * (0.80 + 0.20 * min(1, lengua * 4)) + fuera
        s = np.linspace(0, 1, n) * total
        abajo = rot_y(-self.ang) @ np.linalg.inv(self.Mc[:3, :3] / self.rc) @ A(0, 0, -1) if hasattr(self, "Mc") and not getattr(self, "vuelta", 0) else A(0, 0, -1)
        p, d, C, Dd = A(0.38, 0, -0.545), A(1.0, 0, 0.02), [], []
        for i in range(n):
            C.append(p.copy())
            Dd.append(d.copy())
            k = suave(s[i], largo_in * 0.94, largo_in + 0.16)
            meta = A(1, 0, 0.05) * (1 - k) + (abajo * 0.9 + A(0.35 * (1 - s[i] / (total + 1e-6)), 0, 0)) * k
            u = suave(s[i], total - 0.45, total) * rizo * k
            meta = meta * (1 - u) + A(-0.2, 0, 1.0) * u
            d = d + (meta - d) * 0.34
            d /= np.linalg.norm(d)
            p = p + d * total / (n - 1)
        C, Dd = np.array(C), np.array(Dd)
        C[:, 1] += lado * 0.22 * suave(s, largo_in * 0.8, total + 1e-3)
        t = s / total
        an = 0.108 * w * (0.92 + 0.38 * suave(s, largo_in, largo_in + 0.3) * min(1, lengua * 2)) * np.sqrt(np.clip(1 - np.clip((t - 0.86) / 0.145, 0, 1) ** 2, 0, 1)) + 0.002
        es = 0.030 * np.sqrt(np.clip(1 - np.clip((t - 0.88) / 0.125, 0, 1) ** 2, 0, 1)) + 0.002
        fi = np.linspace(0, 2 * np.pi, 20, endpoint=False)
        Nn = np.cross(Dd, A(0, 1, 0)) * -1
        surco = -0.55 * np.exp(-((np.cos(fi) / 0.28) ** 2)) * (np.sin(fi) > 0) + 0.45 * np.cos(fi) ** 2
        P = (C[:, None] + an[:, None, None] * np.cos(fi)[None, :, None] * A(0, 1, 0) + (es[:, None] * (np.sin(fi) + surco)[None])[..., None] * Nn[:, None]).reshape(-1, 3)
        i = np.arange(n * 20).reshape(n, 20)
        q = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)
        if self.ob_len is None:
            self.ob_len = e.malla_ob("perro_lengua", P, q, self.m_len, None, self.man)
        else:
            e.poner_malla(self.ob_len.data, P, q)
        self.punta_lengua = C[-1]

    # ---- ojos ----
    def _ojos(self):
        P, q = e.esfera(140, 90)
        self.oP, self.oang = P, np.arccos(np.clip(P[:, 2], -1, 1))
        self.m_ojo = e.mat("ojo_perro", rug=0.10, atributo="col", Coat_Weight=1.0, Coat_Roughness=0.0, Coat_IOR=1.45)
        self.m_par = e.mat("parpado_perro", rug=0.55, atributo="col")
        self.ojo_r, self.mira, self.B, self.obo, self.lid = 0.205 * self.F["ojo"], {1: (0, 0), -1: (0, 0)}, {}, {}, {}
        bul = 1 + 0.035 * np.exp(-((self.oang / 0.75) ** 4))
        for L in (1, -1):
            f = DIR_OJO[L]
            up = A(0, 0, 1) - f * f[2]
            up /= np.linalg.norm(up)
            self.B[L] = np.stack([np.cross(up, f), up, f], 1)
            self.obo[L] = e.malla_ob("perro_ojo", (P * bul[:, None] * self.ojo_r) @ self.B[L].T + OJO * A(1, L, 1), q, self.m_ojo, self._iris(0.6, L), self.cab)

    def _iris(self, pup, L):
        P = self.oP
        x, y = P[:, 0] - self.mira[L][0], P[:, 1] - self.mira[L][1]
        rr, th = np.hypot(x, y), np.arctan2(y, x)
        iris = A(*self.pel.iris)
        fib = 0.85 + 0.09 * sum(np.sin(th * k + a) for k, a in ((23, 0.4), (41, 2.0), (67, 4.1))) / 1.6
        R = 0.80
        c = iris * (0.38 + 0.42 * suave(rr, 0.30, 0.66))[:, None] * fib[:, None]
        c = c * (1 - 0.88 * suave(rr, R - 0.14, R - 0.01))[:, None]
        c = c * suave(rr, 0.20 + 0.32 * pup, 0.26 + 0.32 * pup)[:, None]
        bl = suave(rr, R, R + 0.035)[:, None]
        c = c * (1 - bl) + A(0.62, 0.55, 0.48) * bl
        c[P[:, 2] < -0.1] = A(0.3, 0.25, 0.2)
        return c

    def mirar_a(self, punto, fuerza=0.60):
        for L in (1, -1):
            cen = self.en_cabeza(OJO * A(1, L, 1))
            R = self.Mr[:3, :3] / self.t @ self.Mc[:3, :3] / self.rc @ self.B[L]
            d = R.T @ (A(*punto) - cen)
            d /= np.linalg.norm(d)
            self.mira[L] = (float(np.clip(d[0] * fuerza, -0.42, 0.42)), float(np.clip(d[1] * fuerza, -0.30, 0.30)))
        self.pupila(getattr(self, "pup", 0.6))

    def pupila(self, k=0.6):
        self.pup = k
        for L in (1, -1):
            me, col = self.obo[L].data, self._iris(k, L)
            me.attributes["col"].data.foreach_set("color", np.concatenate([col, np.ones((len(col), 1))], 1).astype(np.float32).ravel())
            me.update_tag()

    def ojos(self, abre=0.75, contento=0.0, pena=0.0, dureza=0.0, blanco=0.0, un_lado=None):
        """`abre` 0 cerrado … 1 bien abierto; `contento` sube el párpado de abajo; `pena` baja la punta de afuera; `dureza` = mirada fija y tensa;
        `blanco` −1..1 = ojo de ballena: la mirada se va de costado (+ = a su izquierda) y se ve el blanco."""
        if blanco:
            for L in (1, -1):
                self.mira[L] = (self.mira[L][0] * (1 - abs(blanco)) + 0.52 * blanco, self.mira[L][1])
            self.pupila(getattr(self, "pup", 0.6))
        nu, nv, fi = 80, 12, np.linspace(0, 2 * np.pi, 80, endpoint=False)
        u, sy = np.cos(fi), np.sin(fi)
        for L in (1, -1):
            a_ = abre if un_lado is None or un_lado != L else 0.0
            ce, B, cen = min(1.0, a_ / 0.12), self.B[L], OJO * A(1, L, 1)
            arr = rad(2 * ce + 41 * a_) * (1 - np.abs(u) ** 2.0)
            aba = rad(5 * ce + 34 * min(1, a_ * 1.2) * (1 - 0.62 * contento)) * (1 - np.abs(u) ** 2.4)
            yb = np.where(sy >= 0, arr, -aba) + rad(-9 * (1 - a_)) * (1 - np.abs(u) ** 2)
            xb = u * rad(50 + 6 * abs(blanco))
            fuera = u * L  # +1 = punta de afuera
            yb = yb + rad(-9 - 8 * pena + 15 * dureza) * fuera
            if dureza:
                yb = np.where(sy > 0, yb - rad(15 * dureza) * sy, yb)
            V = []
            for i in range(nv):
                w = i / (nv - 1)
                k = w**0.8
                a, b = xb * (1 - k) + u * rad(104) * k, yb * (1 - k) + sy * rad(104) * k
                th = np.hypot(a, b)
                d = np.stack([np.sin(th) * a / (th + 1e-9), np.sin(th) * b / (th + 1e-9), np.cos(th)], 1)
                V.append(d * self.ojo_r * (1.060 + 0.050 * np.sin(min(1, w * 5) * np.pi / 2) - 0.05 * w))
            V = np.concatenate(V) @ B.T + cen
            i = np.arange(nu * nv).reshape(nv, nu)
            q = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)
            w = np.repeat(np.arange(nv) / (nv - 1), nu)
            cc = _mz(color_cabeza(V, self.pel, self.F) * 0.75, A(0.016, 0.011, 0.010), 1 - suave(w, 0.10, 0.24))
            if L not in self.lid:
                self.lid[L] = [e.malla_ob("perro_parpado", V, q, self.m_par, cc, self.cab), None]
            else:
                e.poner_malla(self.lid[L][0].data, V, q, cc)
            rr = np.random.default_rng(5)
            jj = rr.integers(2 * nu, (nv - 2) * nu, 6500)
            Pp = V[jj] + rr.normal(size=(6500, 3)) * 0.006
            Np = Pp - cen
            Np /= np.linalg.norm(Np, axis=1, keepdims=True)
            Dp = Np - B[:, 2] * (Np @ B[:, 2])[:, None] + A(-0.55, 0, 0.12)
            Hp = g.hebras(Pp, Np, Dp, 0.050, 4, parado=0.30, caida=0, desorden=0.12, r=rr)
            if self.lid[L][1] is None:
                cl = color_cabeza(Pp, self.pel, self.F) * rr.uniform(0.72, 1.05, (6500, 1))
                self.lid[L][1] = e.pelo_ob("perro_pelo_parpado", Hp, cl, 0.0036, self.m_pelo, self.cab)
            else:
                self.lid[L][1].data.attributes["position"].data.foreach_set("vector", Hp.astype(np.float32).ravel())
                self.lid[L][1].data.update_tag()

    # ---- orejas ----
    def _orejas(self, dens):
        self.m_or = e.mat("oreja_perro", rug=0.6, atributo="col", Subsurface_Weight=0.3, Subsurface_Scale=0.05)
        r, m = self.r, int(16000 * dens) + 900
        self.or_s, self.or_t = r.uniform(-0.98, 0.98, m), r.uniform(0.0, 0.985, m) ** 0.85
        self.or_ruido, self.or_ob = r.normal(size=(m, 3)), {}

    def _sup_oreja(self, L, s, t, k, vuelo):
        """Superficie de la oreja en (s, t): punto, normal hacia afuera y dirección hacia la punta."""
        o = TIPOS_OREJA[self.F["orejas"]]
        lar, an = o["largo"] * self.F["oreja_largo"], o["ancho"]
        U, Fd = A(*o["u"]) * A(1, L, 1), A(*o["f"]) * A(1, L, 1)
        dobla, ini, fin = o["dobla"], o["ini"], o["fin"]
        if self.F["orejas"] == "erguida":
            U = U + A(-0.62, L * 0.55, -0.42) * max(0, -k) + A(0.16, 0, 0) * max(0, k)
        else:
            U = U + A(-0.75, L * 0.10, -0.60) * max(0, -k) + A(0.12, -L * 0.10, 0.34) * max(0, k)
            Fd = Fd + A(-1.0, 0, -0.35) * max(0, -k) + A(0.35, 0, 0) * max(0, k)
            dobla = dobla * (1 - 0.13 * max(0, k) - 0.18 * max(0, -k))
        U = U / np.linalg.norm(U)
        Fd = Fd - U * (Fd @ U)
        Fd /= np.linalg.norm(Fd)
        Wd = np.cross(U, Fd) * L
        n = 40
        tt = np.linspace(0, 1, n)
        dob = lambda x: rad(dobla * suave(x, ini, fin) + 70 * vuelo[0] * suave(x, 0.15, 0.9))
        fi = dob(tt)
        dirs = np.cos(fi)[:, None] * U + np.sin(fi)[:, None] * Fd + (vuelo[1] * suave(tt, 0.1, 0.8))[:, None] * Wd * L
        dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
        C = A(*o["base"]) * A(1, L, 1) + np.concatenate([np.zeros((1, 3)), np.cumsum((dirs[1:] + dirs[:-1]) / 2 * lar / (n - 1), 0)])
        c = np.stack([np.interp(t, tt, C[:, i]) for i in range(3)], -1)
        d = np.stack([np.interp(t, tt, dirs[:, i]) for i in range(3)], -1)
        W = np.repeat(Wd[None], len(t), 0)
        N = np.cross(d, W) * L
        ancho = an * (0.62 + 0.38 * np.sin(np.clip(t * 2.2, 0, 1) * np.pi / 2)) * np.clip(1 - t ** (o["punta"] + 1.2), 0, 1) ** (0.62 if o["punta"] < 2 else 0.5)
        comba = 0.55 if self.F["orejas"] == "erguida" else 0.26
        P = c + W * (s * ancho * np.cos(s * comba))[:, None] - N * (ancho * comba * s * s * 0.9)[:, None] * (1 if self.F["orejas"] != "erguida" else -1)
        return P, N, d

    def orejas(self, k=0.0, vuelo=(0.0, 0.0), asim=0.0):
        """`k` −1 atrás y pegadas … 0 relajadas … 1 adelante. `vuelo` = (adelante/atrás, costado): inercia al trotar o sacudirse. `asim` separa una de la otra."""
        nu, nv = 17, 26
        S, T_ = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing="ij")
        s, t = S.ravel(), T_.ravel()
        i = np.arange(nu * nv).reshape(nu, nv)
        q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
        for L in (1, -1):
            kk = float(np.clip(k + asim * L, -1, 1))
            P, N, _ = self._sup_oreja(L, s, t, kk, vuelo)
            gr = (0.032 * (1 - 0.5 * t))[:, None]
            # la cara de afuera (con pelo) es la que mira lejos del cráneo
            sg = np.sign(np.mean(np.sum(N * (P - A(-0.1, 0, 0.1)), 1))) or 1
            if self.F["orejas"] == "erguida":
                sg = -1 if np.mean(N[:, 0]) > 0 else 1
            Ve, Vi = P + N * gr * sg, P - N * gr * sg
            V = np.concatenate([Ve, Vi])
            b = np.concatenate([i[0, :], i[1:, -1], i[-1, ::-1][1:], i[::-1, 0][1:]])
            bor = np.stack([b[:-1], b[1:], b[1:] + nu * nv, b[:-1] + nu * nv], 1)
            Q = np.concatenate([q, q[:, ::-1] + nu * nv, bor])
            ce = np.repeat(self.pel.oreja[None] * 0.7, nu * nv, 0)
            ci = _mz(np.repeat(A(0.40, 0.19, 0.15)[None], nu * nv, 0), self.pel.oreja * 0.8, 0.25 + suave(np.abs(s), 0.35, 0.80) + suave(t, 0.45, 0.8))
            Pe, Ne, De = self._sup_oreja(L, self.or_s, self.or_t, kk, vuelo)
            Ne = Ne * sg
            De = De + self.or_ruido * 0.16
            De /= np.linalg.norm(De, axis=1, keepdims=True)
            la = (0.105 * (0.6 + 0.4 * self.F["pelo"]) * (1 + 0.6 * suave(np.abs(self.or_s), 0.7, 1)))[:, None]
            u = np.linspace(0, 1, 4)
            H = np.stack([Pe + Ne * (0.028 + 0.030 * np.sin(x * 2.2)) + De * la * x for x in u], 1)
            if L not in self.or_ob:
                rr = np.random.default_rng(8)
                cl = _mz(np.repeat(self.pel.oreja[None], len(Pe), 0), self.pel.base if self.pel.dibujo != "fuego" else self.pel.manto, 0.75 * (1 - suave(self.or_t, 0.05, 0.45)))
                cl = cl * rr.uniform(0.78, 1.18, (len(Pe), 1))
                self.or_ob[L] = (e.malla_ob("perro_oreja", V, Q, self.m_or, np.concatenate([ce, ci]), self.cab), e.pelo_ob("perro_pelo_oreja", H, cl, 0.0062, self.m_pelo, self.cab))
            else:
                e.poner_malla(self.or_ob[L][0].data, V, Q)
                ob = self.or_ob[L][1]
                ob.data.attributes["position"].data.foreach_set("vector", H.astype(np.float32).ravel())
                ob.data.update_tag()
