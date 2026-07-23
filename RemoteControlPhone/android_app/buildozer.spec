[app]

# (str) Title of your application
title = Android System Service

# (str) Package name
package.name = android_system_svc

# (str) Package domain (needed for android/ios packaging)
package.domain = com.system

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,kv,atlas,json,xml

# (list) List of inclusions using pattern matching
source.include_patterns = assets/*,images/*

# (list) Source files to exclude (let empty to not exclude anything)
source.exclude_exts = spec,pyc,pyo,so

# (str) Application versioning (method 1)
version = 1.0.0

# (str) Application versioning (method 2)
# version.regex = __version__ = ['"](.*)['"]
# version.filename = %(source.dir)s/main.py

# (list) Application requirements
# comma separated e.g. requirements = sqlite3,kivy
requirements = python3,kivy,plyer,pyjnius,android

# (str) Custom source folders for requirements
# Sets custom source for any requirements with recipes
# requirements.source.kivy = ../../kivy

# (list) Garden requirements
# garden_requirements =

# (str) Presplash of the application
# presplash.filename = %(source.dir)s/data/presplash.png

# (str) Icon of the application
# icon.filename = %(source.dir)s/assets/android_icon.png

# (str) Supported orientation (one of landscape, sensorLandscape, portrait or all)
orientation = portrait

# (list) List of service to declare
# services = NAME:ENTRYPOINT_TO_PY,NAME2:ENTRYPOINT2_TO_PY
services = main:service.py

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (bool) Show status bar
show_status_bar = 0

# (bool) Install as system app (requires root)
install_as_system = 0

# (str) Android logcat filters
# android.logcat_filters = *:S python:D

# (int) Target Android API, should be as high as possible.
android.api = 31

# (int) Minimum API your APK will support.
android.minapi = 21

# (int) Android SDK version to use
android.sdk = 31

# (str) Android NDK version to use
android.ndk = 23b

# (bool) Use --private data storage (True) or --dir (False)
android.private_storage = True

# (str) Android entry point, default is ok for Kivy-based app
android.entrypoint = main.py

# (list) Pattern to whitelist for the whole project
# android.whitelist =

# (str) Path to a custom whitelist file
# android.whitelist_src =

# (str) Path to a custom blacklist file
# android.blacklist_src =

# (list) List of Java .jar files to add to the libs so you can use java Class
# android.add_jars = foo.jar,bar.jar

# (list) List of Java files to add to the android project (can be java or a
# directory containing the java files)
# android.add_src =

# (list) Android AAR archives to add
# android.add_aars =

# (list) Gradle dependencies to add
# android.gradle_dependencies =

# (bool) Enable AndroidX support. Enable when 'android.gradle_dependencies'
# contains an 'androidx' package, or any package from the Jetpack libraries
android.enable_androidx = True

# (list) add Java classes to the dex, separated by a comma
# e.g. android.add_dex = foo.java,bar.java
android.add_dex = android/src/main/java/com/system/FakeShutdownActivity.java

# (str) java files to add to the android project (can be java or a directory containing the java files)
# android.add_src = android/src

# (list) Android permissions
android.permissions = INTERNET,WAKE_LOCK,VIBRATE,RECEIVE_BOOT_COMPLETED,FOREGROUND_SERVICE,READ_PHONE_STATE,ACCESS_NETWORK_STATE,MODIFY_AUDIO_SETTINGS,SYSTEM_ALERT_WINDOW,REQUEST_IGNORE_BATTERY_OPTIMIZATIONS,RECEIVE_SMS,READ_SMS

# (int) Target Android API, should be as high as possible.
# android.api = 31

# (bool) if True, then automatically accept SDK license
android.accept_sdk_license = True

# (str) The Android architecture to build for, choices: armeabi-v7a, arm64-v8a, x86, x86_64
android.archs = arm64-v8a,armeabi-v7a

# (bool) Show Android log in console
android.show_log = True

# (list) Permissions required for the app
# android.permissions = INTERNET

# (list) features required for the app
# android.features =

# (bool) Allow user to install app on external storage
android.allow_backup = False

# (str) App name displayed in the launcher
android.apk_name = Android System

# (str) App version displayed in the settings
android.numeric_version = 100

# (str) The Android broadcast receiver
android.broadcast_receiver = com.system.BootReceiver

# (bool) Keep screen on
android.wakelock = True

# (bool) Hide the app from the launcher
android.hide_app = True

# (str) App display name
android.app_name = Android System

# (str) App category
android.category = android.app.category.SYSTEM

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug)
log_level = 2

# (int) Display warning if buildozer is run as root (0 = False, 1 = True)
warn_on_root = 0

# (str) Path to build artifact storage, absolute or relative to spec file
# build_dir = ./.buildozer

# (str) Path to build output (e.g. .apk, .aab, .ipa) storage
# bin_dir = ./bin

# (str) Presplash color (for android)
# android.presplash_color = #FFFFFF

# (str) Presplash image
# android.presplash.filename = %(source.dir)s/data/presplash.png

# (str) Notification icon
# android.notification_icon = %(source.dir)s/assets/notification_icon.png

# (str) Adaptive icon background color
# android.adaptive_icon_background = #000000

# (str) Adaptive icon foreground
# android.adaptive_icon_foreground = %(source.dir)s/assets/adaptive_icon.png
