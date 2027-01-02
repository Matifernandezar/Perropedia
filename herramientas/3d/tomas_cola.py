"""Episodio «Mueve la cola, pero no quiere que lo toques». Todas a 30 cuadros reales (la cola que vibra no admite cuadros inventados), salvo `cerebro`.

  python rodaje.py tomas_cola <carpeta> <toma> --escala 90 --spp 6 --dens 0.7 --hilos 2
Derecha e izquierda son las del perro: en las tomas del lado va de espaldas (giro 90) y coinciden con las de la pantalla."""
import numpy as np
import estudio as e, escenarios_perro as P, escenarios3d as X, caninos as C, acciones_perro as Q, cosas3d as K
from acciones_perro import tr, neutro, actuar, vivir
from gato3d import A
from tomas_perro import TomaPerro, DENS

PI2 = 2 * np.pi
MANGA_EXTRANA, MANGA_TUTOR = (0.30, 0.32, 0.34), P.AMBAR


def lerp(a, b, k):
    return A(*a) + (A(*b) - A(*a)) * k


def tieso(S, t, k=1.0):
    """Cuerpo duro: cola alta que vibra, peso adelante, boca cerrada, orejas al frente y mirada fija."""
    Q.cola_alerta(S, t, 0.55 + 0.45 * k, hz=3.6)
    S["cola"]["barrido"] = (0.12 + 0.05 * k) * np.sin(PI2 * 3.6 * t)
    S["orejas"] += 0.9 * k
    S["boca"]["comisura"] = 0.15 - 0.75 * k
    S["ojos"].update(abre=0.84 + 0.06 * k, dureza=0.85 * k)
    S["cara"]["ceja"] = 0.45 - 0.80 * k
    S["dcab"] = S["dcab"] + A(0.02, 0, -0.04) * k
    return S


# ---------- vereda: la mano y el perro tieso ----------
class Vereda(TomaPerro):
    mano = True

    def armar(self):
        P.vereda()
        self.perro()
        if self.mano:
            self.m = K.Mano(manga=MANGA_EXTRANA)


class Gancho(Vereda):
    """Una mano entra hacia un perro quieto que mueve la cola cortito; con «no quiere» (1,85 s) el perro se clava y la mano frena."""
    seg = 3.7

    def toma(self, t):
        k = tr(t, 1.55, 1.85)
        S = neutro(C.mezclar(C.POSES["parado"], C.POSES["alerta"], 0.55 + 0.45 * k), giro=-24)
        vivir(S, t, calma=1 - 0.8 * k)
        tieso(S, t, 0.25 + 0.75 * k)
        S["cab"][1] += 21 * k  # corre la cara
        S["ojos"]["blanco"] = -0.8 * k
        S["orejas"] -= 0.9 * k
        S["dcab"] = S["dcab"] + A(-0.16, 0.05, 0.03) * k
        actuar(self.D, S)
        u = 1 - (1 - min(1, t / 1.75)) ** 1.6
        a, b = (7.0, -3.2, 6.2), (5.45, -2.8, 5.65)
        p = lerp(a, b, u) + A(0.35, -0.08, 0.10) * tr(t, 1.80, 2.05) + A(0, 0, 0.05) * np.sin(PI2 * 0.9 * t)
        self.m.poner(tuple(p), 158, 6 - 10 * tr(t, 1.8, 2.1), 0)
        z = 1.35 * tr(t, 0, 1.85)  # acercamiento que frena en seco
        self.cam((4.6 - 0.2 * z, -21.5 + 1.7 * z, 3.7 + 0.35 * z), (1.95 + 0.25 * z, 0, 4.15 + 0.25 * z), 34.5, f=5)


class ColaDetalle(Vereda):
    """La cola de cerca: alta, dura, vibración corta. La cámara sube de la base a la punta."""
    seg, mano = 2.6, False

    def armar(self):
        super().armar()
        e.luz_area((-7, 9, 9), (-2, 0, 6), 4, 2600, P.FRIA, visible=False)

    def toma(self, t):
        S = neutro("alerta", giro=-30)
        vivir(S, t, calma=0.3)
        tieso(S, t)
        actuar(self.D, S)
        k = tr(t, 0.0, 1.3)
        self.cam((-4.2, -19.5, 6.6), (-1.75 - 0.15 * k, 0.6, 5.2 + 0.9 * k), 88, foco=(-2.1, 1.0, 6.0), f=5)


class Tieso(Vereda):
    """Medio cuerpo, tres cuartos: orejas, boca y cuerpo duros. Sirve para «eso es tensión» y para marcar cada señal."""
    seg = 3.2

    def toma(self, t):
        S = neutro("alerta", giro=-40)
        vivir(S, t, calma=0.25)
        tieso(S, t)
        S["mirar"] = (12, -13, 6)
        actuar(self.D, S)
        self.m.poner((5.15 + 0.04 * np.sin(PI2 * 0.8 * t), -4.6, 5.0), 146, 4)
        self.cam((6.6 - 0.25 * t, -20, 5.6), (1.15, -0.6, 4.55), 45, f=4.5)


class Retira(Vereda):
    """La mano baja y se va; el perro afloja, baja la cola y da un paso atrás. La cámara retrocede."""
    seg = 3.9

    def toma(self, t):
        k = tr(t, 1.5, 2.7)
        d = 1.15 * tr(t, 1.6, 2.8)
        S = neutro("alerta", giro=-24)
        p = C.mezclar(C.POSES["alerta"], C.POSES["parado"], k)
        r = np.radians(-24)
        S["pose"] = C.con(p)
        for g_, n, f in (("pies", "I", 0.0), ("manos", "I", 0.22), ("pies", "D", 0.42), ("manos", "D", 0.62)):  # un paso atrás, de a una pata
            q = tr(t, 1.6 + f, 1.6 + f + 0.5)
            S["pose"][g_][n] = S["pose"][g_][n] + A(d / self.D.F["tamano"] - 1.15 / self.D.F["tamano"] * q, 0, 0.13 * np.sin(np.pi * q))
        S["pos"] = A(-d * np.cos(r), -d * np.sin(r), 0)
        vivir(S, t, calma=0.3 + 0.7 * k)
        tieso(S, t, 1 - k)
        am = Q.cola_amistosa(neutro("parado"), t, 0.35 * tr(t, 2.5, 3.2), altura=0.30, hz=1.5, cadera=0.4)
        S["cola"].update(altura=1.0 - 0.72 * k, barrido=S["cola"]["barrido"] * (1 - k) + am["cola"]["barrido"], onda=am["cola"]["onda"])
        S["boca"]["comisura"] = -0.6 + 0.95 * k
        S["orejas"] += -0.35 * k
        actuar(self.D, S)
        u = tr(t, 0.6, 1.9)
        m = lerp((6.1, -2.95, 5.8), (10.6, -5.4, 2.6), u)
        self.m.poner(tuple(m), 158, 2 + 26 * tr(t, 0.4, 1.2))
        z = tr(t, 0.4, 3.5)
        self.cam((4.4 + 0.3 * z, -19.5 - 1.6 * z, 4.0), (2.1 - 1.5 * z, 0, 4.4 - 0.3 * z), 35.5, f=5)


class Portada(Vereda):
    """Portada del episodio: duro, de reojo, con la cola bien visible y la mano que llega. Cada cuadro es un encuadre (se exporta uno solo)."""
    seg = 0.2
    X0 = 0.7  # corrido por la vereda: lejos del árbol
    ENCUADRES = (dict(mano=(3.85, -4.5, 4.9), gm=150, cam=(4.75, -15.6, 4.4), ve=(1.08, -0.4, 7.35), lente=44),
                 dict(mano=(3.95, -4.3, 4.95), gm=152, cam=(5.0, -16.2, 4.9), ve=(1.38, -0.4, 6.15), lente=44))

    def armar(self):
        super().armar()
        x = self.X0
        pared = X.mat_ruido("revoque_portada", (0.022, 0.135, 0.160), (0.034, 0.185, 0.210), 0.8, 0.92, 0.3)  # petróleo: el dorado del perro resalta
        for o in e.bpy.data.objects:
            if o.type != "MESH":
                continue
            m = [s.material.name for s in o.material_slots if s.material]
            y = float(np.mean([(o.matrix_world @ e.Vector(c)).y for c in o.bound_box]))
            if any(n.startswith("revoque") for n in m):
                for s in o.material_slots:
                    s.material = pared
            elif 13 < y < 17.6 and not any(n.startswith("zocalo") for n in m):
                o.hide_render = True  # puerta, ventana y macetas: pared lisa detrás del título y de la cola
        e.luz_area((x + 7.5, -13, 10), (x + 1.5, -1, 5), 5, 1500, P.CALIDA, visible=False)
        e.luz_area((x - 7, 8, 10), (x - 1, 0, 6), 4, 3200, P.FRIA, visible=False)

    def cuadro(self, i):
        q, d = self.ENCUADRES[i % len(self.ENCUADRES)], A(self.X0, 0, 0)
        S = neutro("alerta", pos=tuple(d), giro=-40)
        tieso(S, 0.07)
        S["cola"]["barrido"] = 0.10
        S["cab"][1] -= 22
        S["ojos"].update(abre=1.0, blanco=0.9)
        S["orejas"] = 0.25
        S["mirar"] = tuple(d + A(9.0, -5.0, 4.6))
        actuar(self.D, S)
        self.m.poner(tuple(d + A(*q["mano"])), q["gm"], 2)
        self.cam(tuple(d + A(*q["cam"])), tuple(d + A(*q["ve"])), q["lente"], f=3.2)


# ---------- living: el saludo ----------
class Saludo(TomaPerro):
    """Recibe a su humano: mano en el pecho, cola suelta, boca abierta."""
    seg = 3.0

    def armar(self):
        P.living_dia()
        self.perro()
        self.h = P.Piernas((6.2, 2.5, 0), 200)
        self.m = K.Mano(manga=MANGA_TUTOR, largo=6.0)

    def toma(self, t):
        S = neutro("parado", pos=(-0.9, 0, 0), giro=-12)
        vivir(S, t)
        Q.cola_amistosa(S, t, 1.0, cadera=1.6)
        Q.jadear(S, t, 0.5)
        Q.contento(S, 1.0)
        S["cab"][0] -= 5
        S["cab"][1] -= 26
        S["mirar"] = (5.5, -9, 9)
        actuar(self.D, S)
        w = np.sin(PI2 * 1.5 * t)
        q = self.D.mundo(A(0.32, 0.10, 2.50))
        self.m.poner(tuple(q + A(0.32 * w, 0, 0.05 - 0.03 * w)), 199, 36 - 2 * w)
        self.cam((2.6 - 0.35 * t, -22, 4.8), (1.0, 0, 4.2), 32.5, f=5)


class CuerpoEntero(TomaPerro):
    """Tres cuartos de atrás: el barrido llega a la cadera y mueve todo el cuerpo."""
    seg = 2.4

    def armar(self):
        P.living_dia()
        self.perro()
        self.h = P.Piernas((4.9, 5.4, 0), 232)

    def toma(self, t):
        S = neutro("parado", pos=(0, 0, 0), giro=52)
        vivir(S, t)
        Q.cola_amistosa(S, t, 1.12, cadera=2.6)
        S["cab"][1] += 7 * np.sin(PI2 * 1.9 * t + 2.2)
        Q.jadear(S, t, 0.6)
        Q.contento(S, 1.0)
        S["cab"][0] -= 8
        actuar(self.D, S)
        self.cam((-3.6 + 0.3 * t, -21, 6.0), (0.05, 0.5, 4.0), 43, foco=self.D.mundo(A(-1.1, 0, 2.2)), f=5.5)


class Lado(TomaPerro):
    """De espaldas en el living. La cámara gira hasta quedar justo atrás (2,6 s) y se queda: sirve para el loop abierto y para el cierre."""
    seg = 7.6

    def armar(self):
        P.living_dia()
        self.perro()

    def toma(self, t):
        S = neutro("parado", giro=90)
        vivir(S, t)
        Q.cola_amistosa(S, t, 0.78, altura=0.36, hz=1.25, cadera=0.9)
        actuar(self.D, S)
        a = np.radians(-90 - 34 * (1 - tr(t, 0.2, 2.5)))
        self.cam((19.5 * np.cos(a), 19.5 * np.sin(a), 2.7), (0, 0.4, 3.75), 46, foco=(0, -2.6, 4.2), f=5)


class Llega(TomaPerro):
    """Visto desde la puerta: levanta las orejas, reconoce y viene al trote."""
    seg = 2.6

    def armar(self):
        P.living_dia()
        e.luz_area((-3, -17, 8), (0, 0, 3), 7, 2600, (1.0, 0.72, 0.42), visible=False)
        self.perro()

    def toma(self, t):
        k = tr(t, 1.25, 1.75)  # frena frente a la cámara
        S = neutro("parado", giro=-104)
        v, r = C.avance("trote", self.D.F["tamano"]) / 0.52 * 0.80, np.radians(-104)
        d = v * (min(t, 1.25) + 0.25 * (1 - (1 - min(1, max(0, t - 1.25) / 0.5)) ** 2))
        S["pose"] = C.pose_marcha(d / C.avance("trote", self.D.F["tamano"]), "trote", 1 - k, C.con(C.POSES["parado"]))
        S["pos"] = A(2.3 + d * np.cos(r), 8.2 + d * np.sin(r), 0)
        vivir(S, t, calma=k)
        S["cola"].update(altura=0.42, barrido=0.85 * np.sin(PI2 * 1.9 * t), onda=0.6 * np.sin(PI2 * 1.9 * t - 1.2))
        Q.jadear(S, t, 0.8)
        Q.contento(S, 1.0)
        S["pose"]["giro_eje"] += 2.4 * k * np.sin(PI2 * 1.9 * t + 0.4)
        S["mirar"] = (0.6, -30, 7)
        actuar(self.D, S)
        self.cam((0.6, -22, 4.2), (0.75, 0, 3.75), 45, f=5)


# ---------- el experimento ----------
class Bari(TomaPerro):
    """El recinto desde arriba, con la cámara que filma la cola."""
    seg = 2.7

    def armar(self):
        P.recinto_prueba()
        self.perro()
        P.camara_filmacion((-1.7, -4.2, 13.6), (0, -1.2, 3), 1.25)
        br = e.mat("brazo_c", (0.10, 0.11, 0.13), 0.4, Metallic=0.6)
        X.tubo([(-1.7, -4.2, 14.4), (-1.7, -4.2, 16.2), (-9.4, -4.2, 16.2), (-9.4, -4.2, 0)], 0.16, br, 16, "brazo")

    def toma(self, t):
        S = neutro("parado", giro=90)
        vivir(S, t)
        Q.cola_amistosa(S, t, 0.6, altura=0.30, hz=1.5, cadera=0.6)
        S["orejas"] += 0.6
        actuar(self.D, S)
        self.cam((5.2 - 0.8 * t, -22 + 0.4 * t, 24.0 - 0.6 * t), (-0.7, 1.0, 5.0), 43, foco=(0, 0, 4), f=8)


class BariVe(TomaPerro):
    """De espaldas en el recinto. `quien` aparece en la abertura y la cola se carga hacia un lado en `gira`."""
    seg, quien, lado, luz, gira = 4.3, "humano", 1, P.CALIDA, 2.2  # `gira` = segundo en que la cola se carga

    def armar(self):
        y = P.recinto_prueba()
        self.perro()
        e.luz_area((-6 * self.lado, 20, 13), (0, 12, 5), 6, 2600, self.luz, visible=False)
        if self.quien == "humano":
            self.h = P.Piernas((0.4, y + 3.6, 0), -90)
            self.m, self.m2 = K.Mano(manga=MANGA_TUTOR), K.Mano(manga=MANGA_TUTOR)
        else:
            self.O = C.Perro(C.FAMILIA["grande"], dens=DENS)

    def toma(self, t):
        en, k = tr(t, 0.1, 0.9), tr(t, self.gira, self.gira + 0.7)
        S = neutro(C.mezclar(C.POSES["parado"], C.POSES["alerta"], 0.0 if self.quien == "humano" else 0.75 * en), giro=90)
        vivir(S, t)
        hz, amp = (1.9, 0.62) if self.quien == "humano" else (1.5, 0.42)
        w = PI2 * hz * t
        S["cola"].update(altura=0.34 if self.quien == "humano" else 0.46, barrido=0.62 * self.lado * k + (0.75 * (1 - k) + amp * k) * np.sin(w) * (0.5 + 0.5 * en), onda=0.45 * np.sin(w - 1.2) + 0.25 * self.lado * k)
        S["pose"]["giro_eje"] += 2.2 * np.sin(w + 0.4)
        if self.quien == "humano":
            S["orejas"] -= 0.2
            x = 5.5 * (1 - en)
            self.h.poner((0.4 + x, 13.4, 0), -90)
            self.m.poner((-1.9 + x + 0.18 * np.sin(PI2 * 1.6 * t), 11.7, 6.9), -90, 40)
            self.m2.poner((3.15 + x, 13.0, 6.6), -84, 80, 80)
        else:
            S["orejas"] += 0.7
            Z = neutro("alerta", pos=(1.9 - 7.5 * (1 - en), 13.6, 0), giro=-96)
            Z["giro"] = -96 + 94 * (1 - en)
            Z["pose"] = C.pose_marcha(7.5 * en / C.avance("paso", self.O.F["tamano"]), "paso", 1 - tr(t, 0.75, 0.95), C.con(C.POSES["alerta"]))
            vivir(Z, t, 2, calma=0.2)
            tieso(Z, t)
            Z["mirar"] = (0, 0, 6)
            actuar(self.O, Z)
        actuar(self.D, S)
        self.cam((0, -21.5, 10.6 - 0.1 * t), (0, 1.6, 4.55), 47, foco=(0, -2.2, 4.6), f=8)


class BariHumano(BariVe):
    pass


class BariPerro(BariVe):
    quien, lado, luz, gira = "perro", -1, P.FRIA, 2.6


# ---------- maqueta ----------
class Cerebro(TomaPerro):
    """Cerebro de resina en dos mitades que mueve la cola con cordones cruzados. A los 3,2 s tira la mitad ámbar y la cola va a la derecha."""
    fps, seg = 15, 5.6

    def armar(self):
        P.estudio("crema")
        z = P.pedestal((0, 0, 0), 3.4, 0.8)
        self.q = P_MAQ((0, 0, z))
        self.D = C.Perro(C.MESTIZO, dens=DENS * 0.7)

    def toma(self, t):
        k = 0.30 * np.sin(PI2 * 0.7 * t) * (1 - tr(t, 2.7, 3.1)) + tr(t, 3.05, 3.45) * (0.80 + 0.20 * np.cos(PI2 * 1.1 * (t - 3.45)))
        self.q.tirar(k)
        S = neutro("sentado", pos=(4.35, 8.0, 0), giro=-122)
        vivir(S, t, 1)
        S["mirar"] = (0, 0, 6)
        Q.ladear(S, 0.7 * tr(t, 3.3, 3.8), -1)
        actuar(self.D, S)
        a = np.radians(-96 + 1.9 * t)
        e.camara((27 * np.cos(a), 27 * np.sin(a), 7.0), (0.35, 0, 4.3), 66, (0, -1.6, 5.4), 0.55)


def P_MAQ(pos):
    import maquetas_perro as M
    return M.MaquetaCerebro(pos, 1.0)


# ---------- otros perros lo notan ----------
class PantallaPerro(TomaPerro):
    """Un perro gris, de espaldas, mira en una pantalla la silueta de otro cuya cola se carga a SU izquierda."""
    seg, raza = 6.5, "gris"

    def armar(self):
        P.estudio("acero", k=0.55)
        self.p = P.Pantalla((1.7, 10.5, 0), 9.6, 10.8, 1.5, ficha={**C.FAMILIA["grande"], "tamano": 2.45}, dens=0.10)
        self.perro()
        e.luz_area((0.9, 10.0, 7), (0, 0, 4), 9, 1700, (0.45, 0.78, 1.0), visible=False)

    def toma(self, t):
        Z = neutro("alerta", pos=self.p.pos, giro=90)
        vivir(Z, t, 3)
        w = PI2 * 1.6 * t
        k = tr(t, 4.3, 5.0)
        Z["cola"].update(altura=0.30, barrido=-0.85 * k + (0.7 - 0.35 * k) * np.sin(w), onda=0.45 * np.sin(w - 1.2) - 0.25 * k)
        Z["pose"]["giro_eje"] += 2.0 * np.sin(w + 0.4)
        actuar(self.p.D, Z)
        S = neutro("sentado", pos=(-3.1, -0.9, 0), giro=60)
        vivir(S, t)
        S["orejas"] += 0.8 * tr(t, 0.2, 0.6) - 1.3 * tr(t, 5.4, 6.0)
        S["cola"].update(altura=0.10, barrido=0.15)
        S["mirar"] = (1.2, 12, 7.5)
        actuar(self.D, S)
        self.cam((-1.2 + 0.12 * t, -21 + 0.35 * t, 6.4), (0.5, 3, 5.3), 46, foco=(1.7, 11, 6), f=9)


class Ansioso(TomaPerro):
    """Primer plano del perro gris con la luz de la pantalla: se relame, baja las orejas y corre la cabeza."""
    seg, raza = 3.8, "gris"

    def armar(self):
        P.estudio("acero", k=0.42)
        self.perro()
        self.l = e.luz_area((11, -7, 7.5), (1.2, -1.0, 5.4), 7, 2300, (0.42, 0.78, 1.0), visible=False)
        e.luz_area((-8, 7, 9), (0, 0, 5), 4, 2600, P.CALIDA, visible=False)

    def toma(self, t):
        k = tr(t, 0.3, 1.0)
        S = neutro("sentado", giro=-46)
        vivir(S, t)
        S["orejas"] += 0.5 - 1.45 * k
        S["ojos"].update(pena=0.7 * k, abre=S["ojos"]["abre"] + 0.12 * k)
        S["cara"]["ceja"] += 0.45 * k
        for a in (0.75, 2.55):
            if a < t < a + 0.8:
                Q.lamerse(S, (t - a) / 0.8)
        S["cab"][1] += 24 * tr(t, 1.7, 2.3) * (1 - 0.35 * tr(t, 3.2, 3.8))
        S["ojos"]["blanco"] = -0.75 * tr(t, 1.8, 2.3)
        S["pose"]["respira"] += 0.03 * k * np.sin(PI2 * (1.0 + 0.7 * k) * t)
        actuar(self.D, S)
        self.l.data.energy = 2300 * (1 + 0.10 * np.sin(PI2 * 1.6 * t))
        self.cam((6.8, -17.5, 6.9), (1.0, -1.0, 5.4), 74, f=5)


# ---------- colas distintas ----------
class Colas(TomaPerro):
    """Tres perros sobre pedestales: cola en sable, enroscada y casi sin cola. Paneo de izquierda a derecha."""
    seg = 3.8
    XS = (-10.8, 0.0, 8.0)

    def armar(self):
        P.estudio("crema")
        self.zs = [P.pedestal((x, 0, 0), r, a) for x, r, a in zip(self.XS, (3.5, 3.1, 3.0), (0.8, 1.5, 1.5))]
        self.Ds = [C.Perro(C.FAMILIA[r], dens=DENS) for r in ("labrador", "rosca", "rabon")]
        self.D = self.Ds[1]
        e.luz_area((-14, -10, 10), (-8, 0, 4), 6, 1500, P.CALIDA, visible=False)

    def toma(self, t):
        for k, (D, x, z, gi) in enumerate(zip(self.Ds, self.XS, self.zs, (158, 152, 150))):
            S = neutro("parado", pos=(x + 0.35, 0, z), giro=gi)
            vivir(S, t, k * 1.7)
            w = PI2 * (1.7 + 0.25 * k) * t
            S["cola"].update(altura=(0.30, 0.75, 0.45)[k], barrido=(0.6, 0.25, 0.8)[k] * np.sin(w), onda=(0.5, 0.0, 0.4)[k] * np.sin(w - 1.2))
            S["pose"]["giro_eje"] += (2.0, 1.4, 3.2)[k] * np.sin(w + 0.4)
            S["cab"][1] -= 34
            Q.contento(S, 0.5)
            actuar(D, S)
        x = -10.0 + 10.1 * tr(t, 0.50, 1.35) + 7.6 * tr(t, 2.0, 2.7)
        self.cam((x + 2.4, -20, 6.2), (x + 1.1, 0, 4.7), 46, foco=(x + 1.0, -0.5, 4.8), f=7)


TOMAS = dict(portada=Portada, gancho=Gancho, detalle=ColaDetalle, tieso=Tieso, retira=Retira, saludo=Saludo, cuerpo=CuerpoEntero, lado=Lado, llega=Llega, bari=Bari,
             bhumano=BariHumano, bperro=BariPerro, cerebro=Cerebro, pantalla=PantallaPerro, ansioso=Ansioso, colas=Colas)
