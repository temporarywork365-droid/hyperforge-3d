"""
HyperForge 3D v4.0 — APEX MULTI-SHOT HOLLYWOOD DIRECTOR ENGINE (Blender 5.3)
Eliminates ALL dark/static ("kaali-kaali / un-animated") flaws with:
  1. Physical Multi-Scattering Sky (`ShaderNodeTexSky` MULTIPLE_SCATTERING) + EEVEE Fast GI Global Illumination
     (Vibrant Golden-Hour Sci-Fi Metropolis / Crisp Studio Daylight / Electric Twilight — ZERO pitch-black void!)
  2. Real Bundled 3D `.glb` Assets:
     - 8 Multi-Story Architectural 3D Skyscrapers & Commercial Buildings (`skyscraper-a..e.glb`, `building-a..f.glb`)
     - 59-Material Articulated Skeletal-Animated Humanoid Robot Mech (`mech-brainstem.glb`) + Running Fox (`fox-animated.glb`)
     - 8 Sculpted 3D Futuristic & Sports Cars (`car-future.glb`, `car-police.glb`, `car-sports.glb`, `car-suv.glb`) with SPINNING 4 WHEELS!
     - 6 Banking 3D Sci-Fi Spacecraft (`speeder-a.glb`, `craft-racer.glb`, `craft-cargo.glb`) with glowing plasma thrusters!
  3. 4 Multi-Camera Hollywood Director Cuts bound to Timeline Markers + Real 3D Shutter Motion Blur:
     - Shot 1 (0–25%): Low Boulevard Tracking Shot (spinning wheels, speeding cars, rising 3D skyscrapers)
     - Shot 2 (25–50%): Shallow-DOF Hero Orbit around the Animated 59-Material Humanoid Robot Mech in the Command Plaza
     - Shot 3 (50–75%): High-Speed Aerial Banking Chase Cam behind a 3D Sci-Fi Speeder weaving through the skyline
     - Shot 4 (75–100%): Grand Golden-Hour Crane Reveal + Extruded Brushed-Gold & Cyan 3D Monument Title
"""
import json
import math
import os
import random
import sys
import bpy
from mathutils import Vector

argv = sys.argv
argv = argv[argv.index("--") + 1:] if "--" in argv else []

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

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
MODELS_DIR = os.path.join(REPO_ROOT, "assets", "models")

os.makedirs(OUT_DIR, exist_ok=True)
with open(SCENE_JSON, "r", encoding="utf-8") as f:
    DATA = json.load(f)

WIDTH, HEIGHT = [int(x) for x in RES_STR.lower().split("x")]
RNG = random.Random(77)

# Rich, vibrant, well-lit studio atmospheres (ZERO pitch-black "kaali-kaali" void!)
ATMOS_PRESETS = {
    "cyberpunk": {
        "sun_elev": math.radians(14.0),
        "sun_rot": math.radians(142),
        "sky_strength": 0.14,
        "sun_energy": 3.2,
        "sun_color": (1.0, 0.72, 0.42),
        "fill_color": (0.18, 0.48, 1.0),
        "rim_color": (1.0, 0.16, 0.52),
        "accent_hex": "#00e5ff",
        "accent2_hex": "#ff2a85",
        "gold_hex": "#ffb703",
    },
    "sunset": {
        "sun_elev": math.radians(8.5),
        "sun_rot": math.radians(135),
        "sky_strength": 0.15,
        "sun_energy": 3.6,
        "sun_color": (1.0, 0.52, 0.20),
        "fill_color": (0.38, 0.28, 0.92),
        "rim_color": (1.0, 0.22, 0.45),
        "accent_hex": "#ff9e00",
        "accent2_hex": "#ff006e",
        "gold_hex": "#ffd166",
    },
    "studio": {
        "sun_elev": math.radians(28.0),
        "sun_rot": math.radians(130),
        "sky_strength": 0.16,
        "sun_energy": 3.4,
        "sun_color": (1.0, 0.96, 0.9),
        "fill_color": (0.42, 0.68, 1.0),
        "rim_color": (0.2, 0.85, 1.0),
        "accent_hex": "#38bdf8",
        "accent2_hex": "#34d399",
        "gold_hex": "#facc15",
    },
    "matrix": {
        "sun_elev": math.radians(12.0),
        "sun_rot": math.radians(140),
        "sky_strength": 0.12,
        "sun_energy": 2.8,
        "sun_color": (0.55, 1.0, 0.72),
        "fill_color": (0.12, 0.85, 0.45),
        "rim_color": (0.0, 1.0, 0.5),
        "accent_hex": "#00ff66",
        "accent2_hex": "#38bdf8",
        "gold_hex": "#a7f3d0",
    },
    "noir": {
        "sun_elev": math.radians(14.0),
        "sun_rot": math.radians(145),
        "sky_strength": 0.11,
        "sun_energy": 3.0,
        "sun_color": (1.0, 0.85, 0.68),
        "fill_color": (0.45, 0.52, 0.68),
        "rim_color": (1.0, 0.65, 0.2),
        "accent_hex": "#f59e0b",
        "accent2_hex": "#e2e8f0",
        "gold_hex": "#fbbf24",
    },
}

PAL = ATMOS_PRESETS.get(DATA.get("theme", "cyberpunk"), ATMOS_PRESETS["cyberpunk"])

def hex_to_rgb(hex_str):
    h = str(hex_str or "#00e5ff").lstrip("#")
    if len(h) != 6:
        return (0.0, 0.9, 1.0)
    return tuple(pow(int(h[i:i+2], 16) / 255.0, 2.2) for i in (0, 2, 4))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# --- Blender 5.3 EEVEE Next: Raytracing + Fast Global Illumination + Real 3D Motion Blur ---
scene.render.engine = "BLENDER_EEVEE"
if hasattr(scene, "eevee"):
    ev = scene.eevee
    if hasattr(ev, "taa_render_samples"):
        ev.taa_render_samples = max(20, SAMPLES)
    if hasattr(ev, "use_raytracing"):
        ev.use_raytracing = True
    if hasattr(ev, "use_fast_gi"):
        ev.use_fast_gi = True
    if hasattr(ev, "direct_light_intensity"):
        ev.direct_light_intensity = 1.0
    if hasattr(ev, "indirect_light_intensity"):
        ev.indirect_light_intensity = 1.15
    if hasattr(ev, "use_shadows"):
        ev.use_shadows = True
    if hasattr(ev, "use_bokeh_jittered"):
        ev.use_bokeh_jittered = True

# Crisp 80-degree Cinema Action Shutter Motion Blur (dynamic wheels/cars without smearing hero subjects!)
scene.render.use_motion_blur = True
scene.render.motion_blur_shutter = 0.20

scene.render.resolution_x = WIDTH
scene.render.resolution_y = HEIGHT
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.render.image_settings.file_format = "PNG"

# AgX Cinematic Color Transform (calibrated exposure for physical Nishita sky!)
scene.view_settings.view_transform = "AgX"
try:
    scene.view_settings.look = "AgX - Punchy"
except Exception:
    pass
scene.view_settings.exposure = -0.25

# --- Physical Multi-Scattering Atmosphere Sky (`ShaderNodeTexSky`) ---
world = bpy.data.worlds.new("ApexPhysicalSky")
scene.world = world
world.use_nodes = True
wnodes = world.node_tree.nodes
wlinks = world.node_tree.links
wnodes.clear()

w_out = wnodes.new("ShaderNodeOutputWorld")
w_bg = wnodes.new("ShaderNodeBackground")
w_bg.inputs["Strength"].default_value = PAL["sky_strength"]

w_sky = wnodes.new("ShaderNodeTexSky")
try:
    w_sky.sky_type = "MULTIPLE_SCATTERING"
except Exception:
    w_sky.sky_type = "SINGLE_SCATTERING"
w_sky.sun_disc = False
w_sky.sun_elevation = PAL["sun_elev"]
w_sky.sun_rotation = PAL["sun_rot"]
w_sky.air_density = 1.35
if hasattr(w_sky, "dust_density"):
    w_sky.dust_density = 1.65
if hasattr(w_sky, "ozone_density"):
    w_sky.ozone_density = 1.8

wlinks.new(w_sky.outputs["Color"], w_bg.inputs["Color"])
wlinks.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

# --- Blender 5.3 Compositor (`compositing_node_group` + Fog Glow Bloom) ---
try:
    scene.use_nodes = True
    comp_tree = bpy.data.node_groups.new("ApexCompositor", "CompositorNodeTree")
    scene.compositing_node_group = comp_tree
    cnodes = comp_tree.nodes
    clinks = comp_tree.links
    cnodes.clear()

    c_rl = cnodes.new("CompositorNodeRLayers")
    c_glare = cnodes.new("CompositorNodeGlare")
    if hasattr(c_glare, "glare_type"):
        c_glare.glare_type = "FOG_GLOW"
    if "Threshold" in c_glare.inputs:
        c_glare.inputs["Threshold"].default_value = 3.5
    elif hasattr(c_glare, "threshold"):
        c_glare.threshold = 3.5

    # Output group socket in Blender 5.x CompositorNodeTree
    if hasattr(comp_tree, "interface"):
        comp_tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        c_out = cnodes.new("NodeGroupOutput")
        clinks.new(c_rl.outputs["Image"], c_glare.inputs["Image"])
        clinks.new(c_glare.outputs["Image"], c_out.inputs["Image"])
except Exception:
    pass

col_world = bpy.data.collections.new("01_Environment")
col_plaza = bpy.data.collections.new("02_Hero_Plaza_and_Mech")
col_city = bpy.data.collections.new("03_Real_3D_Skyscrapers")
col_vehicles = bpy.data.collections.new("04_Vehicles_and_Spacecraft")
col_fx = bpy.data.collections.new("05_Conduits_and_Title")
for c in (col_world, col_plaza, col_city, col_vehicles, col_fx):
    scene.collection.children.link(c)

def move_to_collection(obj, target_col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    target_col.objects.link(obj)

# --- Studio PBR Materials ---
def make_pbr_mat(name, base_rgb, metallic=0.8, roughness=0.2, coat=0.0, emission_rgb=None, emission_str=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_rgb, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if coat > 0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.04
    if emission_rgb and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission_rgb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_str
    return mat

def make_architectural_facade_mat(name, stone_rgb, accent_hex):
    """Rich daytime/golden-hour architectural glass + titanium/travertine facade with illuminated interior bays."""
    acc = hex_to_rgb(accent_hex)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")

    coord = nodes.new("ShaderNodeTexCoord")
    wave = nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Z"
    wave.inputs["Scale"].default_value = 6.8

    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*stone_rgb, 1.0)  # Warm brushed titanium / architectural cladding!
    ramp.color_ramp.elements[1].position = 0.48
    ramp.color_ramp.elements[1].color = (0.03, 0.07, 0.14, 1.0)  # Sapphire reflective architectural glass!

    rough_ramp = nodes.new("ShaderNodeValToRGB")
    rough_ramp.color_ramp.interpolation = "CONSTANT"
    rough_ramp.color_ramp.elements[0].position = 0.0
    rough_ramp.color_ramp.elements[0].color = (0.34, 0.34, 0.34, 1.0)
    rough_ramp.color_ramp.elements[1].position = 0.48
    rough_ramp.color_ramp.elements[1].color = (0.05, 0.05, 0.05, 1.0)

    vor = nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 18.5
    vor.inputs["Randomness"].default_value = 0.0
    em_ramp = nodes.new("ShaderNodeValToRGB")
    em_ramp.color_ramp.interpolation = "CONSTANT"
    em_ramp.color_ramp.elements[0].position = 0.0
    em_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    em_ramp.color_ramp.elements[1].position = 0.74
    em_ramp.color_ramp.elements[1].color = (*acc, 1.0)

    bsdf.inputs["Metallic"].default_value = 0.72
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.6
        bsdf.inputs["Coat Roughness"].default_value = 0.05

    links.new(coord.outputs["Object"], wave.inputs["Vector"])
    links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    links.new(wave.outputs["Fac"], rough_ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(rough_ramp.outputs["Color"], bsdf.inputs["Roughness"])
    links.new(coord.outputs["Object"], vor.inputs["Vector"])
    links.new(vor.outputs["Color"], em_ramp.inputs["Fac"])
    if "Emission Color" in bsdf.inputs:
        links.new(em_ramp.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 2.1
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat

def make_boulevard_asphalt_mat():
    mat = bpy.data.materials.new("BoulevardAsphalt")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.045, 0.05, 0.062, 1.0)  # Slate gray asphalt, NOT pitch black!
    bsdf.inputs["Metallic"].default_value = 0.18
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.75
        bsdf.inputs["Coat Roughness"].default_value = 0.06

    coord = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.25
    noise.inputs["Detail"].default_value = 8.0
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.38
    ramp.color_ramp.elements[0].color = (0.05, 0.05, 0.05, 1.0)
    ramp.color_ramp.elements[1].position = 0.68
    ramp.color_ramp.elements[1].color = (0.42, 0.42, 0.42, 1.0)

    links.new(coord.outputs["Object"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Roughness"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat

mat_asphalt = make_boulevard_asphalt_mat()
mat_plaza_stone = make_pbr_mat("PlazaTitanium", (0.16, 0.18, 0.22), metallic=0.75, roughness=0.22, coat=0.5)
mat_sidewalk = make_pbr_mat("SidewalkStone", (0.22, 0.24, 0.28), metallic=0.25, roughness=0.38)
mat_gold = make_pbr_mat("MonumentGold", hex_to_rgb(PAL["gold_hex"]), metallic=0.96, roughness=0.14, coat=0.8, emission_rgb=hex_to_rgb(PAL["gold_hex"]), emission_str=1.6)
mat_neon_cyan = make_pbr_mat("NeonCyan", hex_to_rgb(PAL["accent_hex"]), metallic=0.2, roughness=0.1, emission_rgb=hex_to_rgb(PAL["accent_hex"]), emission_str=14.0)
mat_neon_pink = make_pbr_mat("NeonPink", hex_to_rgb(PAL["accent2_hex"]), metallic=0.2, roughness=0.1, emission_rgb=hex_to_rgb(PAL["accent2_hex"]), emission_str=14.0)
mat_tire = make_pbr_mat("RubberTire", (0.03, 0.03, 0.035), metallic=0.1, roughness=0.65)

CAR_PAINTS = [
    make_pbr_mat("CarPaint_Crimson", (0.75, 0.03, 0.08), metallic=0.85, roughness=0.12, coat=1.0),
    make_pbr_mat("CarPaint_Cyan", (0.02, 0.55, 0.92), metallic=0.88, roughness=0.10, coat=1.0),
    make_pbr_mat("CarPaint_Gold", (0.92, 0.52, 0.04), metallic=0.90, roughness=0.14, coat=1.0),
    make_pbr_mat("CarPaint_Pearl", (0.82, 0.85, 0.90), metallic=0.65, roughness=0.12, coat=1.0),
]

FACADE_STYLES = [
    make_architectural_facade_mat("Facade_Titanium", (0.32, 0.36, 0.42), PAL["accent_hex"]),
    make_architectural_facade_mat("Facade_WarmStone", (0.44, 0.36, 0.28), PAL["gold_hex"]),
    make_architectural_facade_mat("Facade_SlateBlue", (0.18, 0.26, 0.38), PAL["accent2_hex"]),
    make_architectural_facade_mat("Facade_Champagne", (0.38, 0.35, 0.30), PAL["accent_hex"]),
]

# --- Sun & Studio Fill Rig (Bright, crisp, dynamic shadows — ZERO crushed black!) ---
sun_data = bpy.data.lights.new("GoldenSun", type="SUN")
sun_data.energy = PAL["sun_energy"]
sun_data.color = PAL["sun_color"]
sun_data.angle = math.radians(1.8)
sun_obj = bpy.data.objects.new("GoldenSun", sun_data)
sun_obj.rotation_euler = (math.radians(62), math.radians(-28), math.radians(38))
col_world.objects.link(sun_obj)

def add_area(name, loc, target, energy, size, color):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = energy
    ld.size = size
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    col_world.objects.link(lo)
    return lo

add_area("SkyBounceFill", (-35, -35, 30), (0, 0, 4), 2200, 24.0, PAL["fill_color"])
add_area("PlazaHeroRim", (14, 16, 10), (0, 6, 3), 1800, 10.0, PAL["rim_color"])
add_area("PlazaFrontKey", (-8, -8, 8), (0, 6, 3), 1600, 8.0, (1.0, 0.94, 0.86))

# --- Ground Boulevard, Sidewalks & Glowing Lane Dividers ---
bpy.ops.mesh.primitive_plane_add(size=2400, location=(0, 0, 0))
ground = bpy.context.active_object
ground.data.materials.append(mat_asphalt)
move_to_collection(ground, col_world)

# Raised architectural sidewalks flanking the main 16m Grand Boulevard (X = -8..+8 is the 4-lane road!)
for side_x in (-13.5, 13.5):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(side_x, 0, 0.12))
    sw = bpy.context.active_object
    sw.scale = (9.0, 180.0, 0.24)
    sw.data.materials.append(mat_sidewalk)
    move_to_collection(sw, col_world)

# Glowing boulevard lane lines
for lane_x in (-8.2, 0.0, 8.2):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(lane_x, 0, 0.015))
    ln = bpy.context.active_object
    ln.scale = (0.09, 180.0, 0.02)
    ln.data.materials.append(mat_neon_cyan if lane_x != 0 else mat_gold)
    move_to_collection(ln, col_world)

# Timeline setup: 8.0s = 192 frames @ 24fps (4 crisp 2.0s shots!)
total_frames = FRAMES_OVERRIDE if FRAMES_OVERRIDE > 0 else max(96, FPS * 8)
scene.frame_start = 1
scene.frame_end = total_frames

# --- Helper: Import & Center Real `.glb` Asset Cleanly Under a Pivot ---
def import_glb_centered(glb_path, target_col, scale=1.0, override_mat=None, wheel_spin_dist=0.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb_path)
    imported = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()

    meshes = [o for o in imported if o.type == "MESH" and "Icosphere" not in o.name]
    if not meshes:
        meshes = [o for o in imported if o.type == "MESH"]

    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    cx = (min(v.x for v in pts) + max(v.x for v in pts)) * 0.5 if pts else 0.0
    cy = (min(v.y for v in pts) + max(v.y for v in pts)) * 0.5 if pts else 0.0
    min_z = min(v.z for v in pts) if pts else 0.0

    pivot = bpy.data.objects.new("AssetPivot", None)
    target_col.objects.link(pivot)

    offset_holder = bpy.data.objects.new("AssetOffset", None)
    offset_holder.parent = pivot
    offset_holder.scale = (scale, scale, scale)
    offset_holder.location = (-cx * scale, -cy * scale, -min_z * scale)
    target_col.objects.link(offset_holder)

    roots = [o for o in imported if o.parent is None]
    for r in roots:
        r.parent = offset_holder

    for o in imported:
        move_to_collection(o, target_col)
        if "Icosphere" in o.name and o.type == "MESH":
            o.hide_render = True
        if override_mat and o.type == "MESH":
            o.data.materials.clear()
            if "wheel" in o.name.lower():
                o.data.materials.append(mat_tire)
                if abs(wheel_spin_dist) > 0.1:
                    o.rotation_euler = (0, 0, 0)
                    o.keyframe_insert(data_path="rotation_euler", frame=1)
                    o.rotation_euler = (wheel_spin_dist / max(0.25, 0.35 * scale), 0, 0)
                    o.keyframe_insert(data_path="rotation_euler", frame=total_frames)
            else:
                o.data.materials.append(override_mat)

    return pivot, imported

# --- 1. CENTRAL HERO COMMAND PLAZA + 59-MATERIAL ANIMATED HUMANOID ROBOT MECH (`BrainStem.glb`) ---
PLAZA_Y = 6.0
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=5.2, depth=0.45, location=(0, PLAZA_Y, 0.22))
plaza_base = bpy.context.active_object
plaza_base.data.materials.append(mat_plaza_stone)
move_to_collection(plaza_base, col_plaza)

# Counter-rotating glowing holographic rings around the Mech Plaza (framed below waist & above head so Mech chest/face is 100% unobstructed!)
for r_idx, (rad, z_h, mat_r, spd) in enumerate([
    (5.0, 0.48, mat_neon_cyan, 2.0),
    (4.2, 0.85, mat_neon_pink, -2.6),
    (4.5, 6.6, mat_gold, 2.2),
]):
    bpy.ops.mesh.primitive_torus_add(major_radius=rad, minor_radius=0.045, major_segments=64, location=(0, PLAZA_Y, z_h))
    ring = bpy.context.active_object
    ring.rotation_euler = (math.radians(5 if r_idx == 1 else -4), 0, 0)
    ring.data.materials.append(mat_r)
    move_to_collection(ring, col_plaza)
    ring.keyframe_insert(data_path="rotation_euler", frame=1)
    ring.rotation_euler.z += spd * math.pi
    ring.keyframe_insert(data_path="rotation_euler", frame=total_frames)

mech_path = os.path.join(MODELS_DIR, "characters", "mech-brainstem.glb")
mech_focus_pos = Vector((0, PLAZA_Y, 3.2))
if os.path.exists(mech_path) and os.path.getsize(mech_path) > 100000:
    mech_pivot, mech_objs = import_glb_centered(mech_path, col_plaza, scale=2.15)
    mech_pivot.location = (0, PLAZA_Y, 0.45)
    # Orient front of humanoid robot 3/4 toward camera!
    mech_pivot.rotation_euler = (0, 0, math.radians(-145))
    mech_focus_pos = Vector((0, PLAZA_Y, 3.2))

# Also add the skeletal-animated running Fox along the right sidewalk!
fox_path = os.path.join(MODELS_DIR, "characters", "fox-animated.glb")
if os.path.exists(fox_path):
    fox_pivot, fox_objs = import_glb_centered(fox_path, col_plaza, scale=0.022)
    for o in fox_objs:
        if o.animation_data and o.animation_data.action:
            run_act = next((a for a in bpy.data.actions if "Run" in a.name), None)
            if run_act:
                o.animation_data.action = run_act
    fox_pivot.location = (10.5, -24.0, 0.25)
    fox_pivot.keyframe_insert(data_path="location", frame=1)
    fox_pivot.location = (10.5, 22.0, 0.25)
    fox_pivot.keyframe_insert(data_path="location", frame=total_frames)

# --- 2. REAL 3D `.glb` ARCHITECTURAL SKYSCRAPERS LINING BOTH SIDES OF THE GRAND BOULEVARD ---
SKYSCRAPER_FILES = [
    os.path.join(MODELS_DIR, "buildings", f)
    for f in [
        "skyscraper-a.glb", "skyscraper-b.glb", "skyscraper-c.glb",
        "skyscraper-d.glb", "skyscraper-e.glb", "building-a.glb",
        "building-c.glb", "building-f.glb",
    ]
    if os.path.exists(os.path.join(MODELS_DIR, "buildings", f))
]

entities = DATA.get("entities", [])[:36]
building_tops = []

for idx, ent in enumerate(entities):
    side = -1 if idx % 2 == 0 else 1
    row = idx // 2
    tier = row % 2  # Front avenue row + taller second skyline row!
    bx = side * (16.5 + tier * 10.5)
    by = -44.0 + (row // 2) * 11.5
    raw_h = float((ent.get("size") or [1.5, 5.0, 1.5])[1])
    z_scale = max(2.6, min(6.2, raw_h * 0.48 + tier * 1.4))
    xy_scale = 3.4 + tier * 0.8

    facade_mat = FACADE_STYLES[idx % len(FACADE_STYLES)]
    glb_file = SKYSCRAPER_FILES[idx % len(SKYSCRAPER_FILES)] if SKYSCRAPER_FILES else None

    if glb_file:
        b_piv, _ = import_glb_centered(glb_file, col_city, scale=1.0, override_mat=facade_mat)
        b_piv.location = (bx, by, 0.22)
        b_piv.rotation_euler = (0, 0, math.radians(90 if side < 0 else -90))
        final_scale = (xy_scale, xy_scale, z_scale)
    else:
        bpy.ops.mesh.primitive_cube_add(size=2.0, location=(bx, by, z_scale))
        b_piv = bpy.context.active_object
        b_piv.data.materials.append(facade_mat)
        move_to_collection(b_piv, col_city)
        final_scale = (xy_scale * 0.6, xy_scale * 0.6, z_scale)

    # Staggered animated rise-in with subtle spring settle during Shot 1!
    if row < 8:
        f0 = 1 + row * 3
        f_peak = min(total_frames, f0 + 16)
        f_settle = min(total_frames, f_peak + 6)
        b_piv.scale = (final_scale[0], final_scale[1], final_scale[2] * 0.15)
        b_piv.keyframe_insert(data_path="scale", frame=1)
        b_piv.keyframe_insert(data_path="scale", frame=f0)
        b_piv.scale = (final_scale[0], final_scale[1], final_scale[2] * 1.06)
        b_piv.keyframe_insert(data_path="scale", frame=f_peak)
        b_piv.scale = final_scale
        b_piv.keyframe_insert(data_path="scale", frame=f_settle)
    else:
        b_piv.scale = final_scale

    top_z = 2.88 * z_scale
    building_tops.append(Vector((bx, by, top_z)))

    # Glowing rooftop beacon crown
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(bx, by, top_z + 0.3))
    beacon = bpy.context.active_object
    beacon.scale = (2.4, 2.4, 0.18)
    beacon.data.materials.append(mat_neon_cyan if idx % 3 != 0 else mat_gold)
    move_to_collection(beacon, col_fx)

# --- 3. REAL 3D CARS DRIVING DOWN THE 4-LANE BOULEVARD WITH SPINNING WHEELS! ---
CAR_FILES = [
    os.path.join(MODELS_DIR, "vehicles", f)
    for f in ["car-future.glb", "car-sports.glb", "car-police.glb", "car-suv.glb"]
    if os.path.exists(os.path.join(MODELS_DIR, "vehicles", f))
]

LANES = [
    (-5.8, -1, 46.0, -48.0),
    (-2.6, -1, 32.0, -62.0),
    (2.6, 1, -48.0, 46.0),
    (5.8, 1, -30.0, 64.0),
]

hero_car_pivot = None
for c_idx in range(8):
    if not CAR_FILES:
        break
    lane_x, dir_y, y_start, y_end = LANES[c_idx % len(LANES)]
    offset_y = (c_idx // 4) * (-22.0 * dir_y)
    ys = y_start + offset_y
    ye = y_end + offset_y
    dist = ye - ys

    car_mat = CAR_PAINTS[c_idx % len(CAR_PAINTS)]
    car_piv, _ = import_glb_centered(
        CAR_FILES[c_idx % len(CAR_FILES)],
        col_vehicles,
        scale=1.55,
        override_mat=car_mat,
        wheel_spin_dist=abs(dist),
    )
    car_piv.rotation_euler = (0, 0, 0 if dir_y > 0 else math.pi)
    car_piv.location = (lane_x, ys, 0.02)
    car_piv.keyframe_insert(data_path="location", frame=1)
    car_piv.location = (lane_x, ye, 0.02)
    car_piv.keyframe_insert(data_path="location", frame=total_frames)

    # Linear interpolation for constant high-speed road velocity + motion blur!
    if car_piv.animation_data and car_piv.animation_data.action:
        for fc in getattr(car_piv.animation_data.action, "fcurves", []):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"

    if c_idx == 2:
        hero_car_pivot = car_piv

# --- 4. REAL 3D SCI-FI SPACECRAFT BANKING THROUGH THE SKYLINE WITH THRUSTER TRAILS! ---
SHIP_FILES = [
    os.path.join(MODELS_DIR, "scifi", f)
    for f in ["speeder-a.glb", "craft-racer.glb", "craft-cargo.glb"]
    if os.path.exists(os.path.join(MODELS_DIR, "scifi", f))
]

hero_ship_pivot = None
for s_idx in range(5):
    if not SHIP_FILES:
        break
    ship_piv, _ = import_glb_centered(SHIP_FILES[s_idx % len(SHIP_FILES)], col_vehicles, scale=1.9)
    # Glowing plasma thruster cone attached to rear of ship
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.38, depth=2.2, location=(0, -2.2, 0.65), rotation=(math.radians(-90), 0, 0))
    thruster = bpy.context.active_object
    thruster.data.materials.append(mat_neon_cyan if s_idx % 2 == 0 else mat_neon_pink)
    thruster.parent = ship_piv
    move_to_collection(thruster, col_vehicles)

    base_alt = 8.5 + s_idx * 2.4
    dir_s = 1 if s_idx % 2 == 0 else -1
    for k in range(9):
        frac = k / 8.0
        fnum = 1 + int(frac * (total_frames - 1))
        sy = (-52.0 + frac * 108.0) * dir_s
        sx = math.sin(frac * math.pi * 2.0 + s_idx) * 6.2
        sz = base_alt + math.cos(frac * math.pi * 2.0 + s_idx) * 1.6
        bank_roll = -math.cos(frac * math.pi * 2.0 + s_idx) * math.radians(26) * dir_s

        ship_piv.location = (sx, sy, sz)
        ship_piv.rotation_euler = (0, bank_roll, 0 if dir_s > 0 else math.pi)
        ship_piv.keyframe_insert(data_path="location", frame=fnum)
        ship_piv.keyframe_insert(data_path="rotation_euler", frame=fnum)

    if s_idx == 0:
        hero_ship_pivot = ship_piv

# --- 5. SLEEK ANIMATED DATA ENERGY ORBS RACING ALONG 4 HERO CONDUITS ---
mat_conduit_soft = make_pbr_mat("ConduitSoft", hex_to_rgb(PAL["accent_hex"]), metallic=0.3, roughness=0.2, emission_rgb=hex_to_rgb(PAL["accent_hex"]), emission_str=4.2)
plaza_core_pt = Vector((0, PLAZA_Y, 6.6))
for b_idx, b_top in enumerate(building_tops[:4]):
    mid = (b_top + plaza_core_pt) * 0.5
    mid.z += 4.2
    cdata = bpy.data.curves.new(f"Conduit_{b_idx}", type="CURVE")
    cdata.dimensions = "3D"
    cdata.bevel_depth = 0.028
    spline = cdata.splines.new("BEZIER")
    spline.bezier_points.add(2)
    for i, pt in enumerate([b_top, mid, plaza_core_pt]):
        bp = spline.bezier_points[i]
        bp.co = pt
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    cobj = bpy.data.objects.new(f"ConduitObj_{b_idx}", cdata)
    cobj.data.materials.append(mat_conduit_soft)
    move_to_collection(cobj, col_fx)

    # Moving glowing data packet sphere racing from skyscraper to Command Plaza!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.22)
    orb = bpy.context.active_object
    orb.data.materials.append(mat_neon_pink if b_idx % 2 == 0 else mat_gold)
    move_to_collection(orb, col_fx)
    for k in range(7):
        u = ((k / 6.0) + b_idx * 0.25) % 1.0
        pt = (1 - u) ** 2 * b_top + 2 * (1 - u) * u * mid + (u ** 2) * plaza_core_pt
        fnum = 1 + int((k / 6.0) * (total_frames - 1))
        orb.location = pt
        orb.keyframe_insert(data_path="location", frame=fnum)

# --- 6. HIGH-CONTRAST OBSIDIAN HOLOGRAPHIC MONOLITH + GOLD/CYAN 3D MONUMENT TITLE ---
title_text = str(DATA.get("title", "HYPERFORGE 3D")).split("/")[-1].upper()
panel_w = max(16.0, len(title_text) * 1.65)
mat_monolith = make_pbr_mat("ObsidianMonolith", (0.015, 0.022, 0.04), metallic=0.88, roughness=0.14, coat=0.9)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, PLAZA_Y + 6.35, 15.6))
monolith = bpy.context.active_object
monolith.scale = (panel_w, 0.28, 3.6)
monolith.data.materials.append(mat_monolith)
move_to_collection(monolith, col_fx)

# Glowing cyan border rim around the monolith title plate
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, PLAZA_Y + 6.42, 15.6))
mono_rim = bpy.context.active_object
mono_rim.scale = (panel_w + 0.24, 0.16, 3.82)
mono_rim.data.materials.append(mat_neon_cyan)
move_to_collection(mono_rim, col_fx)

bpy.ops.object.text_add(location=(0, PLAZA_Y + 6.05, 14.8))
txt_obj = bpy.context.active_object
txt_obj.data.body = title_text
txt_obj.data.align_x = "CENTER"
txt_obj.data.extrude = 0.26
txt_obj.data.bevel_depth = 0.04
txt_obj.data.size = 2.15
txt_obj.data.space_character = 1.12
txt_obj.rotation_euler = (math.radians(90), 0, 0)
txt_obj.data.materials.append(mat_gold)
move_to_collection(txt_obj, col_fx)

# ==============================================================================
# 7. FOUR MULTI-CAMERA HOLLYWOOD DIRECTOR SHOTS (BOUND VIA TIMELINE MARKERS!)
# ==============================================================================
q1 = 1
q2 = total_frames // 4 + 1          # e.g. frame 49 (2.0s)
q3 = (total_frames * 2) // 4 + 1    # e.g. frame 97 (4.0s)
q4 = (total_frames * 3) // 4 + 1    # e.g. frame 145 (6.0s)

def make_cinema_cam(name, lens, dof_target=None, fstop=2.8):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    if dof_target:
        cd.dof.use_dof = True
        cd.dof.focus_object = dof_target
        cd.dof.aperture_fstop = fstop
    co = bpy.data.objects.new(name, cd)
    col_world.objects.link(co)
    if dof_target:
        tr = co.constraints.new(type="TRACK_TO")
        tr.target = dof_target
        tr.track_axis = "TRACK_NEGATIVE_Z"
        tr.up_axis = "UP_Y"
    return co

# SHOT 1 (Frames 1..q2-1): Low Street-Level Boulevard Action Tracking Shot (32mm)
t1 = bpy.data.objects.new("Target_Shot1", None)
col_world.objects.link(t1)
t1.location = (0, -8.0, 2.2)
t1.keyframe_insert(data_path="location", frame=q1)
t1.location = (0, 8.0, 3.6)
t1.keyframe_insert(data_path="location", frame=q2)

cam1 = make_cinema_cam("CAM_01_BOULEVARD_ACTION", 30.0, dof_target=t1, fstop=3.2)
cam1.location = (7.2, -32.0, 1.8)
cam1.keyframe_insert(data_path="location", frame=q1)
cam1.location = (5.4, -14.0, 2.8)
cam1.keyframe_insert(data_path="location", frame=q2)

# SHOT 2 (Frames q2..q3-1): Hero Medium-Close Shallow-DOF Orbit Around the 59-Material Animated Robot Mech!
t2 = bpy.data.objects.new("Target_Shot2_Mech", None)
t2.location = mech_focus_pos
col_world.objects.link(t2)

cam2 = make_cinema_cam("CAM_02_MECH_HERO", 42.0, dof_target=t2, fstop=4.5)
cam2.location = (-4.6, PLAZA_Y - 7.8, 2.8)
cam2.keyframe_insert(data_path="location", frame=q2)
cam2.location = (4.2, PLAZA_Y - 7.4, 3.5)
cam2.keyframe_insert(data_path="location", frame=q3)

# SHOT 3 (Frames q3..q4-1): High-Speed Aerial Banking Spacecraft Chase Cam (26mm)
cam3 = make_cinema_cam("CAM_03_SPEEDER_CHASE", 26.0, dof_target=hero_ship_pivot, fstop=4.0)
if hero_ship_pivot:
    cam3.location = (3.5, -12.0, 10.2)
    cam3.keyframe_insert(data_path="location", frame=q3)
    cam3.location = (-3.5, 26.0, 12.0)
    cam3.keyframe_insert(data_path="location", frame=q4)
else:
    cam3.location = (0, -20, 12)

# SHOT 4 (Frames q4..total_frames): Grand Golden-Hour Metropolis Crane Reveal + 3D Monument Title (24mm)
t4 = bpy.data.objects.new("Target_Shot4_Finale", None)
col_world.objects.link(t4)
t4.location = (0, PLAZA_Y + 4.0, 9.5)

cam4 = make_cinema_cam("CAM_04_EPIC_FINALE", 24.0, dof_target=t4, fstop=5.6)
cam4.location = (-10.0, -30.0, 9.5)
cam4.keyframe_insert(data_path="location", frame=q4)
cam4.location = (4.0, -36.0, 15.0)
cam4.keyframe_insert(data_path="location", frame=total_frames)

# Bind all 4 cameras to Timeline Markers for automatic hard cuts during single animation render!
scene.camera = cam1
for f_mark, cam_obj, label in [
    (q1, cam1, "SHOT_01_BOULEVARD"),
    (q2, cam2, "SHOT_02_MECH_HERO"),
    (q3, cam3, "SHOT_03_SPEEDER_CHASE"),
    (q4, cam4, "SHOT_04_EPIC_FINALE"),
]:
    m = scene.timeline_markers.new(name=label, frame=f_mark)
    m.camera = cam_obj

# Save fully editable 4-Camera Blender 5.3 Director Project!
blend_path = os.path.join(OUT_DIR, "scene.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_path)

# Render Hero Poster Frame from Shot 4 Grand Finale (shows entire Metropolis + Mech Plaza + Spacecraft + 3D Title!)
hero_frame = min(total_frames, q4 + (total_frames - q4) // 2)
scene.frame_set(hero_frame)
hero_path = os.path.join(OUT_DIR, "hero_frame.png")
scene.render.filepath = hero_path
bpy.ops.render.render(write_still=True)

# Also render Shot 2 Mech Hero Close-up still so README & user get BOTH stills immediately!
mech_still_path = os.path.join(OUT_DIR, "shot2_mech_hero.png")
scene.frame_set(q2 + (q3 - q2) // 2)
scene.render.filepath = mech_still_path
bpy.ops.render.render(write_still=True)

frames_dir = os.path.join(OUT_DIR, "frames")
if not STILL_ONLY:
    os.makedirs(frames_dir, exist_ok=True)
    scene.render.filepath = os.path.join(frames_dir, "frame_")
    bpy.ops.render.render(animation=True)

cut_times = [round((f - 1) / FPS, 3) for f in (q1, q2, q3, q4)]
summary = {
    "version": "4.0.0-apex-director",
    "blendPath": blend_path,
    "heroFramePath": hero_path,
    "mechHeroFramePath": mech_still_path,
    "framesDir": None if STILL_ONLY else frames_dir,
    "totalFrames": total_frames,
    "fps": FPS,
    "cutTimesSec": cut_times,
    "shots": 4,
    "resolution": f"{WIDTH}x{HEIGHT}",
    "engine": scene.render.engine,
}
with open(os.path.join(OUT_DIR, "blender_manifest.json"), "w", encoding="utf-8") as mf:
    json.dump(summary, mf, indent=2)
print("HYPERFORGE_V4_APEX_OK:", json.dumps(summary))
