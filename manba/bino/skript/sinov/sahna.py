"""python3 sahna.py sahna.json  -> Godot'da suratga oladi"""
import subprocess, sys
r = subprocess.run(["xvfb-run", "-a", "-s", "-screen 0 1280x720x24", "/home/claude/godot/Godot_v4.7.2-stable_linux.x86_64", "--path", "/tmp/bino_sinov/g",
    "--rendering-driver", "opengl3", "--rendering-method", "gl_compatibility", "--audio-driver", "Dummy", "-s", "k.gd", "--", sys.argv[1]], capture_output=True, text=True, timeout=230)
for l in (r.stdout + r.stderr).splitlines():
    if any(z in l for z in ("leaked", "never freed", "PagedAlloc", "Godot Engine", "OpenGL API")): continue
    if "uchb=" in l or "SCRIPT ERROR" in l or "ERROR: glb" in l or "Parse" in l: print(l)
