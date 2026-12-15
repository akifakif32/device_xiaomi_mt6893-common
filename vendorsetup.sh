#!/bin/bash
#
# Infinity-X general patches (vendor/infinity-x-general-patches), applied with
# the apply_patch() mechanism of akifakif32/android_device_oneplus_sm8350-common.
# Auto-sourced by build/envsetup.sh. Add a line below for each new patch.

PATCH_DIR="vendor/infinity-x-general-patches"

apply_patch() {
    local target_dir=$1
    local patch_file=$2
    local name=$3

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

apply_patch "frameworks/base" "../../$PATCH_DIR/frameworks/base/0001-SystemUI-Read-the-colored-status-bar-icons-setting-o.patch" "SystemUI: read the colored status bar icons setting only when it changes"
apply_patch "frameworks/base" "../../$PATCH_DIR/frameworks/base/0002-SystemUI-Pick-the-variable-date-format-once-per-layo.patch" "SystemUI: pick the variable date format once per layout pass"
apply_patch "frameworks/base" "../../$PATCH_DIR/frameworks/base/0003-SystemUI-Apply-the-shade-header-insets-again-once-it.patch" "SystemUI: apply the shade header insets again once its width is known"
apply_patch "packages/apps/Dialer" "../../../$PATCH_DIR/packages/apps/Dialer/0001-InCallUI-Don-t-read-credential-encrypted-preferences.patch" "InCallUI: don't read credential encrypted preferences before the first unlock"
apply_patch "packages/apps/Launcher3" "../../../$PATCH_DIR/packages/apps/Launcher3/0001-quickstep-Let-Clear-all-work-for-recent-tasks-withou.patch" "quickstep: let Clear all work for recent tasks without a snapshot"
apply_patch "packages/modules/Bluetooth" "../../../$PATCH_DIR/packages/modules/Bluetooth/0001-Bluetooth-Don-t-drop-connectAudio-while-a-disconnect.patch" "Bluetooth: don't drop connectAudio while a disconnect is pending"
apply_patch "packages/services/Telecomm" "../../../$PATCH_DIR/packages/services/Telecomm/0001-Telecom-Don-t-disconnect-SCO-when-the-Bluetooth-rout.patch" "Telecom: don't disconnect SCO when the Bluetooth route does not change"
