"""
HyperForge 3D v3.0 — Film-Studio Blender 5.3 Cinema VFX Engine
Blade Runner / Tron Legacy grade procedural 3D cinema from any HyperForge scene.json:
  - Multi-tiered stepped obsidian-glass megastructures (podium + shaft + penthouse + spires + selective noise-masked windows)
  - Massive distant Orbital Megastructure Halo Ring in misty night sky
  - Real Volumetric Fog Volume (Principled Volume) for atmospheric depth & light shafts
  - Animated Flying Neon Traffic Light-Trails weaving between skyscrapers
  - Dramatic Low-Angle Cinema Camera (28mm anamorphic-feel) sweeping through the wet neon canyon
  - Blender 5.3 Compositor: Fog Glow + Horizontal Anamorphic Lens Streaks + AgX Punchy Contrast
"""
import json
import math
import os
import random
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
RNG = random.Random(42)

THEME_PALETTES = {
    "cyberpunk": {
        "sky_top": (0.002, 0.004, 0.015),
        "sky_horizon": (0.04, 0.012, 0.075),
        "fog": (0.03, 0.055, 0.11),
        "key": (0.0, 0.85, 1.0),
        "rim": (1.0, 0.08, 0.42),
        "warm": (1.0, 0.58, 0.12),
        "floor": (0.006, 0.008, 0.014),
        "grid": "#00e5ff",
        "halo": "#ff1e6e",
    },
    "studio": {
        "sky_top": (0.006, 0.01, 0.02),
        "sky_horizon": (0.03, 0.06, 0.12),
        "fog": (0.04, 0.07, 0.12),
        "key": (1.0, 0.95, 0.9),
        "rim": (0.18, 0.68, 1.0),
        "warm": (1.0, 0.72, 0.35),
        "floor": (0.01, 0.012, 0.018),
        "grid": "#60a5fa",
        "halo": "#38bdf8",
    },
    "matrix": {
        "sky_top": (0.002, 0.008, 0.004),
        "sky_horizon": (0.008, 0.055, 0.02),
        "fog": (0.01, 0.07, 0.025),
        "key": (0.1, 1.0, 0.42),
        "rim": (0.0, 0.8, 0.3),
        "warm": (0.4, 1.0, 0.6),
        "floor": (0.005, 0.012, 0.007),
        "grid": "#00ff66",
        "halo": "#22c55e",
    },
    "sunset": {
        "sky_top": (0.015, 0.005, 0.035),
        "sky_horizon": (0.28, 0.05, 0.09),
        "fog": (0.14, 0.04, 0.08),
        "key": (1.0, 0.48, 0.1),
        "rim": (1.0, 0.06, 0.42),
        "warm": (1.0, 0.72, 0.2),
        "floor": (0.012, 0.006, 0.015),
        "grid": "#fb923c",
        "halo": "#ff006e",
    },
    "noir": {
        "sky_top": (0.004, 0.004, 0.006),
        "sky_horizon": (0.035, 0.03, 0.025),
        "fog": (0.03, 0.03, 0.035),
        "key": (0.95, 0.95, 1.0),
        "rim": (1.0, 0.62, 0.14),
        "warm": (1.0, 0.72, 0.28),
        "floor": (0.007, 0.007, 0.009),
        "grid": "#f59e0b",
        "halo": "#f59e0b",
    },
}

PAL = THEME_PALETTES.get(DATA.get("theme", "cyberpunk"), THEME_PALETTES["cyberpunk"])

def hex_to_rgb(hex_str):
    h = str(hex_str or "#00e5ff").lstrip("#")
    if len(h) != 6:
        return (0.0, 0.9, 1.0)
    return tuple(pow(int(h[i:i+2], 16) / 255.0, 2.2) for i in (0, 2, 4))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# Render Engine: Blender 5.3 EEVEE with Raytraced Reflections & Volumetrics
scene.render.engine = "BLENDER_EEVEE"
if hasattr(scene, "eevee"):
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = max(24, SAMPLES)
    if hasattr(scene.eevee, "use_raytracing"):
        scene.eevee.use_raytracing = True
    if hasattr(scene.eevee, "use_shadows"):
        scene.eevee.use_shadows = True
    if hasattr(scene.eevee, "volumetric_tile_size"):
        scene.eevee.volumetric_tile_size = "4"

scene.render.resolution_x = WIDTH
scene.render.resolution_y = HEIGHT
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.render.image_settings.file_format = "PNG"

# AgX High-Contrast Film Look
scene.view_settings.view_transform = "AgX"
try:
    scene.view_settings.look = "AgX - High Contrast"
except Exception:
    try:
        scene.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
scene.view_settings.exposure = 0.2

# --- Deep Atmospheric Night Sky ---
world = bpy.data.worlds.new("HyperForgeCinemaWorld")
scene.world = world
world.use_nodes = True
wnodes = world.node_tree.nodes
wlinks = world.node_tree.links
wnodes.clear()

w_out = wnodes.new("ShaderNodeOutputWorld")
w_bg = wnodes.new("ShaderNodeBackground")
w_bg.inputs["Strength"].default_value = 0.65

w_coord = wnodes.new("ShaderNodeTexCoord")
w_sep = wnodes.new("ShaderNodeSeparateXYZ")
w_ramp = wnodes.new("ShaderNodeValToRGB")
w_ramp.color_ramp.elements[0].position = 0.0
w_ramp.color_ramp.elements[0].color = (*PAL["sky_horizon"], 1.0)
w_ramp.color_ramp.elements[1].position = 0.28
w_ramp.color_ramp.elements[1].color = (*PAL["sky_top"], 1.0)

wlinks.new(w_coord.outputs["Generated"], w_sep.inputs["Vector"])
wlinks.new(w_sep.outputs["Z"], w_ramp.inputs["Fac"])
wlinks.new(w_ramp.outputs["Color"], w_bg.inputs["Color"])
wlinks.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

# --- Hollywood Compositor: Fog Glow Bloom + Anamorphic Horizontal Lens Streaks ---
try:
    scene.use_nodes = True
    if scene.node_tree:
        cnodes = scene.node_tree.nodes
        clinks = scene.node_tree.links
        cnodes.clear()
        c_rl = cnodes.new("CompositorNodeRLayers")

        c_bloom = cnodes.new("CompositorNodeGlare")
        c_bloom.glare_type = "FOG_GLOW"
        c_bloom.quality = "HIGH"
        c_bloom.threshold = 1.1
        c_bloom.size = 8
        c_bloom.mix = 0.0

        c_streaks = cnodes.new("CompositorNodeGlare")
        c_streaks.glare_type = "STREAKS"
        c_streaks.quality = "HIGH"
        c_streaks.streaks = 2
        c_streaks.angle_offset = 0.0
        c_streaks.threshold = 2.6
        c_streaks.fade = 0.88
        c_streaks.mix = -0.35

        c_comp = cnodes.new("CompositorNodeComposite")
        clinks.new(c_rl.outputs["Image"], c_bloom.inputs["Image"])
        clinks.new(c_bloom.outputs["Image"], c_streaks.inputs["Image"])
        clinks.new(c_streaks.outputs["Image"], c_comp.inputs["Image"])
except Exception:
    pass

col_world = bpy.data.collections.new("Environment")
col_arch = bpy.data.collections.new("Megastructures")
col_fx = bpy.data.collections.new("Cinema_VFX")
scene.collection.children.link(col_world)
scene.collection.children.link(col_arch)
scene.collection.children.link(col_fx)

# --- Studio Materials ---
def make_rain_asphalt_material():
    """Photorealistic dark rain-slicked asphalt with glossy puddles + rough dry patches."""
    mat = bpy.data.materials.new("RainSlickAsphalt")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*PAL["floor"], 1.0)
    bsdf.inputs["Metallic"].default_value = 0.25
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 1.0
        bsdf.inputs["Coat Roughness"].default_value = 0.02

    coord = nodes.new("ShaderNodeTexCoord")
    puddle_noise = nodes.new("ShaderNodeTexNoise")
    puddle_noise.inputs["Scale"].default_value = 0.14
    puddle_noise.inputs["Detail"].default_value = 6.0
    puddle_noise.inputs["Roughness"].default_value = 0.55

    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.42
    ramp.color_ramp.elements[0].color = (0.015, 0.015, 0.015, 1.0)  # Mirror-like wet puddle
    ramp.color_ramp.elements[1].position = 0.62
    ramp.color_ramp.elements[1].color = (0.34, 0.34, 0.34, 1.0)     # Wet asphalt grain

    micro_noise = nodes.new("ShaderNodeTexNoise")
    micro_noise.inputs["Scale"].default_value = 28.0
    micro_noise.inputs["Detail"].default_value = 10.0

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.04

    links.new(coord.outputs["Object"], puddle_noise.inputs["Vector"])
    links.new(puddle_noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Roughness"])
    links.new(coord.outputs["Object"], micro_noise.inputs["Vector"])
    links.new(micro_noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat

def make_obsidian_armor_material():
    mat = bpy.data.materials.new("ObsidianArmor")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.012, 0.015, 0.022, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.92
    bsdf.inputs["Roughness"].default_value = 0.24
    return mat

def make_blade_runner_tower_material(name, hex_color):
    """Dark obsidian reflective glass with SELECTIVE warm/accent lit office windows (no zebra stripes!)."""
    rgb = hex_to_rgb(hex_color)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.012, 0.016, 0.026, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.92
    bsdf.inputs["Roughness"].default_value = 0.11

    coord = nodes.new("ShaderNodeTexCoord")

    # Fine architectural floor slits along Z
    wave_z = nodes.new("ShaderNodeTexWave")
    wave_z.wave_type = "BANDS"
    wave_z.bands_direction = "Z"
    wave_z.inputs["Scale"].default_value = 1.4
    ramp_z = nodes.new("ShaderNodeValToRGB")
    ramp_z.color_ramp.interpolation = "CONSTANT"
    ramp_z.color_ramp.elements[0].position = 0.0
    ramp_z.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp_z.color_ramp.elements[1].position = 0.72  # Thin sleek window strips, mostly dark glass!
    ramp_z.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

    # Organic Voronoi/Noise occupancy mask so only ~35% of offices are lit!
    vor = nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "F1"
    vor.inputs["Scale"].default_value = 2.8
    vor.inputs["Randomness"].default_value = 0.0  # Crisp architectural window blocks!
    ramp_occ = nodes.new("ShaderNodeValToRGB")
    ramp_occ.color_ramp.interpolation = "CONSTANT"
    ramp_occ.color_ramp.elements[0].position = 0.0
    ramp_occ.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp_occ.color_ramp.elements[1].position = 0.62
    ramp_occ.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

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
    links.new(coord.outputs["Object"], vor.inputs["Vector"])
    links.new(vor.outputs["Color"], ramp_occ.inputs["Fac"])
    links.new(ramp_z.outputs["Color"], mul.inputs["A"])
    links.new(ramp_occ.outputs["Color"], mul.inputs["B"])
    links.new(mul.outputs["Result"], tint.inputs["A"])

    if "Emission Color" in bsdf.inputs:
        links.new(tint.outputs["Result"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 7.5
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat

def make_neon_material(name, hex_color, strength=18.0):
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

def make_volumetric_atmosphere_material():
    mat = bpy.data.materials.new("CinemaAtmosphereFog")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    vol = nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*PAL["fog"], 1.0)
    vol.inputs["Density"].default_value = 0.0085
    vol.inputs["Anisotropy"].default_value = 0.65
    links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return mat

mat_floor = make_rain_asphalt_material()
mat_armor = make_obsidian_armor_material()
mat_grid_dim = make_neon_material("GridSubtle", PAL["grid"], strength=2.6)
mat_halo = make_neon_material("OrbitalHalo", PAL["halo"], strength=24.0)
mat_cyan_hot = make_neon_material("CyanHot", PAL["grid"], strength=22.0)

# --- Infinite Rain-Slicked Asphalt Ground ---
bpy.ops.mesh.primitive_plane_add(size=2400, location=(0, 0, 0))
ground = bpy.context.active_object
ground.name = "RainSlickGround"
ground.data.materials.append(mat_floor)
col_world.objects.link(ground)
scene.collection.objects.unlink(ground)

# Subtle glowing cyber-boulevard street strips (not overwhelming)
for i in range(-48, 54, 12):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(i, 0, 0.008))
    sx = bpy.context.active_object
    sx.scale = (0.045, 72.0, 0.008)
    sx.data.materials.append(mat_grid_dim)
    col_world.objects.link(sx)
    scene.collection.objects.unlink(sx)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, i, 0.008))
    sy = bpy.context.active_object
    sy.scale = (72.0, 0.045, 0.008)
    sy.data.materials.append(mat_grid_dim)
    col_world.objects.link(sy)
    scene.collection.objects.unlink(sy)

# Volumetric Atmosphere Box enveloping the city for real depth haze & god-rays
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 26))
vol_box = bpy.context.active_object
vol_box.name = "AtmosphericFogVolume"
vol_box.scale = (180, 180, 60)
vol_box.data.materials.append(make_volumetric_atmosphere_material())
col_world.objects.link(vol_box)
scene.collection.objects.unlink(vol_box)

# --- Dramatic Chiaroscuro Cinema Lighting ---
def add_spot_or_area(name, loc, target, energy, size, color):
    ldata = bpy.data.lights.new(name=name, type="AREA")
    ldata.energy = energy
    ldata.size = size
    ldata.color = color
    lobj = bpy.data.objects.new(name=name, object_data=ldata)
    lobj.location = loc
    lobj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    col_world.objects.link(lobj)
    return lobj

add_spot_or_area("HeroRim_Cyan", (38, -34, 24), (0, 0, 6), 55000, 16.0, PAL["key"])
add_spot_or_area("HeroRim_Magenta", (-40, 38, 22), (0, 0, 6), 60000, 18.0, PAL["rim"])
add_spot_or_area("WarmCityGlow", (0, -28, 12), (0, 0, 4), 22000, 14.0, PAL["warm"])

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
max_h = 8.0

# --- Build Multi-Tiered Stepped Blade-Runner Megastructures ---
for idx, ent in enumerate(DATA.get("entities", [])):
    eid = ent.get("id", f"obj_{idx}")
    bx, by, bz = to_blender_pos(ent.get("position", [0, 0, 0]))
    w, h, d = ent.get("size", [1.4, 3.0, 1.4])
    # Boost dramatic skyline height variation
    h = float(h) * 1.45
    color = ent.get("color", "#00e5ff")
    shape = ent.get("shape", "box")

    min_x, max_x = min(min_x, bx), max(max_x, bx)
    min_y, max_y = min(min_y, by), max(max_y, by)
    max_h = max(max_h, bz + h)

    if color not in mat_cache:
        mat_cache[color] = make_blade_runner_tower_material(f"TowerGlass_{color}", color)
    mat_glass = mat_cache[color]
    mat_accent = make_neon_material(f"Accent_{eid}", color, strength=18.0)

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
        # Sleek Armored Cylindrical Data Silo with glowing vertical fin rings
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=w * 0.56, depth=h * 0.22, location=(0, 0, h * 0.11))
        base = bpy.context.active_object
        base.data.materials.append(mat_armor)
        base.parent = pivot
        col_arch.objects.link(base)
        scene.collection.objects.unlink(base)

        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=w * 0.46, depth=h * 0.78, location=(0, 0, h * 0.61))
        shaft = bpy.context.active_object
        shaft.data.materials.append(mat_glass)
        shaft.parent = pivot
        col_arch.objects.link(shaft)
        scene.collection.objects.unlink(shaft)

        bpy.ops.mesh.primitive_torus_add(major_radius=w * 0.54, minor_radius=0.06, location=(0, 0, h * 0.96))
        halo = bpy.context.active_object
        halo.data.materials.append(mat_accent)
        halo.parent = pivot
        col_arch.objects.link(halo)
        scene.collection.objects.unlink(halo)
    elif shape in ("octahedron", "cone"):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=w * 0.55, location=(0, 0, h * 0.5))
        core = bpy.context.active_object
        core.data.materials.append(mat_accent)
        core.parent = pivot
        col_arch.objects.link(core)
        scene.collection.objects.unlink(core)
    else:
        # 3-Tier Stepped Cyberpunk Megastructure:
        # Tier 1: Dark Armored Podium Base
        podium_h = max(0.8, h * 0.2)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, podium_h * 0.5))
        podium = bpy.context.active_object
        podium.scale = (w * 1.15, d * 1.15, podium_h)
        podium.data.materials.append(mat_armor)
        podium.parent = pivot
        col_arch.objects.link(podium)
        scene.collection.objects.unlink(podium)

        # Glowing Podium Collar Strip
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, podium_h + 0.05))
        collar = bpy.context.active_object
        collar.scale = (w * 1.17, d * 1.17, 0.07)
        collar.data.materials.append(mat_accent)
        collar.parent = pivot
        col_arch.objects.link(collar)
        scene.collection.objects.unlink(collar)

        # Tier 2: Obsidian Glass Main Shaft with selective lit windows
        shaft_h = h * 0.65
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, podium_h + shaft_h * 0.5))
        shaft = bpy.context.active_object
        shaft.scale = (w * 0.92, d * 0.92, shaft_h)
        bpy.ops.object.transform_apply(scale=True)
        bev = shaft.modifiers.new(name="Bevel", type="BEVEL")
        bev.width = 0.045
        bev.segments = 2
        shaft.data.materials.append(mat_glass)
        shaft.parent = pivot
        col_arch.objects.link(shaft)
        scene.collection.objects.unlink(shaft)

        # Tier 3: Stepped Penthouse Crown + Neon Rim + Twin Spires
        pent_h = h * 0.18
        pent_z = podium_h + shaft_h
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, pent_z + pent_h * 0.5))
        pent = bpy.context.active_object
        pent.scale = (w * 0.66, d * 0.66, pent_h)
        pent.data.materials.append(mat_armor)
        pent.parent = pivot
        col_arch.objects.link(pent)
        scene.collection.objects.unlink(pent)

        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, pent_z + pent_h + 0.04))
        trim = bpy.context.active_object
        trim.scale = (w * 0.68, d * 0.68, 0.07)
        trim.data.materials.append(mat_accent)
        trim.parent = pivot
        col_arch.objects.link(trim)
        scene.collection.objects.unlink(trim)

        if h >= 8.0:
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.04, depth=2.6, location=(w * 0.16, 0, pent_z + pent_h + 1.3))
            sp1 = bpy.context.active_object
            sp1.data.materials.append(mat_accent)
            sp1.parent = pivot
            col_arch.objects.link(sp1)
            scene.collection.objects.unlink(sp1)

            # Floating holographic ring around hero megatowers
            if idx % 7 == 0:
                bpy.ops.mesh.primitive_torus_add(major_radius=w * 0.95, minor_radius=0.045, location=(0, 0, pent_z + 0.4))
                hring = bpy.context.active_object
                hring.data.materials.append(mat_halo)
                hring.parent = pivot
                col_arch.objects.link(hring)
                scene.collection.objects.unlink(hring)

    kfs = ent.get("keyframes")
    if kfs and len(kfs) >= 2:
        for kf in kfs:
            fnum = max(1, min(total_frames, int((float(kf["t"]) / duration_sec) * total_frames) + 1))
            pivot.location = to_blender_pos(kf["pos"])
            pivot.keyframe_insert(data_path="location", frame=fnum)

    entity_centers[eid] = Vector((bx, by, bz + h * 0.72))

cx = (min_x + max_x) * 0.5 if max_x > min_x else 0.0
cy = (min_y + max_y) * 0.5 if max_y > min_y else 0.0
span = max(20.0, (max_x - min_x), (max_y - min_y))

# --- Massive Distant Orbital Megastructure Halo Ring in the Misty Night Sky ---
bpy.ops.mesh.primitive_torus_add(
    major_radius=span * 0.95,
    minor_radius=0.42,
    major_segments=96,
    minor_segments=16,
    location=(cx - span * 0.45, cy + span * 1.15, max_h * 0.85),
    rotation=(math.radians(72), math.radians(14), math.radians(-22)),
)
mega_halo = bpy.context.active_object
mega_halo.name = "OrbitalMegaHalo"
mega_halo.data.materials.append(mat_halo)
col_fx.objects.link(mega_halo)
scene.collection.objects.unlink(mega_halo)

# Inner cyan counter-ring
bpy.ops.mesh.primitive_torus_add(
    major_radius=span * 0.78,
    minor_radius=0.18,
    major_segments=96,
    minor_segments=12,
    location=(cx - span * 0.45, cy + span * 1.15, max_h * 0.85),
    rotation=(math.radians(72), math.radians(14), math.radians(-22)),
)
inner_halo = bpy.context.active_object
inner_halo.name = "OrbitalInnerHalo"
inner_halo.data.materials.append(mat_cyan_hot)
col_fx.objects.link(inner_halo)
scene.collection.objects.unlink(inner_halo)

# --- Glowing High-Altitude Laser Data Beams ---
for idx, link in enumerate(DATA.get("links", [])[:22]):
    p0 = entity_centers.get(link.get("from"))
    p2 = entity_centers.get(link.get("to"))
    if not p0 or not p2:
        continue
    mid = (p0 + p2) * 0.5
    mid.z += max(3.5, (p0 - p2).length * 0.25)

    curve_data = bpy.data.curves.new(f"Beam_{idx}", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = 0.055
    curve_data.bevel_resolution = 4
    spline = curve_data.splines.new("BEZIER")
    spline.bezier_points.add(2)
    for i, pt in enumerate([p0, mid, p2]):
        bp = spline.bezier_points[i]
        bp.co = pt
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"

    beam = bpy.data.objects.new(f"BeamObj_{idx}", curve_data)
    beam.data.materials.append(make_neon_material(f"BeamNeon_{idx}", PAL["halo"] if idx % 2 == 0 else PAL["grid"], strength=20.0))
    col_fx.objects.link(beam)

# --- Animated Flying Neon Traffic Light-Streaks Weaving Through the City ---
for t_idx in range(18):
    alt = RNG.uniform(3.0, max_h * 0.85)
    lane = RNG.uniform(-span * 0.55, span * 0.55)
    is_x = (t_idx % 2 == 0)
    col_hex = PAL["grid"] if t_idx % 3 != 0 else PAL["halo"]
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, alt))
    car = bpy.context.active_object
    car.name = f"TrafficStreak_{t_idx}"
    car.scale = (2.4, 0.08, 0.08) if is_x else (0.08, 2.4, 0.08)
    car.data.materials.append(make_neon_material(f"CarGlow_{t_idx}", col_hex, strength=26.0))
    col_fx.objects.link(car)
    scene.collection.objects.unlink(car)

    d_sign = 1 if t_idx % 4 < 2 else -1
    start_p = (cx - d_sign * span * 0.8, cy + lane, alt) if is_x else (cx + lane, cy - d_sign * span * 0.8, alt)
    end_p = (cx + d_sign * span * 0.8, cy + lane, alt) if is_x else (cx + lane, cy + d_sign * span * 0.8, alt)
    car.location = start_p
    car.keyframe_insert(data_path="location", frame=1)
    car.location = end_p
    car.keyframe_insert(data_path="location", frame=total_frames)

# --- Dramatic Low-Angle Hero Cinema Camera (Blade Runner Sweeping Shot!) ---
target_empty = bpy.data.objects.new("CameraLookAt", None)
target_empty.location = (cx, cy, max_h * 0.52)
col_world.objects.link(target_empty)

cam_data = bpy.data.cameras.new("CinemaCamera")
cam_data.lens = 26.0
cam_data.dof.use_dof = True
cam_data.dof.focus_object = target_empty
cam_data.dof.aperture_fstop = 2.8  # Cinematic shallow depth of field!

cam_obj = bpy.data.objects.new("CinemaCamera", cam_data)
col_world.objects.link(cam_obj)
scene.camera = cam_obj

track = cam_obj.constraints.new(type="TRACK_TO")
track.target = target_empty
track.track_axis = "TRACK_NEGATIVE_Z"
track.up_axis = "UP_Y"

# Sleek, subtle metallic-neon floating 3D sky title framed cleanly inside the Orbital Halo!
title_text = str(DATA.get("title", "HYPERFORGE 3D")).split("/")[-1].upper()
bpy.ops.object.text_add(location=(cx, cy, max_h * 0.94))
txt_obj = bpy.context.active_object
txt_obj.data.body = title_text
txt_obj.data.align_x = "CENTER"
txt_obj.data.extrude = 0.12
txt_obj.data.bevel_depth = 0.025
txt_obj.data.size = max(1.6, span * 0.048)
txt_obj.data.space_character = 1.25  # Sleek cinema letter-spacing!
txt_obj.data.materials.append(make_neon_material("CinemaTitle", "#e2f8ff", strength=14.0))
col_fx.objects.link(txt_obj)
scene.collection.objects.unlink(txt_obj)

txt_track = txt_obj.constraints.new(type="TRACK_TO")
txt_track.target = cam_obj
txt_track.track_axis = "TRACK_Z"
txt_track.up_axis = "UP_Y"

# Low-angle dramatic arc sweeping across the wet neon reflections looking UP at the skyline & halo
cam_r = span * 1.04
num_keys = 7
for i in range(num_keys):
    frac = i / (num_keys - 1)
    angle = math.radians(-112) + frac * math.radians(68)
    fnum = 1 + int(frac * (total_frames - 1))
    cam_z = 4.2 + frac * 7.8  # Starts low near wet asphalt reflections, rises heroically!
    cam_obj.location = (
        cx + math.cos(angle) * cam_r,
        cy + math.sin(angle) * cam_r,
        cam_z,
    )
    cam_obj.keyframe_insert(data_path="location", frame=fnum)

# Save editable Blender 5.3 studio file
blend_path = os.path.join(OUT_DIR, "scene.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_path)

# Render Hero Frame at dramatic mid-rise sweet spot
hero_frame = min(total_frames, max(1, int(total_frames * 0.45)))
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
print("HYPERFORGE_BLENDER_V3_OK:", json.dumps(summary))
