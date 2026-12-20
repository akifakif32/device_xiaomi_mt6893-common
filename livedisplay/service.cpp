/*
 * SPDX-License-Identifier: Apache-2.0
 */

#define LOG_TAG "vendor.lineage.livedisplay-service.mt6893"

#include <aidl/vendor/lineage/livedisplay/BnAntiFlicker.h>
#include <android-base/file.h>
#include <android-base/logging.h>
#include <android/binder_manager.h>
#include <android/binder_process.h>

using ::aidl::vendor::lineage::livedisplay::BnAntiFlicker;
using ::android::base::WriteStringToFile;

namespace {

// mi_disp panel parameter; the panel keeps DC mode across power on itself.
constexpr const char* kDispParamPath = "/sys/class/drm/card0-DSI-1/disp_param";
constexpr const char* kDcOn = "0x40000";
constexpr const char* kDcOff = "0x50000";

class AntiFlicker : public BnAntiFlicker {
  public:
    ndk::ScopedAStatus getEnabled(bool* _aidl_return) override {
        *_aidl_return = enabled_;
        return ndk::ScopedAStatus::ok();
    }

    ndk::ScopedAStatus setEnabled(bool enabled) override {
        if (!WriteStringToFile(enabled ? kDcOn : kDcOff, kDispParamPath)) {
            PLOG(ERROR) << "Failed to write " << kDispParamPath;
            return ndk::ScopedAStatus::fromExceptionCode(EX_UNSUPPORTED_OPERATION);
        }
        enabled_ = enabled;
        return ndk::ScopedAStatus::ok();
    }

  private:
    bool enabled_ = false;
};

}  // namespace

int main() {
    ABinderProcess_setThreadPoolMaxThreadCount(0);

    auto af = ndk::SharedRefBase::make<AntiFlicker>();
    std::string instance = std::string() + AntiFlicker::descriptor + "/default";
    binder_status_t status = AServiceManager_addService(af->asBinder().get(), instance.c_str());
    CHECK_EQ(status, STATUS_OK);

    ABinderProcess_joinThreadPool();
    return EXIT_FAILURE;  // should not reach
}
