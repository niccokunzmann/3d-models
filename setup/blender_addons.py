# Install and enable the Blender add-ons used by this repo.
# Run: blender --background --python-exit-code 1 --python setup/blender_addons.py -- <apps/dl dir>
import sys, zipfile
import bpy, addon_utils

dl = sys.argv[sys.argv.index("--") + 1]
zips = [
    "building_tools_v1.0.13.zip",       # legacy add-on
    "RetopoFlow_v3.4.10.zip",           # extension
    "tripo-3d-for-blender-v0.7.7.zip",  # legacy add-on
]
failed = False
for z in zips:
    path = f"{dl}/{z}"
    names = zipfile.ZipFile(path).namelist()
    is_extension = any(n.endswith("blender_manifest.toml") and n.count("/") <= 1 for n in names)
    try:
        if is_extension:
            bpy.ops.extensions.package_install_files(filepath=path, repo="user_default", enable_on_install=True)
        else:
            module = names[0].split("/")[0]
            bpy.ops.preferences.addon_install(filepath=path, overwrite=True)
            addon_utils.enable(module, default_set=True, persistent=True)
        print("installed", z)
    except Exception as e:
        failed = True
        print("FAILED", z, repr(e))
bpy.context.preferences.use_preferences_save = True
bpy.ops.wm.save_userpref()
print("enabled:", sorted(bpy.context.preferences.addons.keys()))
if failed:
    sys.exit(1)
