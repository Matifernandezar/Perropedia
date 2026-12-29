"""Arma el gato 3D en la escena de Blender (malla, pelo, ojos, párpados, nariz, bigotes, dientes) y lo anima."""
import numpy as np, bpy
from mathutils import Matrix
import gato3d as g
from gato3d import A, suave
import estudio as e


class Gato3D:
    def __init__(self, pose, pel=g.MICHI_3D, densidad=1.0, detalle=1.0, cuerpo=True, collar=(0.02, 0.42, 0.42)):
        self.pose, self.pel = pose, pel
        r = pose.r_cab
        self.r = np.random.default_rng(11)
        self.m_piel = e.mat("piel", rug=0.6, atributo="col")
        self.m_pelo = e.mat_pelo()
        self.m_boca = e.mat("boca", (0.62, 0.17, 0.17), 0.28, Subsurface_Weight=0.35, Subsurface_Scale=0.03, Coat_Weight=0.6, Coat_Roughness=0.08)
        self.cab = e.colgar(bpy.data.objects.new("cabeza", None))
        self.man = e.colgar(bpy.data.objects.new("mandibula", None), self.cab)
        self._cabeza(densidad, detalle)
        self._ojos()
        if cuerpo:
            self._cuerpo(densidad, detalle)
        if collar:
            self._collar(collar)
        self.mover()
        self.boca(0)
        self.parpados(0.55)

    # ---- movimiento ----
    def mover(self, dpos=(0, 0, 0), dcab=0.0, giro=0.0, ladeo=0.0):
        p = self.pose
        R = g.rot_z(giro) @ p.R @ g.rot_y(dcab) @ g.rot_x(ladeo)
        M = np.eye(4)
        M[:3, :3] = R * p.r_cab
        M[:3, 3] = p.cab + A(*dpos)
        self.M = M
        self.cab.matrix_world = Matrix(M.tolist())

    def punto(self, p, mand=0.0):
        """Punto local de la cabeza → mundo (si `mand` > 0, girado con la mandíbula abierta ese ángulo)."""
        p = A(*p)
        if mand:
            p = g.rot_y(mand - 3.0) @ (p - g.BISAGRA) + g.BISAGRA
        return self.M[:3, :3] @ p + self.M[:3, 3]

    def boca(self, ang):
        R = np.eye(4)
        R[:3, :3] = g.rot_y(ang - 6.5)  # 0 = labios juntos
        T = np.eye(4)
        T[:3, 3] = g.BISAGRA
        Ti = np.eye(4)
        Ti[:3, 3] = -g.BISAGRA
        self.man.matrix_basis = Matrix((T @ R @ Ti).tolist())
        self.ang_boca = ang

    # ---- cabeza ----
    def _cabeza(self, dens, det):
        pel, r = self.pel, self.r
        esc = self.pose.r_cab
        v, c, n = g.malla(g.sdf_cabeza, (-1.15, -1.25, -0.95), (1.5, 1.25, 1.1), 0.03 / det)
        dentro = g.elip(v * A(1, 1, 1), (0.98, 0, -0.66), (0.46, 0.25, 0.155), g.rot_y(6)) < 0.03
        col = g.color_cabeza(v, pel) * 0.75
        col[dentro] = A(0.45, 0.10, 0.10)
        cuenca = np.linalg.norm(v * A(1, 0, 1) + np.stack([0 * v[:, 0], np.abs(v[:, 1]), 0 * v[:, 0]], 1) - g.OJO_C, axis=1) < g.OJO_R * 1.12
        col[cuenca] = pel.base * 0.45
        e.malla_ob("craneo", v, c, self.m_piel, col, self.cab)
        # mandíbula
        vm, cm, nm = g.malla(g.sdf_mandibula, (0.3, -0.6, -1.0), (1.45, 0.6, -0.3), 0.022 / det)
        cav = g.elip(vm, (0.88, 0, -0.54), (0.30, 0.145, 0.10), g.rot_y(4)) < 0.035
        colm = g.color_cabeza(vm, pel) * 0.8
        colm[cav] = A(0.45, 0.10, 0.10)
        e.malla_ob("mandibula_m", vm, cm, self.m_piel, colm, self.man)

        # pelo de la cabeza
        def peso(p):
            q = p * A(1, 0, 1) + np.stack([0 * p[:, 0], np.abs(p[:, 1]), 0 * p[:, 0]], 1)
            w = np.ones(len(p))
            w *= np.linalg.norm(q - g.OJO_C, axis=1) > g.OJO_R * 1.13
            w *= g.elip(p, (0.98, 0, -0.66), (0.46, 0.25, 0.155), g.rot_y(6)) > 0.035
            w *= g.elip(p, (1.27, 0, -0.115), (0.13, 0.155, 0.10)) > 0.0
            w *= 1 + 1.6 * suave(p[:, 0], 0.4, 0.9)
            w *= np.where(p[:, 0] < -0.55, 0.6, 1)
            return w

        def pelos(v, c, n, cuantos, peso, padre, nombre):
            P, N = g.sembrar(v, c, n, cuantos, peso, r)
            ay = np.abs(P[:, 1])
            # flujo: nace en la nariz y corre hacia atrás; en la frente sube, en el cachete baja
            D = P - A(1.42, 0, -0.02)
            D /= np.linalg.norm(D, axis=1, keepdims=True)
            D += A(-0.35, 0, 0) + np.stack([0 * ay, 0 * ay, np.where(P[:, 2] < -0.1, -0.35, 0.1)], 1)
            largo = 0.055 + 0.20 * suave(-P[:, 0], -0.95, 0.1) + 0.16 * suave(ay, 0.55, 0.95) * suave(-P[:, 2], -0.15, 0.35)
            largo = np.where(P[:, 0] > 0.95, 0.075, largo)
            menton = suave(-P[:, 2], 0.55, 0.75)
            largo += 0.06 * menton
            qe = P * A(1, 0, 1) + np.stack([0 * ay, ay, 0 * ay], 1)
            largo *= 0.45 + 0.55 * suave(np.linalg.norm(qe - g.OJO_C, axis=1), 0.32, 0.52)
            H = g.hebras(P, N, D, largo, 5, parado=0.38, caida=0.10, desorden=0.13, r=r)
            col = g.color_cabeza(P, pel) * r.uniform(0.80, 1.16, (len(P), 1))
            return e.pelo_ob(nombre, H, col, 0.0038 * r.uniform(0.7, 1.3, len(P)), self.m_pelo, padre)

        pelos(v, c, n, int(200000 * dens), peso, self.cab, "pelo_cab")
        pelos(vm, cm, nm, int(28000 * dens), lambda p: (g.elip(p, (0.88, 0, -0.54), (0.30, 0.145, 0.10), g.rot_y(4)) > 0.045) * 1.0, self.man, "pelo_man")

        # orejas
        m_or = e.mat("oreja", rug=0.55, atributo="col", Subsurface_Weight=0.5, Subsurface_Scale=0.06)
        for L in (1, -1):
            P, q, nn, t, s = g.oreja(L, **g.FORMA["oreja"])[:5]
            _, _, _, _, _, arriba = g.oreja(L, **g.FORMA["oreja"])
            G = 0.028 * (1 - 0.6 * t)[:, None]
            colI = A(0.80, 0.36, 0.28) * (0.75 + 0.25 * t[:, None])
            colE = pel.base * 0.6
            nu, nv = 26, 30
            V2 = np.concatenate([P, P + nn * G])
            k = nu * nv
            idx = np.arange(k).reshape(nu, nv)
            b = np.concatenate([idx[0, :], idx[1:, -1], idx[-1, ::-1][1:]])
            borde = np.stack([b[:-1], b[1:], b[1:] + k, b[:-1] + k], 1)
            e.malla_ob("oreja", V2, np.concatenate([q[:, ::-1], q + k, borde]), m_or, np.concatenate([colI, np.repeat(colE[None], k, 0)]), self.cab)
            tri = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
            Pe, Ne = g.sembrar(P + nn * G, tri, nn, int(9000 * dens), None, r)
            punta = suave((Pe - A(0.04, L * 0.54, 0.62)) @ arriba, 0.45, 0.86)
            He = g.hebras(Pe, Ne, np.repeat(arriba[None], len(Pe), 0), 0.085, 4, parado=0.22, caida=0, desorden=0.12, r=r)
            colp = (pel.base * (1 - punta[:, None] * 0.6) + pel.raya * punta[:, None] * 0.6) * r.uniform(0.8, 1.15, (len(Pe), 1))
            e.pelo_ob("pelo_oreja", He, colp, 0.0058, self.m_pelo, self.cab)
            # borde y mechones claros de adentro
            bp = P[idx[:, 2:]].reshape(-1, 3)
            ss, tt = s[idx[:, 2:]].ravel(), t[idx[:, 2:]].ravel()
            sel = ((ss * -L > 0.55) & (tt < 0.55)) | (tt < 0.12)
            bp = np.repeat(bp[sel], int(20 * dens) + 1, 0)
            bp = bp + r.normal(size=bp.shape) * 0.02
            cen = P[idx[nu // 2, nv // 3]]
            Dm = (cen - bp) * 0.8 + arriba * 0.55 - nn.mean(0) * 0.25
            Hm = g.hebras(bp, np.repeat(-nn.mean(0)[None], len(bp), 0), Dm, 0.27, 5, parado=0.2, caida=0, desorden=0.2, r=r)
            e.pelo_ob("mechon_oreja", Hm, np.repeat(pel.claro[None], len(bp), 0) * r.uniform(0.85, 1.05, (len(bp), 1)), 0.0032, self.m_pelo, self.cab)

        # nariz
        def sn(p):
            q = p.copy()
            q[..., 1] = np.abs(q[..., 1])
            d = g.elip(q, (1.265, 0, -0.085), (0.075, 0.135, 0.060))
            d = g.smin(d, g.elip(q, (1.275, 0, -0.145), (0.065, 0.060, 0.075)), 0.05)
            d = g.smax(d, -g.elip(q, (1.335, 0.078, -0.120), (0.045, 0.030, 0.024), g.rot_z(25)), 0.012)
            return g.smax(d, -g.caps(q, (1.36, 0, -0.12), (1.33, 0, -0.26), 0.012, 0.014), 0.012)

        vn, cn, nn = g.malla(sn, (1.1, -0.2, -0.3), (1.42, 0.2, 0.03), 0.008)
        m_nar = e.mat("nariz", pel.nariz, 0.38, Subsurface_Weight=0.3, Subsurface_Scale=0.03, Coat_Weight=0.5, Coat_Roughness=0.2)
        nt = m_nar.node_tree
        tx = nt.nodes.new("ShaderNodeTexVoronoi")
        tx.inputs["Scale"].default_value = 55
        tc = nt.nodes.new("ShaderNodeTexCoord")
        bu = nt.nodes.new("ShaderNodeBump")
        bu.inputs["Strength"].default_value = 0.25
        bu.inputs["Distance"].default_value = 0.01
        nt.links.new(tc.outputs["Object"], tx.inputs["Vector"])
        nt.links.new(tx.outputs["Distance"], bu.inputs["Height"])
        nt.links.new(bu.outputs[0], nt.nodes["Principled BSDF"].inputs["Normal"])
        e.malla_ob("nariz", vn, cn, m_nar, None, self.cab)

        # bigotes y cejas
        m_big = e.mat("bigote", (0.95, 0.93, 0.88), 0.25, Subsurface_Weight=0.0)
        Hs, Rs = [], []
        for L in (1, -1):
            for i in range(4):
                for j in range(3):
                    b = A(1.10 - 0.075 * j + 0.02 * i, L * (0.335 + 0.035 * j), -0.23 - 0.062 * i)
                    d = A(0.10 - 0.16 * j + r.normal() * 0.05, L * 1.0, 0.10 - 0.15 * i + r.normal() * 0.04)
                    d /= np.linalg.norm(d)
                    la = r.uniform(0.75, 1.0) * (0.7 + 0.22 * j)
                    u = np.linspace(0, 1, 12)[:, None]
                    Hs.append(b + d * la * u + A(-0.28, 0, -0.22) * la * u**2.2)
                    Rs.append(0.0042)
            for i in range(4):
                b = A(0.62 - 0.03 * i, L * (0.34 + 0.06 * i), 0.50)
                d = A(0.25, L * (0.25 + 0.18 * i), 0.9)
                u = np.linspace(0, 1, 12)[:, None]
                Hs.append(b + d * 0.5 * u + A(-0.30, L * 0.1, -0.02) * u**2)
                Rs.append(0.0034)
        o = e.pelo_ob("bigotes", np.array(Hs), np.ones((len(Hs), 3)) * 0.9, np.array(Rs), m_big, self.cab, punta=0.08)
        # dientes
        m_di = e.mat("diente", (0.92, 0.88, 0.78), 0.18, Subsurface_Weight=0.2, Subsurface_Scale=0.02)
        for L in (1, -1):
            for (x, y, z, la, si, pad) in ((1.11, 0.115, -0.435, 0.125, -1, self.cab), (1.07, 0.092, -0.60, 0.085, 1, self.man)):
                la = la * (g.FORMA["colmillo"] if si < 0 else 1)
                u = np.linspace(0, 1, 8)
                P, q = e.torno([(0.026 * (1 - a) ** 0.6 + 0.001, a * la) for a in u], 14)
                P[:, 0] -= 0.10 * (P[:, 2] / la) ** 2 * la * 3
                P[:, 2] *= si
                e.malla_ob("diente", P + A(x, L * y, z), q, m_di, None, pad)

    # ---- ojos ----
    def _ojos(self):
        self.eje_ojo = {}
        self.pelo_par = {}
        self.mirar = (0.0, 0.0)
        self.lids = {}
        P, q = e.esfera(160, 100)
        ang = np.arccos(np.clip(P[:, 2], -1, 1))
        # pupila vertical: distancia elíptica en el plano (y, x) del ojo
        self.ojo_P, self.ojo_ang = P, ang
        m = e.mat("ojo", rug=0.12, atributo="col", Coat_Weight=1.0, Coat_Roughness=0.0, Coat_IOR=1.45)
        self.m_ojo = m
        for L in (1, -1):
            f = A(0.90, L * 0.40, 0.05)
            f /= np.linalg.norm(f)
            up = A(0, 0, 1) - f * f[2]
            up /= np.linalg.norm(up)
            lat = np.cross(up, f)
            B = np.stack([lat, up, f], 1)
            self.eje_ojo[L] = B
            cen = g.OJO_C * A(1, L, 1)
            bul = 1 + 0.045 * np.exp(-((ang / 0.75) ** 4))
            ob = e.malla_ob("ojo", (P * bul[:, None] * g.OJO_R) @ B.T + cen, q, m, self._iris(0.45, L), self.cab)
            self.lids[L] = [ob, None, cen]
        self.m_par = e.mat("parpado", rug=0.55, atributo="col")

    def mirar_a(self, punto, fuerza=0.55):
        """Los dos ojos apuntan a un punto del mundo (con la cabeza ya puesta en su lugar)."""
        self.mirar = {}
        for L in (1, -1):
            cen = self.M[:3, :3] @ (g.OJO_C * A(1, L, 1)) + self.M[:3, 3]
            d = self.eje_ojo[L].T @ (self.M[:3, :3].T @ (A(*punto) - cen))
            d = d / np.linalg.norm(d)
            self.mirar[L] = (np.clip(d[0] * fuerza, -0.62, 0.62), np.clip(d[1] * fuerza, -0.5, 0.5))

    def _iris(self, pup, L=1):
        P, ang = self.ojo_P, self.ojo_ang
        mi = self.mirar[L] if isinstance(self.mirar, dict) else self.mirar
        x, y = P[:, 0] - mi[0], P[:, 1] - mi[1]
        iris = A(*self.pel.iris)
        rr = np.hypot(x, y)
        th = np.arctan2(y, x)
        rf = np.random.default_rng(2)
        fib = 0.80 + 0.10 * sum(np.sin(th * k + p0 + 2.2 * np.sin(rr * q0)) for k, p0, q0 in zip((23, 37, 61, 89), rf.uniform(0, 6, 4), (5, 8, 4, 7))) / 1.6
        borde = suave(rr, 0.78, 0.96)
        centro = A(0.80, 0.55, 0.10) if self.pel.iris[1] >= self.pel.iris[0] else iris * 1.2
        mz = suave(rr, 0.28, 0.62)[:, None]
        c = (centro * (1 - mz) + iris * mz) * (0.50 + 0.62 * fib)[:, None]
        c = c * (1 - borde[:, None] * 0.85)
        dp = np.hypot(x / (0.09 + 0.38 * pup), y / 0.50)
        c = c * suave(dp, 0.88, 1.0)[:, None]
        esc = suave(rr, 0.975, 0.995)[:, None]
        c = c * (1 - esc) + A(0.35, 0.30, 0.25) * esc
        c[P[:, 2] < 0] = A(0.3, 0.25, 0.2)
        return c

    def pupila(self, k):
        for L in (1, -1):
            me = self.lids[L][0].data
            col = self._iris(k, L)
            me.attributes["col"].data.foreach_set("color", np.concatenate([col, np.ones((len(col), 1))], 1).astype(np.float32).ravel())
            me.update_tag()

    def parpados(self, abre, sonrisa=0.0, enojo=0.0, pena=0.0):
        """abre: 1 bien abierto, 0 cerrado. enojo: el párpado de arriba baja en diagonal hacia la nariz (mirada de malo).
        pena: baja en diagonal hacia AFUERA (se siente mal, está triste o débil)."""
        nu, nv = 96, 14
        fi = np.linspace(0, 2 * np.pi, nu, endpoint=False)
        for L in (1, -1):
            ob, lid, cen = self.lids[L]
            B = self.eje_ojo[L]
            cx, sy = np.cos(fi), np.sin(fi)
            # borde almendrado (en ángulos sobre la esfera); el rabillo de afuera sube un poco
            ax = np.radians(60)
            u = cx
            ce = min(1.0, abre / 0.12)  # del todo cerrado: sin rendija
            arr = np.radians(2 * ce + 43 * abre) * (1 - np.abs(u) ** 2.6)
            aba = np.radians(6 * ce + 36 * min(1, abre * 1.2) * (1 - 0.6 * sonrisa)) * (1 - np.abs(u) ** 2.4)
            base = np.radians(-10 * (1 - abre))  # al cerrar, el párpado de arriba baja
            yb = np.where(sy >= 0, arr, -aba) + base * (1 - np.abs(u) ** 2)
            xb = u * ax
            yb = yb + np.radians(10 - 24 * enojo - 15 * pena) * u * (-L)  # inclinación felina
            if enojo:
                adentro = suave(-u * L, -0.75, 0.75)  # 1 del lado de la nariz
                yb = np.where(sy > 0, np.minimum(yb, yb - np.radians(26 * enojo) * adentro * sy), yb)
            if pena:
                afuera = 1 - suave(-u * L, -0.75, 0.75)
                yb = np.where(sy > 0, np.minimum(yb, yb - np.radians(24 * pena) * afuera * sy), yb)
            V = []
            for j in range(nv):
                w = j / (nv - 1)
                k = w**0.8
                ex, ey = np.cos(fi) * np.radians(104), np.sin(fi) * np.radians(104)
                a, b = xb * (1 - k) + ex * k, yb * (1 - k) + ey * k
                th = np.hypot(a, b)
                d = np.stack([np.sin(th) * a / (th + 1e-9), np.sin(th) * b / (th + 1e-9), np.cos(th)], 1)
                rad = g.OJO_R * (1.064 + 0.016 * np.sin(min(1, w * 6) * np.pi / 2) - 0.05 * w)
                V.append(d * rad)
            V = np.concatenate(V) @ B.T + cen
            i = np.arange(nu * nv).reshape(nv, nu)
            q = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)
            w = np.repeat(np.arange(nv) / (nv - 1), nu)[:, None]
            cc = g.color_cabeza(V, self.pel) * 0.55 + self.pel.base * 0.35
            tinta = 1 - suave(w, 0.03, 0.085)
            cc = cc * (1 - tinta) + A(0.018, 0.010, 0.008) * tinta
            if lid is None:
                self.lids[L][1] = e.malla_ob("parpado", V, q, self.m_par, cc * 0.8, self.cab)
            else:
                e.poner_malla(lid.data, V, q, cc * 0.8)
            # pelito del párpado (raíces fijas en la malla del párpado)
            rr = np.random.default_rng(5)
            tri = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
            m = 9000
            jj = rr.integers(nu, (nv - 3) * nu, m)
            Pp = V[jj]
            Np = Pp - cen
            Np /= np.linalg.norm(Np, axis=1, keepdims=True)
            Pp = Pp + rr.normal(size=Pp.shape) * 0.008
            # el pelo sale del borde hacia afuera (radial) y se peina hacia la sien
            ce = B[:, 2]
            Dp = Np - ce * (Np @ ce)[:, None]
            Dp /= np.linalg.norm(Dp, axis=1, keepdims=True) + 1e-9
            Dp = Dp + (A(-0.55, 0, 0.25))[None]
            Hp = g.hebras(Pp, Np, Dp, 0.046, 4, parado=0.42, caida=0, desorden=0.12, r=rr)
            cl = g.color_cabeza(Pp, self.pel) * 0.6 + self.pel.base * 0.4
            colp = cl * rr.uniform(0.8, 1.15, (m, 1))
            viejo = self.pelo_par.get(L)
            if viejo is None:
                self.pelo_par[L] = e.pelo_ob("pelo_parpado", Hp, colp, 0.0034, self.m_pelo, self.cab)
            else:
                viejo.data.attributes["position"].data.foreach_set("vector", Hp.astype(np.float32).ravel())
                viejo.data.update_tag()

    # ---- cuerpo ----
    def _cuerpo(self, dens, det):
        pose, pel, r = self.pose, self.pel, self.r
        f = lambda p: g.sdf_cuerpo(p, pose)
        mn = np.minimum(pose.cola.min(0), A(-3.6, -0.95, 0)) - 0.25
        mx = A(-0.05, 0.95, max(1.75, pose.cuerpo[0][1][0][2] + 0.45))
        v, c, n = g.malla(f, mn, mx, 0.045 / det)
        e.malla_ob("cuerpo", v, c, self.m_piel, g.color_cuerpo(v, pose, pel) * 0.55)
        P, N = g.sembrar(v, c, n, int(420000 * dens), lambda p: np.where(p[:, 2] < 0.03, 0, 1) * np.where((p[:, 0] > -0.35) & (p[:, 2] > 0.7), 0.1, 1), r)
        D, L = g.flujo_cuerpo(P, pose)
        H = g.hebras(P, N, D, L, 5, parado=0.42, caida=0.22, desorden=0.16, r=r)
        H[..., 2] = np.maximum(H[..., 2], 0.004)
        col = g.color_cuerpo(P, pose, pel) * r.uniform(0.78, 1.16, (len(P), 1))
        e.pelo_ob("pelo_cuerpo", H, col, 0.0029 * r.uniform(0.7, 1.3, len(P)), self.m_pelo)

    def _collar(self, color, t=0.42, hundir=0.012):
        """Collar que sigue el contorno real del cuello: para cada ángulo busca dónde termina el cuerpo (SDF)."""
        a, b = A(*self.pose.cuerpo[0][1][0]), A(*self.pose.cuerpo[0][1][1])
        d = (b - a) / np.linalg.norm(b - a)
        cen = a + (b - a) * t
        lat = A(0, 1, 0)
        up = np.cross(d, lat)
        u = np.linspace(0, 2 * np.pi, 120, endpoint=False)
        dirs = np.outer(np.cos(u), lat) + np.outer(np.sin(u), up)
        rs = np.linspace(0.2, 0.9, 141)
        D = g.sdf_cuerpo(cen + dirs[:, None, :] * rs[None, :, None], self.pose)
        R = rs[np.argmax(D > 0, axis=1)]
        for _ in range(4):
            R = (np.roll(R, 1) + R + np.roll(R, -1)) / 3
        R = R + hundir
        V, k = [], 12
        for w in np.linspace(0, 2 * np.pi, k, endpoint=False):
            V.append(cen + dirs * (R + 0.012 + 0.018 * np.cos(w))[:, None] + d * 0.042 * np.sin(w))
        V = np.concatenate(V)
        i = np.arange(120 * k).reshape(k, 120)
        q = np.stack([i, np.roll(i, -1, 1), np.roll(np.roll(i, -1, 1), -1, 0), np.roll(i, -1, 0)], -1).reshape(-1, 4)
        e.malla_ob("collar", V, q, e.mat("collar", color, 0.35, Coat_Weight=0.4))
        j = int(np.argmin((cen + dirs * R[:, None])[:, 2] - 0.0 * u))
        P, qq = e.esfera(32, 20)
        c = cen + dirs[j] * (R[j] + 0.085) + d * -0.01
        e.malla_ob("chapita", P * A(0.075, 0.075, 0.075) + c, qq, e.mat("oro", (0.95, 0.62, 0.18), 0.18, Metallic=1.0))
