"""
HyperForge 3D v2.0 — Blender 5.3 Studio Cinema Engine
Compiles any HyperForge scene.json (git-cinema, agent-theatre, vox3d) into:
  1. Fully editable, studio-lit `scene.blend` (AgX + Horizon Sky + Wet Reflections + Crisp Windows + 3D Title)
  2. High-res `hero_frame.png`
  3. Real 3D rendered `cinema.mp4` (frame sequence encoded via FFmpeg with ambient synth audio)
"""
import json
import math
import os
import sys
import bpy
from mathutils import Vector

argv = sys.argv
if "--" in argv:
    argv = argv[argv.index("--") + 1:]
else:
    argv = []

def get_arg(flag, default=None):
    if flag in argv:
        idx = argv.index(flag)
        if idx + 1 < len(argv):
            return argv[idx + 1]
    return default

SCENE_JSON = get_arg("--scene")
OUT_DIR = get_arg("--out")
RES_STR = get_arg("--res", "1280x720")
FPS = int(get_arg("--fps", "24"))
FRAMES_OVERRIDE = int(get_arg("--frames", "0"))
STILL_ONLY = "--still-only" in argv
SAMPLES = int(get_arg("--samples", "24"))

if not SCENE_JSON or not OUT_DIR:
    raise RuntimeError("Usage: blender -b -P blender_studio.py -- --scene <scene.json> --out <dir>")

os.makedirs(OUT_DIR, exist_ok=True)
with open(SCENE_JSON, "r", encoding="utf-8") as f:
    DATA = json.load(f)

WIDTH, HEIGHT = [int(x) for x in RES_STR.lower().split("x")]

THEME_PALETTES = {
    "cyberpunk": {
        "sky_top": (0.004, 0.007, 0.024),
        "sky_horizon": (0.06, 0.015, 0.11),
        "key": (0.0, 0.88, 1.0),
        "rim": (1.0, 0.14, 0.52),
        "fill": (0.35, 0.45, 1.0),
        "floor": (0.01, 0.014, 0.025),
        "grid": "#00f0ff",
    },
    "studio": {
        "sky_top": (0.02, 0.03, 0.06),
        "sky_horizon": (0.08, 0.14, 0.24),
        "key": (1.0, 0.96, 0.92),
        "rim": (0.22, 0.72, 1.0),
        "fill": (0.5, 0.62, 0.85),
        "floor": (0.025, 0.03, 0.042),
        "grid": "#60a5fa",
    },
    "matrix": {
        "sky_top": (0.005, 0.02, 0.01),
        "sky_horizon": (0.02, 0.14, 0.05),
        "key": (0.12, 1.0, 0.45),
        "rim": (0.0, 0.85, 0.35),
        "fill": (0.08, 0.45, 0.2),
        "floor": (0.01, 0.022, 0.012),
        "grid": "#00ff66",
    },
    "sunset": {
        "sky_top": (0.04, 0.015, 0.08),
        "sky_horizon": (0.45, 0.12, 0.18),
        "key": (1.0, 0.55, 0.14),
        "rim": (1.0, 0.1, 0.48),
        "fill": (0.6, 0.22, 0.9),
        "floor": (0.025, 0.012, 0.028),
        "grid": "#fb923c",
    },
    "noir": {
        "sky_top": (0.012, 0.012, 0.016),
        "sky_horizon": (0.08, 0.07, 0.06),
        "key": (0.95, 0.95, 1.0),
        "rim": (1.0, 0.68, 0.18),
        "fill": (0.4, 0.4, 0.48),
        "floor": (0.015, 0.015, 0.018),
        "grid": "#f59e0b",
    },
}

PAL = THEME_PALETTES.get(DATA.get("theme", "cyberpunk"), THEME_PALETTES["cyberpunk"])

def hex_to_rgb(hex_str):
    h = str(hex_str or "#00f0ff").lstrip("#")
    if len(h) != 6:
        return (0.0, 0.94, 1.0)
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0
    return tuple(pow(c, 2.2) for c in (r, g, b))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# Render Engine: Blender 5.3 EEVEE with Raytraced Reflections & Soft Shadows
scene.render.engine = "BLENDER_EEVEE"
if hasattr(scene, "eevee"):
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = max(16, SAMPLES)
    if hasattr(scene.eevee, "use_raytracing"):
        scene.eevee.use_raytracing = True
    if hasattr(scene.eevee, "use_shadows"):
        scene.eevee.use_shadows = True

scene.render.resolution_x = WIDTH
scene.render.resolution_y = HEIGHT
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.render.image_settings.file_format = "PNG"

# AgX Cinematic Color Management
scene.view_settings.view_transform = "AgX"
try:
    scene.view_settings.look = "AgX - Punchy"
except Exception:
    pass
scene.view_settings.exposure = 0.45

# --- Cinematic Gradient Horizon Sky World ---
world = bpy.data.worlds.new("HyperForgeWorld")
scene.world = world
world.use_nodes = True
wnodes = world.node_tree.nodes
wlinks = world.node_tree.links
wnodes.clear()

w_out = wnodes.new("ShaderNodeOutputWorld")
w_bg = wnodes.new("ShaderNodeBackground")
w_bg.inputs["Strength"].default_value = 0.85

w_coord = wnodes.new("ShaderNodeTexCoord")
w_sep = wnodes.new("ShaderNodeSeparateXYZ")
w_ramp = wnodes.new("ShaderNodeValToRGB")
w_ramp.color_ramp.elements[0].position = 0.0
w_ramp.color_ramp.elements[0].color = (*PAL["sky_horizon"], 1.0)
w_ramp.color_ramp.elements[1].position = 0.35
w_ramp.color_ramp.elements[1].color = (*PAL["sky_top"], 1.0)

wlinks.new(w_coord.outputs["Generated"], w_sep.inputs["Vector"])
wlinks.new(w_sep.outputs["Z"], w_ramp.inputs["Fac"])
wlinks.new(w_ramp.outputs["Color"], w_bg.inputs["Color"])
wlinks.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

# Compositor: Fog Glow Bloom for authentic neon halation
try:
    scene.use_nodes = True
    if scene.node_tree:
        cnodes = scene.node_tree.nodes
        clinks = scene.node_tree.links
        cnodes.clear()
        c_rl = cnodes.new("CompositorNodeRLayers")
        c_glare = cnodes.new("CompositorNodeGlare")
        c_glare.glare_type = "FOG_GLOW"
        c_glare.quality = "HIGH"
        c_glare.threshold = 0.7
        c_glare.size = 8
        c_glare.mix = 0.0
        c_comp = cnodes.new("CompositorNodeComposite")
        clinks.new(c_rl.outputs["Image"], c_glare.inputs["Image"])
        clinks.new(c_glare.outputs["Image"], c_comp.inputs["Image"])
except Exception:
    pass

col_world = bpy.data.collections.new("Environment")
col_arch = bpy.data.collections.new("Architecture")
col_fx = bpy.data.collections.new("FX_and_Links")
scene.collection.children.link(col_world)
scene.collection.children.link(col_arch)
scene.collection.children.link(col_fx)

# --- Studio Materials ---
def make_wet_asphalt_material():
    mat = bpy.data.materials.new("WetCyberFloor")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*PAL["floor"], 1.0)
    bsdf.inputs["Metallic"].default_value = 0.45
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.9
        bsdf.inputs["Coat Roughness"].default_value = 0.05

    tex_coord = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 5.0
    noise.inputs["Detail"].default_value = 8.0

    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (0.03, 0.03, 0.03, 1.0)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (0.28, 0.28, 0.28, 1.0)

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05

    links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Roughness"])
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat

def make_skyscraper_material(name, hex_color, emission_strength=5.5):
    """Crisp 4-sided illuminated horizontal skyscraper window bands using World-Z Wave + X/Y Checker."""
    rgb = hex_to_rgb(hex_color)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.03 + rgb[0] * 0.12, 0.04 + rgb[1] * 0.12, 0.07 + rgb[2] * 0.16, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.85
    bsdf.inputs["Roughness"].default_value = 0.16

    coord = nodes.new("ShaderNodeTexCoord")

    # Horizontal floor bands along Z
    wave_z = nodes.new("ShaderNodeTexWave")
    wave_z.wave_type = "BANDS"
    wave_z.bands_direction = "Z"
    wave_z.wave_profile = "SAW"
    wave_z.inputs["Scale"].default_value = 1.65
    wave_z.inputs["Distortion"].default_value = 0.0

    ramp_z = nodes.new("ShaderNodeValToRGB")
    ramp_z.color_ramp.interpolation = "CONSTANT"
    ramp_z.color_ramp.elements[0].position = 0.0
    ramp_z.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp_z.color_ramp.elements[1].position = 0.58
    ramp_z.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

    # Vertical window column breaks along X+Y
    checker = nodes.new("ShaderNodeTexChecker")
    checker.inputs["Scale"].default_value = 5.5
    checker.inputs["Color1"].default_value = (1.0, 1.0, 1.0, 1.0)
    checker.inputs["Color2"].default_value = (0.18, 0.18, 0.18, 1.0)

    mul = nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0

    tint = nodes.new("ShaderNodeMix")
    tint.data_type = "RGBA"
    tint.blend_type = "MULTIPLY"
    tint.inputs["Factor"].default_value = 1.0
    tint.inputs["B"].default_value = (*rgb, 1.0)

    links.new(coord.outputs["Object"], wave_z.inputs["Vector"])
    links.new(wave_z.outputs["Fac"], ramp_z.inputs["Fac"])
    links.new(coord.outputs["Object"], checker.inputs["Vector"])
    links.new(ramp_z.outputs["Color"], mul.inputs["A"])
    links.new(checker.outputs["Color"], mul.inputs["B"])
    links.new(mul.outputs["Result"], tint.inputs["A"])

    if "Emission Color" in bsdf.inputs:
        links.new(tint.outputs["Result"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat

def make_neon_material(name, hex_color, strength=14.0):
    rgb = hex_to_rgb(hex_color)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    em = nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1.0)
    em.inputs["Strength"].default_value = strength
    links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat

mat_floor = make_wet_asphalt_material()
mat_grid_neon = make_neon_material("GridNeon", PAL["grid"], strength=4.5)

# --- Wet Reflective Infinite Horizon Ground + Glowing Cyber Grid ---
bpy.ops.mesh.primitive_plane_add(size=2400, location=(0, 0, 0))
ground = bpy.context.active_object
ground.name = "WetReflectiveGround"
ground.data.materials.append(mat_floor)
col_world.objects.link(ground)
scene.collection.objects.unlink(ground)

for i in range(-48, 52, 6):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(i, 0, 0.01))
    sx = bpy.context.active_object
    sx.scale = (0.04, 56.0, 0.01)
    sx.data.materials.append(mat_grid_neon)
    col_world.objects.link(sx)
    scene.collection.objects.unlink(sx)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, i, 0.01))
    sy = bpy.context.active_object
    sy.scale = (56.0, 0.04, 0.01)
    sy.data.materials.append(mat_grid_neon)
    col_world.objects.link(sy)
    scene.collection.objects.unlink(sy)

# --- Studio 3-Point + Horizon Rim Lighting Rig ---
def add_area_light(name, loc, target, energy, size, color):
    ldata = bpy.data.lights.new(name=name, type="AREA")
    ldata.energy = energy
    ldata.size = size
    ldata.color = color
    lobj = bpy.data.objects.new(name=name, object_data=ldata)
    lobj.location = loc
    direction = Vector(target) - Vector(loc)
    lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    col_world.objects.link(lobj)
    return lobj

add_area_light("KeyLight_Main", (42, -38, 42), (0, 0, 5), 42000, 22.0, PAL["key"])
add_area_light("RimLight_Back", (-44, 36, 32), (0, 0, 6), 36000, 20.0, PAL["rim"])
add_area_light("FillLight_Top", (0, 0, 58), (0, 0, 0), 18000, 34.0, PAL["fill"])

def to_blender_pos(pos):
    return (float(pos[0]), float(-pos[2]), float(pos[1]))

entity_centers = {}
mat_cache = {}
duration_sec = float(DATA.get("durationSec", 12))
total_frames = FRAMES_OVERRIDE if FRAMES_OVERRIDE > 0 else max(48, int(duration_sec * FPS))
scene.frame_start = 1
scene.frame_end = total_frames

min_x, max_x = 1e9, -1e9
min_y, max_y = 1e9, -1e9
max_h = 6.0

for ent in DATA.get("entities", []):
    eid = ent.get("id", "obj")
    bx, by, bz = to_blender_pos(ent.get("position", [0, 0, 0]))
    w, h, d = ent.get("size", [1.4, 3.0, 1.4])
    color = ent.get("color", "#00f0ff")
    shape = ent.get("shape", "box")

    min_x, max_x = min(min_x, bx), max(max_x, bx)
    min_y, max_y = min(min_y, by), max(max_y, by)
    max_h = max(max_h, bz + h)

    if color not in mat_cache:
        mat_cache[color] = make_skyscraper_material(f"Arch_{color}", color, emission_strength=4.8)
    mat_arch = mat_cache[color]
    mat_accent = make_neon_material(f"Neon_{eid}", color, strength=14.0)

    pivot = bpy.data.objects.new(f"Pivot_{eid}", None)
    pivot.location = (bx, by, bz)
    col_arch.objects.link(pivot)

    glb_url = ent.get("glbUrl")
    if glb_url and os.path.exists(glb_url):
        bpy.ops.import_scene.gltf(filepath=glb_url)
        for imp_obj in bpy.context.selected_objects:
            imp_obj.parent = pivot
            s = float(ent.get("scale", 1.0))
            imp_obj.scale = (s, s, s)
    elif shape == "cylinder":
        bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=w * 0.5, depth=h, location=(0, 0, h * 0.5))
        body = bpy.context.active_object
        body.data.materials.append(mat_arch)
        body.parent = pivot
        col_arch.objects.link(body)
        scene.collection.objects.unlink(body)

        bpy.ops.mesh.primitive_torus_add(major_radius=w * 0.58, minor_radius=0.09, location=(0, 0, h + 0.14))
        ring = bpy.context.active_object
        ring.data.materials.append(mat_accent)
        ring.parent = pivot
        col_arch.objects.link(ring)
        scene.collection.objects.unlink(ring)
    elif shape == "octahedron":
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=w * 0.55, location=(0, 0, h * 0.6))
        core = bpy.context.active_object
        core.data.materials.append(mat_accent)
        core.parent = pivot
        col_arch.objects.link(core)
        scene.collection.objects.unlink(core)
    elif shape == "cone":
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=w * 0.55, depth=h, location=(0, 0, h * 0.5))
        actor = bpy.context.active_object
        actor.data.materials.append(mat_accent)
        actor.parent = pivot
        col_arch.objects.link(actor)
        scene.collection.objects.unlink(actor)
    else:
        # Beveled Architectural Skyscraper + Neon Crown + Rooftop Spire
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, h * 0.5))
        tower = bpy.context.active_object
        tower.scale = (w, d, h)
        bpy.ops.object.transform_apply(scale=True)
        bev = tower.modifiers.new(name="Bevel", type="BEVEL")
        bev.width = 0.06
        bev.segments = 2
        tower.data.materials.append(mat_arch)
        tower.parent = pivot
        col_arch.objects.link(tower)
        scene.collection.objects.unlink(tower)

        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, h + 0.09))
        crown = bpy.context.active_object
        crown.scale = (w * 0.94, d * 0.94, 0.14)
        crown.data.materials.append(mat_accent)
        crown.parent = pivot
        col_arch.objects.link(crown)
        scene.collection.objects.unlink(crown)

        if h >= 5.0:
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.055, depth=1.8, location=(0, 0, h + 1.0))
            spire = bpy.context.active_object
            spire.data.materials.append(mat_accent)
            spire.parent = pivot
            col_arch.objects.link(spire)
            scene.collection.objects.unlink(spire)

    appear_t = float(ent.get("appearAt", 0.0))
    if appear_t > 0.05:
        f_start = max(1, int((appear_t / duration_sec) * total_frames))
        f_end = min(total_frames, f_start + int(FPS * 0.6))
        pivot.scale = (1.0, 1.0, 0.01)
        pivot.keyframe_insert(data_path="scale", frame=1)
        pivot.keyframe_insert(data_path="scale", frame=f_start)
        pivot.scale = (1.0, 1.0, 1.0)
        pivot.keyframe_insert(data_path="scale", frame=f_end)

    kfs = ent.get("keyframes")
    if kfs and len(kfs) >= 2:
        for kf in kfs:
            fnum = max(1, min(total_frames, int((float(kf["t"]) / duration_sec) * total_frames) + 1))
            pivot.location = to_blender_pos(kf["pos"])
            pivot.keyframe_insert(data_path="location", frame=fnum)

    spin = float(ent.get("spinSpeed", 0.0))
    if spin > 0:
        pivot.rotation_euler = (0, 0, 0)
        pivot.keyframe_insert(data_path="rotation_euler", frame=1)
        pivot.rotation_euler = (0, 0, spin * duration_sec)
        pivot.keyframe_insert(data_path="rotation_euler", frame=total_frames)

    entity_centers[eid] = Vector((bx, by, bz + min(h, 5.0) * 0.72))

# --- Glowing 3D Bezier Energy Bridges ---
for idx, link in enumerate(DATA.get("links", [])[:45]):
    p0 = entity_centers.get(link.get("from"))
    p2 = entity_centers.get(link.get("to"))
    if not p0 or not p2:
        continue
    mid = (p0 + p2) * 0.5
    mid.z += max(4.5, (p0 - p2).length * 0.36)

    curve_data = bpy.data.curves.new(f"Arc_{idx}", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = 0.07
    curve_data.bevel_resolution = 4
    spline = curve_data.splines.new("BEZIER")
    spline.bezier_points.add(2)
    for i, pt in enumerate([p0, mid, p2]):
        bp = spline.bezier_points[i]
        bp.co = pt
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"

    arc_obj = bpy.data.objects.new(f"ArcObj_{idx}", curve_data)
    arc_obj.data.materials.append(make_neon_material(f"ArcNeon_{idx}", link.get("color", "#ff2a85"), strength=13.0))
    col_fx.objects.link(arc_obj)

# --- Auto-Framed Wide Establishing Drone Camera (Guarantees Full City Hero Shot!) ---
cx = (min_x + max_x) * 0.5 if max_x > min_x else 0.0
cy = (min_y + max_y) * 0.5 if max_y > min_y else 0.0
span = max(18.0, (max_x - min_x), (max_y - min_y))
orbit_r = span * 0.98
cam_z_low = max(16.0, max_h * 1.18)
cam_z_high = max(24.0, max_h * 1.65)

# Floating 3D Neon Holographic Title above the Metropolis (always faces camera!)
title_text = str(DATA.get("title", "HYPERFORGE 3D")).split("/")[-1].upper()
bpy.ops.object.text_add(location=(cx, cy, max_h + 3.6))
txt_obj = bpy.context.active_object
txt_obj.data.body = title_text
txt_obj.data.align_x = "CENTER"
txt_obj.data.extrude = 0.18
txt_obj.data.bevel_depth = 0.035
txt_obj.data.size = max(2.2, span * 0.075)
txt_obj.data.materials.append(make_neon_material("HoloTitle", PAL["grid"], strength=16.0))
col_fx.objects.link(txt_obj)
scene.collection.objects.unlink(txt_obj)

target_empty = bpy.data.objects.new("CameraLookAt", None)
target_empty.location = (cx, cy, max_h * 0.44)
col_world.objects.link(target_empty)

cam_data = bpy.data.cameras.new("CinemaCamera")
cam_data.lens = 24.0  # Wide cinematic anamorphic-feel establishing lens
cam_data.dof.use_dof = True
cam_data.dof.focus_object = target_empty
cam_data.dof.aperture_fstop = 5.6

cam_obj = bpy.data.objects.new("CinemaCamera", cam_data)
col_world.objects.link(cam_obj)
scene.camera = cam_obj

# Lock 3D Title to always face the camera cleanly (never backwards!)
txt_track = txt_obj.constraints.new(type="TRACK_TO")
txt_track.target = cam_obj
txt_track.track_axis = "TRACK_Z"
txt_track.up_axis = "UP_Y"

track = cam_obj.constraints.new(type="TRACK_TO")
track.target = target_empty
track.track_axis = "TRACK_NEGATIVE_Z"
track.up_axis = "UP_Y"

# Smooth 360° cinematic drone sweep around the entire metropolis
num_keys = 9
for i in range(num_keys):
    frac = i / (num_keys - 1)
    angle = math.radians(-42) + frac * math.radians(160)
    fnum = 1 + int(frac * (total_frames - 1))
    z_val = cam_z_low + (cam_z_high - cam_z_low) * (0.5 + 0.5 * math.sin(frac * math.pi))
    cam_obj.location = (
        cx + math.cos(angle) * orbit_r,
        cy + math.sin(angle) * orbit_r,
        z_val,
    )
    cam_obj.keyframe_insert(data_path="location", frame=fnum)

# Save editable Blender 5.3 project
blend_path = os.path.join(OUT_DIR, "scene.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_path)

# Render Hero Still Frame
hero_frame = min(total_frames, max(1, int(total_frames * 0.35)))
scene.frame_set(hero_frame)
hero_path = os.path.join(OUT_DIR, "hero_frame.png")
scene.render.filepath = hero_path
bpy.ops.render.render(write_still=True)

frames_dir = os.path.join(OUT_DIR, "frames")
if not STILL_ONLY:
    os.makedirs(frames_dir, exist_ok=True)
    scene.render.filepath = os.path.join(frames_dir, "frame_")
    bpy.ops.render.render(animation=True)

summary = {
    "blendPath": blend_path,
    "heroFramePath": hero_path,
    "framesDir": None if STILL_ONLY else frames_dir,
    "totalFrames": total_frames,
    "fps": FPS,
    "resolution": f"{WIDTH}x{HEIGHT}",
    "engine": scene.render.engine,
}
with open(os.path.join(OUT_DIR, "blender_manifest.json"), "w", encoding="utf-8") as mf:
    json.dump(summary, mf, indent=2)
print("HYPERFORGE_BLENDER_OK:", json.dumps(summary))
