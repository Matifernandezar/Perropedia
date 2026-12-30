"""Biblioteca de tomas del perro: gestos y escenarios listos para reusar en cualquier episodio.

  python rodaje.py tomas_perro <carpeta> <toma> --escala 90 --spp 6 --dens 0.6 --hilos 2
  bash montar.sh <carpeta> <recursos> <toma> 1        (30 cuadros por segundo reales: sin «fantasmas» en colas y patas)
  Lentas (`fps = 15`): montar con k = 2.

Cada toma: `n` cuadros a `fps`; `t` = segundos. Para otra raza: PERRO=labrador python rodaje.py …"""
import os
import numpy as np
import estudio as e, escenarios_perro as P, escenarios3d as X, caninos as C, acciones_perro as Q
from acciones_perro import tr, neutro, actuar, vivir
from gato3d import A
from rodaje import Toma

DENS = float(os.environ.get("DENS", 0.6))


class TomaPerro(Toma):
    fps = 30
    seg = 3.0
    raza = "mestizo"
    rebotes = 3

    @property
    def n(self):
        return int(round(self.seg * self.fps))

    def perro(self, **k):
        self.D = C.Perro(C.FAMILIA[os.environ.get("PERRO", self.raza)], dens=DENS, **k)
        return self.D

    def cuadro(self, i):
        self.toma(i / self.fps)

    def cam(self, pos, hacia, lente=58, foco=None, f=4.0):
        e.camara(tuple(pos), tuple(hacia), lente, tuple(foco if foco is not None else self.D.en_cabeza((0.7, 0, 0.1))), f * 0.1)


# ---------- parque ----------
class ParqueTrota(TomaPerro):
    """Trota por la plaza con la cola en alto; la cámara va al lado. Dos ciclos de trote (el fondo avanza)."""
    seg = 2 * 2 * 0.52

    def armar(self):
        self.pasto = P.parque()
        self.perro()

    def toma(self, t):
        X.viento_pasto(self.pasto, t, 0.05)
        S = neutro("parado", pos=(-6, 0, 0))
        d = C.avance("trote", self.D.F["tamano"]) * t / 0.52
        Q.marcha(S, d, self.D, "trote")
        Q.jadear(S, t, 0.8)
        actuar(self.D, S)
        x = S["pos"][0]
        self.cam((x + 13.5, -18, 4.4), (x + 0.5, 0, 3.0), 50)


class ParqueJuego(TomaPerro):
    """Reverencia de juego frente a la pelota: invitación a jugar."""
    seg = 4.0

    def armar(self):
        self.pasto = P.parque()
        P.pelota((6.3, -1.4, 0.55), 0.36)
        self.perro()

    def toma(self, t):
        X.viento_pasto(self.pasto, t, 0.05)
        S = neutro("parado", pos=(-1, 0, 0), giro=-22)
        k = Q.resorte(t / 1.1) if t < 3.0 else 1 - tr(t, 3.0, 3.6)
        Q.reverencia(S, t, k)
        vivir(S, t)
        Q.contento(S, k)
        S["boca"].update(abre=0.22 * k, lengua=0.25 * k)
        S["mirar"] = (9, -14, 4)
        actuar(self.D, S)
        self.cam((11 - t * 0.3, -18.5, 3.8), (0.5, 0, 2.8), 46)


class ParqueRetrato(TomaPerro):
    """Primer plano jadeando contento, con la plaza desenfocada."""
    seg = 3.0

    def armar(self):
        P.parque(30000, hora="tarde")
        self.perro()

    def toma(self, t):
        S = neutro("sentado", giro=-52)
        Q.jadear(S, t)
        vivir(S, t)
        Q.cola_amistosa(S, t, 0.8, altura=0.2)
        S["mirar"] = (7, -14, 6)
        actuar(self.D, S)
        self.cam((6.8, -13.5, 6.8), (0.9, -1.0, 5.2), 74, f=3.0)


# ---------- vereda ----------
class VeredaPaseo(TomaPerro):
    """Paseo con correa floja, al paso; la cámara acompaña."""
    seg = 2 * 1.0

    def armar(self):
        P.vereda()
        self.perro()
        self.correa = P.Correa(P.TURQUESA)

    def toma(self, t):
        S = neutro("parado", pos=(-5, 0, 0))
        Q.marcha(S, C.avance("paso", self.D.F["tamano"]) * t / 1.0, self.D)
        vivir(S, t)
        Q.contento(S, 0.5)
        actuar(self.D, S)
        x = S["pos"][0]
        self.correa.poner(self.D.mundo(self.D.j["cab"] + A(-0.36, 0, 0.02)), (x - 4.2, 1.5, 11.5), 1.10)
        self.cam((x + 14, -17.5, 5.0), (x + 0.4, 0, 3.6), 48)


class VeredaOlfatea(TomaPerro):
    """Olfatea la vereda: el paseo también es leer olores."""
    seg = 4.0

    def armar(self):
        P.vereda()
        self.perro()

    def toma(self, t):
        S = neutro("olfatea", giro=-18)
        Q.olfatear(S, t)
        Q.cola_amistosa(S, t, 0.35, altura=0.42, hz=1.3, cadera=0.4)
        S["pose"]["respira"] += 0.02 * np.sin(6.28 * 2.8 * t)
        actuar(self.D, S)
        self.cam((14 - 0.4 * t, -17.5, 3.4), (0.7, 0, 2.6), 50, foco=self.D.trufa())


# ---------- patio ----------
class PatioSacude(TomaPerro):
    """Se sacude de la cabeza a la cola."""
    seg = 2.6

    def armar(self):
        P.patio()
        self.perro()

    def toma(self, t):
        S = neutro("parado", giro=-30)
        vivir(S, t)
        Q.sacudirse(S, (t - 0.35) / 1.75, 1.75)
        actuar(self.D, S)
        self.cam((9.5, -19, 4.8), (0.1, 0, 3.0), 52)


class PatioBebe(TomaPerro):
    """Toma agua a lengüetazos."""
    seg = 2 / 2.2 * 3

    def armar(self):
        P.patio()
        self.perro()
        P.bebedero((4.45, 0, 0), 1.25)

    def toma(self, t):
        S = neutro(C.con(C.POSES["come"], cab=(1.60, 0, 1.06)))
        Q.beber(S, t)
        S["ojos"]["abre"] = 0.6
        S["cola"].update(barrido=0.25 * np.sin(6.28 * 0.73 * t))
        actuar(self.D, S)
        self.cam((14.5, -14.5, 4.0), (1.75, 0, 2.3), 47, foco=self.D.trufa())


class PatioLadra(TomaPerro):
    """Dos ladridos (a 0,7 s y 1,15 s) y se queda atento. Va con `ladrido-cercano.wav`."""
    seg = 3.0
    golpes = (0.70, 1.15)

    def armar(self):
        P.patio()
        self.perro()

    def toma(self, t):
        S = neutro(C.mezclar(C.POSES["parado"], C.POSES["alerta"], tr(t, 0.1, 0.6)), giro=-28)
        vivir(S, t)
        Q.cola_alerta(S, t, 0.7)
        S["orejas"] += 0.8 * tr(t, 0.1, 0.5)
        Q.ladrar(S, t, self.golpes)
        S["mirar"] = (16, -12, 6)
        actuar(self.D, S)
        self.cam((11, -18, 5.2), (0.4, 0, 3.6), 54)


# ---------- living ----------
class LivingLadea(TomaPerro):
    """Sentado, mira a cámara y ladea la cabeza para un lado y para el otro."""
    seg = 4.0

    def armar(self):
        P.living_dia()
        self.perro()

    def toma(self, t):
        S = neutro("sentado", giro=-62)
        vivir(S, t)
        k = Q.resorte((t - 0.5) / 0.7) - (1 + 1.0) * Q.resorte((t - 2.1) / 0.8) * 0.5 * 2
        Q.ladear(S, k)
        S["cola"].update(barrido=0.35 * np.sin(6.28 * 0.8 * t))
        S["mirar"] = (4.5, -17, 6.4)
        actuar(self.D, S)
        self.cam((4.6, -17.5, 6.6), (0.6, -0.5, 4.1), 62)


class LivingBosteza(TomaPerro):
    """Echado en la cama, bosteza, se relame y apoya la cabeza."""
    seg = 5.4
    fps = 15

    def armar(self):
        P.living_dia(cama=True)
        self.perro()

    def toma(self, t):
        k = tr(t, 3.7, 4.9)
        S = neutro(C.mezclar(C.POSES["echado"], C.POSES["descanso"], k), pos=(0.2, 0, 0.55), giro=-38)
        vivir(S, t)
        S["ojos"]["abre"] = (0.55 - 0.45 * k) * min(1, S["ojos"]["abre"] / 0.7)
        if 0.5 < t < 2.8:
            Q.bostezar(S, (t - 0.5) / 2.3)
        if 2.8 < t < 3.6:
            Q.lamerse(S, (t - 2.8) / 0.8)
        actuar(self.D, S)
        self.cam((8.5, -17, 7.0), (0.8, -0.4, 2.5), 60)


class LivingPanza(TomaPerro):
    """Panza arriba en la alfombra, se refriega."""
    seg = 1 / 0.7 * 2

    def armar(self):
        P.living_dia()
        self.perro()

    def toma(self, t):
        S = neutro("panza", pos=(-0.5, 0, 0.18), giro=-20)
        Q.panza_arriba(S, t)
        Q.contento(S)
        S["boca"].update(abre=0.18, lengua=0.2)
        S["ojos"]["abre"] = 0.45
        actuar(self.D, S)
        self.cam((6.5, -18, 7.0), (0.9, 0, 1.7), 52)


# ---------- consultorio ----------
class ConsultorioPata(TomaPerro):
    """Sentado en el consultorio, ofrece la pata."""
    seg = 3.4

    def armar(self):
        P.consultorio_perro()
        self.perro()

    def toma(self, t):
        k = Q.resorte((t - 0.6) / 0.8)
        S = neutro(C.mezclar(C.POSES["sentado"], C.POSES["da_la_pata"], k), giro=-40)
        vivir(S, t)
        Q.contento(S, 0.6)
        Q.cola_amistosa(S, t, 0.5, altura=0.18, cadera=0.3)
        S["mirar"] = (9, -16, 6)
        actuar(self.D, S)
        self.cam((7.2, -17.5, 5.6), (0.7, -0.4, 3.6), 60)


# ---------- estudio: lenguaje corporal ----------
class Estudio(TomaPerro):
    tono = "crema"
    raiz_pose = "parado"
    giro_ = 0.0
    lente = 43
    centro = 0.3

    def armar(self):
        P.estudio(self.tono)
        self.perro()

    def gesto(self, S, t):
        pass

    def toma(self, t):
        S = neutro(self.raiz_pose, giro=self.giro_)
        vivir(S, t)
        self.gesto(S, t)
        actuar(self.D, S)
        self.camara_(t)

    def camara_(self, t):
        self.cam((4.5, -23, 5.2), (self.centro, 0, 2.9), self.lente, f=8)


class ColaAmistosa(Estudio):
    """Cola suelta a media altura, en arcos amplios."""
    tono, giro_, seg = "ambar", 128.0, 2 / 1.9 * 2
    centro = 1.0

    def gesto(self, S, t):
        Q.cola_amistosa(S, t)
        Q.contento(S)
        S["boca"].update(abre=0.2, lengua=0.25)

    def camara_(self, t):
        self.cam((3.6, -18.5, 5.0), (0.95, 0, 3.1), self.lente, foco=(1.3, -1.4, 3.4), f=8)


class ColaAlerta(Estudio):
    """Cola alta y rígida, vibración corta: atención o tensión."""
    tono, giro_, raiz_pose, seg = "acero", 0.0, "alerta", 2.4

    def gesto(self, S, t):
        Q.cola_alerta(S, t)
        S["orejas"] = 1.0
        S["boca"]["comisura"] = -0.4
        S["ojos"].update(abre=0.95, dureza=0.5)


class ColaMiedo(Estudio):
    """Cola entre las patas, cuerpo encogido, orejas atrás: miedo."""
    tono, giro_, raiz_pose, seg = "turquesa", 14.0, "encogido", 2.4

    def gesto(self, S, t):
        Q.cola_miedo(S, t)
        S["orejas"] = -1.0
        S["ojos"].update(abre=0.95, pena=1.0)
        S["cara"]["ceja"] = 0.9
        S["boca"]["comisura"] = -0.4
        S["dcab"] = A(0, 0, 0.012 * np.sin(6.28 * 8 * t))


class CaraBallena(Estudio):
    """Ojo de ballena: gira la cabeza y deja los ojos atrás."""
    tono, giro_, raiz_pose, seg = "turquesa", -60.0, "sentado", 3.0

    def gesto(self, S, t):
        k = tr(t, 0.5, 1.1)
        Q.ojo_de_ballena(S, -1, k)

    def camara_(self, t):
        self.cam((6.0, -16.5, 6.8), (0.8, -1.2, 5.3), 80, f=6)


class CaraGrunido(Estudio):
    """Hocico fruncido y mirada fija: aviso serio."""
    tono, giro_, raiz_pose, seg = "alerta", -38.0, "alerta", 2.4

    def gesto(self, S, t):
        Q.grunir(S, t, tr(t, 0.2, 0.7))
        Q.cola_alerta(S, t)
        S["mirar"] = (11, -16, 6)

    def camara_(self, t):
        self.cam((10.5, -15.5, 6.6), (1.8, -1.8, 5.8), 84, f=6)


class CaraRelame(Estudio):
    """Se relame dos veces sin comida cerca."""
    tono, giro_, raiz_pose, seg = "crema", -50.0, "sentado", 3.2

    def gesto(self, S, t):
        for a in (0.6, 1.8):
            if a < t < a + 0.8:
                Q.lamerse(S, (t - a) / 0.8)
        S["orejas"] -= 0.4

    def camara_(self, t):
        self.cam((7.8, -15.5, 6.6), (0.9, -1.2, 5.3), 80, f=6)


class Familia(TomaPerro):
    """Cinco tamaños y formas en fila: diferencias por raza, tamaño y edad."""
    fps, seg = 15, 4.0

    def armar(self):
        P.estudio("turquesa")
        self.Ds = [C.Perro(C.FAMILIA[r], dens=DENS * 0.6) for r in ("cachorro", "chico", "mestizo", "grande", "chato")]
        self.D = self.Ds[2]

    def toma(self, t):
        for k, (D, x, y, gi, po) in enumerate(zip(self.Ds, (-3.5, 0.0, -2.1, 2.2, 3.5), (-3.0, -2.2, 3.4, 5.2, -3.0), (-78, -88, -80, -98, -102), ("sentado", "sentado", "sentado", "sentado", "sentado"))):
            S = neutro(po, pos=(x, y, 0), giro=gi)
            vivir(S, t, k * 1.7)
            Q.cola_amistosa(S, t + k * 0.3, 0.5, altura=0.2, cadera=0.3)
            if k % 2 == 0:
                Q.jadear(S, t + k, 0.7)
            S["mirar"] = (0, -24, 5)
            actuar(D, S)
        self.cam((0.6 * t - 1.2, -29, 6.5), (0.0, 0, 3.6), 52, foco=(0, -1, 3), f=11)


class MaquetaHocicos(TomaPerro):
    """Hocico largo y hocico corto, cortados por la mitad, a la misma escala y sobre pedestales. Giran despacio."""
    fps, seg = 15, 4.0

    def armar(self):
        import maquetas_perro as M
        P.estudio("crema")
        self.ms = M.exhibidor([C.FAMILIA["mestizo"], C.FAMILIA["chato"]])

    def toma(self, t):
        for m in self.ms:
            m.rotation_euler.z = np.radians(-14 + 6 * t)
        e.camara((1.2 - 0.6 * t, -27, 6.4), (0.1, 0, 5.4), 62, (0, 0, 5), 1.4)


class Juguetes(TomaPerro):
    """Bodegón sobre pedestal: comedero, soga, mordillo, peluche y pelota. La cámara gira despacio; sirve de fondo o para nombrar un juguete."""
    fps, seg = 15, 4.0

    def armar(self):
        P.estudio("crema")
        z = P.pedestal((0, 0, 0), 4.6, 0.7)
        P.peluche((-1.5, 1.4, z), giro=-62, t=1.35)
        P.comedero((1.9, 0.9, z), r=1.15)
        P.soga([(-2.6, -1.7, z + 0.17), (-1.7, -2.1, z + 0.17), (-0.7, -1.8, z + 0.17), (0.2, -2.3, z + 0.17), (0.9, -2.1, z + 0.17)])
        P.mordillo((2.3, -1.7, z + 0.17), giro=24, t=1.1)
        P.pelota((0.35, -0.5, z + 0.42), r=0.42).location = (0.35, -0.5, z + 0.42)

    def toma(self, t):
        a = np.radians(-97 + 3.5 * t)
        e.camara((19 * np.cos(a), 19 * np.sin(a), 7.4), (0, 0, 1.3), 52, (0.2, -0.6, 1.2), 1.0)


class ConsultorioMesa(TomaPerro):
    """Perro chico sentado en la camilla del consultorio, tranquilo, mira a cámara."""
    fps, seg, raza = 15, 3.2, "chico"

    def armar(self):
        self.z = P.consultorio_perro(mesa=True)
        self.perro()

    def toma(self, t):
        S = neutro("sentado", pos=(0, 0, self.z), giro=-52)
        vivir(S, t)
        Q.ladear(S, 0.8 * tr(t, 1.1, 1.6) * (1 - tr(t, 2.5, 3.0)))
        S["mirar"] = (4.5, -17, self.z + 2.4)
        actuar(self.D, S)
        self.cam((4.3, -12.5, self.z + 2.4), (0.15, 0, self.z + 1.25), 50, f=5)


TOMAS = {k: v for k, v in dict(
    parque_trota=ParqueTrota, parque_juego=ParqueJuego, parque_retrato=ParqueRetrato, vereda_paseo=VeredaPaseo, vereda_olfatea=VeredaOlfatea,
    patio_sacude=PatioSacude, patio_bebe=PatioBebe, patio_ladra=PatioLadra, living_ladea=LivingLadea, living_bosteza=LivingBosteza, living_panza=LivingPanza,
    consultorio_pata=ConsultorioPata, cola_amistosa=ColaAmistosa, cola_alerta=ColaAlerta, cola_miedo=ColaMiedo, cara_ballena=CaraBallena, cara_grunido=CaraGrunido,
    cara_relame=CaraRelame, familia=Familia, maqueta_hocicos=MaquetaHocicos, juguetes=Juguetes, consultorio_mesa=ConsultorioMesa).items()}
