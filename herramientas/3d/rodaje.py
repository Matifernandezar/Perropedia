"""Rodaje de tomas 3D: corre las `Toma` de un módulo y guarda los cuadros. Se puede cortar y seguir (saltea lo hecho).

  python rodaje.py tomas_crias <carpeta> <toma>[,<toma>…] [--escala 100] [--spp 6] [--hilos 2] [--paso 2] [--cuadros 0,20]
  python rodaje.py tomas_crias <carpeta> <toma> --blend <archivo.blend>      (guarda la escena animada para abrirla en Blender)

Después `montar.sh <carpeta> <recursos> <toma> 2` arma el MP4 (con cuadros intermedios)."""
import sys, os, time, argparse, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
import estudio as e


def guardar_blend(t, archivo):
    """Escena editable: cámara, luces y objetos con claves en todos los cuadros. La malla que se deforma (cuerpo, pelo, boca) queda
    en la pose del cuadro del medio: moverla de verdad sigue siendo cosa del código."""
    s = bpy.context.scene
    s.frame_start, s.frame_end, s.render.fps = 0, t.n - 1, 15
    for i in range(t.n):
        t.cuadro(i)
        s.camera.data.shift_y = -t.sube
        for o in s.objects:
            if o.type in {"CAMERA", "LIGHT", "MESH", "EMPTY", "CURVES", "CURVE"}:
                for p in ("location", "rotation_euler", "scale"):
                    o.keyframe_insert(p, frame=i)
        s.camera.data.keyframe_insert("shift_y", frame=i)
        s.camera.data.dof.keyframe_insert("focus_distance", frame=i)
    t.cuadro(t.n // 2)
    s.frame_set(t.n // 2)
    archivo = os.path.abspath(archivo)
    os.makedirs(os.path.dirname(archivo), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=archivo, compress=True)
    print("guardado", archivo, os.path.getsize(archivo) // 1024, "KB", flush=True)


class Toma:
    n = 60
    rebotes = 3
    sube = 0.0
    paso = None

    def armar(self):
        pass

    def cuadro(self, i):
        pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("modulo")
    ap.add_argument("carpeta")
    ap.add_argument("tomas")
    ap.add_argument("--escala", type=int, default=100)
    ap.add_argument("--spp", type=int, default=6)
    ap.add_argument("--hilos", type=int, default=0)
    ap.add_argument("--paso", type=int, default=1)
    ap.add_argument("--cuadros")
    ap.add_argument("--dens", type=float, default=1.0)
    ap.add_argument("--rebote-difuso", type=int, default=1)
    ap.add_argument("--parte", default="0/1", help="k/n: reparte los cuadros entre n procesos")
    ap.add_argument("--blend", help="guarda la escena editable en ese archivo, sin renderizar (conviene --dens 0.08)")
    a = ap.parse_args()
    os.environ["DENS"] = str(a.dens)
    mod = importlib.import_module(a.modulo)
    k, n = [int(x) for x in a.parte.split("/")]
    for nombre in a.tomas.split(","):
        d = os.path.join(a.carpeta, nombre)
        os.makedirs(d, exist_ok=True)
        t = mod.TOMAS[nombre]()
        paso = 1 if a.paso == 1 else t.paso or a.paso
        lista = [int(x) for x in a.cuadros.split(",")] if a.cuadros else sorted({*range(0, t.n, paso), t.n - 1})[k::n]
        arch = lambda i: os.path.join(d, f"{i:04d}.png")
        faltan = [i for i in lista if a.cuadros or not os.path.exists(arch(i))]
        if not faltan and not a.blend:
            print(nombre, "ya estaba", flush=True)
            continue
        t0 = time.time()
        e.limpiar()
        t.armar()
        e.configurar(720, 1280, a.escala, a.spp, rebotes=t.rebotes, hilos=a.hilos)
        bpy.context.scene.cycles.use_light_tree = True
        bpy.context.scene.cycles.diffuse_bounces = a.rebote_difuso
        bpy.context.scene.cycles.adaptive_min_samples = 0
        if a.blend:
            guardar_blend(t, a.blend)
            continue
        t1 = time.time()
        for i in faltan:
            if os.path.exists(arch(i)) and not a.cuadros:
                continue
            t.cuadro(i)
            bpy.context.scene.camera.data.shift_y = -t.sube
            tmp = arch(i) + f".{k}.tmp.png"
            e.render(tmp)
            os.replace(tmp, arch(i))
        print(f"{nombre}: {len(faltan)} cuadros, armado {t1 - t0:.0f} s, {(time.time() - t1) / len(faltan):.1f} s por cuadro", flush=True)


if __name__ == "__main__":
    main()
