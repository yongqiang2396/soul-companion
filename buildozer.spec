[app]

# (str) Title of your application
title = Soul Companion

# (str) Package name
package.name = soulcompanion

# (str) Package domain (needed for android/ios packaging)
package.domain = com.yourname

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,json,kv,txt,md,jsonl

# (list) List of inclusions using pattern matching
#source.include_patterns = assets/*,images/*.png

# (list) Source files to exclude (let empty to not exclude anything)
#source.exclude_exts = spec

# (list) List of directory to exclude (let empty to not exclude anything)
source.exclude_dirs = tests,bin,__pycache__,.git,venv,env,.idea,.vscode

# (list) List of exclusions using pattern matching
#source.exclude_patterns = license,images/*/*.jpg

# (str) Application versioning (method 1)
version = 1.0.0

# (str) Application versioning (method 2)
# version.regex = __version__ = ['"](.*)['"]
# version.filename = %(source.dir)s/main.py

# (list) Application requirements
# comma separated e.g. requirements = sqlite3,kivy
requirements = python3,kivy,kivymd,plyer,requests,uiautomator2,httpx,attrs,certifi,charset_normalizer,idna,urllib3,sniffio,anyio,httpcore,h11

# (str) Custom source folders for requirements
# Sets custom source for any requirements with recipes
# requirements.source.kivy = ../../kivy

# (str) Presplash of the application
android.presplash = assets/presplash.png

# (str) Icon of the application
android.icon = assets/icon.png

# (str) Supported orientation (one of landscape, sensorLandscape, portrait or all)
orientation = portrait

# (list) List of service to declare
#services = NAME:ENTRYPOINT_TO_PY,NAME2:ENTRYPOINT2_TO_PY

# (str) Python-for-android (p4a) specific settings
# (str) Python-for-android fork to use, defaults to master
p4a.branch = master

# (str) OUYA Console category
# Should be one of game or app
# If not specified, defaults to app
android.ouya.category = app

# (str) Filename of OUYA Console icon. It must be a 732x412 png image.
#android.ouya.icon.filename = %(source.dir)s/data/ouya_icon.png

# (str) XML file to include as an intent filters in <activity> tag
#android.manifest.intent_filters =

# (str) launchMode to set for the main activity
#android.manifest.launch_mode = standard

# (list) Android additional libraries to copy into libs/armeabi
#android.add_libs_armeabi = libs/android/*.so
#android.add_libs_armeabi_v7a = libs/android-v7/*.so
#android.add_libs_arm64_v8a = libs/android-v8/*.so
#android.add_libs_x86 = libs/android-x86/*.so
#android.add_libs_mips = libs/android-mips/*.so

# (bool) Indicate whether the screen should stay on
# Don't forget to add the WAKE_LOCK permission if you set this to True
android.wakelock = True

# (list) Android application meta-data to set (key=value format)
#android.meta_data =

# (list) Android library project to add (will be added in the
# build.gradle automatically.)
#android.library_references =

# (list) Android shared libraries to add to the AndroidManifest.xml
#android.shared_libraries =

# (list) Android permissions
android.permissions = INTERNET,FOREGROUND_SERVICE,WAKE_LOCK,RECEIVE_BOOT_COMPLETED,QUERY_ALL_PACKAGES

# (int) Target Android API, should be as high as possible.
android.api = 33

# (int) Minimum API your APK / AAB will support.
android.minapi = 24

# (int) Android SDK version to use
#android.sdk = 20

# (str) Android NDK version to use
android.ndk = 25c

# (str) Android SDK build tools version (use stable version, not rc)
android.build_tools_version = 34.0.0

# (int) Android NDK API to use. This is the minimum API your app will support, it should usually match android.minapi.
#android.ndk_api = 24

# (bool) Use --private data storage (True) or --dir public storage (False)
android.private_storage = False

# (str) Android NDK directory (if empty, it will be automatically downloaded.)
#android.ndk_path =

# (str) Android SDK directory (if empty, it will be automatically downloaded.)
#android.sdk_path =

# (str) ANT directory (if empty, it will be automatically downloaded.)
#android.ant_path =

# (bool) If True, then skip trying to update the Android sdk
# This can be useful to avoid excess Internet downloads
#android.skip_update = False

# (bool) If True, then automatically accept SDK license
# agreements. This is required since SDK version 28+.
android.accept_sdk_license = True

# (str) Android entry point, default is ok for most cases
#android.entrypoint = org.kivy.android.PythonActivity

# (str) Full name including package path of the Java class that implements
# Android Activity
#android.activity_class_name = org.kivy.android.PythonActivity

# (str) Extra xml to write directly inside the <manifest> element of AndroidManifest.xml
# Use that parameter to provide a filename from where to load your custom XML code
#android.extra_manifest_xml =

# (str) Extra xml to write directly inside the <manifest><application> tag of AndroidManifest.xml
# Use that parameter to provide a filename from where to load your custom XML code
#android.extra_manifest_application_xml =

# (str) Full name including package path of the Java class that implements
# Android Service (must be a subclass of Service)
#android.service_class_name = org.kivy.android.PythonService

# (str) Android Obb storage path
#android.obb_dir = /mnt/sdcard/Android/obb

# (str) Android Obb filename
#android.obb_filename =

# (bool) Copy library instead of making a libpymodules.so
#android.copy_libs = 1

# (str) The Android arch to build for, choices: armeabi-v7a, arm64-v8a, x86, x86_64
# In past, was `android.arch` as we weren't supporting builds for multiple archs at the same time.
android.archs = arm64-v8a,armeabi-v7a

# (int) overrides automatic versionCode computation (used in build.gradle)
#android.numeric_version = 1

# (bool) enables Android auto backup feature (Android API >=23)
android.allow_backup = True

# (str) XML file for custom AndroidManifest.xml
#android.manifest = 

# (str) proguard configuration file
#android.proguard = 

# (str) string.xml file for custom strings.xml
#android.string_xml = 

# (str) gradle configuration file
#android.gradle = 

# (bool) enable AndroidX
android.enable_androidx = True

# (list) gradle repositories to add
android.gradle_repositories = google,mavenCentral

# (str) gradle dependencies to add
#android.gradle_dependencies = 

# (str) additional Java source folders
#android.add_src = 

# (str) additional Java source files
#android.add_java = 

# (str) additional Java class folders
#android.add_jars = 

# (str) additional AAR files
#android.add_aars = 

# (str) additional JAR files
#android.add_jars = 

# (bool) If True, then buildozer will try to use gradle to build the APK
#android.gradle = True

# (str) python-for-android (p4a) log level
log_level = 2

# (int) Display warning if buildozer is run as root (0 = never, 1 = warn, 2 = error)
warn_on_root = 1

# (str) Path to build artifact storage, absolute or relative to spec file
# build_dir = ./.buildozer

# (str) Path to build output (where built .apk are placed)
# bin_dir = ./bin

#    -----------------------------------------------------------------------------
#    List of tokens to remove from the final APK to reduce size (proguard style)
#    -----------------------------------------------------------------------------
#android.proguard = 

#    -----------------------------------------------------------------------------
#    (str) python-for-android (p4a) log level
#    -----------------------------------------------------------------------------

#    -----------------------------------------------------------------------------
#    (int) Display warning if buildozer is run as root (0 = never, 1 = warn, 2 = error)
#    -----------------------------------------------------------------------------

#    -----------------------------------------------------------------------------
#    (str) Path to build artifact storage, absolute or relative to spec file
#    -----------------------------------------------------------------------------
# build_dir = ./.buildozer

#    -----------------------------------------------------------------------------
#    (str) Path to build output (where built .apk are placed)
#    -----------------------------------------------------------------------------
# bin_dir = ./bin

#    -----------------------------------------------------------------------------
#    List of tokens to remove from the final APK to reduce size (proguard style)
#    -----------------------------------------------------------------------------
#android.proguard = 
