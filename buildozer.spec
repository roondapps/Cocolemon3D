[app]
title = CoColemon 3D Studio
package.name = cocolemon
package.domain = org.cocolemon

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json
version = 0.1.0
requirements = python3,kivy,pillow,pyjnius @ git+https://github.com/kivy/pyjnius.git@eaf76a5#egg=pyjnius


# KUNCI VERSI PYTHON UNTUK ANDROID DI SINI
p4a.python_version = 3.11

orientation = portrait, landscape

android.archs = arm64-v8a
android.api = 33
android.minapi = 24

android.build_tools_version = 33.0.2
android.accept_sdk_license = True

android.permissions = WRITE_EXTERNAL_STORAGE, READ_EXTERNAL_STORAGE

log_level = 2
warn_on_root = 1


p4a.branch = develop
