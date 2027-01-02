"""Primeros auxilios y calor, a escala del perro (1 unidad = 10 cm). Piezas genéricas, opacas y sin marcas:
  `Mojado` (pelo que se moja de verdad), `Chorro` + `Goteo` + `charco` (agua), `manguera`, `canilla`, `Baba`, `Encias`, `ToallaLomo`, `ManoAgarra`,
  `telefono`, `Ficha` (moneda con número), `Cintas` (aire), `ventilador_pie`, `patio_toldo` (sombra), `manta_camilla`, `gota_escultura`, `autito`, `botella`, `cuenco_plegable`."""
import numpy as np, bpy
from mathutils import Matrix, Vector
import estudio as e, gato3d as g, escenarios3d as X, escenarios_perro as P, cosas3d as K
from gato3d import A, suave, smin, caps, elip

PI2 = 2 * np.pi
AGUA_CLARA = (0.72, 0.93, 0.97)


def _pon(ob, V, q, col=None):
    e.poner_malla(ob.data, V, q, col)
    ob.data.update_tag()


def _vacia(nombre, m):
    return e.malla_ob(nombre, np.zeros((3, 3)), np.array([[0, 1, 2]]), m)


def _cola_tubo(C, r, nu=14):
    """Tubo de radio variable a lo largo de C: vértices y caras (punta y cola cerradas si r llega a ~0)."""
    C, r = np.asarray(C, float), np.broadcast_to(np.asarray(r, float), len(C))
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    ref = A(0, 0, 1) if abs(T[:, 2]).mean() < 0.8 else A(0, 1, 0)
    a = np.cross(T, ref)
    a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-9
    b = np.cross(a, T)
    th = np.linspace(0, PI2, nu, endpoint=False)
    V = (C[:, None] + r[:, None, None] * (np.cos(th)[None, :, None] * a[:, None] + np.sin(th)[None, :, None] * b[:, None])).reshape(-1, 3)
    i = np.arange(len(C) * nu).reshape(len(C), nu)
    return V, np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)


def mat_agua_clara(nombre="agua_v", blanco=0.16, col=(0.80, 0.95, 1.0), fondo=AGUA_CLARA):
    """Agua que se ve sobre fondos claros: vidrio con un poco de brillo blanco. Sombra suave."""
    m = e.mat_agua(nombre, fondo, 0.02)
    nt = m.node_tree
    sal = nt.nodes["Material Output"] if "Material Output" in nt.nodes else next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    viejo = sal.inputs[0].links[0].from_socket
    d, mx = nt.nodes.new("ShaderNodeBsdfPrincipled"), nt.nodes.new("ShaderNodeMixShader")
    d.inputs["Base Color"].default_value = (*col, 1)
    d.inputs["Roughness"].default_value = 0.08
    mx.inputs[0].default_value = blanco
    nt.links.new(viejo, mx.inputs[1])
    nt.links.new(d.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], sal.inputs[0])
    return m


# ---------- pelo mojado ----------
class Mojado:
    """Moja el cuerpo por zonas: el pelo se oscurece, se aplasta, se junta en mechones y brilla. `poner(w)`: `w(p)` recibe los puntos del cuerpo EN REPOSO
    (x −1,2 grupa … 1,2 cuello; z 0 … 3; unidades del perro) y devuelve 0..1. Llamar ANTES de `actuar`. La cabeza nunca se moja."""

    def __init__(self, D, mechones=5200, oscuro=0.46):
        from scipy.spatial import cKDTree
        self.D, self.osc = D, oscuro
        self.H, N = D.H0.copy(), D.N0
        B = self.H[:, 0]
        off = self.H - B[:, None]
        fl = off - N[:, None] * (off * N[:, None]).sum(-1, keepdims=True) * 0.80
        rn = np.random.default_rng(3)
        c = rn.choice(len(B), min(mechones, len(B)), replace=False)
        k = c[cKDTree(B[c]).query(B)[1]]
        u = (np.linspace(0, 1, self.H.shape[1]) ** 1.1)[None, :, None] * 0.80
        self.Hm = B[:, None] + fl * (1 - u) + (fl[k] * 1.12 + (B[k] - B)[:, None] + N[k][:, None] * 0.020) * u
        n = len(B)
        self.col = np.empty(n * 4, np.float32)
        D.ob_pelo.data.attributes["col"].data.foreach_get("color", self.col)
        self.col = self.col.reshape(n, 4)
        self.cv = np.empty(len(D.v0) * 4, np.float32)
        D.ob_cuerpo.data.attributes["col"].data.foreach_get("color", self.cv)
        self.cv = self.cv.reshape(-1, 4)
        self.at = D.ob_pelo.data.attributes.new("moj", "FLOAT", "CURVE")
        nt = D.m_pelo.node_tree
        a, mr = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeMapRange")
        a.attribute_name = "moj"
        mr.inputs[3].default_value, mr.inputs[4].default_value = 0.45, 0.17
        nt.links.new(a.outputs["Fac"], mr.inputs[0])
        nt.links.new(mr.outputs[0], nt.nodes["Principled BSDF"].inputs["Roughness"])

    def poner(self, w):
        D = self.D
        k = np.clip(w(self.H[:, 0]), 0, 1)
        D.H0 = self.H + (self.Hm - self.H) * k[:, None, None]
        c = self.col.copy()
        c[:, :3] *= (1 - self.osc * k)[:, None]
        D.ob_pelo.data.attributes["col"].data.foreach_set("color", c.ravel())
        D.ob_pelo.data.attributes["moj"].data.foreach_set("value", k.astype(np.float32))
        kv = np.clip(w(D.v0), 0, 1)
        c = self.cv.copy()
        c[:, :3] *= (1 - self.osc * kv)[:, None]
        D.ob_cuerpo.data.attributes["col"].data.foreach_set("color", c.ravel())


def zona_mojada(p, cuello=1.0, tronco=1.0, panza=1.0):
    """Cuello, tronco y panza (sin cabeza, cola ni patas de abajo), cada uno 0..1."""
    x, z = p[:, 0], p[:, 2]
    bor = 0.10 * np.sin(x * 11 + p[:, 1] * 7) + 0.06 * np.sin(x * 23 + 1)
    cu = suave(x, 0.72, 0.95) * suave(-z + 0.55 * (x - 1.0), -2.86, -2.62)
    tr = suave(x, -1.28 + bor * 0.5, -0.98) * suave(-x, -1.02, -0.80) * suave(z, 1.52 + bor, 1.72)
    pa = suave(x, -1.10, -0.80) * suave(-x, -0.96, -0.74) * suave(z, 1.10 + bor, 1.36) * suave(-z, -1.90, -1.62)
    return np.maximum.reduce([cu * cuello, tr * tronco, pa * panza])


# ---------- agua ----------
class Chorro:
    """Chorro de canilla (sin presión) de `a` a `b`, con salpicaduras que rebotan. `poner(a, b, t, k)`: `k` 0..1 abre la canilla."""

    def __init__(self, r=0.17, gotas=150, piso=0.0, semilla=1):
        m = mat_agua_clara()
        self.r, self.n, self.piso, self.s = r, gotas, piso, semilla
        self.ob, self.go = _vacia("chorro", m), _vacia("salpica", m)
        self.E = e.esfera(10, 7)

    def poner(self, a, b, t, k=1.0, normal=(0.1, -0.55, 1.0), sale=None):
        for o in (self.ob, self.go):
            o.hide_render = bool(k < 0.03)
        if k < 0.03:
            return
        a, b = A(*a), A(*b)
        u = np.linspace(0, 1, 54)
        d = A(*sale) if sale is not None else (b - a) * A(1.35, 1.35, 0.35)
        C = a + d * u[:, None] + (b - a - d) * (u**2)[:, None]
        C[:, 1] += 0.030 * np.sin(13 * u - 21 * t) * u
        C[:, 0] += 0.026 * np.sin(17 * u - 25 * t + 1) * u
        r = self.r * k**0.5 * (1 + 0.13 * np.sin(19 * u - 34 * t) + 0.08 * np.sin(41 * u - 47 * t)) * (1 - 0.20 * u) * (1 + 1.5 * suave(u, 0.94, 1.0))
        _pon(self.ob, *_cola_tubo(C, r, 18))
        n = A(*normal) / np.linalg.norm(normal)
        V, Q = [], []
        T = 0.34
        for i in range(int(self.n * k)):
            f = t / T + i / self.n * 7.13
            rn = np.random.default_rng((self.s, i, int(np.floor(f))))
            ed = (f - np.floor(f)) * T
            v = n * rn.uniform(3, 12) + rn.normal(size=3) * A(5.0, 3.2, 3.0)
            p = b + rn.normal(size=3) * 0.16 + v * ed + A(0, 0, -49) * ed * ed
            if p[2] < self.piso + 0.03:
                continue
            vv = v + A(0, 0, -98) * ed
            sp = np.linalg.norm(vv)
            R = np.array((Vector(vv / (sp + 1e-9))).to_track_quat("Z", "Y").to_matrix())
            tam = rn.uniform(0.018, 0.060) * (1 - 0.3 * ed / T)
            V.append((self.E[0] * A(tam, tam, tam * (1 + 0.055 * sp))) @ R.T + p)
            Q.append(self.E[1] + len(self.E[0]) * (len(V) - 1))
        if V:
            _pon(self.go, np.concatenate(V), np.concatenate(Q))


class Goteo:
    """Gotas que caen desde una lista de puntos (la panza, el borde del lomo). `poner(puntos, t, k)`."""

    def __init__(self, n=46, semilla=5, piso=0.0):
        self.ob, self.n, self.s, self.piso, self.E = _vacia("goteo", mat_agua_clara("agua_g")), n, semilla, piso, e.esfera(10, 7)

    def poner(self, puntos, t, k=1.0):
        pu = np.asarray(puntos, float)
        V, Q = [], []
        for i in range(int(self.n * k)):
            T = 0.50 + 0.25 * ((i * 0.618) % 1)
            f = t / T + i * 0.377
            rn = np.random.default_rng((self.s, i, int(np.floor(f))))
            ed = (f - np.floor(f)) * T
            p = pu[rn.integers(0, len(pu))] + rn.normal(size=3) * A(0.10, 0.05, 0.02) + A(0, 0, -49 * max(0, ed - 0.12) ** 2)
            if p[2] < self.piso + 0.03:
                continue
            tam = rn.uniform(0.030, 0.055) * min(1, ed / 0.10)
            V.append(self.E[0] * A(tam, tam, tam * (1.15 + 2.2 * max(0, ed - 0.12))) + p)
            Q.append(self.E[1] + len(self.E[0]) * (len(V) - 1))
        self.ob.hide_render = not V
        if V:
            _pon(self.ob, np.concatenate(V), np.concatenate(Q))


class Charco:
    """Charco que crece en el piso. `poner(k)`."""

    def __init__(self, c=(0, 0, 0), rx=3.6, ry=1.9, semilla=2):
        m = e.mat("charco", (0.11, 0.055, 0.040), 0.05, Alpha=0.52, Coat_Weight=1.0, Coat_Roughness=0.03)  # piso mojado: oscurece y brilla
        self.c, self.t, a = A(*c), A(rx, ry), np.linspace(0, PI2, 120, endpoint=False)
        bo = 1 + 0.13 * np.sin(3 * a + semilla) + 0.08 * np.sin(5 * a + 2 * semilla) + 0.04 * np.sin(11 * a)
        rr = A(0, 0.5, 0.9, 0.97, 1.0)
        self.V = np.concatenate([np.stack([r * bo * np.cos(a) * rx, r * bo * np.sin(a) * ry, 0 * a + z], 1) for r, z in zip(rr, (0.040, 0.040, 0.038, 0.030, 0.006))])
        i = np.arange(5 * 120).reshape(5, 120)
        self.ob = e.malla_ob("charco", self.V, np.stack([i[:-1], i[1:], np.roll(i, -1, 1)[1:], np.roll(i, -1, 1)[:-1]], -1).reshape(-1, 4), m)
        self.ob.location = c

    def poner(self, k):
        self.ob.hide_render = bool(k < 0.03)
        self.ob.scale = (max(0.01, k), max(0.01, k), 1)


def manguera(puntos, r=0.15, col=P.TURQUESA, pico=True, ob=None):
    """Manguera de jardín lisa por esos puntos (curva suave); termina en un pico de bronce. Devuelve los objetos para rehacerla en cada cuadro."""
    from scipy.interpolate import CubicSpline
    Q = np.asarray(puntos, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    C = CubicSpline(s, Q)(np.linspace(0, s[-1], 110))
    V, q = _cola_tubo(C, r, 18)
    d = (C[-1] - C[-3]) / np.linalg.norm(C[-1] - C[-3])
    Vp, qp = _cola_tubo(np.stack([C[-1] - d * 0.12, C[-1] + d * 0.02, C[-1] + d * 0.03, C[-1] + d * 0.34, C[-1] + d * 0.36, C[-1] + d * 0.30]), A(r * 1.05, r * 1.30, r * 1.30, r * 1.22, r * 1.0, r * 0.92), 24)
    if ob is None:
        ob = (e.malla_ob("manguera", V, q, e.mat("manguera", col, 0.38, Coat_Weight=0.3)), e.malla_ob("pico", Vp, qp, e.mat("bronce_pico", (0.78, 0.52, 0.20), 0.24, Metallic=1.0)))
    else:
        _pon(ob[0], V, q)
        _pon(ob[1], Vp, qp)
    return ob, C[-1] + d * 0.34, d


def canilla(c, giro=-90, t=1.0):
    """Canilla de bronce en un pilar de ladrillo bajo. Devuelve la boca (donde se enchufa la manguera)."""
    x, y, z = c
    X.caja((x, y, 3.6), (3.2, 3.2, 7.2), X.mat_ruido("pilar", (0.62, 0.56, 0.47), (0.76, 0.70, 0.60), 3, 0.85, 0.3), 0.10)
    X.caja((x, y, 7.35), (3.8, 3.8, 0.4), P.mat_baldosa("tapa_pilar", (0.40, 0.150, 0.080), (0.54, 0.235, 0.130), (0.36, 0.30, 0.24), 1.9, 1.9), 0.08)
    br = e.mat("bronce_can", (0.78, 0.52, 0.20), 0.24, Metallic=1.0)
    y0 = y - 1.6
    X.tubo([(x, y0 + 0.1, 5.4), (x, y0 - 0.9, 5.4)], 0.20, br, 20, "canilla")
    X.tubo([(x, y0 - 0.55, 5.4), (x, y0 - 1.0, 5.36), (x, y0 - 1.22, 5.1), (x, y0 - 1.25, 4.75)], 0.17, br, 18, "canilla")
    X.tubo([(x, y0 - 0.45, 5.5), (x, y0 - 0.45, 6.0)], 0.10, br, 14, "canilla")
    for s in (0, 90):
        a = np.radians(s + 20)
        X.tubo([(x - 0.42 * np.cos(a), y0 - 0.45 - 0.42 * np.sin(a), 6.02), (x + 0.42 * np.cos(a), y0 - 0.45 + 0.42 * np.sin(a), 6.02)], 0.085, e.mat("llave_can", P.TURQUESA, 0.35, Coat_Weight=0.4), 12, "llave")
    return A(x, y0 - 1.25, 4.72)


# ---------- señales en la cara ----------
class Baba:
    """Hilos de baba espesa que cuelgan del labio de abajo. `poner(k, t)` después de `actuar`: k = largo 0..1."""

    def __init__(self, D, puntos=((0.66, 0.24, -0.58), (0.80, -0.20, -0.60)), largo=0.95):
        self.D, self.pu, self.la = D, puntos, largo
        m = mat_agua_clara("baba", 0.55, (0.96, 0.97, 0.95), (0.97, 0.98, 0.97))
        self.ob = [_vacia("baba", m) for _ in puntos]

    def poner(self, k, t):
        for i, (o, p) in enumerate(zip(self.ob, self.pu)):
            o.hide_render = bool(k < 0.03)
            if k < 0.03:
                continue
            c = self.D.en_cabeza(p, mandibula=True)
            u = np.linspace(0, 1, 40)
            L = self.la * k * (1.0 if i == 0 else 0.62) * (1 + 0.07 * np.sin(2.1 * t + i))
            r = 0.040 * (1 - 0.62 * np.sin(np.pi * np.clip(u * 1.1, 0, 1))) + 0.030 * np.exp(-(((u - 0.93) / 0.06) ** 2))
            r = r * np.sqrt(np.clip((1.002 - u) / 0.05, 0, 1)) + 0.002
            C = c + np.stack([0.10 * np.sin(4.6 * t + i) * u**2, 0.05 * np.sin(3.9 * t + 1 + i) * u**2, 0.06 - L * u], 1)
            _pon(o, *_cola_tubo(C, r, 14))


class Encias:
    """Encías a la vista (dos arcos sólidos, arriba y abajo). `rojo(k)`: 0 = rosa sano … 1 = rojo intenso."""

    def __init__(self, D):
        import caninos as C
        xn, w = C._punta(D.F), D.F["hocico_ancho"]
        x1 = max(xn - 0.26, 0.62)
        self.m = e.mat("encia_perro", (0.72, 0.28, 0.27), 0.22, Coat_Weight=0.8, Coat_Roughness=0.06, Subsurface_Weight=0.25, Subsurface_Scale=0.03)
        t = np.linspace(-1, 1, 41)
        for x0, xf, an, z, r, pad in ((xn - 0.215, 0.30, 0.152, -0.372, 0.040, D.cab), (x1 - 0.02, 0.36, 0.128, -0.580, 0.036, D.man)):
            s = np.sign(t) * np.abs(t) ** 0.75
            C_ = np.stack([xf + (x0 - xf) * np.sqrt(np.clip(1 - np.abs(t) ** 3.2, 0, 1)), an * w * s, z + 0 * t], 1)
            V, q = _cola_tubo(C_, r, 12)
            e.malla_ob("encia_perro", V, q, self.m, padre=pad)

    def rojo(self, k):
        self.m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*(A(0.72, 0.28, 0.27) * (1 - k) + A(0.74, 0.018, 0.022) * k), 1)


# ---------- toalla ----------
class ToallaLomo:
    """Toalla que baja sobre el lomo de un perro parado. `poner(k, t)`: 0 = estirada en el aire … 1 = apoyada y colgando a los costados. `calor(k)` la entibia de color.
    Se arma con el cuerpo en la pose de ese momento: crearla después del primer `actuar`. `esquinas` = puntos (mundo) de donde la sostienen las manos."""

    def __init__(self, D, x=(-1.20, 0.62), media=1.34, col=((0.30, 0.52, 0.60), (0.46, 0.68, 0.74)), nx=70, ns=110):
        self.D, self.nx, self.ns, self.col = D, nx, ns, col
        v = np.empty(len(D.v0) * 3, np.float32)
        D.ob_cuerpo.data.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3).astype(float)
        xs, s = np.linspace(*x, nx), np.linspace(-media, media, ns)
        yb = np.linspace(-0.62, 0.62, 63)
        from scipy.ndimage import gaussian_filter
        Z = np.full((nx, 63), 0.0)
        for i, xx in enumerate(xs):
            m = (np.abs(v[:, 0] - xx) < 0.05) & (v[:, 2] > 1.5)
            for j, y in enumerate(yb):
                q = m & (np.abs(v[:, 1] - y) < 0.03)
                Z[i, j] = v[q, 2].max() if q.any() else 1.2
        Z = gaussian_filter(Z, (2.5, 1.0)) + 0.10
        R = np.zeros((nx, ns, 3))
        for i in range(nx):
            for lado in (-1, 1):
                y = np.linspace(0, 0.60, 90)
                z = np.interp(lado * y, yb, Z[i])
                cae = np.argmax(z < 1.86) if (z < 1.86).any() else 89
                yl = y[cae] + 0.05
                C = np.concatenate([np.stack([y[:cae], z[:cae]], 1), np.stack([np.full(60, yl), np.linspace(z[max(0, cae - 1)] - 0.08, 0.3, 60)], 1)])
                la = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
                mm = (s * lado) >= 0
                ss = np.abs(s[mm])
                caida = suave(ss, 0.42, 1.0)
                R[i, mm, 0] = xs[i]
                R[i, mm, 1] = lado * (np.interp(ss, la, C[:, 0]) + caida * (0.045 * np.sin(i * 0.52 + lado) + 0.030 * np.sin(i * 0.95 + 2)))
                R[i, mm, 2] = np.interp(ss, la, C[:, 1])
        self.R = R
        U, S_ = np.meshgrid(np.linspace(0, 1, nx), s, indexing="ij")
        self.F = np.stack([x[0] + (x[1] - x[0]) * U, S_ * 0.92, 2.9 + 0.10 * np.sin(U * 9) * np.cos(S_ * 2) - 0.22 * np.sin(np.pi * U) - 0.10 * (1 - np.abs(S_) / media)], -1)
        i = np.arange(nx * ns).reshape(nx, ns)
        q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
        self.m = X.mat_ruido("toalla_p", col[0], col[1], 46, 0.9, 0.55, Sheen_Weight=0.5)
        self.ob = e.malla_ob("toalla", R.reshape(-1, 3), q, self.m, padre=D.raiz)
        so = self.ob.modifiers.new("grosor", "SOLIDIFY")
        so.thickness, so.offset = 0.045, 1
        su = self.ob.modifiers.new("suave", "SUBSURF")
        su.levels = su.render_levels = 1
        self.nodos = [n for n in self.m.node_tree.nodes if n.type == "VALTORGB"]

    def poner(self, k, t=0.0, alza=1.5):
        kk = suave(np.full((1, 1), k) * 1.35 - 0.35 * np.abs(np.linspace(-1, 1, self.ns))[None, :] * 1.0, 0, 1)[..., None]  # el centro apoya primero
        V = self.F + A(0, 0, alza * (1 - k)) + np.sin(5 * t + self.F[..., :1] * 3) * A(0, 0, 0.03) * (1 - k)
        self.V = V * (1 - kk) + self.R * kk
        self.ob.data.vertices.foreach_set("co", self.V.reshape(-1, 3).astype(np.float32).ravel())
        self.ob.data.update()

    def esquina(self, u, s):
        """Punto de la toalla en el mundo (u 0..1 a lo largo, s 0..1 de costado a costado)."""
        return self.D.mundo(self.V[int(u * (self.nx - 1)), int(s * (self.ns - 1))])

    def calor(self, k):
        cal = (A(0.46, 0.050, 0.016), A(0.74, 0.125, 0.036))
        for n in self.nodos:
            for j, el in ((0, n.color_ramp.elements[0]), (1, n.color_ramp.elements[-1])):
                el.color = (*(A(*self.col[j]) * (1 - k) + cal[j] * k), 1)


# ---------- mano que agarra ----------
class ManoAgarra:
    """Mano cerrada alrededor de algo de radio `r` (manguera, correa, teléfono), con manga. `poner(pos, eje, brazo)`: `eje` = para dónde va lo agarrado;
    `brazo` = para dónde queda el codo (se endereza solo a 90° del eje); `quiebre` = cuánto se dobla la muñeca hacia +eje."""

    def __init__(self, r=0.17, piel=(0.72, 0.42, 0.29), manga=P.AMBAR, escala=1.12, largo=6.0, quiebre=0.0):
        self.r, self.e = K.vacio("mano_agarra"), escala
        r = r / escala
        ro, q_ = r + 0.095, np.radians(quiebre)
        bra = A(-np.cos(q_), np.sin(q_), 0.10)
        bra = bra / np.linalg.norm(bra)
        mu = A(-0.34, 0, r + 0.13)
        pt = lambda f, y, rr=ro: A(rr * np.cos(f), y, rr * np.sin(f))

        def f(p):
            d = elip(p, (-0.02, 0, r + 0.145), (0.44, 0.43, 0.165))
            for y, la in ((-0.30, 0.80), (-0.10, 0.90), (0.10, 0.88), (0.29, 0.74)):
                an = np.radians(62) - np.linspace(0, la / ro, 7)
                D = [caps(p, pt(an[i], y * (1.05 - 0.04 * i)), pt(an[i + 1], y * (1.05 - 0.04 * (i + 1))), 0.104 - 0.004 * i, 0.100 - 0.004 * i) for i in range(6)]
                d = smin(d, np.minimum.reduce(D), 0.05)
            an = np.radians(148) + np.linspace(0, 0.66 / (ro + 0.01), 5)
            D = [caps(p, pt(an[i], -0.34 - 0.05 * i, ro + 0.02), pt(an[i + 1], -0.34 - 0.05 * (i + 1), ro + 0.02), 0.135 - 0.010 * i, 0.125 - 0.010 * i) for i in range(4)]
            d = smin(d, np.minimum.reduce(D), 0.07)
            return smin(d, caps(p, mu, mu + bra * 2.2, 0.225, 0.30), 0.16)

        ex = mu + bra * 2.0
        lo, hi = np.minimum(A(-1.0, -0.9, -r - 0.4), ex - 0.5), np.maximum(A(r + 0.45, 0.75, r + 0.7), ex + 0.5)
        v, c, _ = g.malla(f, lo, hi, 0.030)
        e.malla_ob("mano", v, c, e.mat("piel_h", piel, 0.45, Subsurface_Weight=0.35, Subsurface_Scale=0.06), padre=self.r)
        u = np.linspace(0, 1, 40)
        C = mu + bra * (0.92 + largo * u)[:, None]
        for P_, ra in ((C, 0.35 + 0.16 * np.minimum(1, u * largo / 2.6) + 0.016 * np.sin(u * largo * 15)), (mu + bra * A(0.90, 1.08)[:, None], A(0.392, 0.392))):
            X.tubo(P_, ra, X._tela("manga_a", manga), 28, "manga").parent = self.r

    def poner(self, pos, eje=(0, 1, 0), brazo=(-1, 0, 0.3), espejo=False):
        """`espejo` = la otra mano (el pulgar pasa al otro lado del eje)."""
        y = A(*eje) / np.linalg.norm(eje)
        x = -A(*brazo)
        x = x - y * (x @ y)
        x /= np.linalg.norm(x)
        M = np.eye(4)
        M[:3, :3], M[:3, 3] = np.stack([x, -y if espejo else y, np.cross(x, y)], 1) * self.e, A(*pos)
        self.r.matrix_world = Matrix(M.tolist())


class Telefono:
    """Celular sin marca en una mano. `modo`: "busca" (búsqueda que no termina; `guardar(k)` = marcador turquesa) o "llama" (llamada a la clínica: cruz con huella).
    `poner(pos, giro, inclina)`; `cuadro(t, guardar)`."""

    def __init__(self, modo="busca", alto=1.62, manga=P.AMBAR, lado=1):
        self.modo, self.a = modo, alto
        self.r = K.vacio("telefono")
        antes = set(bpy.data.objects)
        self.c = K.Celular((0, 0, 0), alto=3.0)
        self.c.r.parent, self.c.r.scale, self.c.r.rotation_euler = self.r, [alto / 3.0] * 3, (0, 0, 0)
        for o in set(bpy.data.objects) - antes:
            if o.name.startswith("marca"):
                for s in o.material_slots:
                    s.material = e.mat("marca_t", (0.02, 0.50, 0.47), 0.25, Coat_Weight=0.6)
        if modo == "llama":
            for o in self.c.letras + self.c.lineas + list(self.c.rueda.children):
                o.hide_render = True
            for o in self.c.r.children:
                if o.name.startswith("lupa") or (o.name.startswith("caja_r") and abs(o.data.vertices[0].co.z - 0.87) < 0.3 and o.dimensions.z < 0.4):
                    o.hide_render = True
            w = 3.0 * 0.49
            # onda que late alrededor del contacto
            self.aros = []
            for k in range(2):
                a = np.linspace(0, PI2, 61)
                o = X.tubo(np.stack([0.42 * np.cos(a), 0 * a, 0.42 * np.sin(a)], 1), 0.022, e.mat_luz(f"aro{k}", (0.03, 0.62, 0.58), 1.6), 8, "aro")
                o.parent, o.location = self.c.r, (0, -0.115, 0.52)
                self.aros.append(o)
            X_ = lambda c, t, r, m: K.caja_red(c, t, r, m, self.c.r)
            X.bola((0, -0.10, 0.52), (0.40, 0.03, 0.40), e.mat_luz("disco_c", (0.03, 0.42, 0.40), 1.3), 40).parent = self.c.r
            bl = e.mat_luz("blanco_c", (0.96, 0.97, 0.95), 1.3)
            X_((0, -0.135, 0.52), (0.15, 0.02, 0.46), 0.04, bl)
            X_((0, -0.135, 0.52), (0.46, 0.026, 0.15), 0.04, bl)
            X_((0, -0.10, -0.12), (w * 0.62, 0.012, 0.13), 0.06, e.mat_luz("l1", (0.85, 0.90, 0.95), 1.0))
            X_((0, -0.10, -0.34), (w * 0.40, 0.012, 0.09), 0.04, e.mat_luz("l2", (0.28, 0.36, 0.48), 1.0))
            X.bola((0, -0.10, -0.98), (0.24, 0.03, 0.24), e.mat_luz("colgar", (0.03, 0.55, 0.36), 1.5), 36).parent = self.c.r
            t = np.linspace(-0.95, 0.95, 12)
            X.tubo(np.stack([0.115 * np.sin(t) / np.sin(0.95), -0.14 + 0 * t, -1.03 + 0.085 * np.cos(t * 1.3)], 1), A(*([0.050] * 2 + [0.030] * 8 + [0.050] * 2)), bl, 10, "tubo_t").parent = self.c.r
        self.m = ManoAgarra(0.33 * alto / 1.5, manga=manga, largo=7.0, quiebre=34)
        self.lado = lado  # 1 = la mano entra por la derecha

    def poner(self, pos, giro=0.0, inclina=8.0, rueda=0.0):
        R = g.rot_z(giro) @ g.rot_x(-inclina) @ g.rot_y(rueda)
        M = np.eye(4)
        M[:3, :3], M[:3, 3] = R, A(*pos)
        self.r.matrix_world = Matrix(M.tolist())
        z, x = R @ A(0, 0, 1), R @ A(self.lado, 0, 0)
        self.m.poner(tuple(A(*pos) + R @ A(0, 0.02, -0.30 * self.a)), tuple(z * self.lado), tuple(x), espejo=True)

    def cuadro(self, t, guardar=0.0):
        if self.modo == "busca":
            self.c.cuadro(t * 30, guardar)
        else:
            self.c.cuadro(0, 0, 0)
            for o in self.c.rueda.children:
                o.hide_render = True
            for k, o in enumerate(self.aros):
                u = (t * 0.9 + 0.5 * k) % 1.0
                o.scale = [1 + 0.30 * u] * 3
                o.hide_render = bool(u > 0.9)


# ---------- ficha con número ----------
class Ficha:
    """Moneda gruesa con un número en relieve, parada en el piso. `poner(pos, k, t, giro)`: k 0..1 cae y se acomoda."""

    def __init__(self, n, r=1.05, col=P.TURQUESA, tinta=P.CREMA):
        self.r, self.ra = K.vacio(f"ficha{n}"), r
        m, mt = e.mat("ficha", tuple(x * 1.25 for x in col), 0.32, Coat_Weight=0.5), e.mat("ficha_n", tinta, 0.45)
        R = g.rot_x(90)
        b = 0.07 * r
        V, q = e.torno([(0, 0.20 * r), (r * 0.80, 0.20 * r), (r * 0.84, 0.25 * r), (r - b, 0.25 * r), (r, 0.25 * r - b), (r, -0.25 * r + b), (r - b, -0.25 * r), (0, -0.25 * r)], 72)
        e.malla_ob("ficha", V @ R.T, q[:, ::-1], m, padre=self.r)
        cu = bpy.data.curves.new("numero", "FONT")
        cu.body, cu.size, cu.extrude, cu.bevel_depth, cu.align_x, cu.align_y = str(n), r * 1.45, 0.06 * r, 0.018 * r, "CENTER", "CENTER"
        cu.offset = 0.028 * r
        cu.materials.append(mt)
        o = e.colgar(bpy.data.objects.new("numero", cu), self.r)
        o.rotation_euler, o.location = (np.radians(90), 0, 0), (0, -0.24 * r, 0)

    def poner(self, pos, k=1.0, giro=0.0, inclina=8.0):
        from acciones_perro import resorte
        u = float(np.clip(k, 0, 1))
        cae = 1 - u**2 if u < 0.55 else (1 - 0.3025) * 0.0 + 0.10 * abs(np.sin((u - 0.55) / 0.45 * np.pi)) * (1 - u) * 2
        if u < 0.55:
            cae = 1 - (u / 0.55) ** 2
        M = np.eye(4)
        M[:3, :3] = g.rot_z(giro + 200 * (1 - resorte(u * 1.1))) @ g.rot_x(-inclina * u)
        M[:3, 3] = A(*pos) + A(0, 0, self.ra + 9 * cae)
        self.r.matrix_world = Matrix(M.tolist())
        for o in self.r.children:
            o.hide_render = bool(k <= 0)


# ---------- aire ----------
def ventilador_pie(c=(0, 0, 0), giro=180, t=1.75, alto=3.5, col=(0.030, 0.30, 0.30)):
    """Ventilador de pie a escala del perro. Devuelve las aspas: `asp.rotation_euler = (ángulo, 0, 0)`."""
    antes = set(bpy.data.objects)
    asp = K.ventilador((0, 0, 0), 0.0, alto)
    r = K.vacio("ventilador", c)
    for o in set(bpy.data.objects) - antes - {r}:
        if o.parent is None:
            o.parent = r
    r.scale, r.rotation_euler = (t, t, t), (0, 0, np.radians(giro))
    bpy.data.materials["aspa"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*col, 1)
    return asp


class Cintas:
    """Cintas de aire sólidas y finas que pasan alrededor del cuerpo, de `x0` a `x1`. `poner(t, k)`."""

    def __init__(self, x0, x1, caminos, col=(0.05, 0.52, 0.52), r=0.062, vel=7.5, largo=0.42):
        """caminos = [(y0, z0, y1, z1, fase)]: por dónde entra y por dónde sale cada una."""
        m = e.mat("cinta", col, 0.35, Coat_Weight=0.4)
        self.c, self.x, self.v, self.la, self.r = caminos, (x0, x1), vel, largo, r
        self.ob = [_vacia("cinta", m) for _ in caminos]

    def poner(self, t, k=1.0):
        L = abs(self.x[1] - self.x[0])
        for i, (o, (y0, z0, y1, z1, f)) in enumerate(zip(self.ob, self.c)):
            u0 = (t * self.v / L * (0.9 + 0.2 * ((i * 0.618) % 1)) + f) % (1 + self.la) - self.la
            a, b = np.clip(u0, 0, 1), np.clip(u0 + self.la, 0, 1)
            o.hide_render = bool(b - a < 0.04 or k < 0.05)
            if o.hide_render:
                continue
            u = np.linspace(a, b, 46)
            s = (u - u0) / self.la
            z = z0 + (z1 - z0) * u + 0.22 * np.sin(5.2 * u + 1.9 * i) + 0.10 * np.sin(11 * u - 3 * t + i)
            y = y0 + (y1 - y0) * u + 0.16 * np.sin(6.3 * u + i)
            r = self.r * k * np.sin(np.pi * np.clip(s, 0, 1)) ** 0.7 + 0.001
            _pon(o, *_cola_tubo(np.stack([self.x[0] + (self.x[1] - self.x[0]) * u, y, z], 1), r, 10))


# ---------- lugares ----------
def patio_toldo(con_canilla=(8.5, 11.5), pasto_n=45000, sol_k=1.0):
    """Patio con toldo rayado: a la izquierda (x < −6) pega el sol; alrededor del origen hay sombra fresca. Devuelve (pasto, boca de la canilla, sol)."""
    pa = P.patio(pasto_n, con_cucha=False)
    s = bpy.data.objects["sol"]
    s.rotation_euler = (-Vector((-6, 10, 14))).to_track_quat("-Z", "Y").to_euler()
    s.data.energy, s.data.color = 8.5 * sol_k, (1.0, 0.82, 0.54)
    tel = [e.mat_pelo(f"toldo{k}", 0.8, 0.45) for k in range(2)]
    x0, x1, y0, y1 = -12.0, 15.0, 3.0, 19.0
    za, zb = 12.6, 15.4
    n = 18
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        v = np.linspace(0, 1, 16)
        z = za + (zb - za) * v - 0.55 * np.sin(np.pi * v)
        y = y0 + (y1 - y0) * v
        C = np.concatenate([[[a, y0 - 0.05, za - 1.3 + 0.25 * np.sin(np.pi * 0)]], np.stack([a + 0 * v, y, z], 1)]), np.concatenate([[[b, y0 - 0.05, za - 1.3]], np.stack([b + 0 * v, y, z], 1)])
        V = np.concatenate(C)
        q = [(j, j + 1, j + 18, j + 17) for j in range(16)]
        e.malla_ob("toldo", V, q, tel[k % 2], np.repeat(A(*((0.030, 0.30, 0.30), (0.86, 0.80, 0.70))[k % 2])[None], len(V), 0))
    po = e.mat("poste", (0.82, 0.80, 0.74), 0.4, Coat_Weight=0.3)
    for x in (x0 + 0.3, x1 - 0.3):
        for y, z in ((y0 + 0.2, za), (y1 - 0.2, zb)):
            X.tubo([(x, y, 0), (x, y, z)], 0.16, po, 16, "poste")
    X.tubo([(x0, y0 + 0.1, za), (x1, y0 + 0.1, za)], 0.12, po, 14, "poste")
    e.luz_area((3, -15, 8), (1, 0, 2.6), 9, 1000, P.FRIA, visible=False).visible_glossy = False
    e.luz_area((-14, -8, 7), (-10, 0, 2.6), 4, 2400, (1.0, 0.72, 0.42), visible=False).visible_glossy = False
    return pa, (canilla((*con_canilla, 0)) if con_canilla else None), s


def manta_camilla(c, t=(11.5, 6.0), cols=(P.CREMA, P.TURQUESA), n=60000):
    """Manta mullida con guardas, doblada sobre la camilla. Devuelve la altura de arriba."""
    nx, ny = 150, 80
    U, V_ = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, ny), indexing="ij")
    Pq = np.stack([U, V_, 0 * U], -1).reshape(-1, 3)
    bo = np.clip(np.minimum(1 - np.abs(Pq[:, 0]), (1 - np.abs(Pq[:, 1])) * t[1] / t[0]) / 0.045, 0, 1)
    z = 0.34 * np.sqrt(1 - (1 - bo) ** 2) + 0.045 * g.ruido3(Pq * A(3, 1.6, 1) + 4, 1.6) * bo
    V = np.stack([Pq[:, 0] * t[0] / 2, Pq[:, 1] * t[1] / 2, np.maximum(z, 0)], 1) + A(*c)
    fr = (np.abs(np.abs(Pq[:, 0]) - 0.80) < 0.055) | (np.abs(np.abs(Pq[:, 0]) - 0.66) < 0.018)
    col = np.where(fr[:, None], A(*cols[1]), A(*cols[0]))
    i = np.arange(nx * ny).reshape(nx, ny)
    e.malla_ob("manta", V, np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), e.mat("manta_m", rug=0.95, atributo="col", Sheen_Weight=0.4), col * 0.8)
    rn = np.random.default_rng(4)
    k = rn.integers(0, len(V), n)
    B = V[k] + rn.normal(size=(n, 3)) * A(0.04, 0.04, 0)
    H = g.hebras(B, np.repeat(A(0, 0, 1)[None], n, 0), rn.normal(size=(n, 3)), 0.10, 4, parado=1.0, caida=0.2, desorden=0.7, r=rn)
    e.pelo_ob("manta_p", H, col[k] * rn.uniform(0.82, 1.1, (n, 1)), 0.012, e.mat_pelo("manta_pm", 0.8, 0.15))
    return c[2] + 0.36


# ---------- esculturas y objetos ----------
def gota_escultura(r=1.3, col=(0.02, 0.44, 0.46)):
    """Gota de agua sólida y brillante (maciza, no transparente). Apoya en z = 0. Devuelve el objeto."""
    u = np.linspace(0, np.pi, 60)
    ra = np.sin(u) * (np.sin(u / 2)) ** 1.5
    z = -np.cos(u)
    V, q = e.torno([(r * 1.30 * a + 1e-4, r * (1.34 - 1.34 * (-b))) for a, b in zip(ra[::-1], z[::-1])], 72)
    V[:, 2] = V[:, 2].max() - V[:, 2]
    if V[np.argmax(np.hypot(V[:, 0], V[:, 1])), 2] > r * 1.34:
        V[:, 2] = V[:, 2].max() - V[:, 2]
    o = e.malla_ob("gota_e", V, q, e.mat("gota_e", col, 0.10, Coat_Weight=1.0, Coat_Roughness=0.03))
    return o


def autito(col=P.CREMA, franja=P.TURQUESA, t=1.0):
    """Autito de madera genérico con una cruz (ir a la veterinaria). Mira a +x, apoya en z = 0. Devuelve (raíz, ruedas)."""
    r = K.vacio("autito")
    m, mf, ne = e.mat("auto_c", col, 0.35, Coat_Weight=0.5), e.mat("auto_f", franja, 0.35, Coat_Weight=0.5), e.mat("auto_r", (0.05, 0.055, 0.065), 0.55)
    vi = e.mat("auto_v", (0.10, 0.19, 0.24), 0.08, Coat_Weight=1.0)
    for c, d, mm, b in (((0, 0, 1.15), (4.4, 2.0, 1.3), m, 0.30), ((-0.35, 0, 2.15), (2.9, 1.8, 1.2), m, 0.34), ((0, 0, 0.90), (4.46, 2.06, 0.36), mf, 0.10)):
        X.caja(c, tuple(x * t for x in d) if t != 1 else d, mm, b).parent = r
    for c, d in (((-0.95, 0, 2.22), (1.05, 1.88, 0.74)), ((0.35, 0, 2.22), (1.05, 1.88, 0.74)), ((1.05, 0, 2.16), (0.20, 1.5, 0.74))):
        X.caja(c, d, vi, 0.10).parent = r
    for s in (-1, 1):
        for d in ((0.24, 0.10, 0.80), (0.80, 0.13, 0.24)):
            X.caja((0.0, s * 1.02, 1.42), d, e.mat("cruz_a", (0.03, 0.50, 0.44), 0.4), 0.03).parent = r
    ru = []
    for x in (-1.35, 1.35):
        v = K.vacio("rueda_a", (x, 0, 0.52), r)
        for s in (-1, 1):
            for R, esp, mm, y in ((0.52, 0.34, ne, 0.98), (0.26, 0.38, mf, 0.99)):
                V, q = e.torno([(0, esp / 2), (R - 0.05, esp / 2), (R, esp / 2 - 0.05), (R, -esp / 2 + 0.05), (R - 0.05, -esp / 2), (0, -esp / 2)], 40)
                e.malla_ob("rueda_m", V @ g.rot_x(90).T + A(0, s * y, 0), q, mm, padre=v)
            X.bola((0.15, s * 1.19, 0), 0.05, e.mat("bulon", P.CREMA, 0.4), 10).parent = v
        ru.append(v)
    return r, ru


def botella(c=(0, 0, 0), col=P.TURQUESA, t=1.0):
    """Botella de agua de paseo, lisa, con tapa."""
    X.torno(c, [(0, 2.25 * t), (0.16 * t, 2.25 * t), (0.20 * t, 2.20 * t), (0.20 * t, 1.92 * t), (0.24 * t, 1.88 * t)], e.mat("tapa_b", P.CREMA, 0.4), 48, "tapa")
    X.torno(c, [(0.22 * t, 1.90 * t), (0.40 * t, 1.66 * t), (0.42 * t, 1.55 * t), (0.42 * t, 0.10 * t), (0.38 * t, 0.02 * t), (0, 0)], e.mat("botella", col, 0.24, Coat_Weight=0.6), 64, "botella")
    X.torno(c, [(0.428 * t, 0.95 * t), (0.428 * t, 0.70 * t)], e.mat("franja_b", P.CREMA, 0.5), 64, "franja")


def cuenco_plegable(c=(0, 0, 0), r=1.15, col=P.AMBAR, nivel=0.72):
    """Bebedero de silicona plegable (fuelle) con agua. Devuelve la altura del agua."""
    X.torno(c, [(0, 0.08), (r * 0.62, 0.08), (r * 0.66, 0.22), (r * 0.78, 0.30), (r * 0.76, 0.44), (r * 0.90, 0.54), (r * 0.94, 0.80), (r * 1.06, 0.82), (r * 1.06, 0.76), (r * 1.0, 0.72), (r * 0.98, 0.52), (r * 0.84, 0.42), (r * 0.86, 0.28), (r * 0.74, 0.18), (r * 0.72, 0.0), (0, 0)],
            e.mat("silicona", col, 0.5), 80, "cuenco_p")
    P_, q = e.torno([(0, nivel), (r * 0.93, nivel), (r * 0.93, nivel - 0.02)], 80)
    e.malla_ob("agua_cp", P_ + A(*c), q, e.mat("agua_cp", (0.55, 0.80, 0.86), 0.03, Transmission_Weight=0.85, IOR=1.33))
    return nivel
