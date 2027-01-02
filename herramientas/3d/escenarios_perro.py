"""Escenarios y objetos de Perropedia, a escala del perro (1 unidad = 10 cm; perro mediano ≈ 4,9 a la cruz). Luminosos, sólidos y sin marcas.

Todos se miran desde −y hacia +y, con el protagonista cerca del origen y el piso en z = 0. Cada uno trae sus luces.
  `estudio, parque, vereda, patio, living_dia, consultorio_perro` + objetos: `comedero, bebedero, pelota, soga, mordillo, peluche, cama_perro, cucha,
  pedestal, banco, arbol, maceta, Correa, Piernas (persona), camara_filmacion, recinto_prueba, Pantalla`."""
import numpy as np, bpy
import gato3d as g, estudio as e, escenarios3d as X
from gato3d import A, suave

AMBAR, DORADO, TURQUESA, ACERO = (0.90, 0.38, 0.018), (1.0, 0.65, 0.19), (0.015, 0.36, 0.34), (0.036, 0.120, 0.235)
ALERTA, CREMA, TINTA = (0.87, 0.085, 0.026), (0.90, 0.82, 0.70), (0.009, 0.016, 0.027)
CALIDA, FRIA, NEUTRA = (1.0, 0.84, 0.64), (0.72, 0.86, 1.0), (1.0, 0.96, 0.90)


def _nodo(m):
    nt = m.node_tree
    return nt, nt.nodes["Principled BSDF"], nt.nodes.new, nt.links.new


def tres_puntos(centro=(0, 0, 2.6), t=1.0, k=1.0, principal=CALIDA, relleno=FRIA, contra=NEUTRA, lado=1):
    """Luz de estudio: principal a 45° (cálida), relleno frío a un cuarto y contra que recorta el pelo. `lado` = de qué lado entra la principal."""
    c = A(*centro)
    f = k * t * t
    return (e.luz_area(tuple(c + A(-7 * lado, -9, 7.5) * t), centro, 5.5 * t, 2600 * f, principal, visible=False),
            e.luz_area(tuple(c + A(9 * lado, -7, 2.5) * t), centro, 8 * t, 700 * f, relleno, visible=False),
            e.luz_area(tuple(c + A(5 * lado, 8.5, 7.5) * t), centro, 4.0 * t, 3600 * f, contra, visible=False))


def sol(desde=(-9, -7, 12), fuerza=4.2, color=(1.0, 0.90, 0.74), blando=2.2):
    l = bpy.data.lights.new("sol", "SUN")
    l.energy, l.color, l.angle = fuerza, color, np.radians(blando)
    from mathutils import Vector
    o = e.colgar(bpy.data.objects.new("sol", l))
    o.rotation_euler = (-Vector(desde)).to_track_quat("-Z", "Y").to_euler()
    return o


def cielo(arriba=(0.16, 0.40, 0.82), horizonte=(0.72, 0.86, 0.96), fuerza=1.0, nubes=0.55, semilla=0.0):
    """Cielo de día con nubes suaves (en el fondo del mundo: no cuesta render)."""
    w = bpy.data.worlds.new("cielo")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    o, b, tc, sp, r = N("ShaderNodeOutputWorld"), N("ShaderNodeBackground"), N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeValToRGB")
    b.inputs[1].default_value = fuerza
    cr = r.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.0, (*horizonte, 1)
    cr.elements[1].position, cr.elements[1].color = 0.50, (*arriba, 1)
    L(tc.outputs["Generated"], sp.inputs[0])
    L(sp.outputs[2], r.inputs[0])
    mp, no, rn, mx = N("ShaderNodeMapping"), N("ShaderNodeTexNoise"), N("ShaderNodeValToRGB"), N("ShaderNodeMix")
    mp.inputs["Scale"].default_value, mp.inputs["Location"].default_value = (2.0, 2.0, 5.5), (semilla, 1.3, 0.2)
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, no.inputs["Roughness"].default_value = 1.7, 6, 0.55
    rn.color_ramp.elements[0].position, rn.color_ramp.elements[1].position = 0.50, 0.72
    rn.color_ramp.elements[1].color = (nubes, nubes, nubes, 1)
    mx.data_type = "RGBA"
    mx.inputs[7].default_value = (1.0, 0.99, 0.97, 1)
    L(tc.outputs["Generated"], mp.inputs[0])
    L(mp.outputs[0], no.inputs["Vector"])
    L(no.outputs[0], rn.inputs[0])
    L(rn.outputs[0], mx.inputs[0])
    L(r.outputs[0], mx.inputs[6])
    L(mx.outputs[2], b.inputs[0])
    L(b.outputs[0], o.inputs[0])


# ---------- materiales ----------
def mat_madera(nombre="madera", c1=(0.20, 0.085, 0.034), c2=(0.46, 0.235, 0.105), tabla=(11.0, 2.1), rug=0.42, eje=0):
    """Piso de tablas con veta; `tabla` = largo y ancho de cada una."""
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt, b, N, L = _nodo(m)
    b.inputs["Roughness"].default_value = rug
    b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = 0.10, 0.15
    tc, mp, no, br, r, mu = (N(x) for x in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeTexBrick", "ShaderNodeValToRGB", "ShaderNodeMix"))
    mp.inputs["Scale"].default_value = (0.26, 3.4, 1) if eje == 0 else (3.4, 0.26, 1)
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, no.inputs["Distortion"].default_value = 2.2, 8, 0.6
    for k, v in (("Scale", 1.0), ("Brick Width", tabla[0]), ("Row Height", tabla[1]), ("Mortar Size", 0.022), ("Color1", (0.80, 0.80, 0.80, 1)), ("Color2", (1.12, 1.12, 1.12, 1)), ("Mortar", (0.18, 0.18, 0.18, 1))):
        br.inputs[k].default_value = v
    r.color_ramp.elements[0].position, r.color_ramp.elements[0].color = 0.30, (*c1, 1)
    r.color_ramp.elements[1].position, r.color_ramp.elements[1].color = 0.72, (*c2, 1)
    mu.data_type, mu.blend_type = "RGBA", "MULTIPLY"
    mu.inputs[0].default_value = 1
    L(tc.outputs["Object"], mp.inputs[0])
    L(mp.outputs[0], no.inputs["Vector"])
    if eje == 0:
        L(tc.outputs["Object"], br.inputs["Vector"])
    else:
        m2 = N("ShaderNodeMapping")
        m2.inputs["Rotation"].default_value = (0, 0, np.pi / 2)
        L(tc.outputs["Object"], m2.inputs[0])
        L(m2.outputs[0], br.inputs["Vector"])
    L(no.outputs[0], r.inputs[0])
    L(r.outputs[0], mu.inputs[6])
    L(br.outputs[0], mu.inputs[7])
    L(mu.outputs[2], b.inputs["Base Color"])
    return m


def mat_baldosa(nombre, c1, c2, junta, ancho=4.0, alto=4.0, desfase=0.0, rug=0.8, relieve=0.5, grano=26, vainillas=0, luz_junta=0.05):
    """Baldosas o ladrillos en el piso (coordenadas del objeto en x, y). `vainillas` = canaletas por baldosa (vereda porteña)."""
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt, b, N, L = _nodo(m)
    b.inputs["Roughness"].default_value = rug
    tc, br, no, mu, bu = (N(x) for x in ("ShaderNodeTexCoord", "ShaderNodeTexBrick", "ShaderNodeTexNoise", "ShaderNodeMix", "ShaderNodeBump"))
    br.offset = desfase
    for k, v in (("Scale", 1.0), ("Brick Width", ancho), ("Row Height", alto), ("Mortar Size", luz_junta), ("Mortar Smooth", 0.3), ("Color1", (*c1, 1)), ("Color2", (*c2, 1)), ("Mortar", (*junta, 1))):
        br.inputs[k].default_value = v
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.3, 8
    mu.data_type, mu.blend_type = "RGBA", "OVERLAY"
    mu.inputs[0].default_value = 0.55
    L(tc.outputs["Object"], br.inputs["Vector"])
    L(tc.outputs["Object"], no.inputs["Vector"])
    L(br.outputs[0], mu.inputs[6])
    L(no.outputs[0], mu.inputs[7])
    L(mu.outputs[2], b.inputs["Base Color"])
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = relieve, 0.06
    alt = N("ShaderNodeMath")
    alt.operation = "SUBTRACT"
    alt.inputs[0].default_value = 1.0
    L(br.outputs[1], alt.inputs[1])
    sal = alt.outputs[0]
    if vainillas:
        wv = N("ShaderNodeTexWave")
        wv.inputs["Scale"].default_value = vainillas / ancho * 0.314 * 1.0
        wv.bands_direction = "X"
        s2 = N("ShaderNodeMath")
        s2.operation = "MULTIPLY"
        L(tc.outputs["Object"], wv.inputs["Vector"])
        L(sal, s2.inputs[0])
        L(wv.outputs[1], s2.inputs[1])
        sal = s2.outputs[0]
    L(sal, bu.inputs["Height"])
    L(bu.outputs[0], b.inputs["Normal"])
    return m


# ---------- objetos ----------
def pedestal(c=(0, 0, 0), r=4.2, alto=0.9, canto=ACERO):
    """Pedestal redondo crema con canto azul acero: para el protagonista o una maqueta didáctica."""
    b = 0.10
    X.torno(c, [(0, alto), (r - b, alto), (r - 0.03, alto - 0.03), (r, alto - b), (r, alto * 0.62)], e.mat("pedestal", CREMA, 0.45), 120, "pedestal")
    X.torno(c, [(r, alto * 0.62), (r + 0.02, alto * 0.60), (r + 0.02, 0.10), (r, 0.0)], e.mat("canto", canto, 0.35, Coat_Weight=0.3), 120, "pedestal_canto")
    return alto


def plato(c, r=1.0, col=TURQUESA, alto=0.62):
    """Cuenco pesado, más ancho abajo (no se vuelca). Devuelve (radio interior, altura del borde)."""
    X.torno(c, [(0, 0.10), (r * 0.62, 0.12), (r * 0.80, alto * 0.80), (r * 0.86, alto * 0.97), (r * 0.92, alto), (r * 0.97, alto * 0.95), (r * 1.10, 0.10), (r * 1.10, 0.02), (r * 1.06, 0.0)],
            e.mat("cuenco", col, 0.22, Coat_Weight=0.6, Coat_Roughness=0.08), 96, "cuenco")
    return r * 0.78, alto


def comedero(c=(3, 0, 0), r=1.0, col=TURQUESA, lleno=0.8, semilla=4):
    """Cuenco con croquetas (`lleno` 0..1)."""
    ri, al = plato(c, r, col)
    if lleno <= 0:
        return
    rn = np.random.default_rng(semilla)
    n, P0, q0 = int(230 * lleno * r * r), *e.torno([(0, 0.045), (0.07, 0.045), (0.095, 0.02), (0.095, -0.02), (0.07, -0.045), (0, -0.045)], 14)
    V, Q, C = [], [], []
    for i in range(n):
        rr, an = ri * np.sqrt(rn.random()) * 0.97, rn.uniform(0, 2 * np.pi)
        z = al * (0.35 + 0.50 * lleno) + 0.20 * lleno * (1 - (rr / ri) ** 2) + rn.uniform(-0.10, 0.03)
        R = g.rot_z(rn.uniform(0, 360)) @ g.rot_x(rn.uniform(-50, 50)) @ g.rot_y(rn.uniform(-50, 50))
        V.append(P0 @ R.T * rn.uniform(0.9, 1.15) + A(rr * np.cos(an), rr * np.sin(an), z) + A(*c))
        Q.append(q0 + i * len(P0))
        C.append(np.repeat((A(0.30, 0.125, 0.045) * rn.uniform(0.65, 1.35))[None], len(P0), 0))
    e.malla_ob("croquetas", np.concatenate(V), np.concatenate(Q), e.mat("croqueta", rug=0.8, atributo="col"), np.concatenate(C))


def bebedero(c=(3, 0, 0), r=1.0, col=ACERO, nivel=0.80):
    """Cuenco con agua. Devuelve la altura del agua."""
    ri, al = plato(c, r, col)
    z = al * nivel
    P, q = e.torno([(0, z), (ri * 1.02, z), (ri * 1.02, z - 0.02)], 96)
    e.malla_ob("agua_cuenco", P + A(*c), q, e.mat("agua_c", (0.55, 0.80, 0.86), 0.03, Transmission_Weight=0.85, IOR=1.33))
    return z


def pelota(c=(3, 0, 0.33), r=0.33, col=(0.62, 0.78, 0.05), pelusa=9000):
    """Pelota de tenis genérica con costura y pelusa. Devuelve un vacío: moverla y girarla con su matriz."""
    v = e.colgar(bpy.data.objects.new("pelota", None))
    P, q = e.esfera(72, 48)
    e.malla_ob("pelota_m", P * r, q, e.mat("pelota_m", tuple(x * 0.7 for x in col), 0.9), None, v)
    t = np.linspace(0, 2 * np.pi, 160)
    a, b = 0.76, 0.24
    C = np.stack([a * np.cos(t) + b * np.cos(3 * t), a * np.sin(t) - b * np.sin(3 * t), 2 * np.sqrt(a * b) * np.sin(2 * t)], 1)
    C /= np.linalg.norm(C, axis=1, keepdims=True)
    o = X.tubo(C * r * 1.012, 0.045 * r, e.mat("costura", (0.90, 0.90, 0.86), 0.7), 8, "costura")
    o.parent = v
    rn = np.random.default_rng(3)
    D = rn.normal(size=(pelusa, 3))
    D /= np.linalg.norm(D, axis=1, keepdims=True)
    D = D[np.min(np.linalg.norm(D[:, None] - C[None, ::3], axis=2), 1) > 0.075]
    H = g.hebras(D * r, D, rn.normal(size=D.shape), 0.075 * r * 1.4, 4, parado=0.7, caida=0, desorden=0.5, r=rn)
    e.pelo_ob("pelota_p", H, A(*col) * rn.uniform(0.8, 1.2, (len(D), 1)), 0.010 * r * 2, e.mat_pelo("pelota_pm", 0.7, 0.15), v)
    v.location = c
    return v


def soga(puntos=None, r=0.16, cols=(TURQUESA, CREMA, AMBAR), nudos=True):
    """Soga trenzada con dos nudos y flecos (juguete de tironeo)."""
    P = np.asarray(puntos if puntos is not None else [(-1.3, 0.2, 0.17), (-0.6, -0.15, 0.17), (0.2, 0.1, 0.17), (1.0, -0.1, 0.17), (1.5, 0.15, 0.17)], float)
    u0 = np.linspace(0, 1, len(P))
    n = 150
    u = np.linspace(0, 1, n)
    from scipy.interpolate import CubicSpline
    C = CubicSpline(u0, P)(u)
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    lat = np.cross(T, A(0, 0, 1))
    lat /= np.linalg.norm(lat, axis=1, keepdims=True)
    up = np.cross(lat, T)
    lar = np.sum(np.linalg.norm(np.diff(C, axis=0), axis=1))
    for k in range(3):
        a = 2 * np.pi * (u * lar / (r * 5.5) + k / 3)
        X.tubo(C + r * 0.52 * (np.cos(a)[:, None] * lat + np.sin(a)[:, None] * up), r * 0.56, X._tela(f"soga{k}", cols[k]), 10, "soga")
    if nudos:
        rn = np.random.default_rng(1)
        for i, s in ((8, -1), (n - 9, 1)):
            for k in range(3):
                t = np.linspace(0, 2 * np.pi, 40)
                R = g.rot_z(np.degrees(np.arctan2(T[i][1], T[i][0]))) @ g.rot_y(70 + 25 * k) @ g.rot_x(60 * k)
                X.tubo(np.stack([r * 1.15 * np.cos(t), r * 1.15 * np.sin(t), 0 * t], 1) @ R.T + C[i], r * 0.62, X._tela(f"nudo{k}", cols[k]), 10, "nudo")
            B = np.repeat(C[0 if s < 0 else -1][None], 420, 0) + rn.normal(size=(420, 3)) * r * 0.32
            H = g.hebras(B, np.repeat((s * T[i])[None], 420, 0), rn.normal(size=B.shape), r * 2.6, 5, parado=1.5, caida=0.5, desorden=0.5, r=rn)
            H[..., 2] = np.maximum(H[..., 2], 0.012)
            e.pelo_ob("fleco", H, np.array(cols)[rn.integers(0, 3, 420)], 0.016, e.mat_pelo("fleco_m", 0.8, 0.1))


def mordillo(c=(0, 0, 0.16), giro=20, col=AMBAR, t=1.0):
    """Mordillo de goma con forma de hueso y puntitos."""
    f = lambda p: g.smin(g.caps(p, (-0.62, 0, 0), (0.62, 0, 0), 0.135, 0.135), np.minimum.reduce([np.linalg.norm(p - A(sx * 0.74, sy * 0.15, 0), axis=-1) - 0.205 for sx in (-1, 1) for sy in (-1, 1)]), 0.10)
    v, q, _ = g.malla(f, (-1.1, -0.5, -0.35), (1.1, 0.5, 0.35), 0.022)
    m = e.mat("goma", col, 0.42, Subsurface_Weight=0.15, Subsurface_Scale=0.05)
    o = e.malla_ob("mordillo", (v * t) @ g.rot_z(giro).T + A(*c), q, m)
    for x in np.linspace(-0.45, 0.45, 5):
        X.bola(tuple(g.rot_z(giro) @ (A(x, 0, 0.125) * t) + A(*c)), 0.045 * t, m, 14)
    return o


def peluche(c=(0, 0, 0), giro=-30, col=(0.55, 0.33, 0.17), t=1.0, n=26000):
    """Osito de peluche sentado."""
    piezas = [("e", (0, 0, 0.62), (0.46, 0.50, 0.58)), ("e", (0.03, 0, 1.42), (0.42, 0.46, 0.40)), ("e", (0.36, 0, 1.32), (0.18, 0.20, 0.15))]
    for s in (1, -1):
        piezas += [("e", (-0.02, s * 0.36, 1.75), (0.09, 0.16, 0.16)), ("c", (0.05, s * 0.42, 0.95), (0.34, s * 0.62, 0.52), 0.15, 0.17), ("c", (0.15, s * 0.28, 0.24), (0.80, s * 0.42, 0.20), 0.20, 0.20)]

    def f(p):
        d = 9.0
        for x in piezas:
            d = g.smin(d, g.elip(p, x[1], x[2]) if x[0] == "e" else g.caps(p, *x[1:]), 0.05)
        return d

    v, q, nn = g.malla(f, (-0.8, -1.1, -0.05), (1.3, 1.1, 2.2), 0.045)
    R, rn = g.rot_z(giro), np.random.default_rng(6)
    pone = lambda P: (P * t) @ R.T + A(*c)
    colr = lambda P: np.where((g.elip(P, (0.38, 0, 1.31), (0.20, 0.20, 0.15)) < 0.03)[:, None], A(0.80, 0.62, 0.42), A(*col))
    e.malla_ob("peluche", pone(v), q, e.mat("peluche_m", rug=0.9, atributo="col"), colr(v) * 0.6)
    P, N = g.sembrar(v, q, nn, n, None, rn)
    H = g.hebras(P, N, rn.normal(size=P.shape), 0.075, 4, parado=1.0, caida=0.1, desorden=0.6, r=rn)
    e.pelo_ob("peluche_p", pone(H.reshape(-1, 3)).reshape(H.shape), colr(P) * rn.uniform(0.75, 1.2, (len(P), 1)), 0.0075 * t, e.mat_pelo("peluche_pm", 0.7, 0.15))
    ne = e.mat("ojo_p", (0.012, 0.010, 0.010), 0.12)
    for s in (1, -1):
        X.bola(pone(A(0.385, s * 0.17, 1.52)[None])[0], 0.052 * t, ne, 18)
    X.bola(pone(A(0.545, 0, 1.37)[None])[0], A(0.05, 0.08, 0.055) * t, ne, 18)


def cama_perro(c=(0, 0, 0), r=3.6, col=(0.040, 0.125, 0.235), adentro=(0.86, 0.78, 0.66), ovalo=0.82, n=60000):
    """Cama redonda mullida con borde y una entrada más baja adelante (−y). Devuelve la altura del colchón."""
    rn = np.random.default_rng(9)
    nu, nv = 200, 40
    U, V = np.meshgrid(np.linspace(0, 2 * np.pi, nu, endpoint=False), np.linspace(0, 2 * np.pi, nv, endpoint=False), indexing="ij")
    baja = 1 - 0.42 * np.exp(-((np.angle(np.exp(1j * (U + np.pi / 2))) / 0.55) ** 2))
    gr = 0.62 * (1 + 0.05 * np.abs(np.sin(U * 7)) ** 0.6)
    P = np.stack([(r - 0.55 + gr * np.cos(V)) * np.cos(U), (r - 0.55 + gr * np.cos(V)) * np.sin(U) * ovalo, np.maximum((0.58 + gr * np.sin(V)) * baja, 0)], -1).reshape(-1, 3)
    i = np.arange(nu * nv).reshape(nu, nv)
    q = np.stack([i, np.roll(i, -1, 0), np.roll(np.roll(i, -1, 0), -1, 1), np.roll(i, -1, 1)], -1).reshape(-1, 4)
    e.malla_ob("cama_borde", P + A(*c), q, X._tela("cama_t", col))
    P, q = e.torno([(0, 0.50), (r * 0.5, 0.46), (r * 0.80, 0.42), (r * 0.9, 0.2)], 90)
    P = P * A(1, ovalo, 1)
    P[:, 2] += 0.05 * g.ruido3(P + 3, 1.4)
    e.malla_ob("cama_colchon", P + A(*c), q, e.mat("colchon", tuple(x * 0.6 for x in adentro), 0.95))
    rr, an = r * 0.83 * np.sqrt(rn.random(n)), rn.uniform(0, 2 * np.pi, n)
    B = np.stack([rr * np.cos(an), rr * np.sin(an) * ovalo, 0.47 - 0.05 * (rr / r) + 0 * rr], 1) + A(*c)
    H = g.hebras(B, np.repeat(A(0, 0, 1)[None], n, 0), rn.normal(size=(n, 3)), 0.20, 4, parado=0.9, caida=0.2, desorden=0.7, r=rn)
    e.pelo_ob("cama_pelo", H, A(*adentro) * rn.uniform(0.78, 1.12, (n, 1)), 0.013, e.mat_pelo("cama_pm", 0.8, 0.15))
    return 0.50


def cucha(c=(0, 0, 0), giro=0, col=(0.72, 0.30, 0.12), techo=ACERO, t=1.0):
    """Cucha de madera con techo a dos aguas; la puerta mira a −y."""
    R = g.rot_z(giro)
    ma = X.mat_ruido("cucha_m", tuple(x * 0.75 for x in col), col, 3, 0.65, 0.25, (0.5, 0.5, 6))
    te = X.mat_ruido("cucha_t", tuple(x * 0.7 for x in techo), techo, 4, 0.6, 0.25)
    pone = lambda P: (A(*P) * t) @ R.T + A(*c)
    w, d, h, hh = 3.6, 4.2, 4.6, 2.2
    o = []
    # frente y fondo con pico; el frente lleva la puerta recortada
    fi = np.linspace(0, np.pi, 24)
    arco = [(-1.55, 0.35)] + [(-1.55 * np.cos(a), 2.7 + 1.55 * np.sin(a)) for a in fi] + [(1.55, 0.35)]
    borde = [(-w, 0), (-w, h), (0, h + hh), (w, h), (w, 0)]
    malla = bpy.data.meshes.new("frente")
    import bmesh
    bm = bmesh.new()
    va = [bm.verts.new((x, 0, z)) for x, z in borde]
    vb = [bm.verts.new((x, 0, z)) for x, z in arco]
    ed = [bm.edges.new((a, b)) for L_ in (va, vb) for a, b in zip(L_, L_[1:] + L_[:1])]
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=ed)
    bm.to_mesh(malla)
    V = np.array([v.co for v in malla.vertices])
    F = [tuple(p.vertices) for p in malla.polygons]
    for y in (-d, -d + 0.25):
        o.append(e.malla_ob("cucha_f", pone(V + A(0, y, 0)), F, ma, suave=False))
    n = len(arco)
    Va = np.array([(x, y, z) for y in (-d, -d + 0.25) for x, z in arco])
    e.malla_ob("cucha_canto", pone(Va), [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], ma, suave=False)
    X.tubo(pone(np.array([(x, -d - 0.04, z) for x, z in arco])), 0.10 * t, e.mat("marco_cu", CREMA, 0.5), 10)
    e.malla_ob("cucha_fondo", pone([(x, d, z) for x, z in borde]), [(0, 1, 2, 3, 4)], ma, suave=False)
    for s in (-1, 1):
        e.malla_ob("cucha_l", pone([(s * w, -d, 0), (s * w, d, 0), (s * w, d, h), (s * w, -d, h)]), [(0, 1, 2, 3)], ma, suave=False)
        for k in range(5):  # tablas del techo
            a, b = k / 5, (k + 1.15) / 5
            p = lambda u, y, e_: (s * (0.0 + u * (w + 0.7)), y, h + hh + 0.28 - u * (w + 0.7) * hh / w + e_)
            y0, y1 = -d - 0.6, d + 0.5
            Q = [p(a, y0, 0.05), p(b, y0, 0.17), p(b, y1, 0.17), p(a, y1, 0.05), p(a, y0, -0.12), p(b, y0, -0.0), p(b, y1, -0.0), p(a, y1, -0.12)]
            e.malla_ob("cucha_te", pone(Q), [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (3, 2, 6, 7)], te, suave=False)
    X.plano(pone((0, 0, 0.32)), R @ A(2 * w * t, 0, 0), R @ A(0, 2 * d * t, 0), e.mat("cucha_p", (0.10, 0.05, 0.03), 0.9))


def maceta(c=(0, 0, 0), r=1.0, alto=1.7, col=(0.62, 0.24, 0.11), hojas=150, verde=(0.10, 0.30, 0.08), largo=2.6, semilla=1, flor=None):
    """Maceta de barro con planta de hojas en arco (y flores si `flor` = color)."""
    X.torno(c, [(0, alto * 0.86), (r * 0.86, alto * 0.86), (r * 0.90, alto), (r * 1.06, alto), (r * 1.06, alto * 0.82), (r * 0.97, alto * 0.80), (r * 0.72, 0.0), (0, 0)], X.mat_ruido("barro", tuple(x * 0.8 for x in col), col, 5, 0.85, 0.15), 64, "maceta")
    rn = np.random.default_rng(semilla)
    V, F, C = [], [], []
    for i in range(hojas):
        an, sal = rn.uniform(0, 2 * np.pi), rn.uniform(0.15, 1.0)
        L, w = largo * rn.uniform(0.55, 1.0), 0.13 * largo * rn.uniform(0.7, 1.1)
        u = np.linspace(0, 1, 9)
        x, z = L * sal * u**1.2, L * (u - 0.62 * sal * u**2.4)
        an2 = w * np.sin(np.pi * np.clip(u * 0.93 + 0.05, 0, 1)) ** 0.8
        d, l = A(np.cos(an), np.sin(an), 0), A(-np.sin(an), np.cos(an), 0)
        b0 = A(*c) + A(0, 0, alto * 0.86) + d * 0.25 * r * rn.random()
        P = b0 + x[:, None] * d + z[:, None] * A(0, 0, 1)
        k = len(V) * 27
        V.append(np.concatenate([P - an2[:, None] * l + A(0, 0, 0.03), P - A(0, 0, 0.02), P + an2[:, None] * l + A(0, 0, 0.03)]))
        F += [(k + a * 9 + j, k + a * 9 + j + 1, k + (a + 1) * 9 + j + 1, k + (a + 1) * 9 + j) for a in (0, 1) for j in range(8)]
        C.append(np.repeat((A(*verde) * rn.uniform(0.6, 1.5) * A(rn.uniform(0.8, 1.5), 1, 1))[None], 27, 0))
        if flor and i % 5 == 0:
            X.bola(P[-1], 0.16, e.mat("flor", flor, 0.6), 12)
    e.malla_ob("hojas", np.concatenate(V), F, e.mat_pelo("hoja_m", 0.45, 0.30), np.concatenate(C))


_COPAS = {}


def arbol(c=(0, 0, 0), h=46, semilla=1, verde=(0.21, 0.42, 0.060), hojas=26000, tronco=(0.16, 0.095, 0.060), copa=0.42):
    """Árbol de hojas de verdad (tarjetitas translúcidas). Los que comparten `semilla` comparten la malla: un parque entero pesa poco."""
    if semilla not in _COPAS or _COPAS[semilla].users == 0:
        r = np.random.default_rng(semilla)
        cen = [A(0, 0, 0.74)] + [A(np.cos(a) * d, np.sin(a) * d, z) for a, d, z in zip(r.uniform(0, 6.28, 13), r.uniform(0.10, 0.30, 13) * copa / 0.42, r.uniform(0.52, 0.92, 13))]
        rad = [0.20] + list(r.uniform(0.11, 0.18, 13))
        k = r.integers(0, len(cen), hojas)
        D = r.normal(size=(hojas, 3))
        D /= np.linalg.norm(D, axis=1, keepdims=True)
        P = np.array(cen)[k] + D * np.array(rad)[k][:, None] * r.uniform(0.70, 1.08, (hojas, 1)) * A(1.15, 1.15, 0.85)
        n = D + r.normal(size=D.shape) * 0.7 + A(0, 0, 0.5)
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        a = np.cross(n, r.normal(size=D.shape))
        a /= np.linalg.norm(a, axis=1, keepdims=True)
        b = np.cross(n, a)
        t = 0.0130 * r.uniform(0.7, 1.3, (hojas, 1))
        V = np.stack([P - a * t * 1.7, P + b * t, P + a * t * 1.7, P - b * t], 1).reshape(-1, 3)
        som = np.clip(0.80 + 0.7 * (P[:, 2:] - 0.62) + 0.25 * D[:, 2:], 0.6, 1.3)
        col = np.repeat(A(*verde) * som * r.uniform(0.65, 1.35, (hojas, 1)) * np.concatenate([r.uniform(0.75, 1.5, (hojas, 1)), np.ones((hojas, 2))], 1), 4, 0)
        o = e.malla_ob("copa", V, np.arange(hojas * 4).reshape(-1, 4), e.mat_pelo(f"follaje{semilla}", 0.5, 0.55), col, suave=False)
        _COPAS[semilla] = o.data
        ob = o
    else:
        ob = e.colgar(bpy.data.objects.new("copa", _COPAS[semilla]))
    ob.scale, ob.location, ob.rotation_euler = (h, h, h), c, (0, 0, c[0] * 0.7 + c[1])
    tm = X.mat_ruido("corteza", tuple(x * 0.55 for x in tronco), tronco, 1.1, 0.95, 0.9, (1, 1, 0.22))
    r = np.random.default_rng(semilla + 50)
    z = np.linspace(0, 0.66, 9)
    B = A(*c) + np.stack([0.018 * np.sin(z * 7), 0.014 * np.cos(z * 5) - 0.014, z], 1) * h
    X.tubo(B, h * (0.030 - 0.026 * z) * (1 + 0.6 * np.exp(-z / 0.025)), tm, 18, "tronco")
    for k in range(5):
        a, z0 = 2 * np.pi * k / 5 + r.uniform(-0.4, 0.4), r.uniform(0.34, 0.50)
        d = A(np.cos(a), np.sin(a), 0)
        X.tubo([A(*c) + (A(0, 0, z0)) * h, A(*c) + (d * 0.09 + A(0, 0, z0 + 0.10)) * h, A(*c) + (d * 0.20 + A(0, 0, z0 + 0.19)) * h], [0.012 * h, 0.009 * h, 0.004 * h], tm, 9, "rama")


def banco(c=(0, 0, 0), giro=0, largo=16, col=(0.40, 0.19, 0.085)):
    """Banco de plaza de listones con patas de hierro (asiento a 4,4)."""
    R = g.rot_z(giro)
    ma, fe = X.mat_ruido("listones", tuple(x * 0.7 for x in col), col, 2, 0.55, 0.25, (0.25, 5, 5)), e.mat("hierro", (0.022, 0.030, 0.034), 0.45, Metallic=0.6)
    for y, z, i in ((-1.6, 4.4, 0), (-0.75, 4.45, 0), (0.10, 4.45, 0), (0.95, 4.45, 0), (1.85, 5.6, 78), (2.05, 6.6, 78), (2.25, 7.6, 78)):
        V = np.array([[x, y_, z_] for x in (-largo / 2, largo / 2) for y_ in (-0.36, 0.36) for z_ in (-0.11, 0.11)]) @ g.rot_x(i).T + A(0, y, z)
        o = e.malla_ob("liston", V @ R.T + A(*c), [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]], ma, suave=False)
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments = 0.06, 2
    for s in (-1, 1):
        x = s * largo * 0.40
        for P in ([(x, -1.8, 0), (x, -1.5, 2.3), (x, -1.8, 4.25), (x, 1.2, 4.25), (x, 1.75, 5.2), (x, 2.45, 8.0)], [(x, 1.9, 0), (x, 1.3, 2.4), (x, 1.2, 4.2)]):
            X.tubo(np.array(P) @ R.T + A(*c), 0.17, fe, 10, "pata")


class Correa:
    """Correa lisa entre dos puntos, con caída natural. `poner(a, b, largo)`: `a` = argolla del collar (`D.mundo`/`D.en_cabeza`), `b` = la mano."""

    def __init__(self, col=TURQUESA, r=0.085):
        self.m, self.r, self.ob = X._tela("correa", col), r, None

    def poner(self, a, b, largo=1.12, piso=0.09):
        a, b = A(*a), A(*b)
        d = np.linalg.norm(b - a)
        u = np.linspace(0, 1, 60)
        fl = d * np.sqrt(max(0, 0.375 * (largo - 1)))
        P = a + (b - a) * u[:, None]
        P[:, 2] = np.maximum(P[:, 2] - 4 * fl * u * (1 - u), np.minimum(piso, P[:, 2]))
        if self.ob:
            bpy.data.objects.remove(self.ob, do_unlink=True)
        self.ob = X.tubo(P, self.r, self.m, 10, "correa")
        return self.ob


class Piernas:
    """Persona de la cintura para abajo (a la altura de los ojos del perro no hace falta más): jean, zapatillas sin marca y borde de la remera.
    Parada en `pos`, mira hacia `giro` (0 = +x). `poner(pos, giro)` la mueve. Para la mano, `cosas3d.Mano` con la misma `manga`."""

    def __init__(self, pos=(0, 0, 0), giro=0.0, jean=(0.045, 0.095, 0.185), zapa=CREMA, remera=AMBAR, separa=1.15, paso=0.5):
        import cosas3d as K
        self.r = K.vacio("persona")
        r_ = np.random.default_rng(5)
        mj = X.mat_ruido("jean", tuple(x * 0.72 for x in jean), jean, 7, 0.92, 0.35)
        mz, ms, ml = X._tela("zapa", zapa), e.mat("suela", (0.90, 0.88, 0.83), 0.6), e.mat("cordon_z", (0.93, 0.92, 0.88), 0.8)
        t = np.linspace(0, 1, 90)

        def zapa_sdf(q):
            d = g.smin(g.elip(q, (0.05, 0, 0.62), (0.72, 0.50, 0.62)), g.elip(q, (1.05, 0, 0.42), (0.98, 0.52, 0.42)), 0.35)
            d = g.smin(d, g.caps(q, A(-0.12, 0, 0.6), A(-0.18, 0, 1.25), 0.44, 0.40), 0.18)
            return np.maximum(d, 0.10 - q[..., 2])

        def suela_sdf(q):
            d = np.minimum(g.elip(q, (0.05, 0, 0.16), (0.82, 0.60, 0.6)), g.elip(q, (1.08, 0, 0.16), (1.08, 0.62, 0.6)))
            return np.maximum(np.maximum(d, q[..., 2] - 0.27), 0.0 - q[..., 2])

        z1, z2 = g.malla(zapa_sdf, (-0.9, -0.7, 0.0), (2.2, 0.7, 1.8), 0.045), g.malla(suela_sdf, (-1.0, -0.8, -0.05), (2.3, 0.8, 0.5), 0.040)
        for s in (-1, 1):
            dx = paso * s * 0.5
            for (v, c, _), m, n in ((z1, mz, "zapatilla"), (z2, ms, "suela")):
                e.malla_ob(n, v * A(1, 1, 1) + A(dx, s * separa, 0), c, m, padre=self.r)
            for k in range(4):
                x = 0.52 + 0.20 * k
                h = 0.94 - 0.15 * k
                u = np.linspace(-1, 1, 9)
                X.tubo(np.stack([dx + x + 0.04 * u, s * separa + 0.30 * u, h - 0.13 * u * u + 0.03], 1), 0.040, ml, 8, "cordon_z").parent = self.r
            P = np.stack([dx * (1 - t) - 0.10 + 0.32 * np.sin(np.pi * t) * 0.8, s * (separa - 0.10 * t), 0.72 + 8.2 * t], 1)
            ra = 0.74 + 0.10 * np.exp(-((t - 0.50) / 0.10) ** 2) + 0.26 * t ** 1.6 + 0.035 * np.sin(38 * t + s) * np.exp(-t * 7) + 0.022 * np.sin(55 * t) * np.exp(-((t - 0.48) / 0.09) ** 2)
            X.tubo(P, ra, mj, 40, "pierna").parent = self.r
            X.tubo(np.stack([P[0] + A(0, 0, 0.02), P[0] + A(0, 0, 0.30)]), ra[0] + 0.035, mj, 40, "dobladillo").parent = self.r
        c = A(-0.05, 0, 0)
        P, q = e.esfera(60, 40)
        e.malla_ob("cadera", P * A(1.28, 1.95, 1.25) + c + A(0, 0, 8.7), q, mj, padre=self.r)
        k = np.linspace(0, 1, 40)
        a = np.linspace(0, 2 * np.pi, 72, endpoint=False)
        z_ = 8.35 + 6.8 * k
        F_ = 1 + 0.028 * np.sin(6 * a)[None] * (1 - k)[:, None] + 0.018 * np.sin(11 * a + 1)[None] * (1 - k)[:, None] + 0.018 * np.sin(5.2 * z_[:, None] + 2.2 * np.sin(2 * a)[None]) * np.exp(-((k - 0.22) / 0.16) ** 2)[:, None]
        W_ = np.interp(k, [0, 0.03, 0.30, 0.65, 1], [2.30, 2.36, 2.12, 2.30, 2.55])[:, None]
        V = np.stack([W_ * 0.68 * np.cos(a)[None] * F_, W_ * np.sin(a)[None] * F_, np.repeat(z_[:, None], 72, 1)], -1).reshape(-1, 3)
        i = np.arange(40 * 72).reshape(40, 72)
        e.malla_ob("remera", V + c, np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4), X._tela("remera", remera), padre=self.r)
        self.poner(pos, giro)

    def poner(self, pos, giro=0.0):
        self.r.location = pos
        self.r.rotation_euler = (0, 0, np.radians(giro))


def camara_filmacion(c, hacia, t=1.0, padre=None):
    """Cámara de filmar genérica, sin marca: cuerpo, lente, visera y lucecita roja. Apunta de `c` a `hacia`."""
    from mathutils import Vector
    import cosas3d as K
    r = K.vacio("filmadora", c)
    r.rotation_euler = (Vector(hacia) - Vector(c)).to_track_quat("X", "Z").to_euler()
    ne, gr = e.mat("cam_n", (0.016, 0.018, 0.022), 0.38, Coat_Weight=0.3), e.mat("cam_g", (0.10, 0.11, 0.13), 0.45)
    for o in (X.caja((0, 0, 0), (2.3 * t, 1.15 * t, 1.3 * t), ne, 0.12 * t), X.caja((-0.2 * t, 0, 0.92 * t), (1.3 * t, 0.36 * t, 0.26 * t), gr, 0.08 * t), X.caja((0.5 * t, 0.66 * t, 0.1 * t), (1.1 * t, 0.16 * t, 0.8 * t), gr, 0.05 * t)):
        o.parent = r
    for x0, x1, ra, m in ((1.1, 1.75, 0.50, gr), (1.7, 2.15, 0.58, ne)):
        X.tubo([(x0 * t, 0, 0), (x1 * t, 0, 0)], ra * t, m, 40, "lente").parent = r
    X.bola((2.02 * t, 0, 0), (0.10 * t, 0.46 * t, 0.46 * t), e.mat("vidrio_c", (0.03, 0.05, 0.10), 0.04, Coat_Weight=1.0), 32).parent = r
    X.bola((1.17 * t, -0.42 * t, 0.46 * t), 0.075 * t, e.mat_luz("rec", (1.0, 0.05, 0.03), 9.0), 12).parent = r
    return r


def recinto_prueba(ancho=15.0, fondo=20.0, alto=10.5, hueco=(9.6, 9.4)):
    """Recinto de ensayo de conducta: tres paredes bajas de madera clara, sin techo, con una abertura al frente (+y) donde aparece lo que el perro mira.
    El perro va en el origen mirando a +y; la abertura está en y = 10. Devuelve esa y."""
    estudio("crema")
    ma, ca = mat_madera("terciado", (0.62, 0.44, 0.26), (0.74, 0.55, 0.34), (30.0, 9.0), 0.6), e.mat("canto_r", (0.86, 0.80, 0.70), 0.55)
    mv = mat_madera("terciado_v", (0.62, 0.44, 0.26), (0.74, 0.55, 0.34), (30.0, 9.0), 0.6, eje=1)
    yf, x = 10.0, ancho / 2
    X.plano((0, 0, 0.012), (ancho + 7, 0, 0), (0, fondo * 2.2, 0), X.mat_ruido("goma", (0.38, 0.41, 0.42), (0.44, 0.47, 0.48), 5, 0.9, 0.12), "goma")
    for s in (-1, 1):
        X.caja((s * (x + 0.25), yf - fondo / 2, alto / 2), (0.5, fondo, alto), mv, 0.05)
        X.caja((s * (x + 0.25), yf - fondo / 2, alto + 0.12), (0.8, fondo + 0.3, 0.3), ca, 0.06)
        w = x - hueco[0] / 2
        X.caja((s * (hueco[0] / 2 + w / 2), yf, alto / 2), (w, 0.5, alto), ma, 0.05)
        X.caja((s * (hueco[0] / 2 + 0.1), yf - 0.1, hueco[1] / 2), (0.45, 0.8, hueco[1]), ca, 0.06)
        X.caja((s * (hueco[0] / 2 + w / 2), yf, alto + 0.12), (w + 0.3, 0.8, 0.3), ca, 0.06)
    return yf


class Pantalla:
    """Pantalla grande sin marca con la silueta OPACA de un perro visto de atrás (como los videos de los estudios). `D` es ese perro: se anima como cualquiera.
    Está en y = `y`, mira hacia −y. La silueta va en un cajón luminoso detrás del marco."""

    def __init__(self, c=(0, 9, 0), ancho=9.0, alto=10.5, base=1.6, ficha=None, dens=0.12, fondo=(0.16, 0.50, 0.78), sombra=(0.006, 0.022, 0.050), fuerza=1.5):
        import caninos as C
        x, y, z0 = c[0], c[1], c[2] + base
        ne = e.mat("marco_p", (0.018, 0.022, 0.028), 0.32, Coat_Weight=0.4)
        for s in (-1, 1):
            X.caja((x + s * (ancho / 2 + 0.2), y + 0.9, z0 + alto / 2), (0.4, 2.6, alto + 0.8), ne, 0.06)
            X.caja((x + s * ancho * 0.3, y + 0.8, c[2] + base / 2 - 0.1), (0.5, 2.6, base), ne, 0.06)
        for z in (z0 - 0.2, z0 + alto + 0.2):
            X.caja((x, y + 0.9, z), (ancho + 0.8, 2.6, 0.4), ne, 0.06)
        X.plano((x, y + 9.9, z0 + alto / 2), (ancho + 14, 0, 0), (0, 0, alto + 14), e.mat_luz("luz_p", fondo, fuerza), "fondo_p")
        for s in (-1, 1):
            X.caja((x + s * (ancho / 2 + 6.2), y + 2.2, z0 + alto / 2), (12.0, 0.1, alto + 24), ne)
        X.caja((x, y + 2.2, z0 + alto + 6.4), (ancho + 8, 0.1, 12.0), ne)
        X.caja((x, y + 2.2, z0 - 1.0), (ancho + 8, 0.1, 1.6), ne)
        antes = set(bpy.data.objects)
        self.D = C.Perro(ficha or C.MESTIZO, dens=dens)
        so = e.mat_luz("silueta", sombra, 1.0)
        for o in set(bpy.data.objects) - antes:
            for s in o.material_slots:
                s.material = so
        self.pos = (x, y + 5.0, z0 + 0.15)
        X.plano((x, y + 5.6, z0 + 0.13), (ancho + 6, 0, 0), (0, 8.5, 0), e.mat_luz("suelo_pl", tuple(0.62 * x for x in fondo), fuerza), "suelo_p")


# ---------- escenarios ----------
def estudio(tono="crema", con_pedestal=False, k=1.0):
    """Ciclorama curvo de estudio. `tono`: crema, turquesa, acero, ambar o alerta. Devuelve la altura donde se apoya el perro."""
    c = dict(crema=(0.74, 0.62, 0.47), turquesa=(0.045, 0.34, 0.34), acero=(0.075, 0.17, 0.28), ambar=(0.76, 0.36, 0.07), alerta=(0.62, 0.10, 0.045))[tono]
    e.mundo(tuple(0.35 + 0.5 * x for x in c), tuple(0.25 + 0.4 * x for x in c), 0.24)
    a = np.linspace(0, np.pi / 2, 24)
    R, y0 = 12, 16
    per = [(-60, 0)] + [(y0 + R * np.sin(x), R - R * np.cos(x)) for x in a] + [(y0 + R, 70)]
    V = np.array([(x, y, z) for y, z in per for x in (-80, 80)])
    e.malla_ob("ciclorama", V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(per) - 1)], e.mat("ciclo", c, 0.85))
    z = pedestal() if con_pedestal else 0.0
    tres_puntos((0, 0, 2.6 + z), 1.0, k)
    e.luz_area((0, 9, 1.0), (0, 24, 12), 7, 1500 * k, tuple(min(1, 0.45 + x) for x in c), visible=False)  # halo del fondo
    return z


def _cesped(n, zona, alto=0.62, col=((0.30, 0.46, 0.055), (0.085, 0.22, 0.025)), fuera=None, semilla=2):
    return X.pasto(n, zona, alto, col, semilla, fuera, radio=0.019, matas=0.35)


def parque(pasto_n=120000, con_banco=True, camino=True, hora="mediodia"):
    """Plaza luminosa: césped, sendero de polvo de ladrillo, árboles, banco y lomas. `hora` = "mediodia" o "tarde" (dorada). Devuelve el pasto para `X.viento_pasto`."""
    tarde = hora == "tarde"
    cielo(*(((0.30, 0.42, 0.72), (1.0, 0.78, 0.52)) if tarde else ()), fuerza=0.95 if tarde else 1.0, semilla=2.0)
    sol((-11, 7, 6.5) if tarde else (-8, -8, 13), 5.0 if tarde else 4.4, (1.0, 0.70, 0.40) if tarde else (1.0, 0.92, 0.78))
    e.luz_area((8, -13, 7), (0, 0, 2.4), 9, 1500 if tarde else 700, (1.0, 0.90, 0.78), visible=False)
    ve = X.mat_ruido("suelo_pasto", (0.075, 0.17, 0.022), (0.15, 0.27, 0.040), 0.35, 0.95, 0.6)
    u, v = np.meshgrid(np.linspace(-190, 190, 150), np.linspace(-30, 260, 120), indexing="ij")
    P = np.stack([u, v, 0 * u], -1).reshape(-1, 3)
    P[:, 2] = suave(P[:, 1], 55, 210) * (13 + 9 * g.ruido3(P * 0.02, 1.0)) + suave(P[:, 1], 24, 60) * 0.8 * g.ruido3(P * 0.05 + 3, 1.0)
    i = np.arange(150 * 120).reshape(150, 120)
    e.malla_ob("suelo", P, np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), ve)
    eje = lambda y: 17 + 0.55 * y - 0.0046 * y * y
    en = lambda x, y: np.abs(x - eje(y)) < 6.2 + 0.4 * np.sin(y * 0.5)
    if camino:
        y = np.linspace(-14, 120, 90)
        w = 6.4 + 0.3 * np.sin(y * 0.9)
        V = np.concatenate([np.stack([eje(y) - w, y, 0.05 + 0 * y], 1), np.stack([eje(y) + w, y, 0.05 + 0 * y], 1)])
        V[:, 2] += 0.02 + suave(V[:, 1], 24, 60) * 0.9
        e.malla_ob("camino", V, [(j, j + 1, j + 91, j + 90) for j in range(89)], X.mat_ruido("ladrillo_p", (0.42, 0.19, 0.10), (0.56, 0.28, 0.16), 2.4, 0.95, 0.5))
    pa = _cesped(pasto_n, (-17, 21, -12, 30), fuera=(lambda x, y: en(x, y)) if camino else None)
    for x, y, h, s in ((-19, 34, 52, 1), (30, 46, 56, 2), (-44, 66, 60, 2), (4, 92, 58, 1), (58, 84, 62, 1), (-78, 110, 66, 1), (34, 128, 60, 2), (-26, 132, 62, 2), (92, 120, 66, 2)):
        arbol((x, y, 0 if y < 60 else 3), h, s)
    if con_banco:
        banco((-6.5, 25, 0), -8)
    return pa


def vereda(casa=True, arbolito=True):
    """Vereda de barrio: baldosas acanaladas, cordón, calle (adelante), frente de casa con puerta, ventana y macetas, árbol en su cazuela."""
    cielo(semilla=5.0)
    sol((-9, -10, 11), 4.0)
    e.luz_area((9, -14, 7), (0, 0, 2.4), 9, 600, NEUTRA, visible=False)
    ba = mat_baldosa("vainilla", (0.50, 0.43, 0.33), (0.58, 0.50, 0.38), (0.24, 0.21, 0.18), 4.0, 4.0, 0, 0.82, 0.45, vainillas=5)
    X.plano((0, 4, 0), (180, 0, 0), (0, 26, 0), ba, "vereda")
    co = X.mat_ruido("cordon", (0.38, 0.37, 0.35), (0.52, 0.51, 0.48), 2, 0.9, 0.4)
    X.caja((0, -9.7, -0.70), (180, 1.4, 1.5), co, 0.12)
    X.plano((0, -60, -1.4), (180, 0, 0), (0, 100, 0), X.mat_ruido("asfalto", (0.045, 0.047, 0.052), (0.085, 0.087, 0.092), 9, 0.92, 0.7), "calle")
    if casa:
        y = 17.0
        pa = X.mat_ruido("revoque", (0.62, 0.40, 0.21), (0.72, 0.49, 0.27), 0.8, 0.92, 0.35)
        pi = X.mat_ruido("zocalo", (0.17, 0.19, 0.20), (0.26, 0.28, 0.29), 2, 0.8, 0.5)
        bl, ma = e.mat("marco_v", (0.86, 0.82, 0.74), 0.5), X.mat_ruido("puerta_m", (0.012, 0.17, 0.17), (0.020, 0.24, 0.23), 1.4, 0.45, 0.15, (4, 4, 0.4))
        X.caja((0, y + 1, 22), (180, 2, 44), pa)
        X.caja((0, y - 0.12, 2.6), (180, 0.4, 5.2), pi, 0.05)
        px = -14
        X.caja((px, y - 0.35, 10.6), (11.4, 0.9, 21.4), bl, 0.08)
        X.caja((px, y - 0.75, 10.2), (9.6, 0.5, 20.0), ma, 0.05)
        for z, al in ((15.0, 7.4), (5.6, 7.4)):
            for dx in (-2.2, 2.2):
                X.caja((px + dx, y - 1.05, z), (3.4, 0.22, al), ma, 0.12)
        X.bola((px + 4.0, y - 1.35, 10.0), 0.38, e.mat("bronce_v", (0.72, 0.48, 0.18), 0.25, Metallic=1.0))
        X.caja((px, y - 2.4, 0.30), (13, 4.2, 0.6), co, 0.08)
        vx = 13
        X.caja((vx, y - 0.30, 17), (15.5, 0.8, 15.5), bl, 0.08)
        for dx in (-3.45, 3.45):
            X.caja((vx + dx, y - 0.62, 17), (6.2, 0.4, 13.8), e.mat("vidrio_v", (0.10, 0.17, 0.21), 0.06, Coat_Weight=1.0), 0.02)
        X.caja((vx, y - 1.0, 8.9), (16.6, 2.4, 0.6), bl, 0.08)
        for k, dx in enumerate((-5.5, -1.8, 1.9, 5.6)):
            maceta((vx + dx, y - 1.1, 9.2), 0.95, 1.5, hojas=70, largo=2.2, semilla=k, flor=((0.86, 0.12, 0.10), (0.95, 0.55, 0.06))[k % 2])
    if arbolito:
        X.caja((-24, -3.5, 0.06), (7.4, 7.4, 0.16), co, 0.05)
        X.plano((-24, -3.5, 0.16), (6.2, 0, 0), (0, 6.2, 0), X.mat_ruido("tierra", (0.075, 0.045, 0.028), (0.13, 0.08, 0.05), 6, 1.0, 0.8))
        arbol((-24, -3.5, 0), 58, 3)
    for x, h, c in ((60, 40, (0.42, 0.50, 0.50)), (-62, 34, (0.70, 0.60, 0.46))):
        X.caja((x, 19.5, h / 2), (52, 5, h), X.mat_ruido(f"vecina{x}", tuple(v * 0.88 for v in c), c, 0.8, 0.9, 0.2))


def pared_lisa(c1=(0.022, 0.135, 0.160), c2=(0.034, 0.185, 0.210)):
    """Para portadas: la pared de `vereda()` queda lisa y de un color que resalta al perro (petróleo), sin puerta, ventana ni macetas."""
    m = X.mat_ruido("revoque_portada", c1, c2, 0.8, 0.92, 0.3)
    for o in [o for o in bpy.data.objects if o.type == "MESH"]:
        n = [s.material.name for s in o.material_slots if s.material]
        y = float(np.mean([(o.matrix_world @ e.Vector(c)).y for c in o.bound_box]))
        if any(k.startswith("revoque") for k in n):
            for s in o.material_slots:
                s.material = m
        elif 13 < y < 17.6 and not any(k.startswith("zocalo") for k in n):
            o.hide_render = True


def patio(pasto_n=60000, con_cucha=True):
    """Patio de casa: piso de ladrillo, cantero de césped, paredón claro con enredadera, macetas y cucha de madera."""
    cielo(semilla=8.0)
    sol((-9, -9, 12), 4.2)
    e.luz_area((9, -13, 7), (0, 0, 2.4), 9, 650, NEUTRA, visible=False)
    X.plano((0, 0, 0), (120, 0, 0), (0, 44, 0), mat_baldosa("ladrillo_piso", (0.40, 0.150, 0.080), (0.54, 0.235, 0.130), (0.36, 0.30, 0.24), 4.4, 2.2, 0.5, 0.85, 0.5), "patio")
    X.plano((0, 27, 0.02), (120, 0, 0), (0, 16, 0), X.mat_ruido("suelo_pasto", (0.075, 0.17, 0.022), (0.15, 0.27, 0.040), 0.35, 0.95, 0.6), "cantero")
    X.caja((0, 19.6, 0.22), (120, 0.9, 0.55), X.mat_ruido("borde_c", (0.62, 0.56, 0.47), (0.74, 0.68, 0.58), 3, 0.85, 0.3), 0.08)
    pa = X.pasto(pasto_n, (-26, 26, 20.2, 34), 0.75, ((0.30, 0.46, 0.055), (0.085, 0.22, 0.025)), 2, None, radio=0.024, matas=0.35)
    X.caja((0, 36, 11), (140, 2, 22), X.mat_ruido("medianera", (0.52, 0.43, 0.31), (0.62, 0.53, 0.40), 0.5, 0.92, 0.35))
    X.caja((0, 35.8, 22.3), (140, 3, 0.8), X.mat_ruido("borde_m", (0.42, 0.17, 0.10), (0.52, 0.24, 0.14), 2, 0.85, 0.3), 0.1)
    # enredadera
    r = np.random.default_rng(4)
    n = 22000
    x, z = r.normal(14, 7.0, n), 22 - np.abs(r.normal(0, 7.5, n))
    ok = z > 0.6
    x, z = x[ok], z[ok]
    n = len(x)
    P = np.stack([x, 34.7 - r.random(n) * 0.9, z], 1)
    nn = A(0, -1, 0.35) + r.normal(size=(n, 3)) * 0.45
    nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    a = np.cross(nn, r.normal(size=(n, 3)))
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b, t = np.cross(nn, a), r.uniform(0.26, 0.50, (n, 1))
    V = np.stack([P - a * t * 1.2, P + b * t, P + a * t * 1.2, P - b * t], 1).reshape(-1, 3)
    e.malla_ob("enredadera", V, np.arange(4 * n).reshape(-1, 4), e.mat_pelo("enred_m", 0.45, 0.30), np.repeat(A(0.085, 0.25, 0.045) * r.uniform(0.55, 1.5, (n, 1)), 4, 0), suave=False)
    for k, (mx, my, rr) in enumerate(((-27, 15.5, 1.7), (-23, 17.2, 1.2), (21, 16, 1.8))):
        maceta((mx, my, 0), rr, rr * 1.7, hojas=130, largo=3.4 * rr / 1.4, semilla=k + 3, flor=(None, (0.95, 0.55, 0.06), None)[k])
    if con_cucha:
        cucha((-9.5, 14.5, 0), 14, t=1.35)
    return pa


def living_dia(cama=False, sillon=True):
    """Living de día a escala del perro: ventanal con sol, paredes verde petróleo (el dorado resalta), sillón, alfombra y planta."""
    cielo(horizonte=(0.80, 0.88, 0.94), fuerza=0.62, semilla=3.0)
    X.plano((0, -6, 0), (110, 0, 0), (0, 48, 0), mat_madera(), "piso")
    pa = X.mat_ruido("pared_l", (0.070, 0.225, 0.225), (0.085, 0.260, 0.255), 0.8, 0.88, 0.08)
    bl = e.mat("blanco", (0.80, 0.76, 0.68), 0.5)
    vx, vz, vw, vh, y = -9.5, 13.5, 11.5, 15.0, 17.0
    x0, x1, z0, z1 = vx - vw / 2, vx + vw / 2, vz - vh / 2, vz + vh / 2
    for c, t in (((-55 / 2 + x0 / 2 - 5, y + 0.4, 14), (x0 + 65, 0.8, 28)), ((x1 / 2 + 27.5, y + 0.4, 14), (55 - x1, 0.8, 28)), ((vx, y + 0.4, z0 / 2), (vw, 0.8, z0)), ((vx, y + 0.4, (z1 + 28) / 2), (vw, 0.8, 28 - z1))):
        X.caja(c, t, pa)
    X.caja((0, y - 0.1, 0.65), (110, 0.35, 1.3), bl, 0.06)
    for c, t in (((x0 - 0.25, y - 0.15, vz), (0.6, 0.7, vh + 1.1)), ((x1 + 0.25, y - 0.15, vz), (0.6, 0.7, vh + 1.1)), ((vx, y - 0.15, z1 + 0.25), (vw + 1.1, 0.7, 0.6)), ((vx, y - 0.6, z0 - 0.25), (vw + 2.0, 1.7, 0.5)), ((vx, y + 0.1, vz), (0.28, 0.35, vh)), ((vx, y + 0.1, vz + 2), (vw, 0.35, 0.26))):
        X.caja(c, t, bl, 0.05)
    # afuera: jardín de verdad, desenfocado por la cámara
    X.plano((0, 120, -1), (400, 0, 0), (0, 200, 0), e.mat("jardin", (0.20, 0.36, 0.07), 0.95), "jardin")
    for ax, ay, ah, s in ((-20, 62, 40, 1), (4, 78, 46, 2), (-44, 88, 50, 1)):
        arbol((ax, ay, -1), ah, s, hojas=15000)
    te = X._tela("cortina", (0.80, 0.66, 0.46))
    for s in (-1, 1):
        nu, nv = 90, 24
        U, W = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")
        cx = vx + s * (vw / 2 + 1.1)
        V = np.stack([cx + s * (U - 0.35) * 3.6 * (1 - 0.18 * np.sin(np.pi * W)), y - 1.1 + 0.32 * np.sin(U * 26) * (0.5 + 0.5 * W), z1 + 1.7 - W * (z1 + 1.4)], -1).reshape(-1, 3)
        i = np.arange(nu * nv).reshape(nu, nv)
        e.malla_ob("cortina", V, np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), te)
    X.tubo([(x0 - 4.5, y - 1.1, z1 + 1.9), (x1 + 4.5, y - 1.1, z1 + 1.9)], 0.16, e.mat("bronce", (0.55, 0.34, 0.14), 0.3, Metallic=1.0))
    sol((-6.0, 15, 13.5), 5.0, (1.0, 0.84, 0.60), 1.5)
    X.alfombra((1.0, 1.0, 0), 9.0, ((0.80, 0.68, 0.50), (0.62, 0.27, 0.06)), 110000)
    if sillon:
        ts = X._tela("sofa", (0.62, 0.33, 0.12))
        sx, sy = 13.5, 11.5
        X.almohadon((sx, sy, 2.7), (19, 8.0, 3.0), ts)
        X.almohadon((sx, sy + 3.3, 6.0), (19, 2.8, 7.0), ts)
        for s in (-1, 1):
            X.almohadon((sx + s * 9.0, sy, 3.9), (2.6, 8.2, 5.0), ts)
        X.almohadon((sx - 6.0, sy + 0.8, 5.6), (4.4, 1.5, 4.2), X._tela("coj", (0.05, 0.30, 0.31)), (-18, 0, 12))
    X.caja((5.5, y - 0.1, 17.5), (6.4, 0.3, 8.0), e.mat("marco_c", (0.20, 0.10, 0.045), 0.4), 0.06)
    X.caja((5.5, y - 0.3, 17.5), (5.5, 0.2, 7.1), e.mat("papel", CREMA, 0.8))
    hu = e.mat("huella", AMBAR, 0.6)
    for x, z, rr in ((0, -0.7, 1.15), (-1.35, 0.85, 0.50), (-0.48, 1.65, 0.54), (0.52, 1.65, 0.54), (1.38, 0.85, 0.50)):
        X.bola((5.5 + x, y - 0.43, 17.5 + z), (rr, 0.05, rr * 0.88), hu)
    maceta((-19, 12.5, 0), 2.0, 3.4, CREMA, 120, largo=7.0, semilla=7)
    if cama:
        cama_perro((0, 0, 0.05), 4.6)
    e.luz_area((9, -16, 11), (0, 0, 2.5), 10, 3000, NEUTRA, visible=False).visible_glossy = False
    e.luz_area((-12, -12, 9), (0, 0, 2.5), 7, 2200, CALIDA, visible=False).visible_glossy = False


def consultorio_perro(mesa=False):
    """Consultorio minimalista. Sin `mesa` el perro va en el piso; con `mesa`, sobre la camilla. Devuelve la altura donde se apoya."""
    e.mundo((0.80, 0.90, 0.92), (0.45, 0.50, 0.50), 0.55)
    X.plano((0, 0, 0), (110, 0, 0), (0, 60, 0), mat_baldosa("porcelanato", (0.56, 0.60, 0.59), (0.60, 0.64, 0.63), (0.40, 0.44, 0.44), 9, 9, 0, 0.28, 0.10, luz_junta=0.04), "piso")
    y = 17
    X.caja((0, y + 1, 14), (110, 2, 28), e.mat("pared_v", (0.70, 0.79, 0.76), 0.85))
    X.caja((0, y - 0.05, 4.2), (110, 0.3, 8.4), e.mat("friso_v", (0.055, 0.40, 0.38), 0.5), 0.05)
    X.caja((0, y - 0.15, 8.5), (110, 0.4, 0.35), e.mat("listel", CREMA, 0.4), 0.05)
    bl, ma = e.mat("mueble_v", (0.86, 0.88, 0.86), 0.35, Coat_Weight=0.3), mat_madera("mesada", (0.40, 0.24, 0.12), (0.62, 0.42, 0.24), (40, 9))
    mx = -13
    X.caja((mx, y - 3, 4.0), (15, 5.6, 8.0), bl, 0.10)
    X.caja((mx, y - 3.1, 8.25), (15.8, 6.2, 0.55), ma, 0.10)
    for k in (-1, 0, 1):
        X.caja((mx + 5 * k, y - 5.9, 4.0), (4.6, 0.25, 7.2), bl, 0.10)
        X.caja((mx + 5 * k, y - 6.1, 6.9), (1.8, 0.25, 0.25), e.mat("tirador", (0.60, 0.62, 0.62), 0.25, Metallic=1.0), 0.05)
    for k, c in enumerate((TURQUESA, AMBAR, CREMA, ACERO)):
        x = mx - 5.6 + 2.3 * k
        X.torno((x, y - 2.6, 8.5), [(0, 3.0), (0.45, 3.0), (0.50, 2.5), (0.82, 2.2), (0.85, 0.0)], e.mat(f"fr{k}", c, 0.25, Coat_Weight=0.5), 32)
        X.torno((x, y - 2.6, 11.45), [(0, 0.5), (0.52, 0.5), (0.52, 0)], bl, 28)
    maceta((mx + 5.6, y - 2.8, 8.5), 0.9, 1.5, CREMA, 80, largo=3.0, semilla=2)
    # cartel con cruz y huella
    X.caja((4.5, y - 0.2, 18.5), (9.5, 0.5, 9.5), e.mat("placa", CREMA, 0.5), 0.8)
    cr = e.mat("cruz", (0.03, 0.50, 0.44), 0.45)
    for t in ((2.3, 0.35, 7.2), (7.2, 0.40, 2.3)):  # espesores distintos: dos caras en el mismo plano se ven negras
        X.caja((4.5, y - 0.55, 18.5), t, cr, 0.25)
    for x, z, rr in ((0, -0.34, 0.68), (-0.80, 0.52, 0.30), (-0.29, 0.98, 0.32), (0.31, 0.98, 0.32), (0.82, 0.52, 0.30)):
        X.bola((4.5 + x, y - 0.80, 18.5 + z), (rr, 0.05, rr * 0.88), e.mat("huella_v", CREMA, 0.5))
    e.luz_area((-7, -11, 15), (0, 0, 2.6), 8, 4200, NEUTRA, visible=False).visible_glossy = False
    e.luz_area((10, -9, 8), (0, 0, 2.6), 8, 1500, FRIA, visible=False).visible_glossy = False
    e.luz_area((6, 11, 14), (0, 0, 3), 5, 3000, NEUTRA, visible=False).visible_glossy = False
    if mesa:
        ac = X.mat_ruido("acero", (0.50, 0.54, 0.56), (0.62, 0.66, 0.68), 2, 0.26, 0.04, (14, 1, 1), Metallic=0.9)
        X.caja((0, 0.4, 7.7), (17, 8.4, 0.5), ac, 0.12)
        X.caja((0, 0.4, 8.02), (15.6, 7.2, 0.20), e.mat("goma_mesa", (0.035, 0.20, 0.21), 0.7), 0.08)
        X.caja((0, 0.4, 3.8), (2.2, 2.2, 7.4), bl, 0.15)
        X.caja((0, 0.4, 0.25), (9, 6, 0.5), bl, 0.15)
        return 8.12
    return 0.0
