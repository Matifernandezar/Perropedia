"""Episodio «Golpe de calor: enfriá primero, trasladá después». El protagonista se cansa, se moja, se ventila y se recupera.

  python rodaje.py tomas_calor <carpeta> <toma> --escala 90 --spp 6 --dens 0.7 --hilos 2
Agua, cola y patas: todos los cuadros reales. Las quietas van a 15 (`fps = 15`, montar con k = 2)."""
import numpy as np, bpy
import estudio as e, escenarios_perro as P, escenarios3d as X, caninos as C, acciones_perro as Q, cosas3d as K, emergencia_perro as U
from acciones_perro import tr, neutro, actuar, vivir
from gato3d import A
from tomas_perro import TomaPerro, DENS

PI2 = 2 * np.pi
CANSADO = C.con(C.mezclar(C.POSES["parado"], C.POSES["olfatea"], 0.20), cabeceo=9, cola=dict(altura=-0.10, barrido=0.0, onda=0.0))
ECHADO = C.POSES["echado"]
MANGA_VET = (0.03, 0.40, 0.40)


def lerp(a, b, k):
    return A(*a) + (A(*b) - A(*a)) * k


def collar(D):
    return D.mundo(D.j["cab"] + A(-0.36, 0, 0.02))


def acalorado(S, t, k=1.0, hz=3.4):
    """Jadeo exagerado: boca muy abierta, lengua larga y ancha, orejas hacia atrás y ojos vencidos. Pasa con calor; no es cara de contento."""
    v = 0.5 + 0.5 * np.sin(PI2 * hz * t)
    S["boca"].update(abre=(0.44 + 0.13 * v) * k, lengua=(0.86 + 0.07 * v) * k, comisura=0.15 + 0.70 * k)
    S["pose"]["respira"] += 0.040 * k * np.sin(PI2 * hz * t)
    S["cab"][0] += 1.5 * k * np.sin(PI2 * hz * t)
    S["cara"].update(ceja=0.45 + 0.30 * k, labio=0.25 * k)
    S["ojos"].update(abre=0.75 - 0.17 * k, pena=0.45 * k, contento=0.10 * k)
    S["orejas"] -= 0.40 * k
    return S


def aliviado(S, t, k=1.0):
    """Ya mejor: jadeo suave, ojos abiertos."""
    Q.jadear(S, t, 0.62 * k, hz=2.0)
    S["ojos"].update(contento=0.25 * k)
    return S


def piel(D, x, z, lado=-1):
    """Punto del costado del cuerpo (coordenadas de reposo x, z) ya movido por la pose, en el mundo, y cuánto sobresale. lado −1 = su derecha."""
    v0 = D.v0
    if not hasattr(D, "_lat"):
        D._lat = {}
    if lado == 0:
        m = np.hypot((v0[:, 0] - x), v0[:, 1]) + 5 * (v0[:, 2] < 2.0) - 0.4 * v0[:, 2]
    else:
        m = np.hypot(v0[:, 0] - x, v0[:, 2] - z) - 0.5 * lado * v0[:, 1]
    ix = np.argpartition(m, 24)[:24]
    v = np.empty(len(v0) * 3, np.float32)
    D.ob_cuerpo.data.vertices.foreach_get("co", v)
    return D.mundo(v.reshape(-1, 3)[ix].astype(float).mean(0))


def sol_fuerte(k=1.35, color=(1.0, 0.80, 0.52)):
    s = bpy.data.objects["sol"]
    s.data.energy *= k
    s.data.color = color
    return s


# ---------- vereda al sol ----------
class Vereda(TomaPerro):
    def armar(self):
        P.vereda()
        sol_fuerte()
        self.perro()
        self.correa = P.Correa(P.TURQUESA)


class Gancho(Vereda):
    """Paseo a pleno sol: el perro frenado, jadeando fuerte, con la correa floja. La cámara entra a la cara."""
    seg = 5.0

    def armar(self):
        super().armar()
        self.baba = U.Baba(self.D, largo=0.5)

    def toma(self, t):
        S = neutro(CANSADO, giro=-34)
        vivir(S, t, calma=1.4)
        acalorado(S, t)
        S["pos"] = A(0, 0.05 * np.sin(PI2 * 0.3 * t), 0)
        S["mirar"] = (9, -14, 4.0)
        actuar(self.D, S)
        self.baba.poner(0.5 + 0.3 * tr(t, 0, 3), t)
        self.correa.poner(collar(self.D), (-4.6, 3.0, 12.5), 1.10)
        k = tr(t, 0.3, 4.2)
        c = self.D.en_cabeza((0.75, 0, -0.18))
        self.cam(lerp((9.0, -20.5, 4.6), (7.4, -12.4, 5.3), k), lerp((0.9, 0, 3.5), tuple(c), k), 40 + 20 * k, f=4.5)


class Celular(Vereda):
    """Una mano busca en el celular mientras el perro jadea atrás; a los 3 s aparece el marcador de guardado."""
    seg, fps = 5.4, 15

    def armar(self):
        super().armar()
        self.tel = U.Telefono("busca", 1.75, lado=1)

    def toma(self, t):
        S = neutro(CANSADO, pos=(-3.0, 0.6, 0), giro=-52)
        vivir(S, t)
        acalorado(S, t)
        S["mirar"] = (3, -14, 5.0)
        actuar(self.D, S)
        self.correa.poner(collar(self.D), (-6.5, 2.0, 12.5), 1.10)
        x, z = 0.44 + 0.03 * np.sin(PI2 * 0.3 * t), 5.35 + 0.04 * np.sin(PI2 * 0.4 * t)
        self.tel.poner((x, -9.2, z), -7, 7)
        self.tel.cuadro(t, tr(t, 3.0, 3.55))
        k = tr(t, 0, 5.5)
        self.cam((0.55 - 0.25 * k, -15.4 + 0.5 * k, 5.75), (0.05, -9.0, 5.45), 50, foco=(x, -9.3, z), f=2.0)


class Frena(Vereda):
    """Uno: el paseo se corta. El perro da dos pasos, para, y cae la ficha 1."""
    seg = 3.0

    def armar(self):
        super().armar()
        self.f = U.Ficha(1)

    def toma(self, t):
        T, a = 1.25, C.avance("paso", 2.0)
        u = min(t, T)
        d = a * 0.80 * (u - u * u / (2 * T))
        S = neutro("parado", pos=(-1.6, 0, 0), giro=-16)
        Q.marcha(S, d, self.D, k=1 - tr(t, 0.75, 1.35))
        S["pose"] = C.mezclar(S["pose"], C.con(CANSADO, manos=S["pose"]["manos"], pies=S["pose"]["pies"]), 0.9)
        S["cola"]["altura"] = -0.05
        vivir(S, t)
        acalorado(S, t, 0.9)
        actuar(self.D, S)
        self.correa.poner(collar(self.D), (-5.0, 2.2, 12.5), 1.03 + 0.10 * tr(t, 1.0, 1.7))
        self.f.poner((3.0, -4.6, 0), np.clip((t - 0.15) / 0.9, 0, 1), -14)
        k = tr(t, 0, 3.4)
        self.cam((6.4, -20.5 + 1.2 * k, 4.0), (0.95, -1.0, 3.15), 40, f=7)


# ---------- plaza al sol ----------
class Plaza(TomaPerro):
    def armar(self):
        self.pasto = P.parque(90000)
        sol_fuerte(1.2, (1.0, 0.86, 0.62))
        self.perro()

    def cuadro(self, i):
        X.viento_pasto(self.pasto, i / self.fps, 0.03)
        super().cuadro(i)


class Paseo(Plaza):
    """Camina despacio, cabeza baja y jadeo: no hace falta un día extremo."""
    seg = 5.4

    def armar(self):
        super().armar()
        self.correa = P.Correa(P.TURQUESA)

    def toma(self, t):
        S = neutro("parado", pos=(-7.0, 0, 0))
        Q.marcha(S, C.avance("paso", 2.0) * 0.82 * t, self.D)
        S["pose"]["cab"] = S["pose"]["cab"] + A(0.06, 0, -0.34)
        S["pose"]["cabeceo"] += 8
        S["cola"]["altura"] = 0.0
        vivir(S, t)
        acalorado(S, t, 0.55 + 0.45 * tr(t, 0, 3), hz=3.0)
        actuar(self.D, S)
        x = S["pos"][0]
        self.correa.poner(collar(self.D), (x - 4.4, 1.5, 12.0), 1.07)
        self.cam((x + 11.5, -18.5, 4.6), (x + 0.6, 0, 3.3), 46)


class CaraCalor(Plaza):
    """Echado en el pasto, al sol. La cámara gira alrededor: jadeo, baba espesa y encías rojo intenso."""
    seg = 6.0

    def armar(self):
        super().armar()
        self.baba, self.enc = U.Baba(self.D), U.Encias(self.D)

    def toma(self, t):
        S = neutro(C.con(ECHADO, cab=(1.34, 0, 2.06)), giro=-44)
        vivir(S, t, calma=1.3)
        acalorado(S, t, 1.0, hz=3.8)
        S["cara"].update(labio=0.45 + 0.85 * tr(t, 3.9, 4.5), arruga=0.25 * tr(t, 3.9, 4.5))
        S["mirar"] = (9, -14, 3.5)
        actuar(self.D, S)
        self.baba.poner(0.30 + 0.70 * tr(t, 2.5, 3.7), t)
        self.enc.rojo(0.55 + 0.45 * tr(t, 3.9, 4.5))
        k = tr(t, 0, 5.4)
        an = np.radians(-54 - 46 * k)
        c = self.D.en_cabeza((0.62, 0, -0.16))
        R = 13.2 - 4.4 * tr(t, 2.0, 4.8)
        self.cam((c[0] + R * np.cos(an), c[1] + R * np.sin(an), 4.9 - 1.0 * k), c + A(-0.15 - 0.15 * k, 0, -0.20 - 0.32 * tr(t, 2.0, 4.8)), 66, foco=self.D.en_cabeza((1.1, -0.15, -0.2)), f=6)


class Tambalea(Plaza):
    """Se tambalea y se echa: no quiere seguir."""
    seg = 3.8

    def toma(self, t):
        k = tr(t, 1.35, 2.7)
        S = neutro(CANSADO, giro=-30)
        Q.transicion(S, C.con(CANSADO, pies=C.POSES["parado"]["pies"]), ECHADO, np.clip((t - 1.3) / 1.4, 0, 1))
        q = (1 - k) * tr(t, 0.1, 0.5)
        v = np.sin(PI2 * 0.62 * t)
        S["eje"] = 0.05
        S["vuelta"] = 6.5 * q * v
        S["pose"]["cab"] = S["pose"]["cab"] + A(0, 0.13 * q * np.sin(PI2 * 0.62 * t + 0.7), -0.10 * q)
        S["cab"][2] += 8 * q * np.sin(PI2 * 0.62 * t + 1)
        for g_, n, f in (("manos", "I", 0.15), ("manos", "D", 0.75)):  # pasitos cruzados para no caerse
            w = np.sin(np.pi * np.clip((t - f) / 0.45, 0, 1))
            S["pose"][g_][n] = S["pose"][g_][n] + A(0.10 * w, 0.06 * w, 0.14 * w)
        vivir(S, t)
        acalorado(S, t, 1.0, hz=3.6)
        S["cola"]["altura"] = -0.2
        S["ojos"]["abre"] = 0.58 - 0.10 * k
        actuar(self.D, S)
        self.cam((8.8, -19.5, 4.4 - 0.5 * k), (0.9, 0, 3.0 - 0.8 * k), 44 + 5 * k, f=5)


# ---------- la regla ----------
class Regla(TomaPerro):
    """Enfriá primero (gota), trasladá después (autito). El perro mira cómo llegan."""
    seg = 6.0

    def armar(self):
        P.estudio("crema")
        self.perro()
        self.g, self.ga = K.vacio("gota_r"), None
        U.gota_escultura(1.25).parent = self.g
        self.a, self.ru = U.autito()

    def toma(self, t):
        S = neutro("sentado", pos=(-0.5, 0.8, 0), giro=-58)
        vivir(S, t)
        k1, k2 = np.clip((t - 2.35) / 0.8, 0, 1), tr(t, 3.6, 4.7)  # apoya en 2,75 s; llega en 4,7 s
        S["mirar"] = tuple(lerp(lerp((4, -18, 5), (-2.4, -5, 2.0), tr(t, 2.1, 2.5) * (1 - tr(t, 3.4, 3.8))), (3.0, -6, 1.5), tr(t, 3.5, 4.0)))
        S["cab"][0] += 7 * tr(t, 2.2, 2.7)
        S["cab"][1] += -7 * tr(t, 2.2, 2.7) * (1 - tr(t, 3.5, 4.0)) + 9 * tr(t, 3.5, 4.0)
        aliviado(S, t, 0.8)
        actuar(self.D, S)
        z = 8 * max(0, 1 - (k1 / 0.5) ** 2) + (0.35 * np.sin(np.pi * (k1 - 0.5) / 0.5) if k1 > 0.5 else 0)
        ap = 0.14 * np.exp(-((k1 - 0.55) / 0.10) ** 2)
        self.g.location = (-2.35, -5.0, z)
        self.g.scale = (1 + ap, 1 + ap, 1 - 1.3 * ap)
        for o in self.g.children:
            o.hide_render = bool(k1 <= 0)
        x = 9.0 - 6.7 * k2
        self.a.location = (x, -5.6, 0)
        self.a.rotation_euler = (0, 0, np.radians(180 + 16))
        self.a.scale = (0.80,) * 3
        for r in self.ru:
            r.rotation_euler = (0, (9 - x) / (0.52 * 0.8), 0)
        k = tr(t, 0, 6.0)
        self.cam((0.6, -23 + 1.5 * k, 5.4), (0.05, -2, 3.30), 46, f=9)


# ---------- patio con toldo: los primeros auxilios ----------
class Patio(TomaPerro):
    """Base: sombra, canilla y perro. `mojado(t)` = (cuello, tronco, panza)."""
    moja = True

    def armar(self):
        self.pasto, self.boca, self.sol = U.patio_toldo()
        self.perro()
        self.moj = U.Mojado(self.D) if self.moja else None

    def mojar(self, c=1.0, tr_=1.0, pa=1.0):
        self.moj.poner(lambda p: U.zona_mojada(p, c, tr_, pa))


class Sombra(Patio):
    """Dos: del sol a la sombra del toldo, caminando despacio. Cae la ficha 2."""
    seg, moja = 4.0, False

    def armar(self):
        super().armar()
        self.correa, self.f = P.Correa(P.TURQUESA), U.Ficha(2)

    def toma(self, t):
        T = 3.5
        u = min(t, T)
        d = 11.6 * (1.18 * u / T - 0.18 * (u / T) ** 4)
        S = neutro("parado", pos=(-12.4, 0, 0))
        Q.marcha(S, d, self.D, k=1 - tr(t, 3.05, 3.6))
        S["pose"]["cab"] = S["pose"]["cab"] + A(0.05, 0, -0.26)
        S["cola"]["altura"] = 0.0
        vivir(S, t)
        acalorado(S, t, 0.9)
        actuar(self.D, S)
        x = S["pos"][0]
        self.correa.poner(self.D.mundo(self.D.j["cab"] + A(-0.02, -0.17, -0.40)), (x + 7.4, -2.4, 11.5), 1.05)
        self.f.poner((2.5, -4.4, 0), np.clip((t - 1.7) / 0.9, 0, 1), -12)
        k = tr(t, 0, 3.0)
        self.cam(lerp((-4.5, -23, 5.2), (4.0, -22, 4.6), k), lerp((-9.8, 0, 3.9), (0.3, 0, 3.5), k), 40, f=6)


class Agua(Patio):
    """Tres: agua de la canilla con manguera, cuello → tronco → panza. La cabeza queda seca."""
    seg = 6.8

    def armar(self):
        super().armar()
        self.ch, self.go, self.cc = U.Chorro(0.20, 170), U.Goteo(54), U.Charco((0.1, -0.5, 0), 4.4, 2.3)
        self.mano = U.ManoAgarra(0.17, manga=P.AMBAR, largo=7.5)
        self.man, self.f = None, U.Ficha(3)

    def toma(self, t):
        S = neutro(C.con(C.POSES["parado"], cab=(1.50, 0, 2.94)), giro=-12)
        vivir(S, t)
        acalorado(S, t, 0.85 - 0.25 * tr(t, 3, 6.5), hz=3.2)
        S["cab"][1] -= 10
        S["mirar"] = (7, -14, 5)
        S["cola"]["altura"] = 0.02
        b1, b2 = tr(t, 3.0, 3.5), tr(t, 4.2, 4.8)  # cuello hasta 3,0 s; tronco 3,5; panza 4,8
        x = 0.90 - 0.55 * b1 + 0.60 * b2 + 0.08 * np.sin(PI2 * 0.5 * t) - 0.95 * tr(t, 3.4, 4.3) - 0.35 * tr(t, 4.9, 6.6)
        self.mojar(tr(t, 0.4, 1.8), tr(t, 2.2, 4.2), tr(t, 4.3, 5.5))
        actuar(self.D, S)
        z = 2.42 - 0.06 * b1 - 0.62 * b2
        p = piel(self.D, x, z)
        pico = p + A(-2.0 + 1.0 * b1 + 0.2 * b2, -3.6, 2.5 - 0.5 * b1 - 1.5 * b2) + A(0.04, 0, 0.05) * np.sin(PI2 * 0.7 * t)
        ap = (p - pico) / np.linalg.norm(p - pico)
        d = ap * A(1, 1, 0.55) + A(0, 0, 0.0)
        d /= np.linalg.norm(d)
        at = pico - d * 0.34
        pts = [at - d * 9 + A(-3.5, -2, -5.5), at - d * 5 + A(-1.6, -1.0, -3.2), at - d * 2.4 + A(-0.35, -0.2, -0.75), at - d * 1.0, at]
        self.man, bo, di = U.manguera(pts, 0.15, ob=self.man)
        self.ch.poner(bo, p, t, tr(t, 0.1, 0.4), normal=(-0.1, -0.7, 0.9), sale=di * np.linalg.norm(p - bo) * 1.0)
        self.mano.poner(at - d * 0.75, d, (-0.55, -0.75, 0.50))
        bajos = [self.D.mundo((xx, yy, 1.52)) for xx in (-0.7, -0.4, 0.0, 0.3) for yy in (-0.15, 0.15)]
        self.go.poner(bajos, t, tr(t, 1.2, 3.0))
        self.cc.poner(0.25 + 0.75 * tr(t, 0.3, 5.5) ** 0.6)
        self.f.poner((3.6, -4.8, 0), np.clip((t - 0.2) / 0.9, 0, 1), -14)
        k = tr(t, 0, 6.6)
        self.cam((4.6 - 1.6 * k, -21, 4.7), (0.45 - 0.35 * k, -0.4, 3.65), 42, f=6)


class Toalla(Patio):
    """El error: dos manos le ponen una toalla mojada encima. Debajo el calor no sale (se entibia de color)."""
    seg = 4.4

    def armar(self):
        super().armar()
        self.mojar()
        self.cc = U.Charco((0.1, -0.5, 0), 4.4, 2.3)
        self.ma = [U.ManoAgarra(0.05, manga=P.AMBAR, largo=7.0) for _ in range(2)]
        self.to = None
        self.lz = e.luz_area((0, -5, 7.5), (0, 0, 4.6), 3, 0.0, (1.0, 0.30, 0.10), visible=False)

    def toma(self, t):
        S = neutro(C.con(C.POSES["parado"], cab=(1.50, 0, 2.92)), giro=-16)
        vivir(S, t)
        k = tr(t, 0.35, 1.5)
        acalorado(S, t, 0.60 + 0.40 * tr(t, 1.8, 3.2), hz=3.0)
        S["mirar"] = (8, -14, 4)
        S["cola"]["altura"] = -0.05
        actuar(self.D, S)
        if self.to is None:
            self.to = U.ToallaLomo(self.D)
        self.to.poner(k, t)
        c = tr(t, 2.0, 3.6)
        self.to.calor(c)
        self.lz.data.energy = 420 * c
        se = tr(t, 1.45, 2.2)
        for m, u, s in zip(self.ma, (0.04, 0.96), (-1, 1)):
            p = self.to.esquina(u, 0.10) + A(0.6 * s, -1.2, 3.8) * se ** 1.3 * 2.6
            m.poner(p, (1, 0, 0), (0.55 * s, -0.55, 0.80))
        self.cc.poner(1.0)
        z = tr(t, 0, 4.6)
        self.cam((5.2 - 0.6 * z, -20.5 + 1.8 * z, 5.3), (0.55, 0, 3.75), 42, f=6)


class Aire(Patio):
    """Cuatro: ventilador sobre el pelo mojado. El aire corre, las orejas vuelan y la luz pasa de ámbar a azul acero."""
    seg = 6.4

    def armar(self):
        super().armar()
        self.mojar()
        self.cc = U.Charco((0.1, -0.5, 0), 4.4, 2.3)
        self.asp = U.ventilador_pie((6.5, 0.9, 0), 190, 1.75, 3.1)
        ca = [(1.6, 6.4, -1.2, 6.5, 0.0), (1.2, 5.2, -2.0, 5.0, 0.35), (1.6, 4.4, -2.1, 3.3, 0.70), (1.9, 6.0, 1.9, 6.1, 0.55), (1.4, 5.7, -1.9, 6.0, 0.95), (1.4, 4.0, -2.0, 2.2, 1.15)]
        self.ci = U.Cintas(5.8, -6.2, ca, r=0.085)
        self.am = e.luz_area((-7, -11, 9), (0, 0, 3), 7, 3800, (1.0, 0.55, 0.20), visible=False)
        self.az = e.luz_area((8, -11, 9), (0, 0, 3), 8, 100, (0.40, 0.72, 1.0), visible=False)
        for l in (self.am, self.az):
            l.visible_glossy = False

    def toma(self, t):
        S = neutro(C.con(C.POSES["parado"], cab=(1.50, 0, 2.96)), giro=-14)
        vivir(S, t)
        k = tr(t, 0.3, 1.1)
        fr = tr(t, 1.6, 4.4)
        acalorado(S, t, 0.75 * (1 - fr), hz=3.0)
        if fr > 0:
            b = {n: v for n, v in S["boca"].items()}
            R = aliviado(neutro("parado"), t, 1.0)
            for n in b:
                S["boca"][n] = b[n] * (1 - fr) + R["boca"][n] * fr
            S["ojos"].update(abre=0.62 + 0.0 * fr, contento=0.55 * fr)
        S["vuelo"] = [-(0.50 + 0.16 * np.sin(PI2 * 2.3 * t) + 0.08 * np.sin(PI2 * 5.1 * t)) * k, 0.12 * np.sin(PI2 * 3.1 * t) * k]
        S["cab"][0] -= 5 * fr
        S["cola"]["altura"] = 0.05 + 0.15 * fr
        S["cola"]["barrido"] = 0.35 * fr * np.sin(PI2 * 0.9 * t)
        actuar(self.D, S)
        self.asp.rotation_euler = (PI2 * 2.6 * max(0, t - 0.15) * 0.97, 0, 0)
        self.ci.poner(t, k)
        self.am.data.energy, self.az.data.energy = 3800 * (1 - fr), 200 + 3800 * fr
        self.sol.data.energy = 8.5 - 5.5 * fr
        self.sol.data.color = tuple(lerp((1.0, 0.84, 0.58), (0.80, 0.90, 1.0), fr))
        self.cc.poner(1.0 - 0.12 * fr)
        z = tr(t, 0, 5.8)
        self.cam((2.6 + 2.6 * z, -24.5 + 1.8 * z, 4.9), (1.9 - 0.2 * z, 0, 3.9), 40, f=7)


class Llama(Patio):
    """Cinco: llamada a la clínica mientras el ventilador sigue andando."""
    seg = 3.9

    def armar(self):
        super().armar()
        self.mojar()
        self.asp = U.ventilador_pie((-6.4, 5.4, 0), -25, 1.75, 3.1)
        self.tel = U.Telefono("llama", 1.75, lado=1)
        e.luz_area((8, -11, 9), (0, 0, 3), 8, 2200, (0.55, 0.80, 1.0), visible=False).visible_glossy = False
        self.sol.data.energy = 3.0

    def toma(self, t):
        S = neutro("sentado", pos=(-2.7, 1.0, 0), giro=-50)
        vivir(S, t)
        aliviado(S, t)
        S["vuelo"] = [-0.35 - 0.12 * np.sin(PI2 * 2.3 * t), 0.08 * np.sin(PI2 * 3.1 * t)]
        S["mirar"] = (2, -14, 5)
        actuar(self.D, S)
        self.asp.rotation_euler = (PI2 * 2.5 * t, 0, 0)
        x, z = 0.50 + 0.03 * np.sin(PI2 * 0.3 * t), 4.55 + 0.04 * np.sin(PI2 * 0.4 * t) - 1.6 * (1 - tr(t, 0, 0.5))
        self.tel.poner((x, -9.0, z), -12, 7)
        self.tel.cuadro(t)
        k = tr(t, 0, 4.4)
        self.cam((0.75 - 0.3 * k, -16.2 + 0.4 * k, 5.3), (0.05, -9.0, 4.95), 47, foco=(x, -9.1, z), f=2.8)


# ---------- consultorio ----------
class Camilla(TomaPerro):
    """A la clínica aunque parezca recuperado: echado sobre la manta, con la mano de la veterinaria en el lomo."""
    seg, fps = 7.6, 15

    def armar(self):
        self.z = U.manta_camilla((0, 0.2, P.consultorio_perro(mesa=True))) - 0.10
        self.perro()
        self.mano = K.Mano(manga=MANGA_VET, largo=13.0)

    def toma(self, t):
        S = neutro(ECHADO, pos=(-0.4, 0.3, self.z), giro=-28)
        vivir(S, t)
        aliviado(S, t, 0.55)
        Q.cola_amistosa(S, t, 0.25, altura=-0.02, hz=1.0, cadera=0.0)
        S["cab"][1] += 6 * tr(t, 2.5, 3.5)
        S["mirar"] = (8, -15, self.z + 4)
        actuar(self.D, S)
        p = piel(self.D, 0.10 - 0.34 * (0.5 - 0.5 * np.cos(PI2 * 0.28 * t)), 2.5, 0)
        self.mano.poner(tuple(p + A(0.1, -0.2, 0.22)), -52, 30, 0)
        an = np.radians(-82 + 20 * tr(t, 0, 7.6))
        self.cam((22 * np.cos(an) + 0.5, 22 * np.sin(an), self.z + 5.2), (0.45, 0, self.z + 1.9), 52, f=6)


class CamillaCara(Camilla):
    """Acercamiento cálido: mira a cámara, tranquilo."""
    seg, fps = 4.8, 15

    def armar(self):
        super().armar()
        e.luz_area((7, -12, self.z + 7), (1.5, -1, self.z + 3), 5, 1900, P.CALIDA, visible=False).visible_glossy = False

    def toma(self, t):
        S = neutro(ECHADO, pos=(-0.4, 0.3, self.z), giro=-50)
        vivir(S, t)
        Q.contento(S, 0.5)
        S["boca"].update(abre=0.0)
        Q.ladear(S, 0.55 * tr(t, 1.2, 1.8))
        k = tr(t, 0, 4.4)
        pc = lerp((7.6, -15.5, self.z + 5.0), (6.0, -11.5, self.z + 4.6), k)
        S["mirar"] = tuple(pc)
        actuar(self.D, S)
        self.mano.r.location = (0, 60, 0)
        c = self.D.en_cabeza((0.45, 0, 0.0))
        self.cam(pc, c + A(-0.3, 0, -0.35), 58, f=3.6)


# ---------- cierre ----------
class Cierre(TomaPerro):
    """Plaza a la tardecita: toma agua fresca de un cuenco plegable, levanta la cabeza y mira a cámara."""
    seg = 5.0

    def armar(self):
        self.pasto = P.parque(90000, hora="tarde")
        self.perro()
        e.luz_area((3, -16, 9), (1.5, 0, 3), 8, 1700, P.CALIDA, visible=False).visible_glossy = False
        U.cuenco_plegable((3.9, -1.9, 0.10), 1.15, P.AMBAR)
        U.botella((5.55, -3.0, 0.05), P.TURQUESA, 1.25)

    def toma(self, t):
        X.viento_pasto(self.pasto, t, 0.05)
        k = tr(t, 2.3, 3.1)
        come = C.con(C.POSES["come"], cab=(1.60, 0, 1.12))
        S = neutro(C.mezclar(come, C.POSES["parado"], k), giro=-26)
        vivir(S, t)
        if k < 0.5:
            Q.beber(S, t, 1 - tr(t, 2.0, 2.4))
            S["ojos"]["abre"] = 0.6
        else:
            Q.contento(S, 0.9 * tr(t, 2.8, 3.3))
            Q.jadear(S, t, 0.8 * tr(t, 3.0, 3.6), hz=2.2)
        S["mirar"] = (8.5, -17, 5)
        S["cab"][1] -= 30 * k
        Q.cola_amistosa(S, t, 0.35 + 0.5 * k, altura=0.30, hz=1.7, cadera=0.5)
        actuar(self.D, S)
        z = tr(t, 1.8, 5.2)
        self.cam((8.6 - 0.6 * z, -20.5 + 1.5 * z, 4.3 + 0.3 * z), (1.5, -0.4, 2.7 + 0.5 * z), 43, f=5)


class Portada(Gancho):
    """Portada: cara jadeando a pleno sol contra una pared lisa, con lugar arriba para el título. Se exporta un solo cuadro."""
    seg = 0.2

    def armar(self):
        super().armar()
        P.pared_lisa()
        e.luz_area((8, -13, 9), (2.5, -1, 5), 5, 1700, P.CALIDA, visible=False)
        e.luz_area((-7, 8, 10), (0, 0, 6), 4, 3200, (1.0, 0.62, 0.30), visible=False)

    def cuadro(self, i):
        t = 1.13
        S = neutro(CANSADO, giro=-46)
        acalorado(S, t)
        S["boca"].update(abre=0.66, lengua=0.95)
        S["ojos"]["abre"] = 0.66
        S["mirar"] = (6.5, -14, 4.6)
        actuar(self.D, S)
        self.baba.poner(0.8, t)
        self.correa.poner(collar(self.D), (-5.6, 3.0, 11.0), 1.12)
        c = self.D.en_cabeza((0.6, 0, -0.2))
        self.cam((6.2, -13.0, 4.7), c + A(-0.2, 0, 0.75), 56, f=5)


TOMAS = dict(gancho=Gancho, celular=Celular, paseo=Paseo, cara_calor=CaraCalor, tambalea=Tambalea, regla=Regla, frena=Frena, sombra=Sombra, agua=Agua, toalla=Toalla,
             aire=Aire, llama=Llama, camilla=Camilla, camilla_cara=CamillaCara, cierre=Cierre, portada=Portada)
