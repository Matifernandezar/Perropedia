#!/usr/bin/env python3
"""Revisa un prompt de producción de Perropedia: estructura exacta, texto limpio para la voz, duración, escenas y cierre.

  python3 validar_prompt.py <prompt.md>

ERROR = hay que corregirlo (sale con código 1). AVISO = mirarlo y decidir. No comprueba que las fuentes digan lo que el guion afirma.
"""
import re
import sys
import unicodedata

SECCIONES = [
    "## 1. GUION COMPLETO PARA LA VOZ (LISTO PARA ELEVENLABS)",
    "## 2. HISTORIA Y ANIMACIONES (ESCENA POR ESCENA · BLENDER 3D)",
    "## 3. DISEÑO SONORO Y SUBTÍTULOS",
    "## 4. MARCA Y CIERRE",
    "## 5. CRITERIO EDITORIAL",
]
CAMPOS = ["Título del episodio", "Formato y duración", "Voz", "Estética", "Estructura"]
CIERRE = (
    "Entregá el MP4 con la marca incorporada y el proyecto editable (`.blend` + Remotion). Revisá legibilidad, zonas seguras "
    "y sincronía con el audio real. No publiques ni programes nada."
)
ARRANQUES = ["sabias que", "alguna vez te preguntaste", "te preguntaste alguna vez", "alguna vez pensaste", "en este video", "hoy te", "hola"]
RAYOS = r"rayos? x|radiograf\w*|transl[uú]cid\w*|holograma\w*|hologr[aá]fic\w*|wireframe|esqueleto \w*(?:brill|lumin)\w*"
NIEGA = r"\b(sin|nada de|ni|no|prohibid\w*|evitar)\b"
SALUD = r"\b(golpe de calor|intoxic\w*|veneno\w*|t[oó]xic\w*|convulsi\w*|urgencia\w*|emergencia\w*|s[ií]ntoma\w*|enferm\w*|v[oó]mit\w*|fiebre|dolor|se ahoga|no respira|dificultad para respirar)\b"
RITMO = (2.5, 3.0)  # palabras por segundo medidas en el canal hermano
COLA = 2.4  # segundos de placa después de la última palabra


def plano(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return " ".join(re.sub(r"[^\w\s]", " ", s).split())


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    t = open(sys.argv[1], encoding="utf-8").read().replace("\r\n", "\n")
    errores, avisos = [], []

    # Encabezado y secciones
    titulos = [l.strip() for l in t.split("\n") if l.startswith("## ")]
    if titulos != SECCIONES:
        errores.append("Las secciones no son las cinco de la plantilla, en orden y con el título exacto. Hay: " + " | ".join(titulos))
    cabeza = t.split("\n## ")[0]
    for c in CAMPOS:
        if not re.search(rf"\*\*{c}:\*\*\s*\S", cabeza):
            errores.append(f"Falta «{c}» en el encabezado.")
    if "sin rayos x" not in cabeza.lower():
        errores.append("La estética del encabezado tiene que decir «SIN rayos X».")
    if not re.search(r"1080\s*[x×]\s*1920", cabeza) or "30 fps" not in cabeza:
        errores.append("El formato tiene que decir 1080x1920 y 30 fps.")
    if not t.rstrip().endswith(CIERRE):
        errores.append("El prompt no termina con el cierre fijo, palabra por palabra.")
    huecos = [h for h in re.findall(r"\[[^\]\n]*\](?!\()", t) if not re.fullmatch(r"\[F\d+\]", h)]
    if huecos:
        avisos.append("Quedan corchetes que parecen huecos de la plantilla: " + ", ".join(huecos[:5]))

    def seccion(i):
        a = t.find(SECCIONES[i])
        if a < 0:
            return ""
        b = t.find("\n## ", a + 5)
        return t[a + len(SECCIONES[i]) : b if b > 0 else len(t)]

    # Voz
    m = re.search(r"```(?:text)?\n(.*?)\n```", seccion(0), re.S)
    voz = m.group(1).strip() if m else ""
    n = len(voz.split())
    if not voz:
        errores.append("No encontré el bloque de voz (```text … ```) en la sección 1.")
    else:
        if "\n" in voz:
            errores.append("El bloque de voz tiene que ser un solo párrafo corrido.")
        malos = sorted(set(re.findall(r"\S*\d\S*", voz)))
        if malos:
            errores.append("Números sin escribir en letras: " + ", ".join(malos))
        signos = sorted(set(re.findall(r"[\[\](){}*#_<>«»\"“”%°$€&/=+|~^]|[\U0001F000-\U0001FAFF\u2600-\u27BF]", voz)))
        if signos:
            errores.append("Signos que la voz no puede leer: " + " ".join(signos))
        for a in ARRANQUES:
            if plano(voz).startswith(a):
                errores.append(f"Arranque prohibido: «{a}…».")
        gancho = re.split(r"(?<=[.!?…])\s", voz)[0]
        if len(gancho.split()) > 12:
            avisos.append(f"La primera frase tiene {len(gancho.split())} palabras; en 3 a 4 segundos entran unas 12.")
        if not plano(voz).endswith("y seguinos en perropedia"):
            errores.append("El guion tiene que terminar con «y seguinos en Perropedia».")
        if "?" not in voz[-220:]:
            errores.append("Falta la pregunta para comentarios en el cierre.")
        if re.search(r"\bvolvamos\b", voz, re.I):
            avisos.append("«volvamos»: usar «regresemos».")
        corto, largo = n / RITMO[1] + COLA, n / RITMO[0] + COLA
        print(f"Voz: {n} palabras, entre {corto:.0f} y {largo:.0f} s con la placa final.")
        if n < 160 or n > 195:
            errores.append(f"{n} palabras: es difícil que dé 60 a 75 segundos. Apuntá a 170–185.")
        elif not 170 <= n <= 185:
            avisos.append(f"{n} palabras: el rango cómodo es 170–185.")
        dicho = re.search(r"(\d+) palabras", cabeza)
        if dicho and int(dicho.group(1)) != n:
            errores.append(f"El encabezado dice {dicho.group(1)} palabras y el guion tiene {n}.")
        if re.search(SALUD, voz, re.I) and not re.search(r"veterinari", voz, re.I):
            errores.append("Tema de salud y la voz no manda al veterinario.")

    # Escenas
    s2 = seccion(1)
    lineas = [l.strip() for l in s2.split("\n") if l.strip()]
    esc = []
    for l in lineas:
        e = re.match(r"— \*\*Escena (\d+) · ([^*]+?)\.\*\* «([^»]+)»: (.{40,})$", l)
        if e:
            esc.append(e)
        else:
            errores.append("Línea fuera de formato en la sección 2: " + l[:90])
    if [int(e.group(1)) for e in esc] != list(range(1, len(esc) + 1)):
        errores.append("Las escenas no están numeradas de corrido.")
    if voz and plano(" ".join(e.group(3) for e in esc)) != plano(voz):
        a, b = plano(" ".join(e.group(3) for e in esc)).split(), plano(voz).split()
        k = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        errores.append(f"Las frases de las escenas no son el guion completo. Se separan en: escenas «…{' '.join(a[max(0, k - 3) : k + 4])}» / voz «…{' '.join(b[max(0, k - 3) : k + 4])}».")
    if esc and not 7 <= len(esc) <= 10:
        avisos.append(f"{len(esc)} escenas; lo habitual es 7 a 10.")

    # Estética
    for f in re.split(r"(?<=[.;:])\s|\n", t):
        for r in re.finditer(RAYOS, f, re.I):
            banda = r.group(0).lower().startswith("trans") and re.search(r"\b(banda|placa|tarjeta)\b[^.;]*$", f[: r.start()], re.I)
            if not banda and not re.search(NIEGA, f[: r.start()], re.I):
                errores.append(f"Estética prohibida («{r.group(0)}»): {f.strip()[:90]}")

    # Marca y criterio
    if "@perropedia" not in seccion(3).lower():
        errores.append("Falta el usuario @perropedia en la sección 4.")
    s5 = seccion(4)
    fuentes = {f for l in s5.split("\n") if re.search(r"https?://", l) for f in re.findall(r"\[(F\d+)\]", l)}
    if len(fuentes) < 2:
        errores.append("La sección 5 necesita al menos dos fuentes [F1], [F2] con enlace.")
    sueltas = sorted(set(re.findall(r"\[(F\d+)\]", t)) - fuentes)
    if sueltas:
        errores.append("Citadas sin enlace: " + ", ".join(sueltas))
    if "no reemplaza la consulta" not in s5.lower():
        errores.append("Falta el aviso «Contenido educativo. No reemplaza la consulta con un veterinario.»")

    for a in avisos:
        print("AVISO:", a)
    for x in errores:
        print("ERROR:", x)
    print("Listo." if not errores else f"{len(errores)} error(es).")
    sys.exit(1 if errores else 0)


if __name__ == "__main__":
    main()
