/*
 * SPDX-FileCopyrightText: The LineageOS Project
 * SPDX-License-Identifier: Apache-2.0
 */
#define LOG_TAG "gpud_shim"

#include <android/hardware_buffer.h>
#include <dlfcn.h>
#include <log/log.h>
#include <pthread.h>
#include <stdint.h>
#include <vndk/window.h>

/* Not exported by the stock libged and libgpu_aux, but imported by the r49p1 libGLES_mali. */
void ged_fr_swd_frame_destroy(void) {}
void ged_fr_swd_mark_frame(int type, int frame, void* a, void* b) { (void)type;(void)frame;(void)a;(void)b; }

/*
 * The r49p1 driver calls this for MTK block / compressed video buffers (0x10f,
 * 0x7f000001, 0x7f000002): src is the original buffer, dst is a freshly
 * allocated NV21 buffer. 0 = success. On failure the driver keeps the original
 * buffer (and Chromium/WebView video turns into green noise).
 *
 * Stock A12 libgpu_aux has no GuiExtBlitAHardwareBuffer, but the MDP conversion
 * that it does for GL takes any destination, so let it write straight to dst.
 */
typedef void* (*create_queue_fn)(int width, int height, int format, int count);
typedef int (*convert_fn)(void* queue, ANativeWindowBuffer* dst, ANativeWindowBuffer* src,
                          int crop_width, int crop_height, int flags);
typedef void (*set_color_space_fn)(ANativeWindowBuffer* dst, ANativeWindowBuffer* src);

static pthread_mutex_t g_lock = PTHREAD_MUTEX_INITIALIZER;
static int g_init;
static void* g_queue;
static create_queue_fn p_create;
static convert_fn p_convert;
static set_color_space_fn p_set_color_space;

static int init_locked(void) {
    if (g_init) return g_queue ? 0 : -1;
    g_init = 1;
    void* h = dlopen("libgpu_aux.so", RTLD_NOW | RTLD_GLOBAL);
    if (!h) { ALOGE("dlopen libgpu_aux.so: %s", dlerror()); return -1; }
    p_create = (create_queue_fn)dlsym(h, "GuiExtAuxCreateBufferQueue");
    p_convert = (convert_fn)dlsym(h, "GuiExtAuxDoConversionIfNeedV2");
    p_set_color_space = (set_color_space_fn)dlsym(h, "GuiExtSetDstColorSpace");
    if (!p_create || !p_convert || !p_set_color_space) { ALOGE("libgpu_aux symbols missing"); return -1; }
    g_queue = p_create(0, 0, 0x11 /* HAL_PIXEL_FORMAT_YCrCb_420_SP (NV21) */, 1);
    if (!g_queue) { ALOGE("GuiExtAuxCreateBufferQueue failed"); return -1; }
    return 0;
}

/* LLNDK only has the opposite conversion, so take the distance between the two from it. */
static ANativeWindowBuffer* to_window_buffer(void* buffer) {
    uintptr_t base = 0x1000;
    base -= (uintptr_t)ANativeWindowBuffer_getHardwareBuffer((ANativeWindowBuffer*)base);
    return (ANativeWindowBuffer*)((uintptr_t)buffer + base);
}

int GpuAuxBlitAHardwareBuffer(void* src, void* dst) {
    int rc = -1;
    pthread_mutex_lock(&g_lock);
    if (src && dst && init_locked() == 0) {
        ANativeWindowBuffer* from = to_window_buffer(src);
        ANativeWindowBuffer* to = to_window_buffer(dst);
        p_set_color_space(to, from);
        rc = p_convert(g_queue, to, from, 0, 0, 0);
    }
    pthread_mutex_unlock(&g_lock);
    return rc;
}
