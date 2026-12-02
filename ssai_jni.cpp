#include <jni.h>
#include <string>
#include <mutex>
#include "llama.h"

// JNI lifecycle bridge. API calls are isolated here so llama.cpp upgrades
// do not affect the Kotlin UI. This starter intentionally reports a clear
// unsupported-runtime error until the pinned llama.cpp adapter is completed.
static std::mutex g_mutex;
static llama_model * g_model = nullptr;
static llama_context * g_ctx = nullptr;

extern "C" JNIEXPORT jint JNICALL
Java_com_ssai_terminal_LocalModelEngine_nativeLoadModel(
        JNIEnv * env, jobject /* thiz */, jstring /* path */,
        jint /* contextSize */, jint /* threads */) {
    std::lock_guard<std::mutex> lock(g_mutex);
    // The llama.cpp C API has changed across releases. Do not silently load
    // with mismatched parameters; complete this adapter against the pinned
    // llama.cpp revision before enabling native inference.
    return -100;
}

extern "C" JNIEXPORT jstring JNICALL
Java_com_ssai_terminal_LocalModelEngine_nativeGenerate(
        JNIEnv * env, jobject /* thiz */, jstring /* prompt */, jint /* maxTokens */) {
    return env->NewStringUTF(
        "Android native inference adapter is not yet implemented. "
        "The model picker and JNI boundary are in place; finish the llama.cpp "
        "version-pinned adapter before using on-device inference."
    );
}

extern "C" JNIEXPORT void JNICALL
Java_com_ssai_terminal_LocalModelEngine_nativeRelease(
        JNIEnv * /* env */, jobject /* thiz */) {
    std::lock_guard<std::mutex> lock(g_mutex);
    if (g_ctx) {
        llama_free(g_ctx);
        g_ctx = nullptr;
    }
    if (g_model) {
        llama_model_free(g_model);
        g_model = nullptr;
    }
}
