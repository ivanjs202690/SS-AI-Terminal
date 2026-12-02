cmake_minimum_required(VERSION 3.22.1)
project(ssai_llama)

# Place a llama.cpp checkout at android/third_party/llama.cpp.
set(LLAMA_CPP_DIR "${CMAKE_CURRENT_LIST_DIR}/../../../../third_party/llama.cpp")
if(NOT EXISTS "${LLAMA_CPP_DIR}/CMakeLists.txt")
    message(FATAL_ERROR
        "llama.cpp source missing. Clone it into android/third_party/llama.cpp; see android/README.md")
endif()

set(LLAMA_BUILD_TESTS OFF CACHE BOOL "" FORCE)
set(LLAMA_BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
set(LLAMA_BUILD_SERVER OFF CACHE BOOL "" FORCE)
set(LLAMA_CURL OFF CACHE BOOL "" FORCE)
add_subdirectory("${LLAMA_CPP_DIR}" llama.cpp-build)

add_library(ssai-llama SHARED ssai_jni.cpp)
find_library(log-lib log)
target_include_directories(ssai-llama PRIVATE "${LLAMA_CPP_DIR}/include")
target_link_libraries(ssai-llama PRIVATE llama ${log-lib})
