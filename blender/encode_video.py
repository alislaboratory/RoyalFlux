"""Encode a PNG frame sequence to an H.264 MP4 with Blender's built-in FFmpeg (no system ffmpeg needed).

    blender -b --factory-startup --python blender/encode_video.py -- FRAMES_DIR OUT.mp4 [FPS]
"""
import bpy, os, sys
argv = sys.argv[sys.argv.index("--") + 1:]
src, out = argv[0], argv[1]
fps = int(argv[2]) if len(argv) > 2 else 30
files = sorted(f for f in os.listdir(src) if f.endswith(".png"))
assert files, "no frames in " + src

sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = 100
sc.render.fps = fps
vs = sc.view_settings                      # frames are already display-referred: pass them through untouched
vs.view_transform = "Standard"; vs.look = "None"; vs.exposure = 0.0; vs.gamma = 1.0
sc.display_settings.display_device = "sRGB"
se = sc.sequence_editor_create()
strips = se.strips if hasattr(se, "strips") else se.sequences
st = strips.new_image("frames", os.path.join(src, files[0]), 1, 1)
for f in files[1:]:
    st.elements.append(f)
sc.frame_start, sc.frame_end = 1, len(files)

ims = sc.render.image_settings
if hasattr(ims, "media_type"):
    ims.media_type = "VIDEO"
ims.file_format = "FFMPEG"
ff = sc.render.ffmpeg
ff.format = "MPEG4"
ff.codec = "H264"
ff.constant_rate_factor = "HIGH"
ff.ffmpeg_preset = "GOOD"
ff.audio_codec = "NONE"
sc.render.use_sequencer = True
sc.render.filepath = out
bpy.ops.render.render(animation=True)
print("ENCODED", len(files), "frames ->", out)
