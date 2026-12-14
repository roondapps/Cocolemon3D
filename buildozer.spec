
[app]

title = CoColemon 3D Studio
package.name = cocolemon
package.domain = org.cocolemon

source.dir = .
source.include_exts = py,kv,png,jpg,jpeg,atlas,json,ttf,otf,mp3,wav,ogg,mp4,obj,mtl,glb,gltf

version = 0.1.0

orientation = portrait,landscape
fullscreen = 0

# Python and Kivy
requirements = python3,kivy,pillow

# Android target
android.archs = arm64-v8a
android.api = 33
android.minapi = 24
android.ndk = 25b
android.build_tools_version = 33.0.2

# Android SDK
android.accept_sdk_license = True
android.skip_update = False

# Python-for-Android
p4a.branch = issue_fix
p4a.bootstrap = sdl2

# Application settings
android.entrypoint = org.kivy.android.PythonActivity
android.presplash_color = #101827

# Permissions
# Add permissions only when the application needs them.

# Build settings
log_level = 2
warn_on_root = 1

[buildozer]
warn_on_root = 0
log_level = 2
