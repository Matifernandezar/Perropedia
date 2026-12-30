"""Maquetas didácticas de Perropedia: piezas OPACAS de museo, con corte limpio y colores planos (nunca rayos X ni cuerpos transparentes).

  m = maqueta_hocico(FAMILIA["mestizo"], pos=(0, 0, 3), t=2.2)      # cabeza cortada por la mitad; el corte mira a −y
  m.rotation_euler.z = …                                            # gira sobre el pedestal

Es un esquema: muestra proporciones y recorrido del aire, no una anatomía de cirugía. Lo que se diga de cada parte sale de la fuente del episodio."""
import numpy as np, bpy
import gato3d as g, estudio as e, caninos as C, escenarios_perro as P, escenarios3d as X
from gato3d import A, suave, elip, caps, smin, smax

YESO, CORTE = (0.80, 0.70, 0.55), (0.82, 0.55, 0.34)
HUESO, PALADAR, LENGUA = (0.96, 0.92, 0.80), (0.060, 0.19, 0.34), (0.86, 0.30, 0.27)


def _via_aerea(F):
    """Recorrido del aire en el plano del corte: narina → nariz → garganta → tráquea. Devuelve puntos y radios."""
    xn = C._punta(F)
    corto = 1 - F["hocico"]
    P_ = np.array([(xn + 0.13, -0.05), (xn - 0.10, -0.06), (0.5 * (xn + 0.25), 0.02), (0.22, -0.02), (-0.05, -0.20), (-0.18, -0.52), (-0.24, -0.92)])
    r = np.array([0.050, 0.095, 0.135, 0.115, 0.095, 0.095, 0.105]) * (1 - np.array([0.45, 0.35, 0.40, 0.45, 0.45, 0.15, 0.05]) * np.clip(corto, 0, 1))
    from scipy.interpolate import PchipInterpolator
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]
    s = np.linspace(0, u[-1], 26)
    return np.stack([PchipInterpolator(u, P_[:, 0])(s), 0 * s, PchipInterpolator(u, P_[:, 1])(s)], 1), PchipInterpolator(u, r)(s)


def maqueta_hocico(F, pos=(0, 0, 0), t=2.0, aire=P.TURQUESA, estrecho=None, detalle=1.0):
    """Media cabeza de resina. `aire` = color de la vía aérea; `estrecho` = color para el tramo angosto (por defecto, rojo-naranja si el hocico es corto)."""
    xn = C._punta(F)
    if estrecho is None and F["hocico"] < 0.5:
        estrecho = P.ALERTA
    v0 = e.colgar(bpy.data.objects.new("maqueta", None))
    ruta, rad = _via_aerea(F)

    def cabeza(p):
        cu = caps(p, (-0.30, 0, -0.25), (-0.62, 0, -1.15), 0.50, 0.47)  # arranque del cuello
        return smin(np.minimum(C.sdf_cabeza(p, F), C.sdf_mandibula(p, F)), cu, 0.18)

    def tubo(p):
        d = np.full(p.shape[:-1], 9.0)
        for i in range(len(ruta) - 1):
            d = np.minimum(d, caps(p, ruta[i], ruta[i + 1], rad[i], rad[i + 1]))
        return d

    def cuerpo(p):
        d = smax(cabeza(p), -p[..., 1], 0.012)  # se queda con la mitad de y > 0
        d = smax(d, p[..., 2] * -1 - 1.02, 0.02)
        return smax(d, -tubo(p), 0.015)

    v, c, n = g.malla(cuerpo, (-1.25, -0.1, -1.15), (xn + 0.25, 1.0, 1.0), 0.020 / detalle)
    y, x, z = v[:, 1], v[:, 0], v[:, 2]
    col = np.repeat(A(*YESO)[None], len(v), 0)
    en_corte = np.abs(y) < 0.016
    col[en_corte] = A(*CORTE)
    q = v * A(1, 0, 1)
    lengua = elip(q, (0.04, 0, -0.52), (0.22, 0.2, 0.17))
    paladar = np.minimum(caps(q, (0.36 * (0.4 + 0.6 * F["hocico"]) + 0.05, 0, -0.235), (0.02, 0, -0.34), 0.050, 0.055), caps(q, (0.02, 0, -0.34), (-0.05, 0, -0.44 - 0.07 * (1 - F["hocico"])), 0.055, 0.042))
    huesos = np.minimum(caps(q, (0.36 * (0.4 + 0.6 * F["hocico"]) + 0.05, 0, -0.235), (xn - 0.20, 0, -0.275), 0.034, 0.030), np.abs(elip(q, (-0.20, 0, 0.20), (0.62, 0.5, 0.44))) - 0.030)
    cerebro = elip(q, (-0.20, 0, 0.20), (0.57, 0.5, 0.39))
    libre = tubo(q) > 0.028
    for d, cc in ((cerebro, (0.86, 0.43, 0.30)), (huesos, HUESO), (lengua, LENGUA), (paladar, PALADAR)):
        k = en_corte & (d < 0) & libre
        col[k] = A(*cc)
    trufa = elip(C._sim(v), (xn + 0.01, 0, -0.030), (0.16, 0.21, 0.14)) < 0.0
    m = e.mat("resina", rug=0.42, atributo="col", Coat_Weight=0.25, Coat_Roughness=0.25)
    e.malla_ob("maqueta_m", v * t, c, m, col, v0)
    # trufa y ojo, macizos
    ne = e.mat("maqueta_n", (0.030, 0.028, 0.030), 0.30, Coat_Weight=0.4)
    vt, ct, _ = g.malla(lambda p: smax(smax(elip(p, (xn + 0.02, 0, -0.030), (0.140, 0.190, 0.120)), -p[..., 1], 0.01), -tubo(p), 0.01), (xn - 0.2, -0.05, -0.25), (xn + 0.25, 0.3, 0.15), 0.010)
    e.malla_ob("maqueta_trufa", vt * t, ct, ne, None, v0)
    # lengua: pieza aparte, apoyada en la boca
    x1 = max(xn - 0.34, 0.50)
    vl, cl, _ = g.malla(lambda p: smax(np.minimum(smin(caps(p, (0.05, 0, -0.52), (x1 * 0.6, 0, -0.505), 0.115, 0.095), caps(p, (x1 * 0.6, 0, -0.505), (x1, 0, -0.53), 0.095, 0.050), 0.05), 9.0), -(p[..., 1] - 0.006), 0.006), (-0.2, -0.05, -0.8), (x1 + 0.2, 0.25, -0.3), 0.012)
    e.malla_ob("maqueta_lengua", vl * t, cl, e.mat("lengua_m", LENGUA, 0.4, Coat_Weight=0.3), None, v0)
    # vía aérea: canal macizo de color, apenas hundido en el corte
    va, ca, _ = g.malla(lambda p: smax(tubo(p) + 0.004, -(p[..., 1] - 0.012), 0.004), (-0.6, -0.05, -1.05), (xn + 0.25, 0.25, 0.3), 0.012)
    colv = np.repeat(A(*aire)[None], len(va), 0)
    if estrecho is not None:
        k = suave(va[:, 0], 0.10, 0.17)[:, None]
        colv = colv * (1 - k) + A(*estrecho) * k
    e.malla_ob("maqueta_aire", va * t, ca, e.mat("aire", rug=0.35, atributo="col", Coat_Weight=0.4), colv, v0)
    v0.location = pos
    return v0


def puntos_hocico(F, t=2.0):
    """Dónde cae cada parte (coordenadas de la maqueta, sin girar): para rótulos y cámara."""
    xn = C._punta(F)
    return {k: A(*p) * t for k, p in dict(narina=(xn + 0.13, 0, -0.05), nariz=(0.5 * (xn + 0.25), 0, 0.02), paladar=(0.02, 0, -0.34), garganta=(-0.12, 0, -0.38), lengua=(0.35, 0, -0.52), traquea=(-0.22, 0, -0.85)).items()}


def exhibidor(fichas, t=2.1, giro=0.0, **k):
    """Mueble de museo: panel azul acero sobre pedestal crema, con un estante por cabeza (la primera, arriba). Devuelve las maquetas."""
    n, paso = len(fichas), 2.42 * t
    z0, cre, ace = P.pedestal((0, 0.6, 0), 4.4, 0.8), e.mat("estante", P.CREMA, 0.45), e.mat("panel", (0.030, 0.105, 0.20), 0.55)
    X.caja((0, 2.3, z0 + paso * n / 2 + 0.2), (7.8, 0.35, paso * n + 0.4), ace, 0.12)
    ms = []
    for i, F in enumerate(fichas):
        z = z0 + paso * (n - 1 - i)
        if i < n - 1:
            X.caja((0, 0.55, z - 0.13), (7.8, 3.5, 0.26), cre, 0.08)
        m = maqueta_hocico(F, (-0.55 * t + 0.35, 0.1, z + 1.02 * t), t, **k)
        m.rotation_euler.z = np.radians(giro)
        ms.append(m)
    return ms


# ---------- cerebro que mueve la cola ----------
class MaquetaCerebro:
    """Dos mitades de cerebro de resina mate, vistas desde ATRÁS (la izquierda del perro a la izquierda de la pantalla), unidas por cordones que se cruzan a
    una palanca con una cola. `tirar(k)`: k = 1, la mitad izquierda (ámbar) tira y la cola va a la derecha; k = −1, la derecha (azul acero) y va a la izquierda.
    Es un esquema del control cruzado, no una anatomía. `pos` = apoyo; mide ≈ 8,6·t de alto."""

    def __init__(self, pos=(0, 0, 0), t=1.0, izq=P.AMBAR, der=(0.055, 0.19, 0.36), cola=(0.52, 0.255, 0.080)):
        import cosas3d as K
        self.r = K.vacio("maqueta_cerebro", pos)
        self.r.scale = (t, t, t)
        br, cr = e.mat("bronce_mc", (0.72, 0.48, 0.20), 0.28, Metallic=1.0), e.mat("resina_c", YESO, 0.55)
        zc = 6.9  # centro del cerebro
        self.mitad = {}
        for n, s, col in (("I", -1, izq), ("D", 1, der)):
            def f(q, s=s):
                w = q * A(s, 1, 1)
                d = smin(elip(w, (0.72, 0.10, 0.05), (0.74, 1.42, 0.92)), elip(w, (0.86, -0.30, -0.30), (0.66, 0.80, 0.62)), 0.25)
                m = g.ruido3(w + 3, 3.3)
                d = d - 0.075 + 0.15 * np.exp(-((m / 0.20) ** 2)) + 0.07 * np.exp(-((g.ruido3(w + 9, 4.6) / 0.16) ** 2))  # surcos
                return smax(d, 0.055 - w[..., 0], 0.06)
            v, c, _ = g.malla(f, (-1.75, -1.6, -1.15), (1.75, 1.75, 1.15), 0.034)
            h = K.vacio(f"mitad{n}", (0, 0, zc), self.r)
            e.malla_ob(f"hemisferio{n}", v, c, e.mat(f"resina{n}", col, 0.46, Coat_Weight=0.15, Coat_Roughness=0.4), padre=h)
            self.mitad[n] = h

        def cere(q):
            return elip(q, (0, -1.22, -0.62), (0.74, 0.46, 0.44)) + 0.022 * np.sin(q[..., 2] * 34 + 2.0 * q[..., 1])
        v, c, _ = g.malla(cere, (-0.9, -1.8, -1.2), (0.9, -0.6, 0.0), 0.030)
        e.malla_ob("cerebelo", v + A(0, 0, zc), c, cr, padre=self.r)
        X.tubo([(0, -0.55, zc - 0.7), (0, -0.62, zc - 1.15), (0, -0.55, zc - 1.7)], [0.34, 0.27, 0.20], cr, 32, "tronco").parent = self.r
        X.tubo([(0, 0.35, 0), (0, 0.35, zc - 0.55)], 0.13, br, 24, "columna").parent = self.r
        X.tubo([(0, 0.35, 3.15), (0, -1.55, 3.15)], 0.10, br, 20, "eje").parent = self.r
        a = np.linspace(0, 2 * np.pi, 40)
        self.zx, self.zb = zc - 1.95, 3.15
        X.tubo(np.stack([0.24 * np.cos(a), 0 * a - 1.62, self.zx + 0.24 * np.sin(a)], 1), 0.045, br, 12, "aro").parent = self.r
        X.tubo([(0, 0.35, self.zx + 0.24), (0, -1.62, self.zx + 0.24)], 0.05, br, 12, "brazo").parent = self.r
        # palanca y cola
        self.pal = K.vacio("palanca", (0, -1.62, self.zb), self.r)
        X.tubo([(-1.62, 0, 0), (1.62, 0, 0)], 0.115, br, 24, "barra").parent = self.pal
        for s in (-1, 1):
            X.bola((s * 1.62, 0, 0), 0.20, br).parent = self.pal
        X.bola((0, -0.06, 0), 0.27, br).parent = self.pal
        u = np.linspace(0, 1, 60)
        C_ = np.stack([0 * u, -0.10 - 0.95 * u ** 1.9, -0.05 - 2.95 * u + 0.62 * u ** 3], 1)
        ra = np.interp(u, [0, 0.12, 0.35, 0.60, 0.82, 0.95, 1], [0.24, 0.25, 0.34, 0.40, 0.31, 0.14, 0.05])

        def cola_sdf(q):
            d = np.full(q.shape[:-1], 9.0)
            for i in range(0, 59, 3):
                d = np.minimum(d, caps(q, C_[i], C_[min(59, i + 3)], ra[i], ra[min(59, i + 3)]))
            n = np.arctan2(q[..., 0], q[..., 1])
            return d + (0.045 * np.sin(8 * n + 3.4 * q[..., 2]) + 0.025 * np.sin(13 * n - 5.0 * q[..., 2])) * suave(-q[..., 2], 0.15, 0.9)  # mechones tallados
        v, c, _ = g.malla(cola_sdf, (-0.8, -1.6, -3.0), (0.8, 0.5, 0.4), 0.034)
        e.malla_ob("cola_maqueta", v, c, e.mat("resina_cola", cola, 0.55), padre=self.pal)
        # cordones de tela: mitad → aro → palanca del otro lado
        P_, q = e.torno([(1, 0), (1, 1)], 20)
        self.cor = {}
        for n, col in (("I", izq), ("D", der)):
            m = X._tela(f"cordon{n}", tuple(min(1, x * 1.05 + 0.02) for x in col))
            self.cor[n] = [e.malla_ob(f"cordon{n}{k}", P_, q, m, padre=self.r) for k in range(2)]
        self.zc = zc
        self.tirar(0)

    @staticmethod
    def _vara(ob, a, b, r):
        from mathutils import Matrix, Vector
        a, b = Vector(a), Vector(b)
        d = b - a
        ob.matrix_local = Matrix.Translation(a) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((r, r, d.length, 1))

    def tirar(self, k):
        th = np.radians(27 * k)
        self.pal.rotation_euler = (0, -th, 0)  # + = la punta de la cola hacia +x (la derecha del perro)
        for n, s in (("I", -1), ("D", 1)):
            f = max(0.0, -s * k)  # cuánto tira esta mitad
            self.mitad[n].location = (s * 0.02, 0, self.zc + 0.16 * f)
            self.mitad[n].scale = [1 + 0.035 * f] * 3
            a = A(s * 1.02, -1.18, self.zc - 0.52 + 0.16 * f)
            m = A(s * -0.02, -1.62 - 0.05 * s, self.zx + 0.02 * s)
            b = A(-s * 1.62 * np.cos(th), -1.62 - 0.05 * s, self.zb - s * 1.62 * np.sin(th) + 0.12)
            self._vara(self.cor[n][0], a, m, 0.066)
            self._vara(self.cor[n][1], m, b, 0.066)
