"""Render the RoyalFlux video clips from poker-chip-scene.blend.

Each clip is set up at run time (animation, cameras, lights), so the saved .blend stays a stills scene.

    blender -b blender/poker-chip-scene.blend --python blender/render_videos.py -- CLIP anim OUTDIR [SPP] [PCT]

CLIP is tap, spin or macro. Frames are written as OUTDIR/CLIP/0001.png ... (re-running resumes where it stopped).
MODE "test" renders one frame instead:  ... -- CLIP test OUTDIR 32 40 FRAME
Turn the frames into an MP4 with encode_video.py.
"""
import bpy, sys, math
from math import radians
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index("--") + 1:]
CLIP, MODE, OUTDIR = argv[0], argv[1], argv[2]
SPP = int(argv[3]) if len(argv) > 3 else 96
PCT = int(argv[4]) if len(argv) > 4 else 100
TEST_FRAME = int(argv[5]) if len(argv) > 5 and argv[5] else None

sc = bpy.context.scene
T = 0.0016
FPS = 30

# use the first available GPU backend for this run only (not saved to preferences)
cp = bpy.context.preferences.addons["cycles"].preferences
for backend in ("METAL", "OPTIX", "CUDA", "HIP", "ONEAPI"):
    try:
        cp.compute_device_type = backend
    except TypeError:
        continue
    cp.get_devices()
    if any(d.type == backend for d in cp.devices):
        for d in cp.devices:
            d.use = d.type == backend
        sc.cycles.device = "GPU"
        break
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = PCT
sc.render.fps = FPS
sc.cycles.samples = SPP
sc.render.image_settings.file_format = "PNG"

OBJ = bpy.data.objects
PHONE = bpy.data.collections["PhoneShot"]

def vis(phone, flipped, hero):
    PHONE.hide_render = not phone
    OBJ["FlippedChip"].hide_render = not flipped
    OBJ["HeroChip"].hide_render = not hero

def smooth(obj_or_data):
    ad = obj_or_data.animation_data
    if ad and ad.action:
        for fc in getattr(ad.action, "fcurves", []):
            for k in fc.keyframe_points:
                k.interpolation = "BEZIER"
                k.easing = "AUTO"

def linear(owner):
    ad = owner.animation_data
    if ad and ad.action:
        try:
            fcs = ad.action.fcurves
        except AttributeError:
            fcs = [fc for layer in ad.action.layers for strip in layer.strips
                   for bag in strip.channelbags for fc in bag.fcurves]
        for fc in fcs:
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"

# LED on/off (shared by every lit chip instance)
LED_EM = bpy.data.materials["LED_Lens_Lit"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
LED_FULL = LED_EM.default_value
LED_LIGHT = OBJ["ChipLit_LEDGlow"].data
LIGHT_FULL = LED_LIGHT.energy

def led(frame, level):
    LED_EM.default_value = LED_FULL * level
    LED_EM.keyframe_insert("default_value", frame=frame)
    LED_LIGHT.energy = LIGHT_FULL * level
    LED_LIGHT.keyframe_insert("energy", frame=frame)

def empty_at(name, loc):
    e = OBJ.get(name) or bpy.data.objects.new(name, None)
    if e.name not in sc.collection.objects:
        sc.collection.objects.link(e)
    e.location = loc
    return e

def make_cam(name, lens, fstop, focus_obj):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36
    cd.sensor_fit = "HORIZONTAL"
    cd.clip_start = 0.002
    cd.clip_end = 5
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    cd.dof.focus_object = focus_obj
    o = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(o)
    return o

def track(o, target):
    c = o.constraints.new("TRACK_TO")
    c.target = target
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"

def soft_card(name, loc, w, h, energy, target, receivers):
    l = bpy.data.lights.new(name, "AREA")
    l.shape = "RECTANGLE"; l.size = w; l.size_y = h; l.energy = energy; l.color = (1.0, 0.95, 0.88)
    o = bpy.data.objects.new(name, l)
    o.location = loc
    o.visible_camera = False
    sc.collection.objects.link(o)
    track(o, target)
    rc = bpy.data.collections.new(name + "Receivers")
    for n in receivers:
        rc.objects.link(OBJ[n])
    o.light_linking.receiver_collection = rc
    return o

# ================================================================ clip: tap
if CLIP == "tap":
    sc.frame_start, sc.frame_end = 1, 150
    vis(phone=True, flipped=False, hero=True)
    root = OBJ["PhoneRoot"]
    chip = OBJ["PhoneChip"]
    rest_loc, rest_rot = chip.location.copy(), chip.rotation_euler.copy()

    # chip drops in from above the top of the phone and settles
    chip.location = rest_loc + Vector((0.008, 0.028, 0.042))
    chip.rotation_euler = Euler((rest_rot.x - radians(28), rest_rot.y + radians(14), rest_rot.z - radians(40)))
    chip.keyframe_insert("location", frame=1); chip.keyframe_insert("rotation_euler", frame=1)
    chip.location = rest_loc + Vector((0.0, 0.002, 0.0012))
    chip.rotation_euler = Euler((rest_rot.x - radians(2), rest_rot.y, rest_rot.z - radians(3)))
    chip.keyframe_insert("location", frame=50); chip.keyframe_insert("rotation_euler", frame=50)
    chip.location, chip.rotation_euler = rest_loc, rest_rot
    chip.keyframe_insert("location", frame=58); chip.keyframe_insert("rotation_euler", frame=58)

    # LED wakes when the chip gets into the phone's field
    led(1, 0.0); led(42, 0.0); led(48, 1.0)

    # screen: time stays on; the read card pops in after the tap
    tm = bpy.data.materials["Disp_White"].copy(); tm.name = "Disp_Time"
    OBJ["UI_Time"].data.materials[0] = tm
    grp = bpy.data.objects.new("UI_Group", None)
    PHONE.objects.link(grp)
    grp.parent = root
    for n in ("UI_Card", "UI_Icon", "UI_Tag", "UI_Now", "UI_Value", "UI_Name", "UI_Info"):
        OBJ[n].parent = grp
    grp.location = (0, -0.006, 0); grp.keyframe_insert("location", frame=56)
    grp.location = (0, 0, 0); grp.keyframe_insert("location", frame=68)
    for mn in ("Disp_Card", "Disp_White", "Disp_Grey", "Disp_Accent"):
        s = bpy.data.materials[mn].node_tree.nodes["Emission"].inputs["Strength"]
        full = s.default_value
        s.default_value = 0.0; s.keyframe_insert("default_value", frame=56)
        s.default_value = full; s.keyframe_insert("default_value", frame=66)
    for n in ("UI_Card", "UI_Icon", "UI_Tag", "UI_Now", "UI_Value", "UI_Name", "UI_Info"):
        o = OBJ[n]
        o.hide_render = True; o.keyframe_insert("hide_render", frame=1)
        o.hide_render = False; o.keyframe_insert("hide_render", frame=57)

    # camera: slow push-in along the hero view
    cam = OBJ["Cam_Phone"]
    bpy.context.view_layer.update()
    look = Vector((0.0871, 0.0056, 0.008))
    L0 = cam.location.copy()
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.lens = 40
    cam.location = L0 + (L0 - look) * 0.10; cam.keyframe_insert("location", frame=1)
    cam.location = L0 - (L0 - look) * 0.07; cam.keyframe_insert("location", frame=150)
    linear(cam)
    rest_world = root.matrix_world @ rest_loc
    cam.data.dof.focus_object = empty_at("TapFocus", rest_world + Vector((0, 0, T)))
    sc.camera = cam

# ================================================================ clip: spin
elif CLIP == "spin":
    sc.frame_start, sc.frame_end = 1, 150
    vis(phone=False, flipped=False, hero=False)
    OBJ["Rail"].hide_render = True                  # its highlight band distracts behind the spin
    C = Vector((0.0, -0.004, 0.0195 + 0.006))       # floating 6 mm above the felt
    chip = bpy.data.objects.new("SpinChip", None)
    chip.instance_type = "COLLECTION"
    chip.instance_collection = bpy.data.collections["ChipLit"]
    sc.collection.objects.link(chip)
    chip.location = C
    chip.rotation_euler = Euler((radians(90), 0, 0)); chip.keyframe_insert("rotation_euler", frame=1)
    chip.rotation_euler = Euler((radians(90), 0, radians(360))); chip.keyframe_insert("rotation_euler", frame=151)
    linear(chip)
    led(1, 1.0)
    tgt = empty_at("SpinTarget", C)
    cam = make_cam("Cam_Spin", 50, 22, tgt)
    cam.location = (0.0, -0.14, C.z + 0.026)
    track(cam, tgt)
    soft_card("SpinCard", (0.05, -0.30, 0.11), 0.30, 0.12, 1.0, tgt, ("ChipLit_Board", "ChipLit_Parts"))
    sc.camera = cam

# ================================================================ clip: macro
elif CLIP == "macro":
    sc.frame_start, sc.frame_end = 1, 120
    vis(phone=False, flipped=True, hero=True)
    bpy.context.view_layer.update()
    fm = OBJ["FlippedChip"].matrix_world
    pc = fm @ Vector((-0.0018, 0.0014, -T / 2 - 0.0004))
    tgt = empty_at("GlideTarget", pc)
    cam = make_cam("Cam_Glide", 100, 32, tgt)
    track(cam, tgt)
    def orbit(r, az, el):
        return pc + Vector((r * math.cos(radians(el)) * math.sin(radians(az)),
                            -r * math.cos(radians(el)) * math.cos(radians(az)),
                            r * math.sin(radians(el))))
    for fr, (r, az, el) in ((1, (0.050, 42, 17)), (60, (0.042, 18, 23)), (120, (0.036, -12, 30))):
        cam.location = orbit(r, az, el)
        cam.keyframe_insert("location", frame=fr)
    led(1, 0.0); led(30, 0.0); led(40, 1.0)
    sc.camera = cam

# ================================================================ render
if MODE == "test":
    sc.frame_set(TEST_FRAME or sc.frame_start)
    sc.render.filepath = "%s/%s_test_%03d.png" % (OUTDIR, CLIP, TEST_FRAME or sc.frame_start)
    import time; t = time.time()
    bpy.ops.render.render(write_still=True)
    print("RENDERED %s frame %d in %.1fs" % (CLIP, sc.frame_current, time.time() - t))
elif MODE == "anim":
    sc.render.filepath = "%s/%s/" % (OUTDIR, CLIP)
    sc.render.use_overwrite = False        # resumable
    sc.render.use_placeholder = True
    bpy.ops.render.render(animation=True)
    print("ANIM DONE", CLIP)
