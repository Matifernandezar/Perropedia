# 3D de estudio por código (Blender + Cycles, sin abrir Blender)

Todo se arma con Python: personajes, pelo, escenarios, luces y cámaras. No hay modelos bajados.

## Preparar (una vez por sesión; ~1,2 GB, fuera del repo)
```bash
python3.13 -m venv ~/bl && ~/bl/bin/pip install -q bpy==5.3.1 numpy scipy scikit-image pillow
```
`bpy` es Blender completo como paquete de Python. El aviso «CUEW initialization failed» es normal: no hay placa de video. Motor: **Cycles**. EEVEE se cae en la nube.

## Archivos
| Archivo | Qué hace |
|---|---|
| `rodaje.py` | Corre las `Toma` de un módulo y guarda los cuadros. Saltea lo hecho. `--blend` guarda la escena editable |
| `estudio.py` | Escena, materiales (`mat`, `mat_agua`, `mat_pelo`, `mat_luz`), luces, cámara con foco y render |
| `escenarios3d.py` | `living(…)`, `oscuro()` (fondo de estudio), `pasto`, `caja`, `bola`, `tubo`, `torno`, `plano`, `almohadon`, `alfombra`, `canasta`; materiales `mat_ruido`, `_tela` |
| `cosas3d.py` | `Boca` (lengua que jadea, encías), `Mano` (con manga y paño), `Toalla`, `ventilador`, `Celular`, `hielera`, `jeringa`, `cuarto_fresco()`, `consultorio()`, `puerta_auto()` |
| `agua3d.py` | Superficie con ondas, gotas y columna de agua |
| `gato3d.py`, `michi3d.py`, `felinos.py` | `gato3d.py` tiene las funciones de volumen y pelo que usa el perro. Los otros dos son heredados; no son personajes de este canal |
| `caninos.py` | **El perro:** `Perro(ficha)`, fichas `FAMILIA`, poses `POSES`, `mezclar`, `con`, `pose_marcha` |
| `acciones_perro.py` | **Sus animaciones**, por capas: `S = neutro("sentado"); vivir(S, t); jadear(S, t); actuar(D, S)` |
| `escenarios_perro.py` | **Escenarios y objetos** a escala del perro: parque, vereda, patio, living, consultorio, estudio |
| `maquetas_perro.py` | Maquetas didácticas **opacas**: hocico largo y corto cortados por la mitad, con mueble de exhibición |
| `emergencia_perro.py` | Calor y primeros auxilios: pelo mojado, chorro, gotas, charco, manguera, toalla, fichas con número, teléfono en mano, ventilador de pie, patio con toldo, manta de camilla |
| `tomas_calor.py` | Episodio «Golpe de calor» (15 tomas + portada) |
| `tomas_perro.py` | **22 tomas listas**; buen punto de partida para las de un video |
| `rapidos.py` | Lista los tramos con movimiento rápido, que necesitan todos los cuadros reales; `--faltan <toma>` da los cuadros listos para `rodaje.py --cuadros` |
| `montar.sh` | PNG → MP4 de 1080×1920; con `k = 2` agrega un cuadro intermedio |

## Usar
Cada video tiene su módulo `tomas_<tema>.py` con `class MiToma(Toma)` (`n` cuadros, `armar()`, `cuadro(i)`, `sube` para correr el encuadre) y un diccionario `TOMAS`.
```bash
cd herramientas/3d
~/bl/bin/python rodaje.py tomas_cola prueba gancho --escala 34 --spp 4 --dens 0.4 --cuadros 40   # vista rápida
~/bl/bin/python rodaje.py tomas_cola fin gancho --hilos 2 --paso 2 --spp 6 --escala 90           # final (base 720×1280)
~/bl/bin/python rodaje.py tomas_cola fin gancho --dens 0.08 --blend ../../producciones/<id>/blender/gancho.blend
bash montar.sh fin ../../producciones/<id>/recursos/3d gancho 2                                  # → 3d-gancho.mp4
```
1 unidad = 10 cm; el personaje mira a +x; piso en z = 0. En Remotion: `Montaje3D` del kit, enganchado a la voz con `useMomento`.

En el `.blend`, cámara, luces y objetos llevan claves en todos los cuadros. Lo que se deforma (cuerpo, pelo, boca) queda en la pose del cuadro del medio.

## Tiempos (4 núcleos, sin placa, 720×1280)
Con un animal con pelo, ≈ 15 s por cuadro; sin animal, ≈ 8 s. Dos procesos con `--hilos 2` rinden un poco más que uno con 4. Siempre en segundo plano y probando antes un cuadro por toma. Una tarea en segundo plano dura 2 horas como máximo: relanzar el mismo comando sigue donde quedó.

## Trampas
- El perro mide 2,45 a la cruz en sus unidades; `tamano` lo lleva al mundo (mediano 2,0 → 4,9). El `living` de `escenarios3d.py` es a escala de gato: usar `living_dia`.
- `POSES` guarda `cab` (cabeza) en unidades del perro: si la cabeza queda lejos, el cuello la trae solo.
- Cola, trote, sacudida y ladrido van a 30 cuadros reales (`montar.sh … 1`). Lo lento (`fps = 15`), con `k = 2`.
- `dens` 0,1 para probar, 0,3 para mirar, 0,7 para el final: el grosor del pelo se compensa solo.
- Pelo con «Principled Hair»: 4 veces más lento y con más ruido. Usar `mat_pelo`.
- Vidrio o agua negros: caras hacia adentro. Invertir con `q[:, ::-1]` (pasa con `torno`).
- Ojos de frente: usar `mirar_a`; con `mirar` fijo cada ojo mira para su lado.
- Los subtítulos van en y ≈ 1430: usar `sube` en la toma para correr el encuadre sin deformar.
- Colores de luz lavados: `s["colores_vivos"] = 1` antes de `configurar()`.
- Movimientos rápidos con `--paso 2`: el cuadro intermedio sale con «fantasmas». Renderizar esos cuadros de verdad (`rapidos.py <carpeta> --faltan <toma>`) y volver a montar; `biblioteca.sh` ya lo hace solo.
- Menos de `--escala 90` en el final se ve blando.
- Un clip que avanza menos de un cuadro por cuadro de video se ve a tirones: dar más índices o más cuadros intermedios.
