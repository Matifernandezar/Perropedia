# Genera efectos de sonido simples con numpy + wave (44,1 kHz, mono, 16 bits).
# Uso: python3 scripts/generar-sfx.py <carpeta-sfx> [nombre …]   (sin nombres: genera todos los de este archivo)
# Efectos: destapar (pop + «pssht» de gas), olfatear (dos inspiraciones cortas por la nariz), burbujeo (efervescencia).
# Humor: suspenso (nota dramática), taza-rota (cerámica que se parte), logro (moneda retro).
# Música y ambiente: elegante (arpegio de arpa «de lujo»), descenso (glissando hacia abajo), calidez (resplandor cálido), silbido-western (duelo del Lejano Oeste), viento (ráfagas suaves).
# Ronroneo que suelda huesos: subgrave (impacto de cine), soldadura (chispazo eléctrico), zumbido-grave (50 Hz modulado a 25), tension (acorde grave tenso).
# Noche de lluvia: lluvia-fuerte (bucle 4 s), trueno, chapoteo, pasos-charco, piano-grave, ladrido (lejano, con eco), arranque (motor de auto).
# Historia del gato: tambor, olas (bucle), fuego (bucle), mazo (subasta), bocina-vapor, percusion-egipcia, asombro.
# Lengua de lija: lija (roce áspero), escaner (barrido digital), cristal (destello agudo), gota-blip (blip líquido), brisa (aire fresco), cepillo (cerdas).
# Puente del arcoíris: piano-calido (música de fondo en bucle de 16 s: piano + cuerdas), hoja-papel (hoja que se mueve), pasos-pasto (carrera sobre pasto).
# Calor extremo: hielo-cruje (hielo que se raja), alarma-suave (dos pitidos limpios), jadeo (bucle de 1,8 s).
# Fatiga de bigotes: arpegio-electrico (12 notas veloces), clics-nerviosos (se aceleran, 2,6 s), acorde-sereno (alivio, 3 s).
# Batcat 3 AM: grillo (canto de grillo), ultrasonido (barrido agudo).
# Gatos: ronroneo (2,5 s, pulsos graves), maullido (tono que sube y baja con formantes), bufido (siseo), trino (gorjeo corto), cascabel.
import sys, wave
import numpy as np

SR = 44100
rng = np.random.default_rng(7)

def guardar(ruta, x):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
    with wave.open(ruta, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())

def pasabanda(x, bajo, alto):
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    X[(fr < bajo) | (fr > alto)] = 0
    return np.fft.irfft(X, len(x))

def destapar():
    n = int(SR * 0.75); t = np.arange(n) / SR
    pop = np.sin(2 * np.pi * 180 * t * np.exp(-t * 18)) * np.exp(-t * 60)
    gas = pasabanda(rng.standard_normal(n), 2500, 9000)
    env = np.clip(t / 0.015, 0, 1) * np.exp(-t * 5.5)
    return 0.9 * pop + 0.5 * gas / np.max(np.abs(gas)) * env

def olfatear():
    n = int(SR * 0.6); t = np.arange(n) / SR
    x = np.zeros(n)
    for ini, dur in [(0.0, 0.17), (0.25, 0.22)]:
        m = (t >= ini) & (t < ini + dur)
        u = (t[m] - ini) / dur
        x[m] += np.sin(np.pi * u) ** 1.5 * (0.6 + 0.4 * u)
    ruido = pasabanda(rng.standard_normal(n), 900, 4500)
    return ruido / np.max(np.abs(ruido)) * x

def burbujeo():
    n = int(SR * 1.6); t = np.arange(n) / SR
    x = np.zeros(n)
    for _ in range(260):
        i = int(rng.uniform(0, n - 600)); f = rng.uniform(2500, 7000); L = int(rng.uniform(80, 400))
        tt = np.arange(L) / SR
        x[i:i + L] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * rng.uniform(300, 900)) * rng.uniform(0.2, 1)
    fondo = pasabanda(rng.standard_normal(n), 4000, 12000) * 0.08
    return (x + fondo) * np.clip(t / 0.05, 0, 1) * np.clip((t[-1] - t) / 0.3, 0, 1)

def ronroneo():
    n = int(SR * 2.5); t = np.arange(n) / SR
    pulsos = (0.5 + 0.5 * np.sin(2 * np.pi * 26 * t)) ** 3
    resp = 0.65 + 0.35 * np.sin(2 * np.pi * t / 1.25 - 1.2)  # inspiración / espiración
    base = pasabanda(rng.standard_normal(n), 40, 420) + 0.6 * np.sin(2 * np.pi * 52 * t)
    return base / np.max(np.abs(base)) * pulsos * resp * np.clip(t / 0.15, 0, 1) * np.clip((t[-1] - t) / 0.3, 0, 1)

def maullido():
    n = int(SR * 0.85); t = np.arange(n) / SR; u = t / t[-1]
    f0 = 480 + 380 * np.sin(np.pi * np.clip(u * 1.1, 0, 1)) ** 1.4  # «miau»: sube y baja
    fase = 2 * np.pi * np.cumsum(f0) / SR
    x = sum(np.sin(k * fase) / k ** 0.8 for k in range(1, 12))
    abre = np.sin(np.pi * np.clip(u * 1.05, 0, 1)) ** 0.7  # la boca se abre y se cierra (formante que se mueve)
    x = pasabanda(x * abre, 300, 5200)
    return x * np.clip(t / 0.04, 0, 1) * np.clip((t[-1] - t) / 0.12, 0, 1)

def bufido():
    n = int(SR * 0.9); t = np.arange(n) / SR
    x = pasabanda(rng.standard_normal(n), 2200, 9500)
    return x * np.clip(t / 0.03, 0, 1) * np.exp(-np.clip(t - 0.35, 0, None) * 6)

def trino():
    n = int(SR * 0.45); t = np.arange(n) / SR
    f0 = 700 + 500 * np.clip(t / 0.18, 0, 1) + 60 * np.sin(2 * np.pi * 22 * t)
    fase = 2 * np.pi * np.cumsum(f0) / SR
    x = np.sin(fase) + 0.4 * np.sin(2 * fase) + 0.2 * np.sin(3 * fase)
    return x * np.clip(t / 0.02, 0, 1) * np.clip((t[-1] - t) / 0.1, 0, 1) * (0.7 + 0.3 * np.sin(2 * np.pi * 22 * t))

def cascabel():
    n = int(SR * 0.9); t = np.arange(n) / SR
    x = np.zeros(n)
    for ini in [0.0, 0.11, 0.2, 0.34]:
        tt = np.clip(t - ini, 0, None); m = t >= ini
        for f in [4200, 5300, 6900, 8100]:
            x[m] += np.sin(2 * np.pi * f * tt[m] * rng.uniform(0.98, 1.02)) * np.exp(-tt[m] * 14) * rng.uniform(0.4, 1)
    return x

def suspenso():
    # nota dramática de suspenso: acorde grave de cuerdas con trémolo que crece (≈1,6 s)
    n = int(SR * 1.6); t = np.arange(n) / SR
    x = np.zeros(n)
    for f, a in [(55, 1.0), (82.4, 0.7), (110, 0.6), (116.5, 0.45), (164.8, 0.3)]:
        fase = 2 * np.pi * f * t + 0.004 * np.sin(2 * np.pi * 5.5 * t) * f
        x += a * sum(np.sin(k * fase) / k ** 1.2 for k in range(1, 9))
    tremolo = 0.75 + 0.25 * np.sin(2 * np.pi * 9 * t)
    env = np.clip(t / 0.9, 0, 1) ** 1.6 * np.clip((t[-1] - t) / 0.08, 0, 1)
    return x * tremolo * env

def taza_rota():
    # taza de cerámica que choca contra el piso y se parte: golpe seco + tintineos de esquirlas
    n = int(SR * 1.2); t = np.arange(n) / SR
    golpe = pasabanda(rng.standard_normal(n), 300, 6000) * np.exp(-t * 28)
    x = golpe / np.max(np.abs(golpe)) * 0.8 + 0.6 * np.sin(2 * np.pi * 140 * t) * np.exp(-t * 40)
    for _ in range(38):
        ini = rng.uniform(0.0, 0.7) ** 1.8; i = int(ini * SR); L = int(SR * 0.25)
        tt = np.arange(min(L, n - i)) / SR
        f = rng.uniform(2200, 7800)
        x[i:i + len(tt)] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * rng.uniform(25, 60)) * rng.uniform(0.1, 0.5) * (1 - ini)
    return x

def logro():
    # moneda / logro desbloqueado de videojuego retro: dos notas de onda cuadrada + arpegio brillante
    notas = [(988, 0.07), (1319, 0.16), (1568, 0.06), (2093, 0.06), (2637, 0.22)]
    partes = []
    for f, d in notas:
        n = int(SR * d); t = np.arange(n) / SR
        partes.append(np.sign(np.sin(2 * np.pi * f * t)) * 0.5 * np.exp(-t * 6))
    return np.concatenate(partes + [np.zeros(int(SR * 0.1))])

def _pulsada(f, n, decae=3.2):
    t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in [(1, 1), (2, 0.45), (3, 0.2), (4, 0.08)])
    return x * np.clip(t / 0.004, 0, 1) * np.exp(-t * decae)

def elegante():
    # arpegio de arpa en Do mayor con un acorde final que se sostiene (música «de lujo»; se corta con otro sonido)
    n = int(SR * 2.6); x = np.zeros(n)
    notas = [261.6, 329.6, 392.0, 523.3, 659.3, 784.0, 1046.5]
    for i, f in enumerate(notas):
        ini = int(SR * 0.09 * i)
        x[ini:] += _pulsada(f, n - ini, 2.4) * (0.6 + 0.06 * i)
    ini = int(SR * 0.75)
    for f in [261.6, 329.6, 392.0, 523.3]:
        x[ini:] += 0.5 * _pulsada(f, n - ini, 1.2)
    return x

def descenso():
    # glissando suave hacia abajo (algo que baja: estrés, tensión), 1,6 s
    n = int(SR * 1.6); t = np.arange(n) / SR
    f0 = 880 * np.exp(-t * 1.1)
    fase = 2 * np.pi * np.cumsum(f0) / SR
    x = np.sin(fase) + 0.3 * np.sin(2 * fase) + 0.15 * np.sin(fase * 1.5)
    return x * np.clip(t / 0.08, 0, 1) * np.clip((t[-1] - t) / 0.5, 0, 1)

def calidez():
    # resplandor cálido: acorde grave que crece con un brillo suave por encima, 2,4 s
    n = int(SR * 2.4); t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * t + k) for k, f in enumerate([196.0, 246.9, 293.7, 392.0]))
    brillo = sum(0.25 * np.sin(2 * np.pi * f * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 3 * t + k)) for k, f in enumerate([1568.0, 1975.5, 2349.3]))
    env = np.sin(np.pi * np.clip(t / t[-1], 0, 1)) ** 1.3
    return (x + brillo) * env

def silbido_western():
    # silbido de duelo del Lejano Oeste: dos notas largas con glissando y vibrato + eco, 2,6 s
    n = int(SR * 2.6); t = np.arange(n) / SR
    f0 = np.where(t < 0.9, 880 + 440 * np.clip(t / 0.25, 0, 1), 1320 - 330 * np.clip((t - 0.9) / 0.3, 0, 1))
    f0 = f0 * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * t) * np.clip((t - 0.2) / 0.4, 0, 1))
    fase = 2 * np.pi * np.cumsum(f0) / SR
    x = np.sin(fase) + 0.08 * np.sin(2 * fase) + 0.02 * np.random.default_rng(3).standard_normal(n)
    x *= np.clip(t / 0.06, 0, 1) * np.clip((1.9 - t) / 0.5, 0, 1)
    eco = np.zeros(n); d = int(SR * 0.32)
    for k in range(1, 4):
        eco[d * k:] += x[: n - d * k] * 0.38 ** k
    return x + eco

def viento():
    # viento suave del desierto: ruido filtrado con ráfagas lentas, 3 s
    n = int(SR * 3.0); t = np.arange(n) / SR
    r = np.random.default_rng(7).standard_normal(n)
    x = pasabanda(r, 250, 1200) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.45 * t) ** 2) + 0.4 * pasabanda(r, 1500, 3200) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * t + 1))
    return x * np.clip(t / 0.6, 0, 1) * np.clip((t[-1] - t) / 0.8, 0, 1)

def acorde_heroe():
    # acorde épico de superhéroe (metales): quinta + octava que crecen, con golpe de timbal, 1,6 s
    n = int(SR * 1.6); t = np.arange(n) / SR
    x = np.zeros(n)
    for fr, a in [(98, 1.0), (147, 0.8), (196, 0.7), (247, 0.45), (294, 0.5)]:
        for h in range(1, 6):
            x += a / h ** 1.2 * np.sin(2 * np.pi * fr * h * t * (1 + 0.002 * np.sin(2 * np.pi * 4.8 * t)))
    x *= np.clip(t / 0.12, 0, 1) * np.clip((1.6 - t) / 0.7, 0, 1)
    tim = np.sin(2 * np.pi * 60 * t * (1 - 0.3 * t)) * np.exp(-t * 7) * 2.2
    return x / 6 + tim

def radar():
    # pulso de radar suave: «ping» con eco que se apaga, 1,4 s
    n = int(SR * 1.4); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 9) + 0.4 * np.sin(2 * np.pi * 1980 * t) * np.exp(-t * 14)
    eco = np.zeros(n); d = int(SR * 0.28)
    for k in range(1, 4):
        eco[d * k:] += x[: n - d * k] * 0.4 ** k
    return x + eco

def misterio():
    # ruido sospechoso de una ventana: crujido de madera + tintineo apagado, 1,5 s
    n = int(SR * 1.5); t = np.arange(n) / SR
    r = np.random.default_rng(11).standard_normal(n)
    cruje = pasabanda(r, 300, 900) * (np.sin(2 * np.pi * 7 * t) ** 8) * np.clip((0.9 - t) / 0.3, 0, 1)
    tin = np.sin(2 * np.pi * 2350 * t) * np.exp(-np.clip(t - 0.95, 0, None) * 10) * (t > 0.95) * 0.5
    return cruje * 1.5 + tin

def grillo():
    # canto de grillo: 3 trinos de pulsos a 4,5 kHz, 1,6 s
    n = int(SR * 1.6); t = np.arange(n) / SR
    tono = np.sin(2 * np.pi * 4500 * t)
    pulsos = (np.sin(2 * np.pi * 30 * t) > 0.2).astype(float)
    trinos = sum(((t > a) & (t < a + 0.28)).astype(float) for a in (0.05, 0.55, 1.05))
    return tono * pulsos * trinos * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t))

def ultrasonido():
    # barrido agudo «fuera del oído humano»: sube de 2 a 12 kHz y se desvanece, 1,2 s
    n = int(SR * 1.2); t = np.arange(n) / SR
    fr = 2000 * (6 ** (t / 1.2))
    fase = 2 * np.pi * np.cumsum(fr) / SR
    return np.sin(fase) * np.clip(t / 0.08, 0, 1) * np.exp(-t * 2.2) * 0.7

def cinta():
    # cinta de papel que se estira del rollo («rrrrip» crepitante) y se corta con un chasquido seco, 0,75 s
    n = int(SR * 0.75); t = np.arange(n) / SR
    r = np.random.default_rng(23).standard_normal(n)
    crepita = np.abs(np.sin(2 * np.pi * (70 + 40 * t) * t)) ** 6 * (0.5 + 0.5 * np.random.default_rng(5).random(n))
    rip = pasabanda(r, 900, 5200) * crepita * np.clip(t / 0.03, 0, 1) * np.clip((0.55 - t) / 0.08, 0, 1)
    corte = pasabanda(r, 1500, 7000) * np.exp(-np.clip(t - 0.6, 0, None) * 60) * (t > 0.6) * 1.6
    return rip * 1.4 + corte

def campo_fuerza():
    # zumbido sci-fi cómico: tono que sube con vibrato y «wobble», brillo arriba y cola que vibra, 1,4 s
    n = int(SR * 1.4); t = np.arange(n) / SR
    fr = 180 + 260 * (1 - np.exp(-t * 5)) + 18 * np.sin(2 * np.pi * 7 * t)
    fase = 2 * np.pi * np.cumsum(fr) / SR
    sierra = 2 * ((fase / (2 * np.pi)) % 1) - 1
    cuerpo = pasabanda(sierra, 150, 2600) * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * t))
    brillo = np.sin(3 * fase) * 0.25 * np.exp(-t * 2)
    return (cuerpo + brillo) * np.clip(t / 0.05, 0, 1) * np.clip((1.4 - t) / 0.35, 0, 1)


def subgrave():
    # impacto sub-grave de cine: «bum» de 55 → 32 Hz con armónicos audibles en el celular, golpe seco y cola larga, 1,6 s
    n = int(SR * 1.6); t = np.arange(n) / SR
    fr = 32 + 23 * np.exp(-t * 9)
    fase = 2 * np.pi * np.cumsum(fr) / SR
    cuerpo = (np.sin(fase) + 0.45 * np.sin(2 * fase) + 0.25 * np.sin(3 * fase) + 0.12 * np.sin(4 * fase)) * np.exp(-t * 2.6)
    golpe = pasabanda(rng.standard_normal(n), 60, 900) * np.exp(-t * 38)
    return cuerpo + 0.5 * golpe / np.max(np.abs(golpe))

def soldadura():
    # chispazo de soldadura: crepitar eléctrico (ráfagas cortas y agudas) sobre un zumbido de 100 Hz, 1,1 s
    n = int(SR * 1.1); t = np.arange(n) / SR
    crep = pasabanda(rng.standard_normal(n), 2500, 12000)
    raf = np.zeros(n)
    for _ in range(46):
        c = int(rng.uniform(0, 0.95) * n); l = int(SR * rng.uniform(0.004, 0.02))
        raf[c:c + l] += rng.uniform(0.4, 1.0)
    zum = np.sign(np.sin(2 * np.pi * 100 * t)) * 0.18 + np.sin(2 * np.pi * 200 * t) * 0.1
    env = np.clip(t / 0.01, 0, 1) * np.clip((1.1 - t) / 0.3, 0, 1)
    return (crep / np.max(np.abs(crep)) * np.clip(raf, 0, 1.2) + zum * (0.6 + 0.4 * np.exp(-t * 3))) * env

def zumbido_grave():
    # ronroneo «de laboratorio»: portadora de 50 Hz con armónicos (100–200 Hz, se oyen en el parlante del celular)
    # modulada a 25 pulsos por segundo; 3 s en bucle sin clics (empieza y termina en 0)
    n = int(SR * 3.0); t = np.arange(n) / SR
    base = np.sin(2 * np.pi * 50 * t) + 0.7 * np.sin(2 * np.pi * 100 * t) + 0.45 * np.sin(2 * np.pi * 150 * t) + 0.25 * np.sin(2 * np.pi * 200 * t)
    mod = 0.55 + 0.45 * np.sin(2 * np.pi * 25 * t) ** 2
    aire = pasabanda(rng.standard_normal(n), 80, 600) * 0.25
    env = np.clip(t / 0.08, 0, 1) * np.clip((3.0 - t) / 0.08, 0, 1)
    return (base * mod + aire * mod) * env

def tension():
    # cambio de tono tenso: acorde grave disonante (tritono + segunda menor) que crece, con trémolo, 1,8 s
    n = int(SR * 1.8); t = np.arange(n) / SR
    notas = [55, 77.8, 58.3, 110]
    x = sum(np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) for f in notas)
    trem = 0.75 + 0.25 * np.sin(2 * np.pi * 9 * t)
    env = np.clip(t / 0.25, 0, 1) * np.clip((1.8 - t) / 0.5, 0, 1)
    return x * trem * env

# ---------- Noche de lluvia (serie interactiva, Ep. 1) ----------
def lluvia_fuerte():
    # lluvia a cántaros: ruido rosado filtrado + gotas sueltas; 4 s en bucle sin clics
    n = int(SR * 4.0); t = np.arange(n) / SR
    blanco = rng.standard_normal(n)
    X = np.fft.rfft(blanco); fr = np.fft.rfftfreq(n, 1 / SR); fr[0] = 1
    X = X / np.sqrt(fr); X[(fr < 200) | (fr > 12000)] = 0
    base = np.fft.irfft(X, n); base /= np.max(np.abs(base))
    gotas = np.zeros(n)
    for _ in range(260):
        i = rng.integers(0, n - 2000); f = rng.uniform(1800, 5200); m = np.arange(1200) / SR
        gotas[i:i + 1200] += np.sin(2 * np.pi * f * m * (1 - m * 6)) * np.exp(-m * 160) * rng.uniform(0.2, 0.7)
    env = np.clip(t / 0.1, 0, 1) * np.clip((4.0 - t) / 0.1, 0, 1)
    return (0.8 * base + 0.35 * gotas) * (0.9 + 0.1 * np.sin(2 * np.pi * 0.5 * t)) * env

def trueno():
    # trueno lejano: chasquido corto + rumor grave que rueda y se apaga (3 s)
    n = int(SR * 3.0); t = np.arange(n) / SR
    rumor = pasabanda(rng.standard_normal(n), 25, 220)
    rumor /= np.max(np.abs(rumor))
    rueda = (0.6 + 0.4 * np.sin(2 * np.pi * 1.7 * t + 1) * np.sin(2 * np.pi * 0.9 * t)) * np.clip(t / 0.12, 0, 1) * np.exp(-t * 1.3)
    chasq = pasabanda(rng.standard_normal(n), 600, 4000) * np.exp(-t * 18) * 0.35
    return rumor * rueda + chasq

def chapoteo():
    # pata o zapatilla que pisa un charco: golpe húmedo + salpicadura aguda (0,5 s)
    n = int(SR * 0.5); t = np.arange(n) / SR
    golpe = np.sin(2 * np.pi * 120 * t * np.exp(-t * 10)) * np.exp(-t * 40)
    agua = pasabanda(rng.standard_normal(n), 1200, 9000)
    agua /= np.max(np.abs(agua))
    gotitas = np.zeros(n)
    for _ in range(14):
        i = rng.integers(int(SR * 0.03), int(SR * 0.3)); f = rng.uniform(2000, 4500); m = np.arange(900) / SR
        gotitas[i:i + 900] += np.sin(2 * np.pi * f * m) * np.exp(-m * 220) * 0.4
    return 0.8 * golpe + 0.55 * agua * np.clip(t / 0.005, 0, 1) * np.exp(-t * 14) + gotitas

def pasos_charco():
    # cuatro pasos sobre la vereda mojada (2 s): suela + agua
    n = int(SR * 2.0); x = np.zeros(n)
    c = chapoteo()
    for k, ini in enumerate([0.05, 0.55, 1.05, 1.55]):
        i = int(SR * ini); seg = c[: min(len(c), n - i)] * (0.75 if k % 2 else 1.0)
        x[i:i + len(seg)] += seg
    return x

def piano_grave():
    # nota grave y emotiva de piano (La1 + octava + quinta), 4 s con resonancia
    n = int(SR * 4.0); t = np.arange(n) / SR
    x = np.zeros(n)
    for f, a in [(55, 1.0), (110, 0.8), (164.8, 0.45), (220, 0.35), (329.6, 0.18)]:
        for h, ah in [(1, 1.0), (2, 0.4), (3, 0.18), (4, 0.08)]:
            x += a * ah * np.sin(2 * np.pi * f * h * t * (1 + 0.0004 * h * h)) * np.exp(-t * (0.9 + 0.5 * h))
    ataque = pasabanda(rng.standard_normal(n), 800, 5000) * np.exp(-t * 90) * 0.15
    return (x + ataque) * np.clip(t / 0.004, 0, 1)

def ladrido():
    # dos ladridos lejanos con eco de calle (1,6 s): tono que cae con formantes + ruido, filtrado como si viniera de lejos
    n = int(SR * 1.6); t = np.arange(n) / SR
    x = np.zeros(n)
    for ini in [0.0, 0.34]:
        m = np.arange(int(SR * 0.2)) / SR
        f0 = 520 * np.exp(-m * 3.2)
        fase = 2 * np.pi * np.cumsum(f0) / SR
        voz = sum(np.sin(h * fase) / h for h in range(1, 9))
        voz = voz + 0.6 * rng.standard_normal(len(m))
        env = np.clip(m / 0.012, 0, 1) * np.exp(-m * 16)
        i = int(SR * ini); x[i:i + len(m)] += voz * env
    x = pasabanda(x, 300, 2200)
    eco = np.zeros(n)
    for d, a in [(0.11, 0.45), (0.23, 0.25), (0.37, 0.12)]:
        k = int(SR * d); eco[k:] += x[:-k] * a
    return x + eco

def arranque():
    # motor de auto que arranca: burro de arranque (3 golpes) → explosión → rugido que sube y queda en ralentí (2,6 s)
    n = int(SR * 2.6); t = np.arange(n) / SR
    burro = np.sin(2 * np.pi * 18 * t) ** 8 * pasabanda(rng.standard_normal(n), 100, 900) * (t < 0.6)
    rpm = np.where(t < 0.6, 0, np.clip((t - 0.6) / 0.35, 0, 1))
    f = 32 + 60 * rpm * np.exp(-np.clip(t - 1.0, 0, None) * 1.6) + 14 * rpm
    fase = 2 * np.pi * np.cumsum(f) / SR
    motor = (np.sin(fase) + 0.6 * np.sin(2 * fase) + 0.35 * np.sin(3 * fase) + 0.4 * np.sign(np.sin(fase)) * 0.4) * rpm
    ruido = pasabanda(rng.standard_normal(n), 60, 1200) * 0.3 * rpm
    env = np.clip((2.6 - t) / 0.2, 0, 1)
    return (0.5 * burro / (np.max(np.abs(burro)) + 1e-9) + motor + ruido) * env

# --- Historia del gato (serie histórica): tambor, olas, fuego, mazo, bocina-vapor, percusion-egipcia, asombro ---
def tambor():
    # golpe de tambor grave de parche (apertura épica, «jugada maestra»): bum con ataque de parche y cola resonante (1,6 s)
    n = int(SR * 1.6); t = np.arange(n) / SR
    f = 62 + 70 * np.exp(-t * 22)
    cuerpo = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2)
    parche = pasabanda(rng.standard_normal(n), 150, 2200) * np.exp(-t * 38)
    return cuerpo + 0.45 * parche / np.max(np.abs(parche))

def olas():
    # mar de noche: olas que suben y rompen suave (bucle de 4 s; usar con SfxBucle largo 120)
    n = int(SR * 4.0); t = np.arange(n) / SR
    ruido = pasabanda(rng.standard_normal(n), 120, 2600)
    env = 0.35 + 0.65 * (0.5 - 0.5 * np.cos(2 * np.pi * t / 4.0)) ** 2
    espuma = pasabanda(rng.standard_normal(n), 2500, 8000) * np.clip(np.sin(2 * np.pi * (t - 1.6) / 4.0), 0, 1) ** 3 * 0.25
    x = ruido / np.max(np.abs(ruido)) * env + espuma / np.max(np.abs(espuma)) * 0.3
    k = int(SR * 0.05); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
    return x

def fuego():
    # fogata o antorcha: rumor grave + chasquidos de leña (bucle de 3 s)
    n = int(SR * 3.0); t = np.arange(n) / SR
    base = pasabanda(rng.standard_normal(n), 60, 700)
    base = base / np.max(np.abs(base)) * (0.35 + 0.1 * np.sin(2 * np.pi * 0.7 * t))
    x = base.copy()
    for _ in range(46):
        i = int(rng.uniform(0, n - 900)); L = int(rng.uniform(150, 800)); tt = np.arange(L) / SR
        x[i:i + L] += pasabanda(rng.standard_normal(L), 1500, 9000) * np.exp(-tt * rng.uniform(250, 700)) * rng.uniform(0.3, 1.2)
    k = int(SR * 0.05); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
    return x

def mazo():
    # martillo de subasta: dos golpes secos de madera («¡vendido!») (0,9 s)
    n = int(SR * 0.9); t = np.arange(n) / SR; x = np.zeros(n)
    for ini, a in [(0.0, 0.8), (0.32, 1.0)]:
        m = t >= ini; tt = t[m] - ini
        x[m] += a * (np.sin(2 * np.pi * 420 * tt) * 0.6 + np.sin(2 * np.pi * 860 * tt) * 0.3) * np.exp(-tt * 45)
        x[m] += a * 0.5 * pasabanda(rng.standard_normal(m.sum()), 800, 5000) * np.exp(-tt * 90)
    return x

def bocina_vapor():
    # bocina de barco a vapor del siglo XIX: dos notas graves juntas con soplido (2,2 s)
    n = int(SR * 2.2); t = np.arange(n) / SR
    env = np.clip(t / 0.12, 0, 1) * np.clip((2.2 - t) / 0.45, 0, 1)
    x = sum(a * np.sin(2 * np.pi * f * k * t) for f in (110, 138.6) for k, a in [(1, 1), (2, 0.5), (3, 0.3), (4, 0.15)])
    soplo = pasabanda(rng.standard_normal(n), 300, 3000) * 0.15
    return (x / 4 + soplo) * env * (1 + 0.03 * np.sin(2 * np.pi * 5 * t))

def percusion_egipcia():
    # pandero de marco con ritmo lento + sistro metálico que tintinea (Egipto antiguo, templo) (2,6 s)
    n = int(SR * 2.6); t = np.arange(n) / SR; x = np.zeros(n)
    for ini, a, grave in [(0, 1, True), (0.45, 0.5, False), (0.75, 0.5, False), (1.2, 0.9, True), (1.65, 0.5, False), (1.95, 0.6, False)]:
        m = t >= ini; tt = t[m] - ini
        if grave:
            x[m] += a * np.sin(2 * np.pi * (90 + 60 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 7)
        else:
            x[m] += a * 0.6 * pasabanda(rng.standard_normal(m.sum()), 400, 3000) * np.exp(-tt * 30)
    sistro = sum(np.sin(2 * np.pi * f * t) for f in (3100, 3900, 4700, 5600)) * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * t)) * 0.05
    return x + sistro * np.clip(t / 0.3, 0, 1) * np.clip((2.6 - t) / 0.6, 0, 1)

def asombro():
    # acorde de asombro: acorde mayor abierto que crece con destellos agudos (descubrimiento, dato que «vuela la cabeza») (2,4 s)
    n = int(SR * 2.4); t = np.arange(n) / SR
    env = np.clip(t / 0.35, 0, 1) * np.clip((2.4 - t) / 0.9, 0, 1)
    x = sum(np.sin(2 * np.pi * f * t) * a for f, a in [(220, 1), (277.2, 0.7), (329.6, 0.7), (440, 0.5), (554.4, 0.3)])
    brillo = sum(np.sin(2 * np.pi * f * t) * np.exp(-((t - d) ** 2) / 0.01) for f, d in [(1760, 0.5), (2217, 0.8), (2637, 1.1), (3520, 1.4)]) * 0.25
    return x / 3 * env + brillo


def caja_musica():
    # caja de música suave: melodía pentatónica lenta con notas de campanita que decaen (ternura, recuerdo, duelo sereno) (4,6 s)
    n = int(SR * 4.6); t = np.arange(n) / SR; x = np.zeros(n)
    notas = [(0.0, 1046.5), (0.45, 1318.5), (0.9, 1568.0), (1.35, 1318.5), (1.8, 1174.7), (2.4, 1046.5), (2.85, 880.0), (3.3, 1046.5)]
    for ini, fr in notas:
        m = t >= ini; tt = t[m] - ini
        campana = np.sin(2 * np.pi * fr * tt) + 0.35 * np.sin(2 * np.pi * fr * 2.76 * tt) * np.exp(-tt * 6) + 0.15 * np.sin(2 * np.pi * fr * 5.4 * tt) * np.exp(-tt * 12)
        x[m] += campana * np.exp(-tt * 2.6) * np.clip(tt / 0.004, 0, 1)
    return x / 3 * np.clip((4.6 - t) / 0.8, 0, 1)

def pad_calmo():
    # colchón cálido y sereno (acorde mayor con 9.ª, lento vaivén), bucle de 4 s parejo: usar con SfxBucle largo 120 (escenas emotivas)
    n = int(SR * 4.0); t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * t + k) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.25 * t + k)) for k, (f, a) in enumerate([(130.8, 1), (196.0, 0.8), (261.6, 0.6), (329.6, 0.5), (293.7, 0.3)]))
    return x / 3 * np.clip(t / 0.25, 0, 1) * np.clip((4.0 - t) / 0.25, 0, 1)


# ---- Lengua de lija (ingeniería microscópica) ----
def lija():
    # roce de papel de lija estilizado: dos pasadas ásperas (ruido granuloso con chasquidos) (1,1 s)
    n = int(SR * 1.1); t = np.arange(n) / SR; x = np.zeros(n)
    grano = pasabanda(rng.standard_normal(n), 1800, 9000)
    clics = (rng.random(n) < 0.012) * rng.standard_normal(n) * 3
    base = grano / np.max(np.abs(grano)) + pasabanda(clics, 2500, 11000)
    for ini, dur in [(0.02, 0.42), (0.55, 0.45)]:
        m = (t >= ini) & (t < ini + dur); u = (t[m] - ini) / dur
        x[m] += np.sin(np.pi * u) ** 0.8 * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * u))
    return base * x

def escaner():
    # barrido de escáner digital limpio: zumbido que recorre de grave a agudo con pulsitos de datos (1,8 s)
    n = int(SR * 1.8); t = np.arange(n) / SR
    fr = 320 + 520 * (t / 1.8); fase = 2 * np.pi * np.cumsum(fr) / SR
    tono = np.sin(fase) + 0.4 * np.sin(2 * fase) + 0.2 * np.sin(3.01 * fase)
    pulsos = 0.75 + 0.25 * (np.sin(2 * np.pi * 14 * t) > 0)
    datos = sum(np.sin(2 * np.pi * 2400 * (t - d)) * np.exp(-((t - d) ** 2) / 0.00002) for d in np.arange(0.15, 1.7, 0.13)) * 0.3
    return (tono * pulsos * 0.6 + datos) * np.clip(t / 0.08, 0, 1) * np.clip((1.8 - t) / 0.3, 0, 1)

def cristal():
    # destello cristalino agudo: «tiiin» con armónicos inarmónicos de vidrio y brillo que se apaga (1,4 s)
    n = int(SR * 1.4); t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in [(2093, 1, 3.2), (3136, 0.6, 4.5), (4699, 0.4, 6), (6272, 0.25, 9), (2637, 0.35, 5)])
    chis = pasabanda(rng.standard_normal(n), 6000, 14000) * np.exp(-t * 30) * 0.15
    return (x / 2 + chis) * np.clip(t / 0.003, 0, 1)

def gota_blip():
    # «blip» líquido rápido: gota que sube por capilaridad (tono que sube rápido + burbujita) (0,45 s)
    n = int(SR * 0.45); t = np.arange(n) / SR
    fr = 380 + 1700 * (1 - np.exp(-t * 18)); fase = 2 * np.pi * np.cumsum(fr) / SR
    blip = np.sin(fase) * np.exp(-t * 9) * np.clip(t / 0.006, 0, 1)
    burbuja = np.sin(2 * np.pi * 1300 * t * (1 + 2.5 * t)) * np.exp(-((t - 0.2) ** 2) / 0.0006) * 0.4
    return blip + burbuja

def brisa():
    # brisa suave de aire fresco: soplido que crece y se va, con un brillo frío arriba (2,6 s)
    n = int(SR * 2.6); t = np.arange(n) / SR
    aire = pasabanda(rng.standard_normal(n), 300, 2600); aire /= np.max(np.abs(aire))
    alto = pasabanda(rng.standard_normal(n), 4000, 9000); alto /= np.max(np.abs(alto))
    env = np.sin(np.pi * np.clip(t / 2.6, 0, 1)) ** 1.4 * (0.8 + 0.2 * np.sin(2 * np.pi * 0.9 * t))
    return (aire + 0.25 * alto) * env

def agua_canilla():
    # agua de canilla que cae sobre pelo y piso: caudal parejo con gorgoteo y salpicaduras; empalma en bucle (3,2 s)
    n = int(SR * 3.2); m = int(SR * 0.2); t = np.arange(n + m) / SR
    cuerpo = pasabanda(rng.standard_normal(n + m), 350, 2400); cuerpo /= np.max(np.abs(cuerpo))
    brillo = pasabanda(rng.standard_normal(n + m), 2600, 7500); brillo /= np.max(np.abs(brillo))
    vaiven = pasabanda(rng.standard_normal(n + m), 0.5, 7); vaiven /= np.max(np.abs(vaiven))
    x = cuerpo * (0.62 + 0.25 * vaiven) + 0.34 * brillo * (0.6 - 0.3 * vaiven)
    for _ in range(230):  # burbujas y gotas: tonos cortos que suben
        i = int(rng.uniform(0, n + m - 2400)); f = rng.uniform(420, 1500); L = int(rng.uniform(500, 2200)); tt = np.arange(L) / SR
        x[i:i + L] += np.sin(2 * np.pi * (f * tt + f * 5 * tt**2)) * np.exp(-tt * rng.uniform(90, 220)) * rng.uniform(0.05, 0.28)
    k = np.linspace(0, 1, m)
    y = x[:n].copy(); y[:m] = x[:m] * np.sqrt(k) + x[n:] * np.sqrt(1 - k)
    return y

def cepillo():
    # pasada suave de cerdas: dos cepilladas (ruido de cerdas con micro-chasquidos que barren) (1,3 s)
    n = int(SR * 1.3); t = np.arange(n) / SR; x = np.zeros(n)
    cerdas = pasabanda(rng.standard_normal(n), 2500, 8000); cerdas /= np.max(np.abs(cerdas))
    chas = pasabanda((rng.random(n) < 0.02) * rng.standard_normal(n), 3000, 10000) * 2
    for ini, dur in [(0.0, 0.55), (0.65, 0.6)]:
        m = (t >= ini) & (t < ini + dur); u = (t[m] - ini) / dur
        x[m] += np.sin(np.pi * u) ** 1.2
    return (cerdas + chas) * x * 0.8


# ---- Puente del arcoíris (luminoso, emotivo) ----
def _piano(fr, dur):
    # nota de piano suave: armónicos que decaen distinto + golpecito de martillo
    t = np.arange(int(SR * dur)) / SR
    x = sum(a * np.sin(2 * np.pi * fr * k * t * (1 + 0.0004 * k * k)) * np.exp(-t * (1.6 + 1.1 * k)) for k, a in [(1, 1), (2, 0.42), (3, 0.18), (4, 0.08)])
    martillo = pasabanda(rng.standard_normal(len(t)), 800, 4000) * np.exp(-t * 90) * 0.04
    return (x + martillo) * np.clip(t / 0.006, 0, 1)

def piano_calido():
    # música de fondo: piano minimalista + cuerdas cálidas, Do – La m – Fa – Sol (4 s cada acorde), bucle circular
    # de 16 s sin costura (lo que suena pasado el final vuelve al principio). Usar con la opción `musica` de video.json.
    L = 16.0; n = int(SR * L); t = np.arange(n) / SR; x = np.zeros(n)
    acordes = [[130.81, 196.0, 261.63, 329.63], [110.0, 164.81, 220.0, 261.63], [87.31, 130.81, 174.61, 220.0], [98.0, 146.83, 196.0, 246.94]]
    melodia = [523.25, 440.0, 349.23, 392.0]
    for i, ac in enumerate(acordes):
        ini = i * 4.0
        # cuerdas: ventana con fundido de 0,8 s que se solapa con el acorde siguiente (circular)
        u = ((t - ini) % L)
        ven = np.clip(u / 0.8, 0, 1) * np.clip((4.8 - u) / 0.8, 0, 1) * (u < 4.8)
        q = lambda f: round(f * L) / L  # frecuencias con ciclos enteros en 16 s: el bucle no hace clic
        vib = 0.0025 * np.sin(2 * np.pi * 5.25 * t)
        cuerdas = sum(a * (np.sin(2 * np.pi * q(f) * t + 2 * np.pi * q(f) * vib / 5.25) + 0.5 * np.sin(2 * np.pi * q(f * 1.003) * t) + 0.25 * np.sin(2 * np.pi * q(f * 2) * t)) for f, a in zip(ac, [0.9, 0.6, 0.45, 0.35]))
        x += 0.16 * cuerdas * ven
        # piano: arpegio lento (una nota por segundo) + nota de melodía arriba
        notas = [ac[0] * 2, ac[1] * 2, ac[3] * 2, ac[2] * 2]
        for j, fr in enumerate(notas):
            x0 = int(SR * (ini + j * 1.0))
            nota = _piano(fr, 3.5) * (0.55 if j else 0.7)
            idx = (x0 + np.arange(len(nota))) % n
            np.add.at(x, idx, nota)
        nota = _piano(melodia[i], 3.8) * 0.45
        idx = (int(SR * (ini + 2.5)) + np.arange(len(nota))) % n
        np.add.at(x, idx, nota)
    return x

def hoja_papel():
    # hoja de papel que se mueve en el aire: roce suave y seco con un leve crujido (0,9 s)
    n = int(SR * 0.9); t = np.arange(n) / SR
    roce = pasabanda(rng.standard_normal(n), 1200, 7000); roce /= np.max(np.abs(roce))
    cruj = pasabanda((rng.random(n) < 0.004) * rng.standard_normal(n), 2000, 9000) * 2.5
    env = np.sin(np.pi * np.clip(t / 0.9, 0, 1)) ** 1.6 * (0.75 + 0.25 * np.sin(2 * np.pi * 7 * t))
    return (roce * 0.8 + cruj) * env

def pasos_pasto():
    # carrera liviana de gato sobre el pasto: golpecitos blandos rápidos con roce de hierba (1,6 s)
    n = int(SR * 1.6); t = np.arange(n) / SR; x = np.zeros(n)
    hierba = pasabanda(rng.standard_normal(n), 1500, 6500); hierba /= np.max(np.abs(hierba))
    for k, d in enumerate(np.arange(0.04, 1.5, 0.13)):
        m = t >= d; tt = t[m] - d
        golpe = np.sin(2 * np.pi * (70 + 15 * (k % 2)) * tt) * np.exp(-tt * 38)
        x[m] += golpe * (0.8 + 0.2 * (k % 3 == 0)) + hierba[m] * np.exp(-tt * 22) * 0.45
    return x * np.clip((1.6 - t) / 0.25, 0, 1)

def carga_energia():
    # carga de energía: zumbido que sube de tono y de volumen y remata en un «ping» cristalino (batería al 100 %) (2,4 s)
    n = int(SR * 2.4); t = np.arange(n) / SR
    u = np.clip(t / 1.9, 0, 1)
    fr = 90 + 520 * u ** 1.6
    fase = 2 * np.pi * np.cumsum(fr) / SR
    zum = (np.sin(fase) + 0.4 * np.sin(2 * fase) + 0.2 * np.sin(3.01 * fase)) * (0.15 + 0.85 * u ** 1.3) * (t < 1.95) * np.clip((1.95 - t) / 0.03, 0, 1)
    m = t >= 1.9; tt = t[m] - 1.9; ping = np.zeros(n)
    ping[m] = (np.sin(2 * np.pi * 2093 * tt) + 0.5 * np.sin(2 * np.pi * 3136 * tt) + 0.25 * np.sin(2 * np.pi * 4186 * tt)) * np.exp(-tt * 5.5) * np.clip(tt / 0.003, 0, 1)
    return zum * 0.55 + ping * 0.7

def resorte():
    # resorte que se tensa (tono que sube con vibración metálica) y se suelta con un rebote grave (1,1 s)
    n = int(SR * 1.1); t = np.arange(n) / SR
    u = np.clip(t / 0.7, 0, 1)
    fr = 180 + 420 * u
    fase = 2 * np.pi * np.cumsum(fr) / SR
    tensa = np.sin(fase) * (0.6 + 0.4 * np.sin(2 * np.pi * 34 * t)) * u * (t < 0.72)
    m = t >= 0.72; tt = t[m] - 0.72; suelta = np.zeros(n)
    suelta[m] = np.sin(2 * np.pi * (140 - 60 * np.clip(tt / 0.3, 0, 1)) * tt) * np.exp(-tt * 9) * (1 + 0.5 * np.sin(2 * np.pi * 18 * tt))
    return tensa * 0.45 + suelta

def tictac_digital():
    # tictac electrónico sutil de reloj digital (cuatro tics alternados agudo/grave) (2 s)
    n = int(SR * 2.0); t = np.arange(n) / SR; x = np.zeros(n)
    for k in range(4):
        d = 0.05 + k * 0.48; m = t >= d; tt = t[m] - d
        fr = 2400 if k % 2 == 0 else 1800
        x[m] += np.sin(2 * np.pi * fr * tt) * np.exp(-tt * 90) + 0.3 * np.sin(2 * np.pi * fr * 1.5 * tt) * np.exp(-tt * 140)
    return x * 0.6

def notas_calmas():
    # tres notas cálidas y suaves que bajan (reposo, ciclo cerrado) (3 s)
    n = int(SR * 3.0); t = np.arange(n) / SR; x = np.zeros(n)
    for ini, fr in [(0.0, 659.3), (0.55, 523.3), (1.1, 392.0)]:
        m = t >= ini; tt = t[m] - ini
        nota = np.sin(2 * np.pi * fr * tt) + 0.3 * np.sin(2 * np.pi * fr * 2 * tt) * np.exp(-tt * 3) + 0.12 * np.sin(2 * np.pi * fr * 3 * tt) * np.exp(-tt * 5)
        x[m] += nota * np.exp(-tt * 1.6) * np.clip(tt / 0.02, 0, 1)
    return x / 2.2 * np.clip((3.0 - t) / 0.5, 0, 1)

# ---- Calor extremo (termorregulación) ----
def hielo_cruje():
    # hielo que se raja: chasquidos agudos encadenados + cristal corto y un golpecito grave (0,9 s)
    n = int(SR * 0.9); t = np.arange(n) / SR; x = np.zeros(n)
    crepita = pasabanda(rng.standard_normal(n), 1800, 9000); crepita /= np.max(np.abs(crepita))
    for d, a in [(0.0, 1.0), (0.05, 0.5), (0.11, 0.8), (0.16, 0.35), (0.24, 0.6), (0.31, 0.3), (0.4, 0.22)]:
        m = t >= d; tt = t[m] - d
        x[m] += a * (crepita[m] * np.exp(-tt * 70) + 0.35 * np.sin(2 * np.pi * (2600 + 900 * a) * tt) * np.exp(-tt * 45))
    x += 0.5 * np.sin(2 * np.pi * 95 * t) * np.exp(-t * 16)
    return x * np.clip((0.9 - t) / 0.2, 0, 1)

def alarma_suave():
    # alarma sutil y limpia: dos pitidos redondos con ataque suave (no estridente) (0,9 s)
    n = int(SR * 0.9); t = np.arange(n) / SR; x = np.zeros(n)
    for d in (0.0, 0.32):
        m = (t >= d) & (t < d + 0.24); u = (t[m] - d) / 0.24
        x[m] += (np.sin(2 * np.pi * 988 * t[m]) + 0.25 * np.sin(2 * np.pi * 1976 * t[m])) * np.sin(np.pi * u) ** 0.7
    return x * 0.7

def jadeo():
    # jadeo rápido de gato: soplidos cortos que entran y salen (bucle parejo de 1,8 s = 54 cuadros; 6 respiraciones)
    n = int(SR * 1.8); t = np.arange(n) / SR
    aire = pasabanda(rng.standard_normal(n), 700, 3600); aire /= np.max(np.abs(aire))
    bajo = pasabanda(rng.standard_normal(n), 250, 900); bajo /= np.max(np.abs(bajo))
    fase = (t / 0.3) % 1.0
    exh = np.where(fase < 0.5, np.sin(np.pi * fase / 0.5), 0) ** 1.3
    inh = np.where(fase >= 0.5, np.sin(np.pi * (fase - 0.5) / 0.5), 0) ** 1.6
    return aire * (exh + 0.45 * inh) + 0.5 * bajo * exh


# ---- Fatiga de bigotes (3D) ----
def arpegio_electrico():
    # arpegio eléctrico veloz: 12 notas que suben con chispa (los bigotes se encienden de a uno) (1,5 s)
    n = int(SR * 1.5); t = np.arange(n) / SR; x = np.zeros(n)
    esc = [0, 3, 7, 10, 12, 15, 19, 22, 24, 27, 31, 34]
    chis = pasabanda(rng.standard_normal(n), 4000, 11000); chis /= np.max(np.abs(chis))
    for i, s in enumerate(esc):
        d = i * 0.075; m = t >= d; tt = t[m] - d; fr = 392 * 2 ** (s / 12)
        x[m] += (np.sin(2 * np.pi * fr * tt + 1.6 * np.sin(2 * np.pi * fr * 2.01 * tt) * np.exp(-tt * 16)) * np.exp(-tt * 7) * 0.5
                 + chis[m] * np.exp(-tt * 85) * 0.22) * np.clip(tt / 0.003, 0, 1)
    return x * np.clip((1.5 - t) / 0.35, 0, 1)

def clics_nerviosos():
    # clics agudos cada vez más rápidos: roce que se acumula, sobrecarga sensorial (2,6 s)
    n = int(SR * 2.6); t = np.arange(n) / SR; x = np.zeros(n)
    d, paso, i = 0.02, 0.27, 0
    while d < 2.5:
        m = (t >= d) & (t < d + 0.05); tt = t[m] - d; k = d / 2.5
        fr = 2100 + 1500 * k + 180 * (i % 3)
        x[m] += (np.sin(2 * np.pi * fr * tt) * np.exp(-tt * 170) + 0.6 * np.sign(np.sin(2 * np.pi * fr * 0.5 * tt)) * np.exp(-tt * 420)) * (0.45 + 0.55 * k)
        d += paso; paso = max(0.034, paso * 0.90); i += 1
    return x * np.clip((2.6 - t) / 0.08, 0, 1)

def acorde_sereno():
    # acorde cálido que se abre despacio (alivio, solución) (3 s)
    n = int(SR * 3.0); t = np.arange(n) / SR; x = np.zeros(n)
    for i, s in enumerate([0, 7, 12, 16, 19, 26]):
        d = 0.05 * i; m = t >= d; tt = t[m] - d; fr = 174.6 * 2 ** (s / 12)
        x[m] += (np.sin(2 * np.pi * fr * tt) + 0.3 * np.sin(2 * np.pi * fr * 2 * tt + 0.4) + 0.4 * np.sin(2 * np.pi * fr * 1.003 * tt)) * np.clip(tt / 0.18, 0, 1) * np.exp(-tt * 0.9) / (1 + 0.25 * i)
    return x * np.clip((3.0 - t) / 0.9, 0, 1)


def cuerdas_pulsadas():
    # música de fondo en bucle sin costura (16 s, 120 por minuto): pizzicato liviano y curioso, con bajo suave y un toque de madera
    n = SR * 16; x = np.zeros(n)
    def nota(t0, midi, fuerza, brillo=0.5, dura=1.4):
        f = 440 * 2 ** ((midi - 69) / 12); N = int(SR * dura); per = SR / f; L = int(per)
        r = np.random.default_rng(int(midi * 7 + t0 * 100)); b = r.uniform(-1, 1, L)
        b = np.convolve(np.r_[b, b, b], np.ones(3) / 3, "same")[L:2 * L] * brillo + np.sin(2 * np.pi * np.arange(L) / L) * (1 - brillo)
        y = np.zeros(N); y[:L] = b
        for i in range(L, N, L):  # cuerda de Karplus-Strong por bloques
            a = y[i - L:i]; q = 0.5 * (a + np.r_[a[-1], a[:-1]]) * 0.986; y[i:i + L] = q[:min(L, N - i)]
        y *= np.clip(np.arange(N) / (0.002 * SR), 0, 1) * np.exp(-np.arange(N) / SR * 3.4)
        i0 = int(t0 * SR); idx = (i0 + np.arange(N)) % n; np.add.at(x, idx, y * fuerza)
    acordes = [(48, [60, 64, 67, 72]), (45, [60, 64, 69, 72]), (41, [60, 65, 69, 72]), (43, [59, 62, 67, 74])]
    dibujo = [(0, 0), (1, 2), (1.5, 1), (2.5, 3), (3, 2), (4, 1), (5, 3), (5.5, 2), (6.5, 1), (7, 0)]
    for c in range(4):
        bajo, ac = acordes[c]; t0 = 4.0 * c
        for q in (0, 2, 4, 6):
            nota(t0 + q * 0.5, bajo + (7 if q in (2, 6) else 0), 0.62, 0.15, 1.1)
        for q, i in dibujo:
            nota(t0 + q * 0.5, ac[i] + (12 if q in (2.5, 5) else 0), 0.40 if q % 1 else 0.48, 0.55)
        for q in range(1, 8, 2):  # golpecito de madera en los contratiempos
            m = int(SR * 0.05); i0 = int((t0 + q * 0.5) * SR); tt = np.arange(m) / SR
            np.add.at(x, (i0 + np.arange(m)) % n, 0.10 * np.sin(2 * np.pi * 820 * tt) * np.exp(-tt * 95))
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR)
    return np.fft.irfft(X / (1 + (fr / 4200) ** 2), n)


EFECTOS = {"destapar": destapar, "olfatear": olfatear, "burbujeo": burbujeo, "ronroneo": ronroneo, "maullido": maullido, "bufido": bufido, "trino": trino, "cascabel": cascabel, "suspenso": suspenso, "taza-rota": taza_rota, "logro": logro, "elegante": elegante, "descenso": descenso, "calidez": calidez, "silbido-western": silbido_western, "viento": viento, "acorde-heroe": acorde_heroe, "radar": radar, "misterio": misterio, "grillo": grillo, "ultrasonido": ultrasonido, "cinta": cinta, "campo-fuerza": campo_fuerza, "subgrave": subgrave, "soldadura": soldadura, "zumbido-grave": zumbido_grave, "tension": tension, "lluvia-fuerte": lluvia_fuerte, "trueno": trueno, "chapoteo": chapoteo, "pasos-charco": pasos_charco, "piano-grave": piano_grave, "ladrido": ladrido, "arranque": arranque, "tambor": tambor, "olas": olas, "fuego": fuego, "mazo": mazo, "bocina-vapor": bocina_vapor, "percusion-egipcia": percusion_egipcia, "asombro": asombro, "caja-musica": caja_musica, "pad-calmo": pad_calmo, "lija": lija, "escaner": escaner, "cristal": cristal, "gota-blip": gota_blip, "brisa": brisa, "agua-canilla": agua_canilla, "cepillo": cepillo, "piano-calido": piano_calido, "hoja-papel": hoja_papel, "pasos-pasto": pasos_pasto, "carga-energia": carga_energia, "resorte": resorte, "tictac-digital": tictac_digital, "notas-calmas": notas_calmas, "hielo-cruje": hielo_cruje, "alarma-suave": alarma_suave, "jadeo": jadeo, "arpegio-electrico": arpegio_electrico, "clics-nerviosos": clics_nerviosos, "acorde-sereno": acorde_sereno, "cuerdas-pulsadas": cuerdas_pulsadas}

if __name__ == "__main__":
    carpeta = sys.argv[1]
    for nombre in sys.argv[2:] or EFECTOS:
        guardar(f"{carpeta}/{nombre}.wav", EFECTOS[nombre]())
        print("✔", nombre)
