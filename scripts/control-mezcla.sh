#!/bin/bash
# Control de mezcla: ¿los efectos tapan la voz? Renderiza SOLO los efectos (imagen oculta, tarda ≈ 1 min) y los compara
# palabra por palabra con recursos/narracion.mp3. Bien: mediana ≥ 13 dB y pocas palabras por debajo de 0 dB.
# Uso: bash scripts/control-mezcla.sh <video>
set -e
ID=$1; W=$(mktemp -d); CLI=node_modules/@remotion/cli/remotion-cli.js
filtro() { grep -v -i "undici\|trace-warn\|docker\|memory\|cgroup" || true; }
node scripts/props-borrador.mjs "$ID" "$W/props.json" 2>&1 | filtro
node $CLI bundle src/index.ts --out-dir="$W/bundle" --public-dir="producciones/$ID/recursos" --log=error 2>&1 | filtro
sed -i 's#</head>#<style>body>div{display:none!important}</style></head>#' "$W/bundle/index.html"
node $CLI render "$W/bundle" VideoNutricion "$W/efectos.wav" --codec=wav --concurrency=2 --log=error --props="$W/props.json" 2>&1 | filtro
python3 - "$ID" "$W/efectos.wav" <<'P'
import subprocess, json, sys
import numpy as np
SR = 16000
def pcm(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-6)
R = f"producciones/{sys.argv[1]}/recursos/"
voz, fx = pcm(R + "narracion.mp3"), pcm(sys.argv[2])
L = json.load(open(R + "palabras.json")); L = L if isinstance(L, list) else L["palabras"]
o = []
for w in L:
    a, b = int(w["inicio"] * SR), int(max(w["fin"], w["inicio"] + 0.12) * SR)
    o.append((float(db(voz[a:b]) - db(fx[a:b])), w["texto"], round(w["inicio"] * 30)))
d = np.array([x[0] for x in o])
print(f"{sys.argv[1]}: voz sobre efectos, mediana {np.median(d):.1f} dB · 5 % peor {np.percentile(d, 5):.1f} dB · palabras tapadas (< 0 dB): {(d < 0).sum()} de {len(d)}")
print("  peores:", ", ".join(f"{t}@{f} {x:.0f}" for x, t, f in sorted(o)[:10]))
n = max(len(voz), len(fx)); m = np.pad(voz, (0, n - len(voz))) + np.pad(fx, (0, n - len(fx)))
print(f"  pico de la mezcla {20 * np.log10(abs(m).max()):.1f} dBFS")
P
rm -rf "$W"
