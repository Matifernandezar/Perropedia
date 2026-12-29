"""Estudio Blender/Cycles por código: escena limpia, materiales, mallas, pelo, luces y render."""
import os, time
import bpy, numpy as np
from mathutils import Matrix, Vector


def limpiar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def configurar(ancho=1080, alto=1920, escala=100, muestras=32, hilos=0, rebotes=4, persistente=True):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    c = s.cycles
    c.device = "CPU"
    c.samples = muestras
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.03
    c.adaptive_min_samples = max(8, muestras // 3)
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.denoising_prefilter = "FAST"
    c.max_bounces = rebotes + 2
    c.diffuse_bounces = 2
    c.glossy_bounces = 3
    c.transmission_bounces = rebotes + 2
    c.transparent_max_bounces = 6
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.blur_glossy = 0.6
    c.sample_clamp_indirect = 4
    r = s.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = ancho, alto, escala
    r.use_persistent_data = persistente
    r.threads_mode = "FIXED" if hilos else "AUTO"
    if hilos:
        r.threads = hilos
    r.film_transparent = False
    if s.get("colores_vivos"):  # escenas con luz de color: AgX lava los cian y los ámbar
        s.view_settings.view_transform = "Khronos PBR Neutral"
    else:
        s.view_settings.view_transform = "AgX"
        s.view_settings.look = "AgX - Medium High Contrast"
    return s


# ---------- materiales ----------
def mat(nombre, color=(0.8, 0.8, 0.8), rug=0.5, atributo=None, **kw):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rug
    for k, v in kw.items():
        b.inputs[k.replace("_", " ")].default_value = v
    if atributo:
        a = m.node_tree.nodes.new("ShaderNodeAttribute")
        a.attribute_name = atributo
        m.node_tree.links.new(a.outputs["Color"], b.inputs["Base Color"])
    return m


def mat_agua(nombre="agua", tinte=(0.93, 0.985, 1.0), rug=0.0):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    g = nt.nodes.new("ShaderNodeBsdfGlass")
    g.inputs["Color"].default_value = (*tinte, 1)
    g.inputs["IOR"].default_value = 1.333
    g.inputs["Roughness"].default_value = rug
    t = nt.nodes.new("ShaderNodeBsdfTransparent")
    t.inputs["Color"].default_value = (*tinte, 1)
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx = nt.nodes.new("ShaderNodeMixShader")  # la sombra del agua es clara (sin cáusticas)
    nt.links.new(lp.outputs["Is Shadow Ray"], mx.inputs[0])
    nt.links.new(g.outputs[0], mx.inputs[1])
    nt.links.new(t.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs[0])
    return m


def mat_pelo(nombre="pelo", rug=0.42, transl=0.22):
    """Pelo: Principled + algo de translúcido (borde encendido a contraluz). 4 veces más rápido y con menos ruido que el
    Principled Hair, y el color sale más vivo."""
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value = rug
    b.inputs["Specular IOR Level"].default_value = 0.35
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_name = "col"
    nt.links.new(a.outputs["Color"], b.inputs["Base Color"])
    if transl:
        t = nt.nodes.new("ShaderNodeBsdfTranslucent")
        nt.links.new(a.outputs["Color"], t.inputs["Color"])
        x = nt.nodes.new("ShaderNodeMixShader")
        x.inputs[0].default_value = transl
        nt.links.new(b.outputs[0], x.inputs[1])
        nt.links.new(t.outputs[0], x.inputs[2])
        nt.links.new(x.outputs[0], nt.nodes["Material Output"].inputs[0])
    return m


def mat_luz(nombre, color, fuerza):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*color, 1)
    e.inputs[1].default_value = fuerza
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


# ---------- geometría ----------
def colgar(ob, padre=None):
    bpy.context.scene.collection.objects.link(ob)
    if padre:
        ob.parent = padre
    return ob


def poner_malla(me, v, c, col=None, suave=True):
    v = np.asarray(v, np.float32)
    c = np.asarray(c, np.int32)
    if len(me.vertices) == len(v) and len(me.polygons) == len(c):
        me.vertices.foreach_set("co", v.ravel())
    else:
        me.clear_geometry()
        k = c.shape[1]
        me.vertices.add(len(v))
        me.vertices.foreach_set("co", v.ravel())
        me.loops.add(c.size)
        me.loops.foreach_set("vertex_index", c.ravel())
        me.polygons.add(len(c))
        me.polygons.foreach_set("loop_start", np.arange(0, c.size, k, dtype=np.int32))
        me.update(calc_edges=True)
        if suave:
            me.polygons.foreach_set("use_smooth", np.ones(len(c), bool))
    if col is not None:
        a = me.attributes.get("col") or me.attributes.new("col", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.concatenate([np.asarray(col, np.float32), np.ones((len(v), 1), np.float32)], 1).ravel())
    me.update()


def malla_ob(nombre, v, c, material, col=None, padre=None, suave=True):
    me = bpy.data.meshes.new(nombre)
    poner_malla(me, v, c, col, suave)
    me.materials.append(material)
    return colgar(bpy.data.objects.new(nombre, me), padre)


def pelo_ob(nombre, H, col, radio, material, padre=None, punta=0.15):
    """H: (hebras, puntos, 3). `radio`: número o arreglo por hebra (en unidades locales)."""
    m, k, _ = H.shape
    cu = bpy.data.hair_curves.new(nombre)
    cu.add_curves([k] * m)
    cu.attributes["position"].data.foreach_set("vector", H.astype(np.float32).ravel())
    ra = cu.attributes.get("radius") or cu.attributes.new("radius", "FLOAT", "POINT")
    u = np.linspace(0, 1, k)
    per = (1 - u**1.8) * (1 - punta) + punta
    R = np.broadcast_to(np.asarray(radio, np.float32).reshape(-1, 1), (m, 1)) * per[None]
    ra.data.foreach_set("value", R.astype(np.float32).ravel())
    a = cu.attributes.new("col", "FLOAT_COLOR", "CURVE")
    a.data.foreach_set("color", np.concatenate([np.clip(col, 0.001, 0.98), np.ones((m, 1))], 1).astype(np.float32).ravel())
    cu.materials.append(material)
    return colgar(bpy.data.objects.new(nombre, cu), padre)


def esfera(nu=48, nv=24):
    u = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    v = np.linspace(0.0001, np.pi - 0.0001, nv)
    V, U = np.meshgrid(v, u, indexing="ij")
    P = np.stack([np.sin(V) * np.cos(U), np.sin(V) * np.sin(U), np.cos(V)], -1).reshape(-1, 3)
    i = np.arange(nu * nv).reshape(nv, nu)
    q = np.stack([i[:-1], i[1:], np.roll(i, -1, 1)[1:], np.roll(i, -1, 1)[:-1]], -1).reshape(-1, 4)
    return P, q


def torno(perfil, nu=128):
    """Sólido de revolución: perfil [(r, z), …]."""
    pr = np.asarray(perfil, float)
    u = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    P = np.stack([pr[:, 0][:, None] * np.cos(u), pr[:, 0][:, None] * np.sin(u), np.repeat(pr[:, 1][:, None], nu, 1)], -1).reshape(-1, 3)
    i = np.arange(len(pr) * nu).reshape(len(pr), nu)
    q = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)
    return P, q


# ---------- luces y cámara ----------
def luz_area(pos, hacia, tam, fuerza, color=(1, 1, 1), forma="RECTANGLE", tam_y=None, visible=True):
    l = bpy.data.lights.new("area", "AREA")
    l.shape, l.size, l.size_y, l.energy, l.color = forma, tam, tam_y or tam, fuerza, color
    o = colgar(bpy.data.objects.new("area", l))
    o.location = pos
    o.rotation_euler = (Vector(hacia) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = visible
    return o


def mundo(arriba=(0.5, 0.6, 0.8), abajo=(0.2, 0.15, 0.1), fuerza=0.5):
    w = bpy.data.worlds.new("mundo")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputWorld")
    b = nt.nodes.new("ShaderNodeBackground")
    b.inputs[1].default_value = fuerza
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    r = nt.nodes.new("ShaderNodeValToRGB")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs[1].default_value, mr.inputs[2].default_value = -0.6, 0.8
    r.color_ramp.elements[0].color = (*abajo, 1)
    r.color_ramp.elements[1].color = (*arriba, 1)
    nt.links.new(tc.outputs["Generated"], sp.inputs[0])
    nt.links.new(sp.outputs[2], mr.inputs[0])
    nt.links.new(mr.outputs[0], r.inputs[0])
    nt.links.new(r.outputs[0], b.inputs[0])
    nt.links.new(b.outputs[0], o.inputs[0])


def camara(pos, hacia, lente=50, foco=None, fstop=2.8, rodar=0.0):
    s = bpy.context.scene
    if not s.camera:
        c = bpy.data.cameras.new("cam")
        s.camera = colgar(bpy.data.objects.new("cam", c))
        c.sensor_fit = "VERTICAL"
        c.sensor_height = 36
        c.clip_start = 0.01
    o = s.camera
    o.location = pos
    q = (Vector(hacia) - Vector(pos)).to_track_quat("-Z", "Y")
    o.rotation_euler = (q.to_matrix() @ Matrix.Rotation(rodar, 3, "Z")).to_euler()
    o.data.lens = lente
    o.data.dof.use_dof = foco is not None
    if foco is not None:
        o.data.dof.focus_distance = (Vector(foco) - Vector(pos)).length if not np.isscalar(foco) else foco
        o.data.dof.aperture_fstop = fstop
    return o


def region(x0=0, y0=0, x1=1, y1=1):
    """Solo renderiza ese recorte (0..1, y desde abajo); el resto queda negro/transparente."""
    r = bpy.context.scene.render
    r.use_border = (x0, y0, x1, y1) != (0, 0, 1, 1)
    r.use_crop_to_border = r.use_border
    r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = x0, y0, x1, y1


def render(archivo):
    s = bpy.context.scene
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.render.image_settings.compression = 20
    s.render.filepath = os.path.abspath(archivo)
    t = time.time()
    fd = os.dup(1)
    nul = os.open(os.devnull, os.O_WRONLY)
    os.dup2(nul, 1)
    try:
        bpy.ops.render.render(write_still=True)
    finally:
        os.dup2(fd, 1)
        os.close(nul)
    return time.time() - t
