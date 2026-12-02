# Android build notes

The Android app now includes:
- A Compose terminal interface.
- A GGUF file picker using Android's Storage Access Framework.
- Copying the selected model into app-private storage.
- A Kotlin/JNI boundary for llama.cpp lifecycle and generation.
- CMake configuration that expects llama.cpp source under `android/third_party/llama.cpp`.

## Important status
The Android inference bridge is **not yet functional**: `ssai_jni.cpp` deliberately returns a clear not-implemented status. This prevents the app from pretending that a model has loaded when the native adapter has not been implemented and tested against a pinned llama.cpp revision. The Linux local inference implementation remains separate and usable.

## Build preparation
1. Install Android Studio, Android SDK 35, NDK `27.2.12479018`, and CMake `3.22.1`.
2. Obtain llama.cpp source and place it at `android/third_party/llama.cpp`.
3. Pin a tested llama.cpp commit/tag before building.
4. Complete `nativeLoadModel` and `nativeGenerate` in `app/src/main/cpp/ssai_jni.cpp` against that exact revision.
5. Build for `arm64-v8a` first. Most current Android phones use this ABI.
6. Add model selection validation and a model-size/RAM warning before production release.

The selected model is copied into the app's private `files/models` directory. Android does not need broad storage permissions. No network permission is declared.
