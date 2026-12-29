#!/bin/bash
#
# Infinity-X general patches (vendor/infinity-x-general-patches), applied with
# the apply_patch() mechanism of akifakif32/android_device_oneplus_sm8350-common.
# Auto-sourced by build/envsetup.sh. Add a line below for each new patch.

PATCH_DIR="vendor/infinity-x-general-patches"

apply_patch() {
    local target_dir=$1
    local patch_file=$2
    local name=$(basename "$patch_file")

    if [ -d "$target_dir" ]; then
        pushd "$target_dir" >/dev/null
        if git apply --reverse --check "$patch_file" >/dev/null 2>&1; then
            echo "${target_dir}: Already applied ($name)"
        elif git apply "$patch_file" >/dev/null 2>&1; then
            echo "${target_dir}: Successfully applied ($name)"
        else
            echo "========================================================================"
            echo " [!] MERGE CONFLICT / PATCH ERROR"
            echo " Target: ${target_dir}"
            echo " Patch Name: ${name}"
            echo " Patch File: ${patch_file}"
            echo " Details of failure:"
            git apply --check "$patch_file"
            echo "========================================================================"
        fi
        popd >/dev/null
    fi
}

apply_patch "frameworks/base" "../../$PATCH_DIR/frameworks/base/0001-SystemUI-Read-the-colored-status-bar-icons-setting-o.patch"
apply_patch "frameworks/base" "../../$PATCH_DIR/frameworks/base/0002-SystemUI-Pick-the-variable-date-format-once-per-layo.patch"
apply_patch "frameworks/base" "../../$PATCH_DIR/frameworks/base/0003-SystemUI-Apply-the-shade-header-insets-again-once-it.patch"
apply_patch "frameworks/base" "../../$PATCH_DIR/frameworks/base/0004-SystemUI-Pause-the-falsing-proximity-sensor-during-a.patch"
apply_patch "frameworks/base" "../../$PATCH_DIR/frameworks/base/0005-SystemUI-Keep-the-scrims-black-in-the-doze-states.patch"
apply_patch "frameworks/base" "../../$PATCH_DIR/frameworks/base/0006-wm-Clear-the-expanded-shade-state-during-an-unlock-t.patch"
apply_patch "frameworks/base" "../../$PATCH_DIR/frameworks/base/0007-DisplayRefreshRateHelper-Read-Infinity-as-the-highes.patch"
apply_patch "frameworks/base" "../../$PATCH_DIR/frameworks/base/0008-DisplayModeDirector-Watch-the-global-battery-saver-r.patch"
apply_patch "frameworks/base" "../../$PATCH_DIR/frameworks/base/0010-Looper-Look-for-an-interrupt-before-asking-for-the-c.patch"
apply_patch "frameworks/base" "../../$PATCH_DIR/frameworks/base/0011-boot-Compile-the-frame-input-and-binder-paths-ahead-.patch"
apply_patch "frameworks/base" "../../$PATCH_DIR/frameworks/base/0012-wm-Remove-the-back-preview-picture-when-SystemUI-die.patch"
apply_patch "frameworks/base" "../../$PATCH_DIR/frameworks/base/0013-PowerManagerService-Send-the-interaction-boost-on-to.patch"
apply_patch "frameworks/base" "../../$PATCH_DIR/frameworks/base/0014-SystemUI-Open-the-shade-for-swipes-that-begin-just-b.patch"
apply_patch "frameworks/base" "../../$PATCH_DIR/frameworks/base/0015-SystemUI-Remove-the-blur-together-with-the-dim-when-.patch"
apply_patch "frameworks/opt/telephony" "../../../$PATCH_DIR/Mediatek/frameworks/opt/telephony/0001-ServiceStateTracker-Report-NR-as-the-voice-network-i.patch"
apply_patch "hardware/mediatek" "../../$PATCH_DIR/Mediatek/hardware/mediatek/0001-InCallService-Scale-the-call-volume-to-the-gain-leve.patch"
apply_patch "packages/apps/DeviceDiagnostics" "../../../$PATCH_DIR/packages/apps/DeviceDiagnostics/0001-DeviceDiagnostics-Don-t-call-the-storage-lifetime-ba.patch"
apply_patch "packages/apps/Dialer" "../../../$PATCH_DIR/packages/apps/Dialer/0001-InCallUI-Don-t-read-credential-encrypted-preferences.patch"
apply_patch "packages/apps/Launcher3" "../../../$PATCH_DIR/packages/apps/Launcher3/0001-quickstep-Let-Clear-all-work-for-recent-tasks-withou.patch"
apply_patch "packages/apps/Launcher3" "../../../$PATCH_DIR/packages/apps/Launcher3/0002-Launcher3-Read-custom-seek-bar-attributes-from-the-L.patch"
apply_patch "packages/apps/Launcher3" "../../../$PATCH_DIR/packages/apps/Launcher3/0003-quickstep-Keep-the-navbar-burn-in-interval-at-least-.patch"
apply_patch "packages/apps/Launcher3" "../../../$PATCH_DIR/packages/apps/Launcher3/0004-Launcher3-Don-t-restart-when-the-Google-app-toggles-.patch"
apply_patch "packages/apps/Launcher3" "../../../$PATCH_DIR/packages/apps/Launcher3/0005-quickstep-Don-t-fade-the-gesture-handle-while-the-sh.patch"
apply_patch "packages/modules/Bluetooth" "../../../$PATCH_DIR/packages/modules/Bluetooth/0001-Bluetooth-Don-t-drop-connectAudio-while-a-disconnect.patch"
apply_patch "packages/services/Telecomm" "../../../$PATCH_DIR/packages/services/Telecomm/0001-Telecom-Don-t-disconnect-SCO-when-the-Bluetooth-rout.patch"
