# Decisions
Bake original 3D model rotations with Blender, then composite at native output size with Pillow and FFmpeg. This avoids rendering a full Cycles scene for every production frame.
