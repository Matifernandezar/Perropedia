"""Decorados 3D reutilizables (Blender/Cycles por código): callejón de noche con cucha, y piezas sueltas (ladrillo, adoquín,
cartón, manta, tachos, plantas, lámpara colgante). Los fondos se arman una vez; las tomas mueven gatos, luces y cámara."""
import numpy as np, bpy
from mathutils import Vector
import gato3d as g, estudio as e
from gato3d import A, suave


# ---------- piezas ----------
def caja(c, t, m, bisel=0.0, giro=0.0, inclina=0.0, nombre="caja"):
    t = A(*t) / 2
    V = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * t
    V = V @ (g.rot_z(giro) @ g.rot_y(inclina)).T + A(*c)
    F = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
    o = e.malla_ob(nombre, V, F, m, suave=False)
    if bisel:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments, b.limit_method = bisel, 3, "NONE"
        o.data.polygons.foreach_set("use_smooth", np.ones(6, bool))
    return o


def torno(c, perfil, m, nu=48, nombre="torno", giro=None):
    P, q = e.torno(perfil, nu)
    if giro is not None:
        P = P @ giro.T
    return e.malla_ob(nombre, P + A(*c), q, m)


def bola(c, r, m, nu=24, nombre="bola"):
    P, q = e.esfera(nu, nu // 2 + 2)
    return e.malla_ob(nombre, P * A(*(np.broadcast_to(r, 3))) + A(*c), q, m)


def tubo(P, r, m, nu=16, nombre="tubo"):
    P = np.asarray(P, float)
    r = np.broadcast_to(np.asarray(r, float), len(P))
    t = np.gradient(P, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    lat = np.cross(t, A(0.03, 1, 0.02))
    mala = np.linalg.norm(lat, axis=1) < 0.05
    lat[mala] = A(1, 0, 0)
    lat /= np.linalg.norm(lat, axis=1, keepdims=True)
    up = np.cross(lat, t)
    u = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    V = P[:, None] + r[:, None, None] * (np.cos(u)[None, :, None] * lat[:, None] + np.sin(u)[None, :, None] * up[:, None])
    i = np.arange(len(P) * nu).reshape(len(P), nu)
    q = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)
    return e.malla_ob(nombre, V.reshape(-1, 3), q, m)


def plano(c, u, v, m, nombre="plano"):
    c, u, v = A(*c), A(*u) / 2, A(*v) / 2
    return e.malla_ob(nombre, [c - u - v, c + u - v, c + u + v, c - u + v], [[0, 1, 2, 3]], m, suave=False)


# ---------- materiales con textura ----------
def _nodos(nombre):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes["Principled BSDF"], nt.nodes.new, nt.links.new


def mat_ladrillo(c1=(0.105, 0.038, 0.026), c2=(0.165, 0.060, 0.036), junta=(0.030, 0.027, 0.027), eje="x", esc=1.35, mojado=0.15):
    """Pared de ladrillo. `eje` = dirección horizontal de la pared (x o y)."""
    m, nt, b, N, L = _nodos("ladrillo")
    tc, sp, co = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeCombineXYZ")
    L(tc.outputs["Object"], sp.inputs[0])
    L(sp.outputs["XYZ".index(eje.upper())], co.inputs[0])
    L(sp.outputs[2], co.inputs[1])
    br, no, no2 = N("ShaderNodeTexBrick"), N("ShaderNodeTexNoise"), N("ShaderNodeTexNoise")
    for k, v in (("Scale", esc), ("Mortar Size", 0.018), ("Mortar Smooth", 0.25), ("Brick Width", 0.62), ("Row Height", 0.23), ("Bias", -0.1)):
        br.inputs[k].default_value = v
    br.inputs["Color1"].default_value, br.inputs["Color2"].default_value, br.inputs["Mortar"].default_value = (*c1, 1), (*c2, 1), (*junta, 1)
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.1, 6
    no2.inputs["Scale"].default_value, no2.inputs["Detail"].default_value = 14, 5
    L(co.outputs[0], br.inputs["Vector"])
    L(tc.outputs["Object"], no.inputs["Vector"])
    L(tc.outputs["Object"], no2.inputs["Vector"])
    mx, rp = N("ShaderNodeMix"), N("ShaderNodeValToRGB")
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs[0].default_value = 1
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[0].color = 0.30, (0.45, 0.45, 0.50, 1)
    rp.color_ramp.elements[1].position, rp.color_ramp.elements[1].color = 0.70, (1.25, 1.2, 1.15, 1)
    L(no.outputs[0], rp.inputs[0])
    L(br.outputs[0], mx.inputs[6])
    L(rp.outputs[0], mx.inputs[7])
    L(mx.outputs[2], b.inputs["Base Color"])
    ma = N("ShaderNodeMath")
    ma.operation = "MULTIPLY_ADD"
    ma.inputs[1].default_value = -1.0
    ad = N("ShaderNodeMath")
    ad.operation = "MULTIPLY_ADD"
    ad.inputs[1].default_value = 0.35
    L(no2.outputs[0], ad.inputs[0])
    L(br.outputs[1], ma.inputs[0])
    ma.inputs[2].default_value = 1
    L(ma.outputs[0], ad.inputs[2])
    bu = N("ShaderNodeBump")
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 0.75, 0.05
    L(ad.outputs[0], bu.inputs["Height"])
    L(bu.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.72 - mojado
    return m


def mat_adoquin(c=(0.050, 0.055, 0.070), charcos=0.52, esc=1.0):
    """Piso de adoquines mojados con charcos que reflejan."""
    m, nt, b, N, L = _nodos("adoquin")
    tc, br, no, fi = N("ShaderNodeTexCoord"), N("ShaderNodeTexBrick"), N("ShaderNodeTexNoise"), N("ShaderNodeTexNoise")
    for k, v in (("Scale", esc), ("Mortar Size", 0.045), ("Mortar Smooth", 0.9), ("Brick Width", 0.95), ("Row Height", 0.62)):
        br.inputs[k].default_value = v
    br.inputs["Color1"].default_value, br.inputs["Color2"].default_value = (*c, 1), tuple(x * 1.7 for x in c) + (1,)
    br.inputs["Mortar"].default_value = (0.012, 0.012, 0.016, 1)
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 0.42, 4
    fi.inputs["Scale"].default_value, fi.inputs["Detail"].default_value = 9, 6
    for x in (br, no, fi):
        L(tc.outputs["Object"], x.inputs["Vector"])
    ch = N("ShaderNodeMapRange")  # 1 = charco
    ch.inputs[1].default_value, ch.inputs[2].default_value = charcos, charcos + 0.07
    L(no.outputs[0], ch.inputs[0])
    L(br.outputs[0], b.inputs["Base Color"])
    ro = N("ShaderNodeMapRange")
    ro.inputs[3].default_value, ro.inputs[4].default_value = 0.46, 0.03
    L(ch.outputs[0], ro.inputs[0])
    L(ro.outputs[0], b.inputs["Roughness"])
    al = N("ShaderNodeMath")
    al.operation = "MULTIPLY_ADD"
    al.inputs[1].default_value, al.inputs[2].default_value = -1.0, 1.0
    L(br.outputs[1], al.inputs[0])
    a2 = N("ShaderNodeMath")
    a2.operation = "MULTIPLY_ADD"
    a2.inputs[1].default_value = 0.30
    L(fi.outputs[0], a2.inputs[0])
    L(al.outputs[0], a2.inputs[2])
    fu = N("ShaderNodeMapRange")
    fu.inputs[3].default_value, fu.inputs[4].default_value = 0.8, 0.0
    L(ch.outputs[0], fu.inputs[0])
    bu = N("ShaderNodeBump")
    bu.inputs["Distance"].default_value = 0.07
    L(fu.outputs[0], bu.inputs["Strength"])
    L(a2.outputs[0], bu.inputs["Height"])
    L(bu.outputs[0], b.inputs["Normal"])
    b.inputs["Coat Weight"].default_value = 0.25
    b.inputs["Coat Roughness"].default_value = 0.12
    return m


def mat_ruido(nombre, c1, c2, esc=6.0, rug=0.7, relieve=0.3, estira=(1, 1, 1), **kw):
    """Material con dos tonos mezclados por ruido (cartón, madera vieja, tela, tierra)."""
    m, nt, b, N, L = _nodos(nombre)
    tc, mp, no, rp = N("ShaderNodeTexCoord"), N("ShaderNodeMapping"), N("ShaderNodeTexNoise"), N("ShaderNodeValToRGB")
    mp.inputs["Scale"].default_value = estira
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = esc, 6
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[0].color = 0.32, (*c1, 1)
    rp.color_ramp.elements[1].position, rp.color_ramp.elements[1].color = 0.68, (*c2, 1)
    L(tc.outputs["Object"], mp.inputs[0])
    L(mp.outputs[0], no.inputs["Vector"])
    L(no.outputs[0], rp.inputs[0])
    L(rp.outputs[0], b.inputs["Base Color"])
    if relieve:
        bu = N("ShaderNodeBump")
        bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = relieve, 0.03
        L(no.outputs[0], bu.inputs["Height"])
        L(bu.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rug
    for k, v in kw.items():
        b.inputs[k.replace("_", " ")].default_value = v
    return m


# ---------- cucha: caja de cartón con manta ----------
def manta(c, tx, ty, alto, hueco=0.30, col1=(0.42, 0.055, 0.045), col2=(0.70, 0.50, 0.28), semilla=3, pelusa=26000, borde=0.0):
    """Manta escocesa arrugada, hundida en el centro, con pelusa."""
    r = np.random.default_rng(semilla)
    nx, ny = 150, 130
    X, Y = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, ny), indexing="ij")
    P2 = np.stack([X * tx, Y * ty, 0 * X], -1).reshape(-1, 3)
    pl = g.ruido3(P2 + semilla, 2.4).reshape(nx, ny) * 0.055 + g.ruido3(P2 * A(1, 2.2, 1) + 9, 4.6).reshape(nx, ny) * 0.022
    b = np.maximum(np.abs(X), np.abs(Y))
    Z = alto + pl - hueco * (1 - suave(b, 0.35, 0.98))
    Z = Z + borde * suave(b, 0.80, 1.0)
    V = np.stack([X * tx / 2 + c[0], Y * ty / 2 + c[1], np.maximum(Z, 0.02) + c[2]], -1).reshape(-1, 3)
    i = np.arange(nx * ny).reshape(nx, ny)
    q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)

    def color(P):
        u, v = (P[:, 0] - c[0]) * 1.5, (P[:, 1] - c[1]) * 1.5
        fr = lambda t, a, b_: suave(np.abs(((t % 1.0) - 0.5)), a, b_)
        k = 0.5 * (1 - fr(u, 0.14, 0.17)) + 0.5 * (1 - fr(v, 0.14, 0.17))
        fino = np.maximum(1 - fr(u + 0.5, 0.015, 0.03), 1 - fr(v + 0.5, 0.015, 0.03))
        c0 = A(*col1) * (1 - 0.72 * k[:, None])
        return c0 * (1 - fino[:, None]) + A(*col2) * fino[:, None]

    m = e.mat("manta", rug=0.9, atributo="col")
    m.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = 0.4
    e.malla_ob("manta", V, q, m, color(V))
    if pelusa:
        tri = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
        n = np.cross(np.gradient(V.reshape(nx, ny, 3), axis=0), np.gradient(V.reshape(nx, ny, 3), axis=1)).reshape(-1, 3)
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        P, Nn = g.sembrar(V, tri, n, pelusa, None, r)
        H = g.hebras(P, Nn, r.normal(size=P.shape), 0.055, 4, parado=1.0, caida=0.1, desorden=0.5, r=r)
        e.pelo_ob("pelusa", H, color(P) * r.uniform(0.8, 1.3, (len(P), 1)), 0.0028, e.mat_pelo("pelusa_m"))
    return V.reshape(nx, ny, 3)


def cucha(c=(3.0, 0, 0), largo=2.7, ancho=4.0, alto=1.25, frente=0.30, abre="+x"):
    """Caja de cartón abierta hacia +x, con manta adentro. El borde de adelante es bajo para ver a los gatitos."""
    car = mat_ruido("carton", (0.30, 0.175, 0.085), (0.42, 0.26, 0.135), 3.0, 0.82, 0.15, (1, 1, 7))
    x0, x1, y0, y1 = c[0] - largo / 2, c[0] + largo / 2, c[1] - ancho / 2, c[1] + ancho / 2
    caja(((x0 + x1) / 2, (y0 + y1) / 2, 0.03), (largo, ancho, 0.05), car)
    caja((x0, c[1], alto * 0.36), (0.05, ancho, alto * 0.72), car, 0.012)  # fondo (bajo: se ve al que llega)
    caja((c[0], y0, alto / 2), (largo, 0.05, alto), car, 0.012)
    caja((c[0], y1, alto / 2), (largo, 0.05, alto), car, 0.012)
    caja((x1, c[1], frente / 2), (0.05, ancho, frente), car, 0.012)
    for s_, yb, an in ((-1, y0, 38), (1, y1, 52)):  # solapas abiertas hacia afuera
        sol = caja((0, 0, 0), (largo * 0.97, 0.045, 0.80), car, 0.012)
        k = np.radians(an)
        sol.location, sol.rotation_euler = (c[0], yb + s_ * 0.40 * np.sin(k + 0.6), alto + 0.40 * np.cos(k + 0.6) - 0.02), (-s_ * (k + 0.6), 0, 0)
    manta((c[0], c[1], 0.05), largo * 0.97, ancho * 0.97, 0.30, hueco=0.16, borde=0.10)
    # puntas de la manta que caen por adelante
    V = []
    nu, nv = 90, 40
    U, W = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing="ij")
    ond = 0.05 * np.sin(U * 13) * W + 0.04 * np.sin(U * 29 + 1) * W
    lar = 0.42 + 0.10 * np.sin(U * 3.1 + 0.6)
    X = x1 - 0.12 + 0.20 * np.sin(np.clip(W * 2.2, 0, 1) * np.pi / 2) + ond + 0.03
    Z = np.where(W < 0.30, frente + 0.05 + 0.05 * np.sin(W / 0.30 * np.pi / 1.2), frente + 0.06 - lar * (W - 0.30) / 0.70)
    V = np.stack([X, c[1] + U * ancho * 0.31 - 0.35, np.maximum(Z, 0.03)], -1).reshape(-1, 3)
    i = np.arange(nu * nv).reshape(nu, nv)
    q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    u, v = V[:, 1] * 1.5, W.reshape(-1) * 1.4
    k = 0.5 * (np.abs((u % 1) - 0.5) < 0.16) + 0.5 * (np.abs((v % 1) - 0.5) < 0.16)
    fi = (np.abs(((u + 0.5) % 1) - 0.5) < 0.022) | (np.abs(((v + 0.5) % 1) - 0.5) < 0.022)
    cc = A(0.42, 0.055, 0.045) * (1 - 0.72 * k[:, None])
    cc[fi] = A(0.70, 0.50, 0.28)
    e.malla_ob("manta_cae", V, q, e.mat("manta2", rug=0.9, atributo="col", Sheen_Weight=0.4), cc)


# ---------- callejón ----------
def callejon(lampara=(2.4, 1.3, 4.7), luz_lampara=1.0, luna=1.0, largo=34, mojado=0.52):
    """Callejón de noche a lo largo de x: la cucha en el fondo ciego (x ≈ 3), la calle iluminada por la luna en x ≈ −20."""
    r = np.random.default_rng(8)
    e.mundo((0.030, 0.050, 0.120), (0.006, 0.008, 0.016), 0.55)
    plano((-8, 0, 0), (60, 0, 0), (0, 40, 0), mat_adoquin(charcos=mojado), "piso")
    la, lb = mat_ladrillo(), mat_ladrillo((0.060, 0.045, 0.055), (0.095, 0.070, 0.080))
    plano((-8, 3.3, 6), (40, 0, 0), (0, 0, 12), la, "pared")
    plano((-10.5, -4.6, 6), (33, 0, 0), (0, 0, 12), lb, "pared_cam")
    plano((7.4, -0.6, 6), (0, 9, 0), (0, 0, 12), mat_ladrillo((0.085, 0.050, 0.042), (0.130, 0.072, 0.052), eje="y"), "pared_fondo")
    zoc = mat_ruido("zocalo", (0.045, 0.045, 0.055), (0.085, 0.085, 0.10), 5, 0.6)
    caja((-8, 3.22, 0.22), (40, 0.22, 0.44), zoc, 0.03)
    caja((-10.5, -4.52, 0.22), (33, 0.22, 0.44), zoc, 0.03)
    # ventanas encendidas
    mar = e.mat("marco", (0.035, 0.040, 0.050), 0.5)
    vid = [e.mat_luz("v1", (1.0, 0.52, 0.18), 1.6), e.mat_luz("v2", (1.0, 0.40, 0.12), 1.0), e.mat_luz("v3", (0.25, 0.50, 1.0), 0.6), e.mat("v4", (0.01, 0.015, 0.03), 0.08)]
    for x in np.arange(-22, 2, 4.4):
        for y, s in ((3.3, -1), (-4.6, 1)):
            for z in (4.6, 8.4):
                if s == -1 and x > -2.5:
                    continue
                v = vid[r.choice(4, p=[0.40, 0.2, 0.12, 0.28])]
                caja((x, y + s * 0.05, z), (1.7, 0.16, 2.1), mar, 0.02)
                caja((x, y + s * 0.10, z), (1.45, 0.12, 1.85), v)
                caja((x, y + s * 0.17, z), (0.07, 0.05, 1.85), mar)
                caja((x, y + s * 0.17, z + 0.2), (1.45, 0.05, 0.07), mar)
                caja((x, y + s * 0.20, z - 1.10), (2.0, 0.42, 0.12), zoc, 0.02)
    # caños y cables
    hie = e.mat("hierro", (0.05, 0.055, 0.07), 0.38, Metallic=0.8)
    for x, y in ((-1.7, 3.08), (-9.2, 3.08), (-6.2, -4.38)):
        tubo([(x, y, 0), (x, y, 11)], 0.10, hie)
        for z in (1.2, 4.2, 7.4):
            torno((x, y, z), [(0.0, -0.09), (0.135, -0.09), (0.135, 0.09), (0.0, 0.09)], hie, 20)
    for k, z in enumerate((6.6, 7.6, 9.0)):
        t = np.linspace(0, 1, 24)
        tubo(np.stack([-7 - 4 * k + 2.5 * t, -4.6 + 7.9 * t, z - 0.9 * np.sin(np.pi * t)], 1), 0.022, hie, 6)
    # tachos, cajones, bolsas, macetas
    ta = e.mat("tacho", (0.10, 0.17, 0.16), 0.30, Metallic=0.75)
    for x, y, h in ((-3.6, 2.35, 1.9), (-5.2, 2.45, 1.75)):
        an = [(0.70 + 0.012 * np.sin(k * 1.9) + 0.05 * k / 12, h * k / 12) for k in range(13)]
        torno((x, y, 0), [(0, 0.02), (0.68, 0.02), *an, (0.70, h)], ta)
        torno((x + 0.03, y, h), [(0.80, -0.06), (0.82, 0.0), (0.78, 0.05), (0.42, 0.17), (0.0, 0.20)], ta, giro=g.rot_x(3))
        tubo([(x - 0.12, y, h + 0.18), (x - 0.12, y, h + 0.30), (x + 0.12, y, h + 0.30), (x + 0.12, y, h + 0.18)], 0.03, hie, 8)
    ma = mat_ruido("madera_v", (0.10, 0.055, 0.028), (0.21, 0.125, 0.065), 2.2, 0.75, 0.4, (1, 1, 9))
    for cx, cy, cz, gi in ((-4.6, -3.45, 0, 8), (-4.5, -3.5, 1.32, -6), (-6.3, -3.5, 0, -10)):
        for k in range(4):
            caja((cx, cy, cz + 0.17 + k * 0.33), (1.5, 1.3, 0.26), ma, 0.02, gi)
        caja((cx, cy, cz + 0.65), (1.36, 1.16, 1.2), e.mat("osc", (0.01, 0.008, 0.006), 0.9), 0, gi)
    hoja = e.mat("hoja", (0.020, 0.075, 0.022), 0.45, Coat_Weight=0.3)
    bar = mat_ruido("barro", (0.20, 0.075, 0.035), (0.30, 0.125, 0.065), 4, 0.7)
    for x, y, s in ((-0.1, 2.55, 1.0), (4.3, 2.6, 1.2), (-8.4, -3.7, 1.3)):
        torno((x, y, 0), [(0, 0.0), (0.34 * s, 0), (0.46 * s, 0.70 * s), (0.52 * s, 0.70 * s), (0.52 * s, 0.82 * s), (0.44 * s, 0.82 * s), (0.42 * s, 0.70 * s), (0, 0.70 * s)], bar)
        VV, QQ, n0 = [], [], 0
        for k in range(46):
            an, al, la_ = r.uniform(0, 6.28), r.uniform(0.35, 1.25), r.uniform(0.7, 1.35) * s
            t = np.linspace(0, 1, 7)
            cen = np.stack([np.cos(an) * np.cos(al) * t * la_, np.sin(an) * np.cos(al) * t * la_, np.sin(al) * t * la_ - 0.45 * la_ * t**2.4], 1) + A(x, y, 0.72 * s)
            an2 = (0.085 * s * np.sin(np.pi * np.clip(t * 0.92 + 0.06, 0, 1)) ** 0.7)[:, None] * A(-np.sin(an), np.cos(an), 0)
            VV.append(np.concatenate([cen - an2, cen + A(0, 0, -0.02), cen + an2]))
            i = np.arange(7) + n0
            for a_, b_ in ((0, 7), (7, 14)):
                QQ.append(np.stack([i[:-1] + a_, i[1:] + a_, i[1:] + b_, i[:-1] + b_], 1))
            n0 += 21
        e.malla_ob("planta", np.concatenate(VV), np.concatenate(QQ), hoja)
    # lámpara de brazo sobre la cucha
    lx, ly, lz = lampara
    co = e.mat("chapa", (0.09, 0.13, 0.12), 0.35, Metallic=0.6)
    tubo([(lx, 3.3, lz + 0.9), (lx, 2.6, lz + 1.15), (lx, ly + 0.35, lz + 1.1), (lx, ly, lz + 0.85), (lx, ly, lz + 0.35)], 0.055, hie, 10)
    torno((lx, ly, lz), [(0.0, 0.42), (0.12, 0.40), (0.20, 0.24), (0.72, -0.02), (0.74, -0.06), (0.70, -0.04), (0.18, 0.18), (0.0, 0.2)], co)
    bola((lx, ly, lz + 0.02), 0.15, e.mat_luz("bulbo", (1.0, 0.62, 0.26), 26))
    s = bpy.data.lights.new("lampara", "SPOT")
    s.energy, s.color, s.spot_size, s.spot_blend, s.shadow_soft_size = 2300 * luz_lampara, (1.0, 0.62, 0.30), np.radians(128), 0.7, 0.16
    o = e.colgar(bpy.data.objects.new("lampara", s))
    o.location = (lx, ly, lz - 0.10)
    r_ = e.luz_area((10.5, -2.5, 4.2), (2.8, 0, 0.7), 3.0, 260 * luz_lampara, (1.0, 0.74, 0.50), visible=False)  # relleno cálido
    r_.visible_glossy = False
    # luna: borde azul desde la boca del callejón y desde arriba
    e.luz_area((-15, -1.5, 8.5), (-2, 0, 1), 4.0, 3300 * luna, (0.30, 0.52, 1.0), visible=False)
    e.luz_area((-3.0, 1.0, 11), (-3.0, 0, 0), 5.0, 520 * luna, (0.35, 0.55, 1.0), visible=False)
    # la calle, al fondo: edificios oscuros con ventanas, farol y luces fuera de foco
    plano((-34, 0, 12), (0, 60, 0), (0, 0, 40), e.mat_luz("cielo", (0.008, 0.018, 0.055), 1.0), "cielo")
    ed = e.mat_luz("edificio", (0.0035, 0.007, 0.020), 1.0)
    for k, (y, w, h) in enumerate(((-5.2, 4.2, 7.5), (-1.6, 3.0, 10.5), (1.55, 3.4, 6.2), (5.0, 3.6, 9.0))):
        caja((-28 - k % 2, y, h / 2), (1, w, h), ed)
        for q in range(9):
            caja((-27.4 - k % 2, y + r.uniform(-0.40, 0.40) * w, r.uniform(1.5, h - 0.6)), (0.1, 0.26, 0.42), vid[r.choice(3, p=[0.5, 0.3, 0.2])])
    bola((-30, -2.9, 14.5), 1.1, e.mat_luz("luna", (0.80, 0.90, 1.0), 2.2))
    bola((-19.5, 1.6, 5.2), 0.30, e.mat_luz("farol", (1.0, 0.60, 0.25), 22))
    tubo([(-19.5, 2.4, 0), (-19.5, 2.4, 5.6), (-19.5, 2.1, 5.85), (-19.5, 1.6, 5.55)], 0.07, hie, 8)
    col = [(1.0, 0.50, 0.16), (1.0, 0.66, 0.30), (0.25, 0.55, 1.0), (1.0, 0.25, 0.14)]
    for k in range(7):
        bola((-24, r.uniform(-4.4, 3.2), r.uniform(0.5, 2.2)), r.uniform(0.06, 0.11), e.mat_luz(f"bk{k}", col[r.choice(4, p=[0.4, 0.3, 0.2, 0.1])], 5), 12)
    e.luz_area((-19, 1.0, 5.5), (-9, 0, 0), 1.6, 900, (1.0, 0.55, 0.24), visible=False)
    return o


def solo_ilumina(luz, objetos):
    """La luz alumbra únicamente esos objetos; el resto igual le hace sombra (sirve para sombras chinas en una pared)."""
    c = bpy.data.collections.new("recibe_" + luz.name)
    for o in objetos:
        c.objects.link(o)
    luz.light_linking.receiver_collection = c


def no_tapa(luz, objetos):
    """Esos objetos no le hacen sombra a esta luz."""
    c = bpy.data.collections.new("tapa_" + luz.name)
    fuera = set(objetos)
    for o in bpy.context.scene.objects:
        if o.type in ("MESH", "CURVES") and o not in fuera:
            c.objects.link(o)
    luz.light_linking.blocker_collection = c


def ocultar(*nombres, si=None):
    """Saca de cuadro lo que tapa la cámara: por comienzo del nombre o por una condición sobre el centro del objeto."""
    for o in bpy.data.objects:
        if o.type not in ("MESH", "CURVES"):
            continue
        if nombres and o.name.startswith(nombres):
            o.hide_render = True
        elif si is not None and o.parent is None and o.type == "MESH" and len(o.data.vertices):
            v = np.empty(len(o.data.vertices) * 3, np.float32)
            o.data.vertices.foreach_get("co", v)
            v = v.reshape(-1, 3)
            if si((v.min(0) + v.max(0)) / 2):
                o.hide_render = True


def rayo_luz(a, b, r0, r1, color=(1.0, 0.62, 0.30), fuerza=0.10):
    """Cono de luz barato (sin volumen): superficie que se ve más de canto que de frente."""
    a, b = A(*a), A(*b)
    P, q = e.torno([(r0, 0), (r1, -np.linalg.norm(b - a))], 48)
    z = (a - b) / np.linalg.norm(b - a)
    x = np.cross(A(0, 1, 0.01), z)
    x /= np.linalg.norm(x)
    P = P @ np.stack([x, np.cross(z, x), z], 1).T + a
    m = bpy.data.materials.new("haz")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, tr, em, mx, lw, pw = (nt.nodes.new(t) for t in ("ShaderNodeOutputMaterial", "ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeAddShader", "ShaderNodeLayerWeight", "ShaderNodeMath"))
    lw.inputs[0].default_value = 0.35
    pw.operation = "MULTIPLY_ADD"
    pw.inputs[1].default_value, pw.inputs[2].default_value = -fuerza, fuerza
    em.inputs[0].default_value = (*color, 1)
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    nt.links.new(pw.outputs[0], em.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[0])
    nt.links.new(em.outputs[0], mx.inputs[1])
    nt.links.new(mx.outputs[0], out.inputs[0])
    o = e.malla_ob("haz", P, q, m)
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return o


# ---------- living cálido ----------
def _tela(nombre, c, rug=0.9):
    return mat_ruido(nombre, tuple(x * 0.82 for x in c), tuple(min(1, x * 1.12) for x in c), 26, rug, 0.25, Sheen_Weight=0.35)


def alfombra(c=(0, 0, 0), r=3.2, cols=((0.62, 0.50, 0.36), (0.10, 0.30, 0.31)), n=70000, semilla=5):
    """Alfombra redonda de pelo corto con aros de color."""
    rn = np.random.default_rng(semilla)
    P, q = e.torno([(0, 0.05), (r * 0.98, 0.05), (r, 0.0)], 80)
    e.malla_ob("alfombra", P + A(*c), q, e.mat("alf", tuple(x * 0.5 for x in cols[0]), 0.95))
    rr, an = r * np.sqrt(rn.random(n)), rn.uniform(0, 2 * np.pi, n)
    B = np.stack([rr * np.cos(an) + c[0], rr * np.sin(an) + c[1], np.full(n, 0.04 + c[2])], 1)
    H = g.hebras(B, np.repeat(A(0, 0, 1)[None], n, 0), rn.normal(size=(n, 3)), 0.17, 4, parado=1.5, caida=0.1, desorden=0.5, r=rn)
    k = (np.abs(rr / r - 0.80) < 0.05) | (np.abs(rr / r - 0.52) < 0.03) | (np.abs(rr / r - 0.94) < 0.02)
    col = np.where(k[:, None], A(*cols[1]), A(*cols[0])) * rn.uniform(0.75, 1.15, (n, 1))
    e.pelo_ob("alfombra_pelo", H, col, 0.012, e.mat_pelo("alf_m", 0.8, 0.1))


def almohadon(c, t, m, giro=(0, 0, 0), nombre="almohadon"):
    P, q = e.esfera(64, 40)
    S_ = np.sign(P) * np.abs(P) ** A(0.42, 0.42, 0.75)
    S_[:, 2] *= 1 - 0.35 * np.maximum(np.abs(S_[:, 0]), np.abs(S_[:, 1])) ** 3
    R = g.rot_z(giro[2]) @ g.rot_y(giro[1]) @ g.rot_x(giro[0])
    return e.malla_ob(nombre, (S_ * A(*t) / 2) @ R.T + A(*c), q, m)


def canasta(c, r=1.75, alto=0.72, col=((0.36, 0.20, 0.085), (0.52, 0.32, 0.15)), manta_col=((0.10, 0.30, 0.33), (0.80, 0.68, 0.48))):
    """Canasta de mimbre ovalada con mantita."""
    mi = mat_ruido("mimbre", *col, 9, 0.6, 0.3)
    for k in range(9):
        z = 0.06 + alto * k / 8
        rr = r * (0.88 + 0.12 * (k / 8) ** 0.7)
        t = np.linspace(0, 2 * np.pi, 97)
        on = 0.035 * np.sin(t * 24 + np.pi * (k % 2))
        tubo(np.stack([c[0] + (rr + on) * np.cos(t) * 0.80, c[1] + (rr + on) * np.sin(t), z + c[2] + 0 * t], 1), 0.062, mi, 8)
    for k in range(24):
        t = 2 * np.pi * k / 24
        rr = r * A(0.88, 0.95, 1.0)
        tubo(np.stack([c[0] + rr * np.cos(t) * 0.80, c[1] + rr * np.sin(t), c[2] + A(0.03, alto * 0.5, alto + 0.05)], 1), 0.045, mi, 8)
    t = np.linspace(0, 2 * np.pi, 97)
    tubo(np.stack([c[0] + r * 1.01 * np.cos(t) * 0.80, c[1] + r * 1.01 * np.sin(t), c[2] + alto + 0.08 + 0.02 * np.sin(t * 30)], 1), 0.095, mi, 10)
    P, q = e.torno([(0.0, 0.0), (r * 0.5, 0.0), (r * 0.86, 0.03), (r * 0.95, 0.20)], 96)
    rn = g.ruido3(P * A(1, 1, 0) + 4, 2.6) * 0.05
    P = P * A(0.80, 1, 1) + A(0, 0, 0.26)
    P[:, 2] += rn
    e.malla_ob("mantita", P + A(*c), q, _tela("mantita", manta_col[0]))


def living(noche=True, ventana=(-3.2, 5.95, 3.9), ventana_t=(3.4, 4.0), sofa=True, cuadro=True):
    """Living cálido. La pared con la ventana está en y = 6; se mira desde −y. Piso de madera, sillón, alfombra, lámpara de pie."""
    from escenarios_perro import mat_madera

    r = np.random.default_rng(3)
    e.mundo((0.10, 0.12, 0.20) if noche else (0.50, 0.55, 0.65), (0.08, 0.05, 0.035), 0.45)
    plano((0, 0, 0), (40, 0, 0), (0, 30, 0), mat_madera(), "piso")
    pa = mat_ruido("pared_l", (0.105, 0.205, 0.215), (0.125, 0.235, 0.245), 3, 0.85, 0.08)
    vx, vy, vz = ventana
    vw, vh = ventana_t
    x0, x1, z0, z1 = vx - vw / 2, vx + vw / 2, vz - vh / 2, vz + vh / 2
    for c, t in ((((-20 + x0) / 2, 6.1, 5), (x0 + 20, 0.2, 10)), (((x1 + 20) / 2, 6.1, 5), (20 - x1, 0.2, 10)), ((vx, 6.1, z0 / 2), (vw, 0.2, z0)), ((vx, 6.1, (z1 + 10) / 2), (vw, 0.2, 10 - z1))):
        caja(c, t, pa)
    bl = e.mat("blanco", (0.62, 0.57, 0.48), 0.5)
    caja((0, 5.95, 0.22), (40, 0.12, 0.44), bl, 0.02)
    for a, b, t in (((x0 - 0.08, 5.93, vz), None, (0.18, 0.22, vh + 0.34)), ((x1 + 0.08, 5.93, vz), None, (0.18, 0.22, vh + 0.34)), ((vx, 5.93, z1 + 0.08), None, (vw + 0.34, 0.22, 0.18)), ((vx, 5.80, z0 - 0.08), None, (vw + 0.6, 0.5, 0.16)), ((vx, 6.0, vz), None, (0.08, 0.10, vh)), ((vx, 6.0, vz + 0.55), None, (vw, 0.10, 0.08))):
        caja(a, t, bl, 0.015)
    # cortinas
    te = _tela("cortina", (0.62, 0.42, 0.24))
    for s in (-1, 1):
        nu, nv = 80, 24
        U, W = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")
        cx = vx + s * (vw / 2 + 0.35)
        V = np.stack([cx + s * (U - 0.35) * 1.15 * (1 - 0.18 * np.sin(np.pi * W)), 5.62 + 0.10 * np.sin(U * 26) * (0.5 + 0.5 * W), z1 + 0.55 - W * (z1 + 0.45)], -1).reshape(-1, 3)
        i = np.arange(nu * nv).reshape(nu, nv)
        e.malla_ob("cortina", V, np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), te)
    tubo([(vx - vw / 2 - 1.5, 5.6, z1 + 0.6), (vx + vw / 2 + 1.5, 5.6, z1 + 0.6)], 0.05, e.mat("bronce", (0.55, 0.34, 0.14), 0.3, Metallic=1.0))
    # afuera
    plano((vx, 16, 6), (40, 0, 0), (0, 0, 26), e.mat_luz("afuera", (0.010, 0.022, 0.060) if noche else (0.75, 0.85, 1.0), 1.0 if noche else 2.4), "afuera")
    if noche:
        bola((vx + 0.9, 15, 7.2), 0.55, e.mat_luz("luna", (0.85, 0.92, 1.0), 3))
        for k in range(26):
            bola((vx + r.uniform(-6, 6), 14.5, r.uniform(1, 5.4)), r.uniform(0.05, 0.10), e.mat_luz(f"b{k}", ((1.0, 0.6, 0.25), (0.4, 0.65, 1.0))[k % 3 == 0], 5), 10)
        e.luz_area((vx, 7.2, vz + 0.8), (vx, 0, 0.4), 2.6, 170, (0.38, 0.58, 1.0), visible=False)
    else:
        e.luz_area((vx - 1, 9.5, vz + 4.5), (vx + 0.8, 0, 0.4), 2.2, 4200, (1.0, 0.80, 0.52), visible=False)
    # lámpara de pie
    br = e.mat("bronce2", (0.55, 0.34, 0.14), 0.3, Metallic=1.0)
    lx, ly = 3.1, 4.6
    torno((lx, ly, 0), [(0, 0.10), (0.55, 0.08), (0.58, 0.0)], br)
    tubo([(lx, ly, 0.05), (lx, ly, 4.6)], 0.045, br)
    torno((lx, ly, 4.3), [(0.92, 0.0), (0.60, 1.15), (0.58, 1.15), (0.90, 0.0)], e.mat_luz("pantalla", (1.0, 0.62, 0.30), 2.6))
    l = bpy.data.lights.new("lamp", "POINT")
    l.energy, l.color, l.shadow_soft_size = 620 if noche else 160, (1.0, 0.64, 0.34), 0.45
    e.colgar(bpy.data.objects.new("lamp", l)).location = (lx, ly, 4.75)
    # sillón, estante y cuadro
    if sofa:
        ts = _tela("sofa", (0.42, 0.135, 0.075))
        sx, sy = 6.2, 4.0
        almohadon((sx, sy, 0.95), (6.4, 2.6, 1.0), ts)
        almohadon((sx, sy + 1.15, 2.0), (6.4, 0.95, 2.4), ts)
        for s in (-1, 1):
            almohadon((sx + s * 3.0, sy, 1.35), (0.85, 2.7, 1.7), ts)
        almohadon((sx - 2.1, sy + 0.35, 1.95), (1.5, 0.5, 1.4), _tela("coj", (0.85, 0.62, 0.25)), (-18, 0, 12))
    if cuadro:
        caja((0.6, 5.97, 5.2), (1.7, 0.08, 2.1), e.mat("marco_c", (0.20, 0.10, 0.045), 0.4), 0.02)
        caja((0.6, 5.92, 5.2), (1.45, 0.06, 1.85), e.mat("papel", (0.80, 0.72, 0.58), 0.8))
        hu = e.mat("huella", (0.75, 0.24, 0.08), 0.6)
        for x, z, rr in ((0.6, 5.0, 0.30), (0.25, 5.42, 0.13), (0.48, 5.62, 0.14), (0.74, 5.62, 0.14), (0.97, 5.42, 0.13)):
            bola((x, 5.88, z), (rr, 0.02, rr * 0.88), hu)
    e.luz_area((1.0, -6.5, 5.0), (0, 0, 0.8), 3.6, 330 if noche else 420, (1.0, 0.80, 0.58), visible=False).visible_glossy = False


# ---------- sabana al atardecer ----------
def pasto(n, zona, alto=0.9, col=((0.62, 0.40, 0.12), (0.30, 0.17, 0.05)), semilla=2, fuera=None, radio=0.010, matas=0.55):
    """Pasto alto y seco: `zona` = (x0, x1, y0, y1). `fuera(x, y)` = True donde no crece. Devuelve (objeto, hebras) para el viento."""
    r = np.random.default_rng(semilla)
    m = int(n * matas / 14)
    cx, cy = r.uniform(zona[0], zona[1], m), r.uniform(zona[2], zona[3], m)
    k = r.integers(0, m, int(n * matas))
    X = np.concatenate([cx[k] + r.normal(size=len(k)) * 0.09, r.uniform(zona[0], zona[1], n - len(k))])
    Y = np.concatenate([cy[k] + r.normal(size=len(k)) * 0.09, r.uniform(zona[2], zona[3], n - len(k))])
    if fuera is not None:
        ok = ~fuera(X, Y)
        X, Y = X[ok], Y[ok]
    B = np.stack([X, Y, 0 * X], 1)
    L = alto * r.uniform(0.45, 1.15, len(B)) * (0.75 + 0.35 * np.sin(X * 0.9 + 1) * np.cos(Y * 0.7))
    H = g.hebras(B, np.repeat(A(0, 0, 1)[None], len(B), 0), r.normal(size=B.shape), L, 6, parado=2.2, caida=0.35, desorden=0.5, r=r)
    t = r.random((len(B), 1))
    ob = e.pelo_ob("pasto", H, (A(*col[0]) * t + A(*col[1]) * (1 - t)) * r.uniform(0.7, 1.2, (len(B), 1)), radio, e.mat_pelo("pasto_m", 0.6, 0.35))
    return ob, H


def viento_pasto(p, t, fuerza=0.10):
    ob, H = p
    u = np.linspace(0, 1, H.shape[1])[None, :] ** 1.7
    f = np.sin(t * 1.7 + H[:, :1, 0] * 0.8 + H[:, :1, 1] * 0.5) + 0.4 * np.sin(t * 3.9 + H[:, :1, 0] * 2.7)
    Q = H.copy()
    Q[:, :, 0] += fuerza * (0.6 + f) * u
    ob.data.attributes["position"].data.foreach_set("vector", Q.astype(np.float32).ravel())
    ob.data.update_tag()


def acacia(c, h=5.0, semilla=1, m=None):
    r = np.random.default_rng(semilla)
    tr, ho = m
    tubo([(c[0], c[1], 0), (c[0] + 0.15 * h * 0.2, c[1], h * 0.45), (c[0] - 0.05 * h, c[1], h * 0.72)], [0.055 * h, 0.036 * h, 0.022 * h], tr, 10)
    for k in range(7):
        a = 2 * np.pi * k / 7 + r.uniform(-0.3, 0.3)
        d = h * r.uniform(0.28, 0.52)
        p1 = (c[0] + d * np.cos(a), c[1] + d * np.sin(a), h * r.uniform(0.90, 1.0))
        tubo([(c[0] + 0.01 * h, c[1], h * r.uniform(0.45, 0.65)), (c[0] + d * 0.5 * np.cos(a), c[1] + d * 0.5 * np.sin(a), h * 0.80), p1], [0.02 * h, 0.013 * h, 0.007 * h], tr, 8)
        P, q = e.esfera(40, 22)
        P = P * (1 + 0.22 * g.ruido3(P * 2 + k, 2.4)[:, None]) * A(0.34, 0.34, 0.085) * h * r.uniform(0.8, 1.1)
        e.malla_ob("copa", P + A(*p1) + A(0, 0, 0.03 * h), q, ho)


def roca(c, t, m, semilla=1):
    P, q = e.esfera(120, 70)
    P = P * (1 + 0.16 * g.ruido3(P + semilla, 1.5) + 0.05 * g.ruido3(P + semilla, 5.0) + 0.02 * g.ruido3(P, 14.0))[:, None]
    P[:, 2] = np.minimum(P[:, 2], 0.62 + 0.05 * g.ruido3(P * A(1, 1, 0) + 3, 3.0))  # tapa plana para pararse
    return e.malla_ob("roca", P * A(*t) + A(*c), q, m)


def cielo_atardecer():
    m = bpy.data.worlds.new("cielo")
    bpy.context.scene.world = m
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o, b, tc, sp, rp, mr = (nt.nodes.new(x) for x in ("ShaderNodeOutputWorld", "ShaderNodeBackground", "ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB", "ShaderNodeMapRange"))
    mr.inputs[1].default_value, mr.inputs[2].default_value = -0.05, 0.75
    cr = rp.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.0, (0.95, 0.30, 0.07, 1)
    cr.elements[1].position, cr.elements[1].color = 1.0, (0.035, 0.030, 0.105, 1)
    for p, c in ((0.10, (1.0, 0.42, 0.10)), (0.26, (0.80, 0.22, 0.10)), (0.48, (0.28, 0.085, 0.17))):
        cr.elements.new(p).color = (*c, 1)
    b.inputs[1].default_value = 0.85
    for a_, b_ in ((tc.outputs["Generated"], sp.inputs[0]), (sp.outputs[2], mr.inputs[0]), (mr.outputs[0], rp.inputs[0]), (rp.outputs[0], b.inputs[0]), (b.outputs[0], o.inputs[0])):
        nt.links.new(a_, b_)


def sabana(sol=(-14, 40, 5.2), pasto_n=90000, sin_pasto=None, zona=(-9, 9, -7, 16), alto=0.8, sol_r=3.6, con_roca=None):
    """Sabana al atardecer, se mira hacia +y (el sol queda de frente: contraluz dorado)."""
    cielo_atardecer()
    plano((0, 20, -0.01), (160, 0, 0), (0, 120, 0), mat_ruido("tierra", (0.21, 0.105, 0.042), (0.36, 0.20, 0.085), 1.4, 0.95, 0.5), "piso")
    P, q = e.esfera(64, 34)
    e.malla_ob("sol", P * A(sol_r, 0.1, sol_r) + A(*sol), q, e.mat_luz("sol", (1.0, 0.66, 0.24), 7))
    lo = e.mat_luz("loma", (0.20, 0.060, 0.045), 1.0)
    for x, y, w, h in ((-26, 52, 22, 3.6), (12, 56, 30, 4.6), (40, 50, 18, 5.4)):
        P, q = e.esfera(48, 26)
        e.malla_ob("loma", P * A(w, 3, h) + A(x, y, 0), q, lo)
    ma = (e.mat("tronco", (0.055, 0.028, 0.018), 0.9), e.mat("copa", (0.050, 0.042, 0.014), 0.9))
    for k, (x, y, h) in enumerate(((6.8, 21, 7.5), (-11, 27, 6.5), (15, 34, 8.5), (-3.5, 38, 5.5))):
        acacia((x, y), h, k, ma)
    p = pasto(pasto_n, zona, alto, fuera=sin_pasto) if pasto_n else None
    d = A(*sol) / np.linalg.norm(sol)
    e.luz_area(tuple(d * 30 + A(0, 0, 3.5)), (0, 0, 1), 5, 26000, (1.0, 0.52, 0.18), visible=False)  # sol rasante
    e.luz_area((3.5, -11, 6), (0, 0, 1.2), 6, 620, (1.0, 0.66, 0.46), visible=False).visible_glossy = False
    e.luz_area((9, -2, 3), (0, 0, 1.5), 3, 260, (0.55, 0.45, 1.0), visible=False)
    return p


# ---------- fondo oscuro con luces ----------
def oscuro(calido=True, y=9.0, n=44, semilla=2, piso=True, cols=None, zona=(-6, 6, 0.3, 9)):
    r = np.random.default_rng(semilla)
    e.mundo((0.020, 0.024, 0.050), (0.010, 0.008, 0.012), 0.6)
    if piso:
        plano((0, 0, 0), (60, 0, 0), (0, 60, 0), e.mat("piso_o", (0.020, 0.022, 0.032), 0.22, Coat_Weight=0.4), "piso")
    cols = cols or (((1.0, 0.50, 0.14), (1.0, 0.68, 0.28), (0.95, 0.28, 0.10)) if calido else ((0.20, 0.75, 0.95), (0.25, 0.45, 1.0), (1.0, 0.62, 0.25)))
    for k in range(n):
        bola((r.uniform(zona[0], zona[1]), y + r.uniform(-1, 3), r.uniform(zona[2], zona[3])), r.uniform(0.05, 0.13), e.mat_luz(f"o{k}", cols[k % len(cols)], r.uniform(2, 6)), 12)


def helice(c, largo=4.6, r=0.62, vueltas=2.2, m1=None, m2=None, mb=None, n=26, padre=None):
    """ADN 3D parado (eje z): dos cintas y peldaños. Devuelve el vacío del que cuelga (girarlo = que rote)."""
    ra = e.colgar(bpy.data.objects.new("helice", None))
    ra.location = c
    t = np.linspace(0, 1, 160)
    obs = []
    for k, m in ((0, m1), (np.pi * 0.86, m2)):
        a = t * vueltas * 2 * np.pi + k
        obs.append(tubo(np.stack([r * np.cos(a), r * np.sin(a), (t - 0.5) * largo], 1), 0.075, m, 12, "adn"))
    for i in range(n):
        u = (i + 0.5) / n
        a, b = u * vueltas * 2 * np.pi, u * vueltas * 2 * np.pi + np.pi * 0.86
        z = (u - 0.5) * largo
        p, q_ = A(r * np.cos(a), r * np.sin(a), z), A(r * np.cos(b), r * np.sin(b), z)
        obs.append(tubo([p, (p + q_) / 2], 0.040, mb[i % len(mb)], 8, "adn"))
        obs.append(tubo([(p + q_) / 2, q_], 0.040, mb[(i + 1) % len(mb)], 8, "adn"))
    for o in obs:
        o.parent = ra
    return ra
