"""Agua y lengua para el gato 3D: superficie del plato con ondas, columna de agua que sube pegada a la lengua, corte de la
columna, gotas, y la lengua en «J» que toca con la cara de arriba de la punta. 1 unidad = 10 cm."""
import numpy as np
import gato3d as g
from gato3d import A, suave


# ---------- lengua (curva en el plano x–z, el gato mira a +x) ----------
def curva_lengua(B0, M, z_obj, rulo=1.0, n_in=14, n_out=46, x_ade=0.0):
    """Centro de la lengua desde la garganta `B0`, por el borde del labio `M`, hasta que el punto más bajo de la «J»
    quede a la altura `z_obj` (si es más alto que la boca, la lengua queda adentro)."""
    d0 = M - B0
    f0 = np.arctan2(d0[2], d0[0])
    s = np.linspace(0, 1, n_out)

    def hacer(L):
        k = np.clip(L / 0.16, 0, 1)
        fin = np.radians(-100 + x_ade)
        fi = f0 + (fin - f0) * suave(s, 0.0, 0.50) * k + np.radians(-92) * rulo * suave(s, 0.56, 0.98) * k
        ds = L / (n_out - 1)
        x = np.concatenate([[0], np.cumsum(np.cos((fi[1:] + fi[:-1]) / 2) * ds)])
        z = np.concatenate([[0], np.cumsum(np.sin((fi[1:] + fi[:-1]) / 2) * ds)])
        return np.stack([M[0] + x, np.full(n_out, M[1]), M[2] + z], 1), fi

    lo, hi = 0.004, 0.62
    for _ in range(30):
        L = (lo + hi) / 2
        P, fi = hacer(L)
        gr = 0.026 * np.clip(L / 0.16, 0.2, 1)
        if (P[:, 2] - gr).min() > z_obj:
            lo = L
        else:
            hi = L
    P, fi = hacer(lo)
    t = np.linspace(0, 1, n_in, endpoint=False)[:, None]
    C = np.concatenate([B0 + d0 * t, P])
    F = np.concatenate([np.full(n_in, f0), fi])
    return C, F, lo


def malla_lengua(C, F, ancho=0.100, grosor=0.018, nu=36, surco=0.45):
    """Superficie de la lengua; devuelve vértices, caras, color, punto más bajo (cara de arriba de la punta) y papilas."""
    n = len(C)
    seg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    d = seg[-1] - seg  # distancia a la punta
    w = ancho * np.sqrt(np.clip(1 - (1 - np.clip(d / 0.085, 0, 1)) ** 2, 0, 1)) * (0.90 + 0.25 * suave(d, 0.05, 0.40)) + 0.0015
    th = grosor * (0.35 + 0.65 * suave(d, 0.0, 0.06)) * (1 + 0.5 * suave(d, 0.15, 0.45)) + 0.001
    dor = np.stack([-np.sin(F), 0 * F, np.cos(F)], 1)  # cara de arriba de la lengua
    psi = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    a = np.sign(np.cos(psi)) * np.abs(np.cos(psi)) ** 0.8
    b = np.sign(np.sin(psi)) * np.abs(np.sin(psi)) ** 0.8
    V = []
    for i in range(n):
        up = b * th[i]
        up = np.where(b > 0, up - surco * th[i] * np.exp(-((a / 0.30) ** 2)) * suave(d[i], 0.13, 0.24), up)
        cuenco = 0.20 * w[i] * a**2 * suave(d[i], 0.12, 0.24)
        V.append(C[i] + np.outer(a * w[i], A(0, 1, 0)) + np.outer(up + cuenco, dor[i]))
    V = np.concatenate(V)
    k = np.arange(n * nu).reshape(n, nu)
    q = np.stack([k[:-1], np.roll(k, -1, 1)[:-1], np.roll(k, -1, 1)[1:], k[1:]], -1).reshape(-1, 4)
    V = np.concatenate([V, C[-1:]])
    tapa = np.stack([k[-1], np.roll(k[-1], -1), np.full(nu, n * nu), np.full(nu, n * nu)], 1)
    dd = np.concatenate([np.repeat(d, nu), [0]])[:, None]
    lado = np.concatenate([np.tile(b, n), [0]])[:, None]
    rosa, claro, osc = A(0.80, 0.25, 0.24), A(0.86, 0.36, 0.33), A(0.62, 0.15, 0.16)
    col = rosa * (1 - suave(-dd, -0.12, 0)) + claro * suave(-dd, -0.12, 0)
    col = col * (0.93 + 0.07 * lado) * (1 - 0.25 * suave(dd, 0.3, 0.6)) + osc * 0.12 * suave(dd, 0.3, 0.6)
    zb = C[:, 2] - 0.5 * th
    i = int(np.argmin(zb))
    # centro de la zona apoyada (no solo el punto más bajo): ahí cuelga el agua
    pe = np.exp(-(zb - zb[i]) / 0.007) * (np.arange(n) > n // 3)
    Q = (C * pe[:, None]).sum(0) / pe.sum()
    Q[2] = zb[i] + 0.1 * th[i]
    # papilas: conitos en la cara de arriba, lejos de la punta (la punta es lisa)
    Pv, Pq = [], []
    r = np.random.default_rng(3)
    dist = np.arange(0.150, min(0.44, seg[-1] * 0.8), 0.0125)
    for jj, dj in enumerate(dist):
        ii = np.interp(dj, d[::-1], np.arange(n)[::-1])
        i0 = int(ii)
        fr = ii - i0
        i1 = min(n - 1, i0 + 1)
        c0, fi = C[i0] * (1 - fr) + C[i1] * fr, F[i0] * (1 - fr) + F[i1] * fr
        do, ta = A(-np.sin(fi), 0, np.cos(fi)), A(np.cos(fi), 0, np.sin(fi))
        wi, ti = np.interp(ii, np.arange(n), w), np.interp(ii, np.arange(n), th)
        for u in np.linspace(-0.80, 0.80, 17) + (jj % 2) * 0.05 + r.normal(size=17) * 0.012:
            tam = 0.0036 * suave(dj, 0.14, 0.26) * r.uniform(0.75, 1.25)
            if tam < 5e-4:
                continue
            dj2 = dj + r.normal() * 0.002
            h = np.sqrt(max(0, 1 - abs(u) ** 2.5)) ** 0.8
            sv = suave(dj, 0.13, 0.24)
            su = ti * (h - surco * sv * np.exp(-((u / 0.30) ** 2))) + 0.20 * sv * wi * u * u
            o = c0 + A(0, 1, 0) * u * wi + do * (su - 0.001) - ta * (dj2 - dj)
            punta = o + do * tam * 1.7 - ta * tam * 1.7
            an = np.linspace(0, 2 * np.pi, 6, endpoint=False)
            base = o + np.outer(np.cos(an) * tam * 0.75, A(0, 1, 0)) + np.outer(np.sin(an) * tam * 0.75, ta)
            b0 = len(Pv) and sum(len(x) for x in Pv)
            Pv.append(np.concatenate([base, punta[None]]))
            Pq.append(np.stack([np.arange(6), np.roll(np.arange(6), -1), np.full(6, 6), np.full(6, 6)], 1) + b0)
    pap = (np.concatenate(Pv), np.concatenate(Pq)) if Pv else None
    return V, np.concatenate([q, tapa]), np.clip(col, 0, 1), Q, pap


# ---------- agua ----------
def ondas(r, focos, k=62.0):
    """focos: lista de (edad en cuadros, amplitud). Tren de ondas que se abre y se apaga."""
    h = np.zeros_like(r)
    for ed, am in focos:
        if ed <= 0:
            continue
        c = 0.0052
        fr = c * ed
        env = np.exp(-(((r - fr * 0.72) / (0.035 + 0.38 * fr)) ** 2)) * np.exp(-ed / 95) / np.sqrt(1 + r / 0.06)
        h += am * env * np.cos(k * (r - fr) * (0.75 + 0.25 * np.exp(-r / 0.2)))
    return h


def superficie(bx, by, R, z0, perfil, focos=(), nt=150, nr=120, r0=0.0, temb=0.0, fase=0.0, ovalo=1.25):
    """Malla única: columna (o montículo) + superficie del plato. `perfil`: (radios, alturas, corrimiento x) de arriba a
    abajo; termina casi horizontal y de ahí sigue la superficie hasta el borde del plato (radio R, centrado en 0,0)."""
    rp, zp, xp = perfil
    th = np.linspace(0, 2 * np.pi, nt, endpoint=False)
    ct, st = np.cos(th), np.sin(th)
    off = bx * ct + by * st
    rmax = -off + np.sqrt(np.maximum(R * R - (bx * bx + by * by) + off * off, 1e-9))
    u = np.linspace(0, 1, nr + 1)[1:] ** 1.5
    n1 = len(rp)
    P = np.empty((n1 + nr, nt, 3))
    H = zp.max() - z0 + 1e-9
    for i in range(n1):
        ze = np.clip((zp[i] - z0) / H, 0, 1)
        ov = 1 + (ovalo - 1) * suave(ze, 0.55, 1.0)
        wob = 1 + temb * ze * (1 - ze) * 4 * np.sin(2 * th + fase + 5 * ze) if temb else 1
        rr = rp[i] * wob
        P[i, :, 0] = bx + xp[i] + rr * ct
        P[i, :, 1] = by + rr * st * ov
        P[i, :, 2] = zp[i] + ondas(np.full(nt, rp[i]), focos) * (1 - suave(ze, 0.0, 0.05))
    rb, zb = rp[-1], zp[-1]
    for j in range(nr):
        rr = rb + (rmax - rb) * u[j]
        P[n1 + j, :, 0] = bx + rr * ct
        P[n1 + j, :, 1] = by + rr * st
        P[n1 + j, :, 2] = z0 + (zb - z0) * np.exp(-(rr - rb) / 0.05) + ondas(rr, focos) * (1 - 0.6 * suave(rr / rmax, 0.9, 1))
    k = np.arange((n1 + nr) * nt).reshape(n1 + nr, nt)
    q = np.stack([k[:-1], k[1:], np.roll(k, -1, 1)[1:], np.roll(k, -1, 1)[:-1]], -1).reshape(-1, 4)
    V = P.reshape(-1, 3)
    # tapa de arriba
    V = np.concatenate([V, P[0].mean(0)[None]])
    c = len(V) - 1
    tapa = np.stack([k[0], np.roll(k[0], -1), np.full(nt, c), np.full(nt, c)], 1)
    return V, np.concatenate([q, tapa])


def perfil_columna(H, cuello, arriba, z0, dx=0.0, lam_b=0.022, lam_t=0.055, n=96, estr=0.0, z_estr=0.42, capilar=0.0, fase=0.0, abraza=0.030):
    """Columna de altura H: arriba abraza la punta de la lengua (casquete de alto `abraza`), cuello fino y base que se
    abre en menisco."""
    ze = np.concatenate([np.linspace(1, 0.06, n - 22), np.geomspace(0.055, 0.003, 22)])
    r = cuello + (arriba - cuello) * np.exp(-(1 - ze) * H / lam_t) + lam_b * (-np.log(np.clip(1 - (1 - ze) ** 4.5, 1e-4, 1)))
    if estr:  # estrangulamiento antes de cortarse
        r = r * (1 - estr * np.exp(-(((ze - z_estr) / 0.17) ** 2)))
    if capilar:
        r = r * (1 + capilar * np.sin(ze * H * 95 + fase) * ze * (1 - ze) * 4)
    z = z0 + H * ze
    x = dx * suave(ze, 0.0, 1.0)
    ang = np.linspace(np.pi / 2 * 0.97, 0, 14, endpoint=False)
    r = np.concatenate([arriba * np.cos(ang) ** 0.9, r])
    z = np.concatenate([z0 + H + abraza * np.sin(ang), z])
    x = np.concatenate([np.full(14, dx), x])
    return np.maximum(r, 0.0006), z, x


def perfil_monte(h, w, z0, n=60):
    """Montículo (h > 0) o hoyo (h < 0) redondeado, para después de que la columna se corta."""
    r = np.linspace(0.0005, w * 2.6, n)
    return r, z0 + h * np.exp(-((r / w) ** 2)), np.zeros(n)


def gota(c, r, estira=1.0, nu=28, nv=18):
    import estudio as e

    P, q = e.esfera(nu, nv)
    P = P * r
    P[:, 2] *= estira
    P[:, :2] /= np.sqrt(estira)
    return P + A(*c), q


def colgante(Q, l, ancho, dx=0.0, nt=48, n=40, ovalo=1.15):
    """Agua que quedó colgada de la lengua: gota redonda de largo l que nace un poco adentro de la lengua."""
    ze = np.linspace(0, 1, n)
    r = ancho * np.sqrt(np.clip(1 - (2 * ze - 1) ** 2, 0, 1)) * (1 - 0.30 * ze)
    r = np.maximum(r, 0.0004)
    th = np.linspace(0, 2 * np.pi, nt, endpoint=False)
    z = Q[2] + 0.35 * l - 1.35 * l * ze
    P = np.stack([Q[0] + dx * ze[:, None] ** 2 + r[:, None] * np.cos(th), Q[1] + ovalo * r[:, None] * np.sin(th), np.repeat(z[:, None], nt, 1)], -1)
    k = np.arange(n * nt).reshape(n, nt)
    q = np.stack([k[:-1], k[1:], np.roll(k, -1, 1)[1:], np.roll(k, -1, 1)[:-1]], -1).reshape(-1, 4)
    V = np.concatenate([P.reshape(-1, 3), P[0].mean(0)[None], P[-1].mean(0)[None]])
    t1 = np.stack([k[0], np.roll(k[0], -1), np.full(nt, n * nt), np.full(nt, n * nt)], 1)
    t2 = np.stack([np.roll(k[-1], -1), k[-1], np.full(nt, n * nt + 1), np.full(nt, n * nt + 1)], 1)
    return V, np.concatenate([q, t1, t2])
