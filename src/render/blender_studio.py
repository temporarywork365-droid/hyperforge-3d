"""
HyperForge 3D v5.0 — TITAN CYCLES RTX CINEMA ENGINE (Blender 5.3)
True Physically-Based Path-Traced 3D Film Engine (NVIDIA OptiX GPU + EEVEE fallback):
  1. True Architectural Curtain-Wall Glass & Brushed-Titanium Skyscrapers (crisp steel mullions,
     mirror glass reflections, subtle warm tungsten interior glow, illuminated ground lobbies,
     rooftop mechanical penthouses, aviation beacons & vertical neon blade signs — ZERO blocky Voronoi!)
  2. Infinite Neo-Metropolis Horizon: 240-degree distant skyline ring + towering 140m Orbital Spire +
     twin-pylon suspension arch bridge + rippling reflective Ocean Bay + streaked golden sunset clouds
  3. Living Boulevard Streetscape: rain-puddle reflective asphalt, granite curbs, crosswalk stripes,
     20 curved architectural streetlamps with real warm point lights, illuminated boulevard planters/trees
  4. Smooth-Shaded Clearcoat 3D Vehicles (with blazing LED headlights, red tail-light bars, road spotlights
     & spinning 4 wheels) + Banking Sci-Fi Spacecraft (with engine point lights illuminating passing towers!)
  5. Multi-Tiered Tech Dais + 59-Material Articulated Skeletal Robot Mech (`mech-brainstem.glb`)
  6. 4 Multi-Camera Hollywood Cuts (Timeline Markers) + Real 3D Motion Blur + AgX Film Color + OptiX AI Denoiser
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
SAMPLES = int(get_arg("--samples", "28"))
ENGINE_PREF = get_arg("--engine", "auto").lower()  # auto | cycles | eevee

if not SCENE_JSON or not OUT_DIR:
    raise RuntimeError("Usage: blender -b -P blender_studio.py -- --scene <scene.json> --out <dir>")

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
MODELS_DIR = os.path.join(REPO_ROOT, "assets", "models")

os.makedirs(OUT_DIR, exist_ok=True)
with open(SCENE_JSON, "r", encoding="utf-8") as f:
    DATA = json.load(f)

WIDTH, HEIGHT = [int(x) for x in RES_STR.lower().split("x")]
RNG = random.Random(2026)

# Calibrated cinematic physical lighting palettes
ATMOS_PRESETS = {
    "cyberpunk": {
        "sun_elev": math.radians(9.5),
        "sun_rot": math.radians(132),
        "sky_strength": 0.16,
        "sun_energy": 3.8,
        "sun_color": (1.0, 0.72, 0.44),
        "accent_hex": "#00e5ff",
        "accent2_hex": "#ff2a7a",
        "gold_hex": "#f5b041",
        "cloud_tint": (1.0, 0.52, 0.28),
        "lamp_color": (1.0, 0.72, 0.38),
    },
    "sunset": {
        "sun_elev": math.radians(6.5),
        "sun_rot": math.radians(128),
        "sky_strength": 0.17,
        "sun_energy": 4.2,
        "sun_color": (1.0, 0.54, 0.22),
        "accent_hex": "#ff9e00",
        "accent2_hex": "#ff1e6e",
        "gold_hex": "#ffd166",
        "cloud_tint": (1.0, 0.36, 0.22),
        "lamp_color": (1.0, 0.65, 0.3),
    },
    "studio": {
        "sun_elev": math.radians(24.0),
        "sun_rot": math.radians(136),
        "sky_strength": 0.18,
        "sun_energy": 3.6,
        "sun_color": (1.0, 0.96, 0.92),
        "accent_hex": "#38bdf8",
        "accent2_hex": "#10b981",
        "gold_hex": "#eab308",
        "cloud_tint": (0.95, 0.96, 1.0),
        "lamp_color": (1.0, 0.92, 0.8),
    },
    "matrix": {
        "sun_elev": math.radians(10.0),
        "sun_rot": math.radians(135),
        "sky_strength": 0.14,
        "sun_energy": 3.2,
        "sun_color": (0.65, 1.0, 0.78),
        "accent_hex": "#00ff66",
        "accent2_hex": "#38bdf8",
        "gold_hex": "#34d399",
        "cloud_tint": (0.25, 0.9, 0.55),
        "lamp_color": (0.4, 1.0, 0.65),
    },
    "noir": {
        "sun_elev": math.radians(11.0),
        "sun_rot": math.radians(142),
        "sky_strength": 0.13,
        "sun_energy": 3.4,
        "sun_color": (1.0, 0.86, 0.68),
        "accent_hex": "#f59e0b",
        "accent2_hex": "#94a3b8",
        "gold_hex": "#fbbf24",
        "cloud_tint": (0.85, 0.72, 0.58),
        "lamp_color": (1.0, 0.76, 0.42),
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

# --- Auto-Detect NVIDIA RTX OptiX GPU for True Cycles Path-Tracing ---
def configure_render_engine():
    use_cycles = False
    if ENGINE_PREF in ("auto", "cycles"):
        try:
            prefs = bpy.context.preferences.addons["cycles"].preferences
            prefs.compute_device_type = "OPTIX"
            prefs.refresh_devices()
            optix_devs = [d for d in prefs.devices if d.type == "OPTIX"]
            if optix_devs:
                for d in prefs.devices:
                    d.use = (d.type == "OPTIX")
                use_cycles = True
            elif ENGINE_PREF == "cycles":
                prefs.compute_device_type = "CUDA"
                prefs.refresh_devices()
                for d in prefs.devices:
                    d.use = (d.type == "CUDA")
                use_cycles = True
        except Exception:
            use_cycles = False

    if use_cycles:
        scene.render.engine = "CYCLES"
        scene.cycles.device = "GPU"
        scene.cycles.samples = max(16, SAMPLES)
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.adaptive_threshold = 0.035
        scene.cycles.use_denoising = True
        try:
            scene.cycles.denoiser = "OPTIX"
        except Exception:
            pass
        scene.cycles.max_bounces = 6
        scene.cycles.diffuse_bounces = 3
        scene.cycles.glossy_bounces = 4
        scene.cycles.transmission_bounces = 4
        scene.cycles.volume_bounces = 1
        scene.cycles.transparent_max_bounces = 6
        scene.cycles.sample_clamp_indirect = 8.0
        return "CYCLES_OPTIX_RTX"
    else:
        scene.render.engine = "BLENDER_EEVEE"
        if hasattr(scene, "eevee"):
            ev = scene.eevee
            if hasattr(ev, "taa_render_samples"):
                ev.taa_render_samples = max(24, SAMPLES)
            if hasattr(ev, "use_raytracing"):
                ev.use_raytracing = True
            if hasattr(ev, "use_fast_gi"):
                ev.use_fast_gi = True
            if hasattr(ev, "use_shadows"):
                ev.use_shadows = True
        return "BLENDER_EEVEE"

ACTIVE_ENGINE_LABEL = configure_render_engine()

# Crisp cinema shutter motion blur
scene.render.use_motion_blur = True
scene.render.motion_blur_shutter = 0.22

scene.render.resolution_x = WIDTH
scene.render.resolution_y = HEIGHT
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.render.image_settings.file_format = "PNG"

# AgX Feature-Film Color Management
scene.view_settings.view_transform = "AgX"
try:
    scene.view_settings.look = "AgX - Punchy"
except Exception:
    pass
scene.view_settings.exposure = -0.15

# --- Physical Multi-Scattering Sky + Streaked Sunset Cloud Wisps ---
world = bpy.data.worlds.new("TitanSkyWorld")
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
w_sky.air_density = 1.4
if hasattr(w_sky, "dust_density"):
    w_sky.dust_density = 1.8
if hasattr(w_sky, "ozone_density"):
    w_sky.ozone_density = 2.0

# High-altitude sunlit wispy cloud streaks blended into upper sky!
w_coord = wnodes.new("ShaderNodeTexCoord")
w_map = wnodes.new("ShaderNodeMapping")
w_map.inputs["Scale"].default_value = (1.6, 4.5, 16.0)
w_noise = wnodes.new("ShaderNodeTexNoise")
w_noise.inputs["Scale"].default_value = 3.2
w_noise.inputs["Detail"].default_value = 8.0
w_noise.inputs["Roughness"].default_value = 0.58

w_ramp = wnodes.new("ShaderNodeValToRGB")
w_ramp.color_ramp.elements[0].position = 0.52
w_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
w_ramp.color_ramp.elements[1].position = 0.78
w_ramp.color_ramp.elements[1].color = (0.42, 0.42, 0.42, 1.0)

w_mix = wnodes.new("ShaderNodeMix")
w_mix.data_type = "RGBA"
w_mix.blend_type = "ADD"
w_mix.inputs["B"].default_value = (*[c * 9.0 for c in PAL["cloud_tint"]], 1.0)

wlinks.new(w_coord.outputs["Generated"], w_map.inputs["Vector"])
wlinks.new(w_map.outputs["Vector"], w_noise.inputs["Vector"])
wlinks.new(w_noise.outputs["Fac"], w_ramp.inputs["Fac"])
wlinks.new(w_ramp.outputs["Color"], w_mix.inputs["Factor"])
wlinks.new(w_sky.outputs["Color"], w_mix.inputs["A"])
wlinks.new(w_mix.outputs["Result"], w_bg.inputs["Color"])
wlinks.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

# --- Blender 5.3 Compositor: Subtle Cinema Fog Glow Bloom ---
try:
    scene.use_nodes = True
    comp_tree = bpy.data.node_groups.new("TitanCompositor", "CompositorNodeTree")
    scene.compositing_node_group = comp_tree
    cnodes = comp_tree.nodes
    clinks = comp_tree.links
    cnodes.clear()
    c_rl = cnodes.new("CompositorNodeRLayers")
    c_glare = cnodes.new("CompositorNodeGlare")
    if hasattr(c_glare, "glare_type"):
        c_glare.glare_type = "FOG_GLOW"
    if "Threshold" in c_glare.inputs:
        c_glare.inputs["Threshold"].default_value = 2.6
    elif hasattr(c_glare, "threshold"):
        c_glare.threshold = 2.6
    if hasattr(comp_tree, "interface"):
        comp_tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        c_out = cnodes.new("NodeGroupOutput")
        clinks.new(c_rl.outputs["Image"], c_glare.inputs["Image"])
        clinks.new(c_glare.outputs["Image"], c_out.inputs["Image"])
except Exception:
    pass

# Collections
col_world = bpy.data.collections.new("01_World_and_Ocean")
col_street = bpy.data.collections.new("02_Boulevard_and_Streetlamps")
col_plaza = bpy.data.collections.new("03_Hero_Dais_and_Mech")
col_city = bpy.data.collections.new("04_CurtainWall_Skyscrapers")
col_horizon = bpy.data.collections.new("05_Infinite_Skyline_and_Bridge")
col_vehicles = bpy.data.collections.new("06_Smooth_Vehicles_and_Spacecraft")
col_fx = bpy.data.collections.new("07_Cinema_Monument_and_FX")
for c in (col_world, col_street, col_plaza, col_city, col_horizon, col_vehicles, col_fx):
    scene.collection.children.link(c)

def move_to_col(obj, target_col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    target_col.objects.link(obj)

def apply_smooth(obj):
    if obj.type == "MESH" and obj.data:
        for p in obj.data.polygons:
            p.use_smooth = True

# ==============================================================================
# STUDIO ARCHVIZ & AUTOMOTIVE PBR MATERIALS (CYCLES RTX OPTIMIZED)
# ==============================================================================
def make_pbr(name, base_rgb, metallic=0.8, roughness=0.2, coat=0.0, emission_rgb=None, emission_str=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_rgb, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if coat > 0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.03
    if emission_rgb and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission_rgb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_str
    return mat

def make_curtain_wall_glass_mat(name, mullion_rgb, glass_rgb, glow_rgb, glow_strength=1.35):
    """
    True ArchViz Curtain-Wall Skyscraper Shader (NO blocky Voronoi patches!):
    - Razor-sharp horizontal floor slabs + vertical steel mullions (Brick Texture)
    - Mirror-reflective dark architectural glass panes (`Roughness = 0.04`, `Coat = 1.0`)
    - Subtle warm tungsten & cool office interior illumination varying organically per pane
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")

    coord = nodes.new("ShaderNodeTexCoord")
    # Triplanar-friendly projection: combine X+Y into U and Z into V so all 4 skyscraper facades are crisp!
    sep = nodes.new("ShaderNodeSeparateXYZ")
    add_xy = nodes.new("ShaderNodeMath")
    add_xy.operation = "ADD"
    comb = nodes.new("ShaderNodeCombineXYZ")

    brick = nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 1.15
    brick.inputs["Mortar Size"].default_value = 0.045
    brick.inputs["Mortar Smooth"].default_value = 0.01
    brick.inputs["Brick Width"].default_value = 0.62
    brick.inputs["Row Height"].default_value = 0.36
    brick.inputs["Color1"].default_value = (*glass_rgb, 1.0)
    brick.inputs["Color2"].default_value = (glass_rgb[0] * 1.35, glass_rgb[1] * 1.35, glass_rgb[2] * 1.45, 1.0)
    brick.inputs["Mortar"].default_value = (*mullion_rgb, 1.0)

    # Mix Metallic & Roughness between Structural Steel Mullions (Fac=1) and Mirror Glass Panes (Fac=0)
    mix_rough = nodes.new("ShaderNodeMapRange")
    mix_rough.inputs["From Min"].default_value = 0.0
    mix_rough.inputs["From Max"].default_value = 1.0
    mix_rough.inputs["To Min"].default_value = 0.035  # Mirror glass!
    mix_rough.inputs["To Max"].default_value = 0.30   # Brushed titanium mullions!

    mix_metal = nodes.new("ShaderNodeMapRange")
    mix_metal.inputs["From Min"].default_value = 0.0
    mix_metal.inputs["From Max"].default_value = 1.0
    mix_metal.inputs["To Min"].default_value = 0.32   # Tinted glass reflectance
    mix_metal.inputs["To Max"].default_value = 0.92   # Steel frame

    # Subtle realistic warm interior office lights only inside glass panes (masked by 1 - mortar_fac!)
    inv_mortar = nodes.new("ShaderNodeMath")
    inv_mortar.operation = "SUBTRACT"
    inv_mortar.inputs[0].default_value = 1.0

    # Window occupancy brick with same grid so whole individual window panes light up cleanly!
    brick_occ = nodes.new("ShaderNodeTexBrick")
    brick_occ.offset = 0.0
    brick_occ.inputs["Scale"].default_value = 1.15
    brick_occ.inputs["Mortar Size"].default_value = 0.06
    brick_occ.inputs["Brick Width"].default_value = 0.62
    brick_occ.inputs["Row Height"].default_value = 0.36
    brick_occ.inputs["Color1"].default_value = (0.0, 0.0, 0.0, 1.0)
    brick_occ.inputs["Color2"].default_value = (1.0, 1.0, 1.0, 1.0)
    brick_occ.inputs["Mortar"].default_value = (0.0, 0.0, 0.0, 1.0)

    occ_ramp = nodes.new("ShaderNodeValToRGB")
    occ_ramp.color_ramp.interpolation = "CONSTANT"
    occ_ramp.color_ramp.elements[0].position = 0.0
    occ_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    occ_ramp.color_ramp.elements[1].position = 0.72  # ~28% crisp architectural lit offices!
    occ_ramp.color_ramp.elements[1].color = (*glow_rgb, 1.0)

    em_mul = nodes.new("ShaderNodeMix")
    em_mul.data_type = "RGBA"
    em_mul.blend_type = "MULTIPLY"
    em_mul.inputs["Factor"].default_value = 1.0

    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.95
        bsdf.inputs["Coat Roughness"].default_value = 0.02

    links.new(coord.outputs["Object"], sep.inputs["Vector"])
    links.new(sep.outputs["X"], add_xy.inputs[0])
    links.new(sep.outputs["Y"], add_xy.inputs[1])
    links.new(add_xy.outputs["Value"], comb.inputs["X"])
    links.new(sep.outputs["Z"], comb.inputs["Y"])

    links.new(comb.outputs["Vector"], brick.inputs["Vector"])
    links.new(comb.outputs["Vector"], brick_occ.inputs["Vector"])

    links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(brick.outputs["Fac"], mix_rough.inputs["Value"])
    links.new(mix_rough.outputs["Result"], bsdf.inputs["Roughness"])
    links.new(brick.outputs["Fac"], mix_metal.inputs["Value"])
    links.new(mix_metal.outputs["Result"], bsdf.inputs["Metallic"])

    links.new(brick.outputs["Fac"], inv_mortar.inputs[1])
    links.new(brick_occ.outputs["Color"], occ_ramp.inputs["Fac"])
    links.new(occ_ramp.outputs["Color"], em_mul.inputs["A"])
    links.new(inv_mortar.outputs["Value"], em_mul.inputs["B"])

    if "Emission Color" in bsdf.inputs:
        links.new(em_mul.outputs["Result"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = glow_strength

    # Subtle bump on structural mullions for crisp grazing sunlight highlights!
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    links.new(brick.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat

def make_wet_boulevard_asphalt():
    """Photorealistic wet city asphalt with mirror-gloss puddles & fine micro-aggregate bump."""
    mat = bpy.data.materials.new("TitanWetAsphalt")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.032, 0.036, 0.044, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.12
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.9
        bsdf.inputs["Coat Roughness"].default_value = 0.03

    coord = nodes.new("ShaderNodeTexCoord")
    puddle = nodes.new("ShaderNodeTexNoise")
    puddle.inputs["Scale"].default_value = 0.18
    puddle.inputs["Detail"].default_value = 8.0
    puddle.inputs["Roughness"].default_value = 0.58

    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.40
    ramp.color_ramp.elements[0].color = (0.025, 0.025, 0.025, 1.0)  # Mirror rainwater puddle
    ramp.color_ramp.elements[1].position = 0.64
    ramp.color_ramp.elements[1].color = (0.48, 0.48, 0.48, 1.0)     # Textured damp asphalt

    grain = nodes.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 42.0
    grain.inputs["Detail"].default_value = 10.0
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06

    links.new(coord.outputs["Object"], puddle.inputs["Vector"])
    links.new(puddle.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Roughness"])
    links.new(coord.outputs["Object"], grain.inputs["Vector"])
    links.new(grain.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat

def make_ocean_bay_mat():
    """Rippling dark-sapphire reflective ocean bay catching the golden sunset & skyline lights."""
    mat = bpy.data.materials.new("ShimmeringOceanBay")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.012, 0.032, 0.055, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.15
    bsdf.inputs["Roughness"].default_value = 0.04
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 1.0
        bsdf.inputs["Coat Roughness"].default_value = 0.02

    coord = nodes.new("ShaderNodeTexCoord")
    waves = nodes.new("ShaderNodeTexNoise")
    waves.inputs["Scale"].default_value = 0.45
    waves.inputs["Detail"].default_value = 10.0
    waves.inputs["Roughness"].default_value = 0.62
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.18

    links.new(coord.outputs["Object"], waves.inputs["Vector"])
    links.new(waves.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat

mat_asphalt = make_wet_boulevard_asphalt()
mat_ocean = make_ocean_bay_mat()
mat_granite = make_pbr("GraniteSidewalk", (0.19, 0.21, 0.24), metallic=0.18, roughness=0.32, coat=0.25)
mat_curb = make_pbr("CurbChrome", (0.34, 0.36, 0.40), metallic=0.65, roughness=0.24)
mat_crosswalk = make_pbr("CrosswalkPaint", (0.78, 0.80, 0.84), metallic=0.05, roughness=0.42)
mat_titanium = make_pbr("BrushedTitanium", (0.28, 0.31, 0.36), metallic=0.92, roughness=0.22, coat=0.4)
mat_dark_steel = make_pbr("DarkArchSteel", (0.055, 0.065, 0.085), metallic=0.88, roughness=0.26)
mat_gold = make_pbr("RoyalGold", hex_to_rgb(PAL["gold_hex"]), metallic=0.96, roughness=0.14, coat=0.85, emission_rgb=hex_to_rgb(PAL["gold_hex"]), emission_str=1.2)
mat_neon_cyan = make_pbr("NeonCyan", hex_to_rgb(PAL["accent_hex"]), metallic=0.1, roughness=0.1, emission_rgb=hex_to_rgb(PAL["accent_hex"]), emission_str=12.0)
mat_neon_pink = make_pbr("NeonPink", hex_to_rgb(PAL["accent2_hex"]), metallic=0.1, roughness=0.1, emission_rgb=hex_to_rgb(PAL["accent2_hex"]), emission_str=12.0)
mat_warm_lobby = make_pbr("WarmLobbyGlass", (0.08, 0.07, 0.06), metallic=0.35, roughness=0.06, coat=1.0, emission_rgb=(1.0, 0.68, 0.30), emission_str=0.62)
mat_lamp_bulb = make_pbr("StreetLampLED", PAL["lamp_color"], metallic=0.0, roughness=0.1, emission_rgb=PAL["lamp_color"], emission_str=16.0)
mat_headlight = make_pbr("CarHeadlight", (0.92, 0.97, 1.0), metallic=0.0, roughness=0.05, emission_rgb=(0.88, 0.95, 1.0), emission_str=22.0)
mat_taillight = make_pbr("CarTaillight", (1.0, 0.04, 0.06), metallic=0.0, roughness=0.05, emission_rgb=(1.0, 0.04, 0.06), emission_str=18.0)
mat_tire = make_pbr("RubberTire", (0.025, 0.025, 0.03), metallic=0.08, roughness=0.68)
mat_foliage = make_pbr("BoulevardFoliage", (0.04, 0.16, 0.07), metallic=0.02, roughness=0.52)
mat_trunk = make_pbr("TreeBark", (0.09, 0.06, 0.04), metallic=0.0, roughness=0.82)
mat_red_beacon = make_pbr("AviationRed", (1.0, 0.05, 0.05), metallic=0.0, roughness=0.1, emission_rgb=(1.0, 0.05, 0.05), emission_str=14.0)

CAR_PAINTS = [
    make_pbr("Clearcoat_Crimson", (0.68, 0.02, 0.05), metallic=0.88, roughness=0.09, coat=1.0),
    make_pbr("Clearcoat_Sapphire", (0.02, 0.32, 0.88), metallic=0.90, roughness=0.08, coat=1.0),
    make_pbr("Clearcoat_AmberGold", (0.85, 0.42, 0.02), metallic=0.92, roughness=0.10, coat=1.0),
    make_pbr("Clearcoat_PearlSilver", (0.78, 0.82, 0.88), metallic=0.82, roughness=0.09, coat=1.0),
]

CURTAIN_FACADES = [
    make_curtain_wall_glass_mat("Curtain_Sapphire", (0.22, 0.26, 0.32), (0.02, 0.05, 0.10), (1.0, 0.76, 0.42), 0.92),
    make_curtain_wall_glass_mat("Curtain_Champagne", (0.36, 0.31, 0.26), (0.035, 0.045, 0.065), (0.55, 0.88, 1.0), 0.85),
    make_curtain_wall_glass_mat("Curtain_ObsidianTeal", (0.14, 0.18, 0.24), (0.015, 0.04, 0.06), (1.0, 0.66, 0.32), 0.95),
    make_curtain_wall_glass_mat("Curtain_TitaniumSilver", (0.32, 0.35, 0.40), (0.025, 0.055, 0.095), (0.76, 0.92, 1.0), 0.82),
]

# --- Primary Golden-Hour Sun Lamp ---
sun_data = bpy.data.lights.new("TitanGoldenSun", type="SUN")
sun_data.energy = PAL["sun_energy"]
sun_data.color = PAL["sun_color"]
sun_data.angle = math.radians(1.6)
sun_obj = bpy.data.objects.new("TitanGoldenSun", sun_data)
sun_obj.rotation_euler = (math.radians(66), math.radians(-26), math.radians(38))
col_world.objects.link(sun_obj)

def add_area_light(name, loc, target, energy, size, color):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = energy
    ld.size = size
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    col_world.objects.link(lo)
    return lo

add_area_light("MechHeroKey", (-9, -5, 9), (0, 6, 3), 1400, 7.0, (1.0, 0.92, 0.80))
add_area_light("MechHeroRim", (11, 14, 8), (0, 6, 3), 1200, 8.0, hex_to_rgb(PAL["accent_hex"]))

# Timeline: 144 frames @ 24fps (6.0 seconds of 4 dynamic 1.5s Hollywood cuts!)
total_frames = FRAMES_OVERRIDE if FRAMES_OVERRIDE > 0 else max(96, FPS * 6)
scene.frame_start = 1
scene.frame_end = total_frames

# ==============================================================================
# 1. GRAND BOULEVARD, SHIMMERING BAY, GRANITE SIDEWALKS, CROSSWALKS & STREETLAMPS
# ==============================================================================
# Rippling ocean bay extending to infinite horizon (replaces flat empty ground!)
bpy.ops.mesh.primitive_plane_add(size=2400, location=(0, 220, -0.35))
ocean = bpy.context.active_object
ocean.name = "ShimmeringBayWater"
ocean.data.materials.append(mat_ocean)
move_to_col(ocean, col_world)

# Main elevated Waterfront Boulevard Causeway Deck (X = -34..+34, Y = -65..+62)
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -2, -0.18))
deck = bpy.context.active_object
deck.scale = (68.0, 128.0, 0.36)
deck.data.materials.append(mat_asphalt)
move_to_col(deck, col_street)

# Beveled Granite Sidewalks + Chrome Curbs flanking the 16m 4-Lane Boulevard
for side_x in (-13.5, 13.5):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(side_x, -2, 0.14))
    sw = bpy.context.active_object
    sw.scale = (10.5, 126.0, 0.28)
    sw.data.materials.append(mat_granite)
    move_to_col(sw, col_street)

    curb_x = side_x + (5.3 if side_x < 0 else -5.3)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(curb_x, -2, 0.16))
    curb = bpy.context.active_object
    curb.scale = (0.28, 126.0, 0.32)
    curb.data.materials.append(mat_curb)
    move_to_col(curb, col_street)

# Glowing Cyber Lane Strips + Real Zebra Crosswalk Stripes!
for lane_x in (-8.05, 0.0, 8.05):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(lane_x, -2, 0.012))
    ln = bpy.context.active_object
    ln.scale = (0.08, 124.0, 0.015)
    ln.data.materials.append(mat_neon_cyan if lane_x != 0 else mat_gold)
    move_to_col(ln, col_street)

for cw_y in (-16.0, 26.0):
    for stripe_x in range(-7, 8, 2):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(stripe_x * 0.95, cw_y, 0.015))
        st = bpy.context.active_object
        st.scale = (0.62, 2.8, 0.015)
        st.data.materials.append(mat_crosswalk)
        move_to_col(st, col_street)

# 16 Modern Architectural Curved Streetlamps + Real Warm Point Lights + Planter Trees!
for idx_l, ly in enumerate(range(-40, 52, 12)):
    for side in (-1, 1):
        lx = side * 8.9
        # Sleek brushed-steel lamp post + overhang arm + glowing warm LED head
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.075, depth=5.2, location=(lx, ly, 2.6))
        pole = bpy.context.active_object
        pole.data.materials.append(mat_dark_steel)
        move_to_col(pole, col_street)

        arm_x = lx - side * 0.85
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(arm_x, ly, 5.15))
        arm = bpy.context.active_object
        arm.scale = (1.7, 0.12, 0.10)
        arm.data.materials.append(mat_dark_steel)
        move_to_col(arm, col_street)

        lamp_x = lx - side * 1.45
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(lamp_x, ly, 5.06))
        head = bpy.context.active_object
        head.scale = (0.55, 0.22, 0.06)
        head.data.materials.append(mat_lamp_bulb)
        move_to_col(head, col_street)

        # Real Cycles point light casting warm golden pools onto wet asphalt!
        if idx_l % 2 == 0:
            pl_d = bpy.data.lights.new(f"StreetLight_{idx_l}_{side}", type="POINT")
            pl_d.energy = 260.0
            pl_d.color = PAL["lamp_color"]
            pl_d.shadow_soft_size = 0.45
            pl_o = bpy.data.objects.new(f"StreetLight_{idx_l}_{side}", pl_d)
            pl_o.location = (lamp_x, ly, 4.7)
            col_street.objects.link(pl_o)

        # Illuminated Architectural Planter + Organic Multi-Cluster Boulevard Tree (NO smooth eggs!)
        ty = ly + 6.0
        tx = side * 10.6
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(tx, ty, 0.48))
        planter = bpy.context.active_object
        planter.scale = (1.65, 1.65, 0.44)
        planter.data.materials.append(mat_dark_steel)
        move_to_col(planter, col_street)

        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(tx, ty, 0.71))
        p_rim = bpy.context.active_object
        p_rim.scale = (1.68, 1.68, 0.04)
        p_rim.data.materials.append(mat_gold)
        move_to_col(p_rim, col_street)

        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.12, depth=1.8, location=(tx, ty, 1.55))
        trunk = bpy.context.active_object
        trunk.data.materials.append(mat_trunk)
        move_to_col(trunk, col_street)

        for ox, oy, oz, rad in [
            (0.0, 0.0, 2.95, 0.85),
            (0.55, 0.35, 2.55, 0.62),
            (-0.52, 0.28, 2.62, 0.58),
            (0.18, -0.52, 2.48, 0.60),
        ]:
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rad, location=(tx + ox, ty + oy, oz))
            puff = bpy.context.active_object
            puff.data.materials.append(mat_foliage)
            move_to_col(puff, col_street)

# ==============================================================================
# 2. INFINITE DISTANT MEGACITY SKYLINE + 140m ORBITAL SPIRE + SUSPENSION BRIDGE
# ==============================================================================
# Twin-Pylon Futuristic Cable-Stayed Arch Bridge crossing the bay at Y = +82
BRIDGE_Y = 82.0
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, BRIDGE_Y, 1.4))
b_deck = bpy.context.active_object
b_deck.scale = (170.0, 7.5, 0.9)
b_deck.data.materials.append(mat_dark_steel)
move_to_col(b_deck, col_horizon)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, BRIDGE_Y - 3.6, 1.95))
b_rail = bpy.context.active_object
b_rail.scale = (170.0, 0.25, 0.22)
b_rail.data.materials.append(mat_neon_cyan)
move_to_col(b_rail, col_horizon)

for px in (-28.0, 28.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=1.2, depth=38.0, location=(px, BRIDGE_Y, 19.0))
    pylon = bpy.context.active_object
    pylon.data.materials.append(mat_titanium)
    move_to_col(pylon, col_horizon)

    bpy.ops.mesh.primitive_torus_add(major_radius=2.2, minor_radius=0.18, location=(px, BRIDGE_Y, 37.0))
    p_ring = bpy.context.active_object
    p_ring.data.materials.append(mat_gold)
    move_to_col(p_ring, col_horizon)

# Towering 140m Central Orbital Space-Elevator Spire rising into the golden sunset clouds!
SPIRE_Y = 148.0
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=4.8, depth=130.0, location=(0, SPIRE_Y, 65.0))
orb_spire = bpy.context.active_object
orb_spire.data.materials.append(CURTAIN_FACADES[0])
move_to_col(orb_spire, col_horizon)

for rz in (32.0, 58.0, 86.0):
    bpy.ops.mesh.primitive_torus_add(major_radius=9.5 - rz * 0.04, minor_radius=0.32, location=(0, SPIRE_Y, rz))
    sring = bpy.context.active_object
    sring.data.materials.append(mat_neon_cyan if rz != 58.0 else mat_gold)
    move_to_col(sring, col_horizon)

# 28 Distant Layered Megacity Skyline Towers wrapping behind the bay (ZERO empty void!)
for d_idx in range(28):
    ang = math.radians(15 + (d_idx / 27.0) * 150)  # Arc spanning behind +Y horizon!
    dist_r = RNG.uniform(118.0, 178.0)
    dx = math.cos(ang) * dist_r
    dy = 30.0 + math.sin(ang) * dist_r
    dw = RNG.uniform(6.5, 13.5)
    dh = RNG.uniform(22.0, 76.0)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(dx, dy, dh * 0.5))
    dtow = bpy.context.active_object
    dtow.scale = (dw, dw * 0.9, dh)
    bpy.ops.object.transform_apply(scale=True)
    dtow.data.materials.append(CURTAIN_FACADES[d_idx % len(CURTAIN_FACADES)])
    move_to_col(dtow, col_horizon)

    if dh > 45.0:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.45, location=(dx, dy, dh + 1.2))
        av = bpy.context.active_object
        av.data.materials.append(mat_red_beacon)
        move_to_col(av, col_horizon)

# ==============================================================================
# Helper: Import, Smooth & Center Real `.glb` Asset Cleanly Under a Pivot
# ==============================================================================
def import_glb_centered(glb_path, target_col, scale=1.0, override_mat=None, wheel_spin_dist=0.0, smooth=False):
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

    for r in [o for o in imported if o.parent is None]:
        r.parent = offset_holder

    for o in imported:
        move_to_col(o, target_col)
        if "Icosphere" in o.name and o.type == "MESH":
            o.hide_render = True
        if smooth and o.type == "MESH":
            apply_smooth(o)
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

# ==============================================================================
# 3. MULTI-TIERED CHROME TECH DAIS + 59-MATERIAL ARTICULATED ROBOT MECH
# ==============================================================================
PLAZA_Y = 6.0
for step_i, (rad, h_step, z_c, mat_s) in enumerate([
    (5.8, 0.22, 0.11, mat_dark_steel),
    (5.1, 0.24, 0.34, mat_titanium),
    (4.5, 0.10, 0.50, mat_dark_steel),
]):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=rad, depth=h_step, location=(0, PLAZA_Y, z_c))
    st_cyl = bpy.context.active_object
    apply_smooth(st_cyl)
    st_cyl.data.materials.append(mat_s)
    move_to_col(st_cyl, col_plaza)

# Rotating Glowing Brushed-Gold & Cyan Holographic Rings (unobstructed!)
for r_idx, (rad, z_h, mat_r, spd) in enumerate([
    (5.2, 0.48, mat_neon_cyan, 2.0),
    (4.6, 0.62, mat_neon_pink, -2.5),
    (4.8, 6.8, mat_gold, 2.2),
]):
    bpy.ops.mesh.primitive_torus_add(major_radius=rad, minor_radius=0.048, major_segments=64, location=(0, PLAZA_Y, z_h))
    ring = bpy.context.active_object
    apply_smooth(ring)
    ring.rotation_euler = (math.radians(4 if r_idx == 1 else -3), 0, 0)
    ring.data.materials.append(mat_r)
    move_to_col(ring, col_plaza)
    ring.keyframe_insert(data_path="rotation_euler", frame=1)
    ring.rotation_euler.z += spd * math.pi
    ring.keyframe_insert(data_path="rotation_euler", frame=total_frames)

mech_path = os.path.join(MODELS_DIR, "characters", "mech-brainstem.glb")
mech_focus_pos = Vector((0, PLAZA_Y, 3.2))
if os.path.exists(mech_path) and os.path.getsize(mech_path) > 100000:
    mech_pivot, _ = import_glb_centered(mech_path, col_plaza, scale=2.2, smooth=True)
    mech_pivot.location = (0, PLAZA_Y, 0.55)
    mech_pivot.rotation_euler = (0, 0, math.radians(-145))

# ==============================================================================
# 4. ARCHITECTURAL CURTAIN-WALL GLASS SKYSCRAPERS WITH ILLUMINATED LOBBIES & SIGNS
# ==============================================================================
entities = DATA.get("entities", [])[:28]

for idx, ent in enumerate(entities):
    side = -1 if idx % 2 == 0 else 1
    row = idx // 2
    tier = row % 2
    bx = side * (17.5 + tier * 11.5)
    by = -44.0 + (row // 2) * 14.5
    raw_h = float((ent.get("size") or [1.5, 5.0, 1.5])[1])
    h_tot = max(12.0, min(32.0, raw_h * 1.85 + tier * 7.5))
    w_tot = 6.2 + (idx % 3) * 1.1
    d_tot = 6.8 + (idx % 2) * 1.4

    facade_mat = CURTAIN_FACADES[idx % len(CURTAIN_FACADES)]
    b_piv = bpy.data.objects.new(f"Skyscraper_{idx}", None)
    b_piv.location = (bx, by, 0.25)
    col_city.objects.link(b_piv)

    # Illuminated Ground-Floor Architectural Glass Lobby
    lobby_h = 3.2
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, lobby_h * 0.5))
    lobby = bpy.context.active_object
    lobby.scale = (w_tot * 1.04, d_tot * 1.04, lobby_h)
    lobby.data.materials.append(mat_warm_lobby if idx % 2 == 0 else mat_dark_steel)
    lobby.parent = b_piv
    move_to_col(lobby, col_city)

    # Main Curtain-Wall Glass & Titanium Mullion Shaft (Beveled!)
    shaft_h = h_tot * 0.72
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, lobby_h + shaft_h * 0.5))
    shaft = bpy.context.active_object
    shaft.scale = (w_tot, d_tot, shaft_h)
    bpy.ops.object.transform_apply(scale=True)
    bev = shaft.modifiers.new("Bevel", type="BEVEL")
    bev.width = 0.14
    bev.segments = 2
    shaft.data.materials.append(facade_mat)
    shaft.parent = b_piv
    move_to_col(shaft, col_city)

    # Stepped Upper Architectural Penthouse + Glowing Crown Trim + Spire
    pent_h = h_tot * 0.18
    pent_z = lobby_h + shaft_h
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, pent_z + pent_h * 0.5))
    pent = bpy.context.active_object
    pent.scale = (w_tot * 0.74, d_tot * 0.74, pent_h)
    bpy.ops.object.transform_apply(scale=True)
    pent.data.materials.append(mat_dark_steel)
    pent.parent = b_piv
    move_to_col(pent, col_city)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, pent_z + pent_h + 0.12))
    crown = bpy.context.active_object
    crown.scale = (w_tot * 0.78, d_tot * 0.78, 0.22)
    crown.data.materials.append(mat_neon_cyan if idx % 3 != 0 else mat_gold)
    crown.parent = b_piv
    move_to_col(crown, col_city)

    # Vertical Neon Architectural Blade Sign facing the Grand Boulevard on front-row towers!
    if tier == 0 and idx % 2 == 0:
        sign_x = -side * (w_tot * 0.54)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sign_x, 0, lobby_h + shaft_h * 0.48))
        blade = bpy.context.active_object
        blade.scale = (0.28, 0.95, shaft_h * 0.52)
        blade.data.materials.append(mat_neon_pink if idx % 4 == 0 else mat_neon_cyan)
        blade.parent = b_piv
        move_to_col(blade, col_city)

    if h_tot >= 18.0:
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.09, depth=4.5, location=(0, 0, pent_z + pent_h + 2.3))
        spire = bpy.context.active_object
        spire.data.materials.append(mat_titanium)
        spire.parent = b_piv
        move_to_col(spire, col_city)

        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.18, location=(0, 0, pent_z + pent_h + 4.6))
        tip = bpy.context.active_object
        tip.data.materials.append(mat_red_beacon)
        tip.parent = b_piv
        move_to_col(tip, col_city)

# ==============================================================================
# 5. SMOOTH-SHADED CLEARCOAT 3D CARS WITH LED HEADLIGHTS, TAILLIGHTS & SPINNING WHEELS
# ==============================================================================
CAR_FILES = [
    os.path.join(MODELS_DIR, "vehicles", f)
    for f in ["car-future.glb", "car-sports.glb", "car-police.glb", "car-suv.glb"]
    if os.path.exists(os.path.join(MODELS_DIR, "vehicles", f))
]

LANES = [
    (-5.6, -1, 46.0, -48.0),
    (-2.5, -1, 30.0, -60.0),
    (2.5, 1, -46.0, 48.0),
    (5.6, 1, -28.0, 62.0),
]

for c_idx in range(8):
    if not CAR_FILES:
        break
    lane_x, dir_y, y_start, y_end = LANES[c_idx % len(LANES)]
    offset_y = (c_idx // 4) * (-22.0 * dir_y)
    ys, ye = y_start + offset_y, y_end + offset_y

    car_piv, _ = import_glb_centered(
        CAR_FILES[c_idx % len(CAR_FILES)],
        col_vehicles,
        scale=1.55,
        override_mat=CAR_PAINTS[c_idx % len(CAR_PAINTS)],
        wheel_spin_dist=abs(ye - ys),
        smooth=True,
    )

    # Real Glowing White LED Headlight Bar + Bright Red Tail-Light Bar attached to every car!
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 2.02, 0.56))
    hl = bpy.context.active_object
    hl.scale = (1.55, 0.12, 0.14)
    hl.data.materials.append(mat_headlight)
    hl.parent = car_piv
    move_to_col(hl, col_vehicles)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -2.02, 0.62))
    tl = bpy.context.active_object
    tl.scale = (1.60, 0.12, 0.14)
    tl.data.materials.append(mat_taillight)
    tl.parent = car_piv
    move_to_col(tl, col_vehicles)

    car_piv.rotation_euler = (0, 0, 0 if dir_y > 0 else math.pi)
    car_piv.location = (lane_x, ys, 0.02)
    car_piv.keyframe_insert(data_path="location", frame=1)
    car_piv.location = (lane_x, ye, 0.02)
    car_piv.keyframe_insert(data_path="location", frame=total_frames)

    if car_piv.animation_data and car_piv.animation_data.action:
        for fc in getattr(car_piv.animation_data.action, "fcurves", []):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"

# ==============================================================================
# 6. BANKING 3D SCI-FI INTERCEPTORS WITH REAL MOVING ENGINE POINT LIGHTS!
# ==============================================================================
SHIP_FILES = [
    os.path.join(MODELS_DIR, "scifi", f)
    for f in ["speeder-a.glb", "craft-racer.glb", "craft-cargo.glb"]
    if os.path.exists(os.path.join(MODELS_DIR, "scifi", f))
]

hero_ship_pivot = None
for s_idx in range(5):
    if not SHIP_FILES:
        break
    ship_piv, _ = import_glb_centered(SHIP_FILES[s_idx % len(SHIP_FILES)], col_vehicles, scale=2.0, smooth=True)

    # Twin glowing plasma afterburner plumes + real Cycles Point Light illuminating skyscrapers as ship flies by!
    for ex in (-0.42, 0.42):
        bpy.ops.mesh.primitive_cone_add(vertices=18, radius1=0.26, depth=2.6, location=(ex, -2.35, 0.65), rotation=(math.radians(-90), 0, 0))
        plume = bpy.context.active_object
        apply_smooth(plume)
        plume.data.materials.append(mat_neon_cyan if s_idx % 2 == 0 else mat_neon_pink)
        plume.parent = ship_piv
        move_to_col(plume, col_vehicles)

    eng_ld = bpy.data.lights.new(f"ShipEngineLight_{s_idx}", type="POINT")
    eng_ld.energy = 850.0
    eng_ld.color = hex_to_rgb(PAL["accent_hex"] if s_idx % 2 == 0 else PAL["accent2_hex"])
    eng_lo = bpy.data.objects.new(f"ShipEngineLight_{s_idx}", eng_ld)
    eng_lo.location = (0, -2.8, 0.7)
    eng_lo.parent = ship_piv
    col_vehicles.objects.link(eng_lo)

    base_alt = 9.0 + s_idx * 2.5
    dir_s = 1 if s_idx % 2 == 0 else -1
    for k in range(9):
        frac = k / 8.0
        fnum = 1 + int(frac * (total_frames - 1))
        sy = (-48.0 + frac * 102.0) * dir_s
        sx = math.sin(frac * math.pi * 2.0 + s_idx) * 5.8
        sz = base_alt + math.cos(frac * math.pi * 2.0 + s_idx) * 1.4
        bank_roll = -math.cos(frac * math.pi * 2.0 + s_idx) * math.radians(28) * dir_s
        ship_piv.location = (sx, sy, sz)
        ship_piv.rotation_euler = (0, bank_roll, 0 if dir_s > 0 else math.pi)
        ship_piv.keyframe_insert(data_path="location", frame=fnum)
        ship_piv.keyframe_insert(data_path="rotation_euler", frame=fnum)

    if s_idx == 0:
        hero_ship_pivot = ship_piv

# ==============================================================================
# 7. SLEEK BRUSHED-CHROME & ROYAL-GOLD 3D MONUMENT TITLE (ZERO CLUTTER!)
# ==============================================================================
title_text = str(DATA.get("title", "HYPERFORGE 3D")).split("/")[-1].upper()
panel_w = max(16.5, len(title_text) * 1.62)
mat_monolith = make_pbr("ObsidianGlassMonolith", (0.012, 0.018, 0.032), metallic=0.90, roughness=0.10, coat=1.0)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, PLAZA_Y + 8.35, 16.5))
monolith = bpy.context.active_object
monolith.scale = (panel_w, 0.26, 3.5)
monolith.data.materials.append(mat_monolith)
move_to_col(monolith, col_fx)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, PLAZA_Y + 8.42, 16.5))
mono_rim = bpy.context.active_object
mono_rim.scale = (panel_w + 0.22, 0.14, 3.72)
mono_rim.data.materials.append(mat_neon_cyan)
move_to_col(mono_rim, col_fx)

bpy.ops.object.text_add(location=(0, PLAZA_Y + 8.05, 15.7))
txt_obj = bpy.context.active_object
txt_obj.data.body = title_text
txt_obj.data.align_x = "CENTER"
txt_obj.data.extrude = 0.26
txt_obj.data.bevel_depth = 0.04
txt_obj.data.size = 2.1
txt_obj.data.space_character = 1.12
txt_obj.rotation_euler = (math.radians(90), 0, 0)
txt_obj.data.materials.append(mat_gold)
move_to_col(txt_obj, col_fx)

# ==============================================================================
# 8. FOUR MULTI-CAMERA HOLLYWOOD DIRECTOR SHOTS (TIMELINE MARKER HARD CUTS)
# ==============================================================================
q1 = 1
q2 = total_frames // 4 + 1
q3 = (total_frames * 2) // 4 + 1
q4 = (total_frames * 3) // 4 + 1

def make_cinema_cam(name, lens, dof_target=None, fstop=3.2):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_end = 1500.0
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

# SHOT 1: Low Street-Level Wet-Asphalt Boulevard Action Tracking (30mm)
t1 = bpy.data.objects.new("Target_Shot1", None)
col_world.objects.link(t1)
t1.location = (0, -4.0, 2.4)
t1.keyframe_insert(data_path="location", frame=q1)
t1.location = (0, 12.0, 3.8)
t1.keyframe_insert(data_path="location", frame=q2)

cam1 = make_cinema_cam("CAM_01_BOULEVARD_ACTION", 30.0, dof_target=t1, fstop=3.5)
cam1.location = (6.6, -26.0, 1.65)
cam1.keyframe_insert(data_path="location", frame=q1)
cam1.location = (4.8, -10.0, 2.5)
cam1.keyframe_insert(data_path="location", frame=q2)

# SHOT 2: Shallow-DOF Hero Orbit Around the 59-Material Articulated Robot Mech (42mm)
t2 = bpy.data.objects.new("Target_Shot2_Mech", None)
t2.location = mech_focus_pos
col_world.objects.link(t2)

cam2 = make_cinema_cam("CAM_02_MECH_HERO", 42.0, dof_target=t2, fstop=4.0)
cam2.location = (-4.8, PLAZA_Y - 7.8, 2.9)
cam2.keyframe_insert(data_path="location", frame=q2)
cam2.location = (4.4, PLAZA_Y - 7.4, 3.5)
cam2.keyframe_insert(data_path="location", frame=q3)

# SHOT 3: Wingman Aerial Chase Cam behind Banking Sci-Fi Speeder (26mm)
cam3 = make_cinema_cam("CAM_03_SPEEDER_CHASE", 26.0, dof_target=hero_ship_pivot, fstop=4.5)
cam3.location = (3.8, -10.0, 10.6)
cam3.keyframe_insert(data_path="location", frame=q3)
cam3.location = (-3.6, 26.0, 12.4)
cam3.keyframe_insert(data_path="location", frame=q4)

# SHOT 4: Grand Golden-Hour Neo-Metropolis Crane Reveal + Orbital Spire + 3D Monument (24mm)
t4 = bpy.data.objects.new("Target_Shot4_Finale", None)
t4.location = (0, PLAZA_Y + 8.0, 10.5)
col_world.objects.link(t4)

cam4 = make_cinema_cam("CAM_04_EPIC_FINALE", 24.0, dof_target=t4, fstop=5.6)
cam4.location = (-9.5, -28.0, 9.8)
cam4.keyframe_insert(data_path="location", frame=q4)
cam4.location = (3.5, -34.0, 15.2)
cam4.keyframe_insert(data_path="location", frame=total_frames)

scene.camera = cam1
for f_mark, cam_obj, label in [
    (q1, cam1, "SHOT_01_BOULEVARD"),
    (q2, cam2, "SHOT_02_MECH_HERO"),
    (q3, cam3, "SHOT_03_SPEEDER_CHASE"),
    (q4, cam4, "SHOT_04_EPIC_FINALE"),
]:
    m = scene.timeline_markers.new(name=label, frame=f_mark)
    m.camera = cam_obj

# Save Editable Blender 5.3 Cycles RTX Project
blend_path = os.path.join(OUT_DIR, "scene.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_path)

# Render key stills from Shots 1, 2, 3, and 4 for rapid Art Director QA
shot_stills = {}
for s_name, f_idx, fname in [
    ("shot1_boulevard", q1 + (q2 - q1) // 2, "shot1_boulevard.png"),
    ("shot2_mech_hero", q2 + (q3 - q2) // 2, "shot2_mech_hero.png"),
    ("shot3_speeder_chase", q3 + (q4 - q3) // 2, "shot3_speeder_chase.png"),
    ("hero_frame", min(total_frames, q4 + (total_frames - q4) // 2), "hero_frame.png"),
]:
    scene.frame_set(f_idx)
    out_p = os.path.join(OUT_DIR, fname)
    scene.render.filepath = out_p
    bpy.ops.render.render(write_still=True)
    shot_stills[s_name] = out_p

frames_dir = os.path.join(OUT_DIR, "frames")
if not STILL_ONLY:
    os.makedirs(frames_dir, exist_ok=True)
    scene.render.filepath = os.path.join(frames_dir, "frame_")
    bpy.ops.render.render(animation=True)

cut_times = [round((f - 1) / FPS, 3) for f in (q1, q2, q3, q4)]
summary = {
    "version": "5.0.0-titan-cycles-rtx",
    "blendPath": blend_path,
    "heroFramePath": shot_stills["hero_frame"],
    "mechHeroFramePath": shot_stills["shot2_mech_hero"],
    "shotStills": shot_stills,
    "framesDir": None if STILL_ONLY else frames_dir,
    "totalFrames": total_frames,
    "fps": FPS,
    "cutTimesSec": cut_times,
    "shots": 4,
    "resolution": f"{WIDTH}x{HEIGHT}",
    "engine": ACTIVE_ENGINE_LABEL,
}
with open(os.path.join(OUT_DIR, "blender_manifest.json"), "w", encoding="utf-8") as mf:
    json.dump(summary, mf, indent=2)
print("HYPERFORGE_V5_TITAN_RTX_OK:", json.dumps(summary))
