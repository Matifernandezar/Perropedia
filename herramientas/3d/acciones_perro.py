"""Animaciones reutilizables de los perros 3D, por capas. Todo depende de `t` (segundos) o de un avance 0..1, nunca del número de cuadro.

  S = neutro("sentado")                       # estado vacío sobre una pose
  vivir(S, t); cola_amistosa(S, t); jadear(S, t)   # capas que se suman (en cualquier orden, salvo `transicion` y `marcha`, que van primero)
  actuar(D, S)                                # lo lleva al perro

Lenguaje corporal: lo que quiere decir cada capa está al lado. No alcanza con una señal suelta: la lectura sale del cuerpo entero y del contexto."""
import numpy as np
import caninos as C
from caninos import POSES, con, mezclar, pose_marcha, avance
from gato3d import A, suave

PI2 = 2 * np.pi


def tr(t, a, b):
    """0 antes de `a`, 1 después de `b`, suave en el medio."""
    return float(suave(t, a, b))


def campana(u, sube=0.25, baja=0.75):
    """0 → 1 → 0 con meseta; `u` 0..1."""
    return tr(u, 0, sube) * (1 - tr(u, baja, 1))


def resorte(u, rebote=0.14, vueltas=1.6):
    """0 → 1 pasándose un poco (gestos con peso)."""
    if u <= 0:
        return 0.0
    return float(1 - np.exp(-6.5 * u) * (np.cos(PI2 * vueltas * u) + rebote * np.sin(PI2 * vueltas * u)))


def neutro(pose="parado", pos=(0, 0, 0), giro=0.0, **k):
    p = POSES[pose] if isinstance(pose, str) else pose
    return dict(pose=con(p), pos=A(*pos), giro=float(giro), vuelta=180.0 if pose == "panza" else 0.0, eje=1.21, cola={}, boca=dict(abre=0.0, lengua=0.0, comisura=0.15, rizo=0.0, lado=0.0),
                ojos=dict(abre=0.75, contento=0.0, pena=0.0, dureza=0.0, blanco=0.0), orejas=0.0, asim=0.0, vuelo=[0.0, 0.0], cara=dict(ceja=0.45, arruga=0.0, labio=0.0, cachete=0.0),
                cab=[0.0, 0.0, 0.0], dcab=A(0, 0, 0), mirar=None, pupila=None, torsion=None, **k)


def actuar(D, S):
    p = con(S["pose"])
    p["cabeceo"] += S["cab"][0]
    p["giro"] += S["cab"][1]
    p["ladeo"] += S["cab"][2]
    p["cab"] = p["cab"] + S["dcab"]
    D.poner(S["pos"], S["giro"], S["vuelta"], eje_z=S["eje"])
    D.postura(p, S["cola"], torsion=S["torsion"])
    D.cara(comisura=S["boca"]["comisura"], **S["cara"])
    D.boca(**{k: v for k, v in S["boca"].items() if k != "comisura"})
    D.orejas(np.clip(S["orejas"], -1, 1), tuple(S["vuelo"]), S["asim"])
    if S["mirar"] is not None:
        D.mirar_a(S["mirar"])
    if S["pupila"] is not None:
        D.pupila(S["pupila"])
    D.ojos(**S["ojos"])
    return S


# ---------- vida ----------
def vivir(S, t, semilla=0, calma=1.0):
    """Respira, parpadea y no se queda nunca del todo quieto."""
    S["pose"]["respira"] += 0.020 * np.sin(PI2 * 0.42 * t + semilla)
    S["cab"][0] += 0.9 * np.sin(PI2 * 0.23 * t + semilla) * calma
    S["cab"][2] += 0.8 * np.sin(PI2 * 0.17 * t + 2 + semilla) * calma
    T = 2.7 + 0.5 * np.sin(semilla + 1.3)
    u = ((t + 1.1 + 0.77 * semilla) % T) / 0.30
    if u < 1:
        S["ojos"]["abre"] *= 1 - 0.97 * np.sin(np.pi * u) ** 0.7
    if ((t + 0.4) % 4.3) < 0.35:  # tironcito de una oreja
        S["asim"] += 0.30 * np.sin(np.pi * ((t + 0.4) % 4.3) / 0.35)
    return S


# ---------- cola ----------
def cola_amistosa(S, t, k=1.0, altura=0.30, hz=1.9, cadera=1.0):
    """Suelta, a media altura, en arcos amplios y con la cadera acompañando: suele ser saludo o buen ánimo."""
    w = PI2 * hz * t
    S["cola"].update(altura=altura, barrido=0.95 * k * np.sin(w), onda=0.80 * k * np.sin(w - 1.2))
    S["pose"]["giro_eje"] += 3.0 * k * cadera * np.sin(w + 0.4)
    return S


def cola_alerta(S, t, k=1.0, hz=3.4):
    """Alta, rígida y con vibración corta: tensión o mucha atención. NO es lo mismo que contento."""
    S["cola"].update(altura=0.35 + 0.65 * k, barrido=0.12 * k * np.sin(PI2 * hz * t), onda=0.0)
    return S


def cola_miedo(S, t=0.0, k=1.0):
    """Baja o entre las patas (a veces con la punta que se mueve apenas): miedo o incomodidad."""
    S["cola"].update(altura=0.1 - 1.1 * k, barrido=0.10 * np.sin(PI2 * 1.6 * t), onda=0.25 * np.sin(PI2 * 1.6 * t))
    return S


# ---------- cara ----------
def jadear(S, t, k=1.0, hz=2.6):
    """Boca suelta y lengua afuera: calor, ejercicio o relajado. (Con la comisura tensa y sin calor puede ser estrés: `k` igual y `comisura=-0.6`.)"""
    v = 0.5 + 0.5 * np.sin(PI2 * hz * t)
    S["boca"].update(abre=(0.26 + 0.09 * v) * k, lengua=(0.52 + 0.07 * v) * k, comisura=0.15 + 0.80 * k)
    S["pose"]["respira"] += 0.022 * k * np.sin(PI2 * hz * t)
    S["cab"][0] += 0.9 * k * np.sin(PI2 * hz * t)
    S["ojos"]["contento"] = max(S["ojos"]["contento"], 0.45 * k)
    return S


def bostezar(S, u):
    """`u` 0..1 (≈ 2,2 s). Con sueño o relajado; repetido y fuera de contexto puede ser señal de estrés."""
    k = tr(u, 0.05, 0.42) * (1 - tr(u, 0.70, 0.90))
    S["boca"].update(abre=1.0 * k, lengua=0.34 * k, rizo=0.9 * k, comisura=0.9 * k)
    S["ojos"]["abre"] *= 1 - 0.98 * tr(k, 0.15, 0.7)
    S["ojos"]["contento"] = max(S["ojos"]["contento"], k)
    S["cab"][0] -= 15 * k
    S["orejas"] -= 0.75 * k
    S["cara"].update(arruga=0.6 * k, ceja=0.5 * k)
    S["pose"]["respira"] += 0.05 * k
    return S


def lamerse(S, u):
    """`u` 0..1 (≈ 0,9 s): lengua que sube por el hocico y vuelve. Sin comida cerca puede ser incomodidad."""
    k = np.sin(np.pi * np.clip(u, 0, 1)) ** 0.8
    S["boca"].update(abre=0.12 * k, lengua=0.42 * k, rizo=1.75 * k, lado=0.8 * np.cos(np.pi * u) * k, comisura=-0.2 * k)
    S["ojos"]["contento"] = max(S["ojos"]["contento"], 0.3 * k)
    return S


def ojo_de_ballena(S, lado=1, k=1.0):
    """La cabeza gira para un lado y los ojos quedan en el otro: se ve el blanco. Incomodidad, sobre todo con el cuerpo tieso."""
    S["ojos"].update(blanco=lado * k, abre=0.75 + 0.15 * k)
    S["cab"][1] -= 26 * lado * k
    S["orejas"] -= 0.9 * k
    S["boca"].update(comisura=-0.55 * k)
    S["cara"]["ceja"] += 0.5 * k
    return S


def grunir(S, t, k=1.0):
    """Hocico fruncido, belfos arriba y mirada fija: aviso serio. Se respeta y se da espacio."""
    v = 0.5 + 0.5 * np.sin(PI2 * 9 * t)
    S["boca"].update(abre=(0.13 + 0.03 * v) * k, comisura=-0.35 * k)
    S["cara"].update(arruga=(0.95 + 0.10 * v) * k, labio=(0.95 + 0.08 * v) * k, ceja=0.45 - 0.85 * k)
    S["ojos"].update(dureza=k, abre=0.80)
    S["orejas"] += 0.6 * k
    S["dcab"] = S["dcab"] + A(0.05, 0, -0.18) * k
    return S


def ladear(S, k=1.0, lado=1):
    """Cabeza inclinada, orejas adelante: atención. (`k` con `resorte` queda más vivo.)"""
    S["cab"][2] += 24 * lado * k
    S["cab"][0] -= 3 * k
    S["orejas"] += 0.9 * abs(k)
    S["cara"]["ceja"] += 0.6 * abs(k)
    S["ojos"]["abre"] += 0.15 * abs(k)
    return S


def contento(S, k=1.0):
    S["ojos"].update(contento=0.7 * k)
    S["boca"]["comisura"] = 0.15 + 0.8 * k
    S["orejas"] -= 0.25 * k
    return S


def ladrar(S, t, golpes, dur=0.24):
    """`golpes` = segundos en que empieza cada ladrido (los mismos del sonido)."""
    for g0 in golpes:
        u = (t - g0) / dur
        if 0 <= u < 1.6:
            k = np.sin(np.pi * min(1, u)) ** 0.6 if u < 1 else 0
            S["boca"].update(abre=0.62 * k, lengua=0.10 * k, comisura=0.2 * k)
            S["cab"][0] -= 9 * k
            S["dcab"] = S["dcab"] + A(0.10, 0, 0.05) * k
            S["pose"]["tor"] = S["pose"]["tor"] + A(-0.03, 0.03) * k
            S["pose"]["respira"] -= 0.03 * k
            S["vuelo"][0] += 0.35 * np.sin(np.pi * min(1, u * 0.8))
    return S


def olfatear(S, t, k=1.0, hz=3.0):
    """Trufa que trabaja y cabeza que barre. Sobre `POSES["olfatea"]` para el piso o en cualquier otra para el aire."""
    v = np.sin(PI2 * hz * t)
    S["cab"][0] += 2.2 * k * v
    S["cab"][1] += 9 * k * np.sin(PI2 * 0.31 * t)
    S["dcab"] = S["dcab"] + A(0.05 * np.sin(PI2 * 0.43 * t), 0.10 * np.sin(PI2 * 0.31 * t), 0.015 * v) * k
    S["cara"].update(arruga=0.28 * k * max(0, v), cachete=0.35 * k * max(0, -v))
    S["ojos"]["abre"] *= 0.82
    return S


def beber(S, t, k=1.0, hz=2.2):
    """Lengüetazos: la lengua baja con la punta hacia atrás y sube rápido. Usar con `POSES["come"]`."""
    u = (t * hz) % 1.0
    v = np.sin(np.pi * u) ** 1.2
    S["boca"].update(abre=(0.10 + 0.13 * v) * k, lengua=0.62 * v * k, rizo=-0.6 * v * k)
    S["cab"][0] += 1.6 * k * v
    return S


def masticar(S, t, k=1.0, hz=2.4):
    v = 0.5 - 0.5 * np.cos(PI2 * hz * t)
    S["boca"].update(abre=0.20 * v * k, lengua=0.05 * k)
    S["cab"][0] += 1.8 * k * v
    S["cara"]["cachete"] = 0.4 * k * (1 - v)
    S["orejas"] += 0.10 * np.sin(PI2 * hz * t) * k
    return S


# ---------- cuerpo entero ----------
def sacudirse(S, u, dur=1.6, hz=3.2):
    """`u` 0..1. La onda nace en la cabeza y termina en la cola. Después del agua o para soltar tensión."""
    env = campana(u, 0.18, 0.72)
    t = u * dur
    S["torsion"] = lambda x: 21 * env * np.sin(PI2 * hz * (t - 0.085 * (1.6 - x)))
    v = np.sin(PI2 * hz * t)
    S["cab"][2] += 34 * env * v
    S["vuelo"][1] += 1.1 * env * np.sin(PI2 * hz * t - 1.2)
    S["ojos"]["abre"] *= 1 - 0.95 * env
    S["cara"]["cachete"] = 0.5 * env * v
    S["cola"].update(barrido=0.9 * env * np.sin(PI2 * hz * (t - 0.30)), onda=0.8 * env * np.sin(PI2 * hz * (t - 0.42)))
    return S


def reverencia(S, t, k=1.0, saltitos=1.0):
    """Codos al piso y cola arriba: invitación a jugar. Mezcla desde la pose que tenga `S`."""
    S["pose"] = mezclar(S["pose"], POSES["reverencia"], k)
    b = abs(np.sin(PI2 * 0.9 * t)) * saltitos * k
    S["pose"]["tor"] = S["pose"]["tor"] + A(0, 0.07) * b
    S["pose"]["pel"] = S["pose"]["pel"] + A(0, 0.05) * (1 - b) * k
    S["dcab"] = S["dcab"] + A(0, 0, 0.10) * b
    cola_amistosa(S, t, k, altura=0.30 + 0.60 * k, hz=2.3)
    S["orejas"] += 0.35 * k
    return S


def panza_arriba(S, t, k=1.0):
    """Boca arriba y cuerpo flojo, se refriega. Con el cuerpo tenso y la cola metida no es un pedido de mimos: es apaciguamiento."""
    w = PI2 * 0.7 * t
    S["vuelta"] = 180 + 9 * k * np.sin(w)
    for n, f in (("I", 0.0), ("D", 1.9)):
        S["pose"]["manos"][n] = S["pose"]["manos"][n] + A(0.07 * np.sin(2 * w + f), 0, 0.06 * np.cos(2 * w + f)) * k
        S["pose"]["pies"][n] = S["pose"]["pies"][n] + A(0.10 * np.sin(w + f), 0, 0.06 * np.cos(w + f)) * k
    S["cab"][2] += 10 * k * np.sin(w + 0.8)
    S["cola"].update(barrido=0.7 * k * np.sin(PI2 * 1.6 * t), onda=0.5 * k * np.sin(PI2 * 1.6 * t - 1))
    return S


def transicion(S, a, b, u, alza=0.13):
    """De una pose a otra (nombres o poses): las patas que se corren se levantan, de a una. Va PRIMERO, pisa la pose de `S`."""
    a, b = (POSES[x] if isinstance(x, str) else x for x in (a, b))
    k = tr(u, 0, 1)
    p = mezclar(a, b, k)
    for i, (grupo, n) in enumerate((("pies", "I"), ("manos", "D"), ("pies", "D"), ("manos", "I"))):
        q = tr(u, 0.10 * i, 0.10 * i + 0.66)
        d = b[grupo][n] - a[grupo][n]
        p[grupo][n] = a[grupo][n] + d * q
        p[grupo][n][2] += alza * min(1.0, np.hypot(d[0], d[1]) / 0.35) * np.sin(np.pi * q)
    S["pose"] = p
    return S


def marcha(S, dist, D, tipo="paso", k=1.0, pose=None):
    """Camina o trota sin patinar: `dist` = unidades del mundo recorridas desde el arranque. El perro avanza hacia donde mira (`giro`)."""
    f = dist / avance(tipo, D.F["tamano"])
    S["pose"] = pose_marcha(f, tipo, k, con(POSES[pose or "parado"]))
    r = np.radians(S["giro"])
    S["pos"] = S["pos"] + A(np.cos(r), np.sin(r), 0) * dist
    w = PI2 * f
    S["vuelo"][0] += (0.55 if tipo == "trote" else 0.14) * k * np.sin(2 * w - 0.7)
    S["orejas"] += 0.15 * k
    S["cola"].update(altura=0.38 if tipo == "trote" else 0.22, barrido=0.30 * k * np.sin(w), onda=0.35 * k * np.sin(w - 1.0))
    return S
