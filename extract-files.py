#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: 2024 The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import (
    lib_fixups,
    lib_fixups_user_type,
)
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)

namespace_imports = [
        'device/xiaomi/mt6893-common',
        'hardware/mediatek',
        'hardware/mediatek/libmtkperf_client',
        "hardware/mediatek/libaedv",
        'hardware/xiaomi'
]

def lib_fixup_vendor_suffix(lib: str, partition: str, *args, **kwargs):
    return f'{lib}_{partition}' if partition == 'vendor' else None


lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
    (
        'vendor.mediatek.hardware.videotelephony@1.0',
    ): lib_fixup_vendor_suffix,
}


blob_fixups: blob_fixups_user_type = {
    'vendor/lib/libvcodec_oal.so': blob_fixup()
        .clear_symbol_version('__aeabi_memcpy')
        .clear_symbol_version('__aeabi_memset')
        .clear_symbol_version('__gnu_Unwind_Find_exidx'),

    'vendor/lib64/egl/mt6893/libGLES_mali.so': blob_fixup()
        .add_needed('libgpud_shim.so'),

    ('vendor/bin/hw/android.hardware.neuralnetworks@1.3-service-mtk-neuron', 'vendor/lib/libnvram.so', 'vendor/lib64/libnvram.so', 'vendor/lib64/libsysenv.so'): blob_fixup()
        .add_needed('libbase_shim.so'),

    'vendor/etc/vintf/manifest/manifest_media_c2_V1_2_default.xml': blob_fixup()
        .regex_replace('1.1', '1.2'),

    ('vendor/etc/init/vendor.xiaomi.hardware.mtdservice@1.2-iseeservice.rc',
     'vendor/etc/init/vendor.xiaomi.hardware.mtdservice@1.2-miteeservice.rc'): blob_fixup()
        .regex_replace('group system keystore drmrpc', 'group system keystore drmrpc mediadrm'),

    'vendor/etc/init/android.hardware.neuralnetworks@1.3-service-mtk-neuron.rc': blob_fixup()
        .regex_replace('on property:ro.vendor.mtk_nn_baseline_support=1',
                       'on boot && property:ro.vendor.mtk_nn_baseline_support=1'),

    ('vendor/bin/hw/android.hardware.gnss-service.mediatek', 'vendor/lib64/hw/android.hardware.gnss-impl-mediatek.so'): blob_fixup()
        .replace_needed('android.hardware.gnss-V1-ndk_platform.so', 'android.hardware.gnss-V1-ndk.so'),

    ('vendor/lib64/libaalservice.so'): blob_fixup()
        .replace_needed('libsensorndkbridge.so', 'android.hardware.sensors@1.0-convert-shared.so'),

    'vendor/lib64/libmnl_mtk.so': blob_fixup()
        .fix_soname()
        .add_needed('libcutils.so'),

    ('vendor/lib/libteei_daemon_vfs.so', 'vendor/lib64/libteei_daemon_vfs.so'): blob_fixup()
        .add_needed('liblog.so'),

    'vendor/bin/hw/mtkfusionrild': blob_fixup()
        .add_needed('libutils-v32.so'),

    'vendor/lib/librt_extamp_intf.so': blob_fixup()
        .replace_needed('libtinyxml2.so', 'libtinyxml2-v34.so'),

    'vendor/lib64/hw/vendor.mediatek.hardware.pq@2.13-impl.so': blob_fixup()
        .replace_needed('libutils.so', 'libutils-v32.so')
        .replace_needed('libtinyxml2.so', 'libtinyxml2-v34.so'),

    ('vendor/lib/libstagefright_soft_ac4dec.so',
     'vendor/lib/libstagefright_soft_ddpdec.so',
     'vendor/lib/libstagefrightdolby.so',
     'vendor/lib64/hw/sensors.mt6893.so',
     'vendor/lib64/libdlbdsservice.so',
     'vendor/lib64/libstagefright_soft_ac4dec.so',
     'vendor/lib64/libstagefright_soft_ddpdec.so',
     'vendor/lib64/libstagefrightdolby.so',
     'vendor/lib64/mediadrm/libwvdrmengine.so'): blob_fixup()
        .replace_needed('libstagefright_foundation.so', 'libstagefright_foundation-v33.so'),
    
    'vendor/bin/mnld': blob_fixup()
        .replace_needed('libmnl.so', 'libmnl_mtk.so')
        .replace_needed('libsensorndkbridge.so', 'android.hardware.sensors@1.0-convert-shared.so'),
        
    # Allocates utils::ComponentStore with its Android 15 size, 0x110 bytes; the
    # libcodec2_hidl@1.2 built here constructs 0x120 with its RefBase at 0x110.
    'vendor/bin/hw/android.hardware.media.c2-mediatek': blob_fixup()
        .binary_regex_replace(b'\x00\x22\x80\x52\x44\x03\x00\x94', b'\x00\x24\x80\x52\x44\x03\x00\x94'),

    'vendor/lib64/libcodec2_mtk_vdec.so': blob_fixup()
        .replace_needed('libdpframework.so', 'libdpframework-v35.so')
        .replace_needed('libpqparamparser.so', 'libpqparamparser-v35.so'),

    # LayeringSetter refuses any temporal layering with B-layers, which is what
    # StagefrightRecorder asks for in slow motion (android.generic.2+2), and
    # leaves the stream unlayered; clear bLayerCount like the AOSP encoders do.
    'vendor/lib64/libcodec2_mtk_venc.so': blob_fixup()
        .replace_needed('libdpframework.so', 'libdpframework-v35.so')
        .replace_needed('libpqparamparser.so', 'libpqparamparser-v35.so')
        .binary_regex_replace(b'\x03\x09\x40\xb9\x7f\x18\x00\x71\xc8\x02\x00\x54\x09\x0d\x40\xb9\x89\x02\x00\x35',
                              b'\x03\x09\x40\xb9\x7f\x18\x00\x71\xc8\x02\x00\x54\x1f\x0d\x00\xb9\x1f\x20\x03\xd5'),

    # Maps the non-reference P frequency 1, 2 and 3 to a reference P distance of
    # 2, 3 and 4, which caps the base layer of a 240 fps recording at 60 fps;
    # make it 2, 4 and 8 so that its four temporal layers can be expressed.
    'vendor/lib/libvcodec_utility_v3a.so': blob_fixup()
        .binary_regex_replace(b'\xd1\xf8\x60\x3e\x03\\+\x14\xd8\x03\x21\x04\x22\xdf\xe8\x03\xf0',
                              b'\xd1\xf8\x60\x3e\x03\x2b\x14\xd8\x04\x21\x08\x22\xdf\xe8\x03\xf0'),

    # Lets MDP convert a decoded video frame for the GPU again every time it is
    # composed, at 5 to 8 ms each. Keep the converted copy while the frame is not
    # marked dirty and the copy was made from the same buffer.
    'vendor/lib64/libgpu_aux.so': blob_fixup()
        .binary_regex_replace(b'\xbb\x00\x80\x12\x6a\xff\xff\x17\x35\x81\x1f\xf8', b'\xbb\x00\x80\x12\x6a\xff\xff\x17\x04\x28\x00\x14')
        .binary_regex_replace(b'\x10\x00\x00\xb0\x11\x6e\x46\xf9\x10\x62\x33\x91\x20\x02\x1f\xd6' + b'\x00' * 48,
                              b'\x10\x00\x00\xb0\x11\x6e\x46\xf9\x10\x62\x33\x91\x20\x02\x1f\xd6'
                              b'\x2a\x81\x5f\xf8\x35\x81\x1f\xf8\x5f\x01\x15\xeb\x41\xff\xfa\x54'
                              b'\xe8\xaf\x43\xb9\x1f\x01\x15\x72\xe1\xfe\xfa\x54\x08\x05\x00\x12'
                              b'\x1f\x09\x00\x71\x81\xfe\xfa\x54\xfb\x03\x1f\x2a\x5a\xd7\xff\x17')
        .sig_replace('f3 03 00 aa e8 07 00 f9 e8 22 00 94', 'f3 03 00 aa e8 07 00 f9 1f 20 03 d5')
        .sig_replace('f8 5f 42 a9 fa 67 41 a9 fd 7b c5 a8 58 22 00 14', 'f8 5f 42 a9 fa 67 41 a9 fd 7b c5 a8 c0 03 5f d6'),

    'vendor/lib64/libdpframework-v35.so': blob_fixup()
        .replace_needed('libaiselector.so', 'libaiselector-v35.so'),

    ('vendor/lib64/libpqhdrmetaparser.so',
     'vendor/lib64/libpqparamparser-v35.so',
     'vendor/lib64/libsdrparser.so'): blob_fixup()
        .replace_needed('libmml.so', 'libmml-v35.so'),

}  # fmt: skip

module = ExtractUtilsModule(
    'mt6893-common',
    'xiaomi',
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    namespace_imports=namespace_imports,
)

if __name__ == '__main__':
    utils = ExtractUtils.device(module)
    utils.run()
