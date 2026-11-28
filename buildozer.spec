# This .spec config file tells Buildozer an app's requirements for being built.

[app]

# (str) Title of your application
title = 发射率计算器

# (str) Package name
package.name = emissivitycalc

# (str) Package domain (needed for android/ios packaging)
package.domain = org.hasee

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (leave empty to include all the files)
source.include_exts = py,png,jpg,kv,atlas,ttc

# (str) Application versioning (method 1)
version = 0.1

# (list) Application requirements
# 纯原生版，去除了 numpy
requirements = python3,kivy

# (list) Supported orientations
orientation = portrait

# 关键：告诉 Buildozer 直接用我们克隆好的本地 Gitee 镜像，不再去连 GitHub
p4a.source_dir = /mnt/c/Users/Hasee/Desktop/MyApp/.buildozer/android/platform/python-for-android
p4a.local_recipes = /mnt/c/Users/Hasee/Desktop/MyApp/.buildozer/android/platform/python-for-android

#
# Android specific
#

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (list) The Android archs to build for
android.archs = arm64-v8a, armeabi-v7a

# (bool) enables Android auto backup feature
android.allow_backup = True

# ======= 关键修改：明确指定 API 和 SDK 版本 =======
android.api = 33
android.sdk = 33
android.ndk = 25b
android.ndk_api = 24
# ===============================================

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug)
log_level = 2

# (int) Display warning if buildozer is run as root
warn_on_root = 1