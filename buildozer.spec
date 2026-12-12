[app]
title = CoColemon 3D Studio
package.name = cocolemon
package.domain = org.cocolemon

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json
version = 0.1.0

requirements = python3,kivy,pillow

orientation = portrait, landscape

android.archs = arm64-v8a
android.api = 33
android.minapi = 24

# KUNCI VERSI STABIL DI SINI
android.build_tools_version = 33.0.2
android.accept_sdk_license = True
android.skip_update = True

android.permissions = WRITE_EXTERNAL_STORAGE, READ_EXTERNAL_STORAGE

log_level = 2
warn_on_root = 1
