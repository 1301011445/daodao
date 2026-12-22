import os, shutil, sys
src = os.path.expandvars(r"%LOCALAPPDATA%\Doubao\User Data\aha\users\3577ece9622acc702a58cc317c5d7ac7\profile_explorer")
dst = r"F:\Daodao\_tmp\xy_prof"
if os.path.exists(dst):
    print("exists", dst); sys.exit(0)
ignore = shutil.ignore_patterns("Cache", "Code Cache", "GPUCache", "DawnCache", "DawnGraphiteCache", "DawnWebGPUCache", "GrShaderCache", "ShaderCache", "Crashpad", "*.ldb", "LOG*")
tot = 0
for root, dirs, files in os.walk(src):
    dirs[:] = [d for d in dirs if d not in ("Cache", "Code Cache", "GPUCache", "DawnCache", "DawnGraphiteCache", "DawnWebGPUCache", "GrShaderCache", "ShaderCache", "Crashpad")]
    rel = os.path.relpath(root, src)
    for f in files:
        p = os.path.join(root, f)
        try:
            sz = os.path.getsize(p)
        except OSError:
            continue
        if sz > 80 * 1024 * 1024:
            continue
        q = os.path.join(dst, rel, f)
        os.makedirs(os.path.dirname(q), exist_ok=True)
        try:
            shutil.copy2(p, q); tot += 1
        except Exception as e:
            pass
print("copied", tot, "files")