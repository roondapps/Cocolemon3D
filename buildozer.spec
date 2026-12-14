[app]
title = CoColemon 3D Studio
package.name = cocolemon
package.domain = org.cocolemon

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json
version = 0.1.0

# KUNCI 1: Jangan pin versi pyjnius. Biarkan p4a memilih versi yang cocok.
# Jika masih gagal, Anda bisa coba pin ke pyjnius==1.9.0 (tersedia untuk Python 3.14)[reference:2].
requirements = python3,kivy,pillow,pyjnius

orientation = portrait, landscape

android.archs = arm64-v8a
android.api = 33
android.minapi = 24

# KUNCI 2: Gunakan NDK yang stabil dan kompatibel.
android.ndk = 25b
android.build_tools_version = 33.0.2
android.accept_sdk_license = True

android.permissions = WRITE_EXTERNAL_STORAGE, READ_EXTERNAL_STORAGE

log_level = 2
warn_on_root = 1

# KUNCI 3: Paksa p4a menggunakan versi terbaru (develop) yang memiliki perbaikan bug.
p4a.branch = develop

# KUNCI 4: Paksa Python yang digunakan untuk build adalah 3.11 (stabil), bukan 3.14.
p4a.python_version = 3.11
