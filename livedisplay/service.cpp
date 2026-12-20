/*
 * SPDX-License-Identifier: Apache-2.0
 */

#define LOG_TAG "vendor.lineage.livedisplay-service.mt6893"

#include <aidl/vendor/lineage/livedisplay/BnAntiFlicker.h>
#include <aidl/vendor/lineage/livedisplay/BnSunlightEnhancement.h>
#include <android-base/file.h>
#include <android-base/logging.h>
#include <android/binder_manager.h>
#include <android/binder_process.h>

using ::aidl::vendor::lineage::livedisplay::BnAntiFlicker;
using ::aidl::vendor::lineage::livedisplay::BnSunlightEnhancement;
using ::android::base::WriteStringToFile;

namespace {

constexpr const char* kDispParamPath = "/sys/class/drm/card0-DSI-1/disp_param";

// A mi_disp panel parameter; the panel keeps it across power on itself.
template <class Interface>
class DispParam : public Interface {
  public:
    DispParam(const char* on, const char* off) : on_(on), off_(off) {}

    ndk::ScopedAStatus getEnabled(bool* _aidl_return) override {
        *_aidl_return = enabled_;
        return ndk::ScopedAStatus::ok();
    }

    ndk::ScopedAStatus setEnabled(bool enabled) override {
        if (!WriteStringToFile(enabled ? on_ : off_, kDispParamPath)) {
            PLOG(ERROR) << "Failed to write " << kDispParamPath;
            return ndk::ScopedAStatus::fromExceptionCode(EX_UNSUPPORTED_OPERATION);
        }
        enabled_ = enabled;
        return ndk::ScopedAStatus::ok();
    }

  private:
    const char* const on_;
    const char* const off_;
    bool enabled_ = false;
};

template <class Interface>
void addService(const char* on, const char* off) {
    auto service = ndk::SharedRefBase::make<DispParam<Interface>>(on, off);
    std::string instance = std::string() + Interface::descriptor + "/default";
    binder_status_t status =
            AServiceManager_addService(service->asBinder().get(), instance.c_str());
    CHECK_EQ(status, STATUS_OK);
}

}  // namespace

int main() {
    ABinderProcess_setThreadPoolMaxThreadCount(0);

    addService<BnAntiFlicker>("0x40000", "0x50000");          // DC dimming
    addService<BnSunlightEnhancement>("0x10000", "0xF0000");  // HBM

    ABinderProcess_joinThreadPool();
    return EXIT_FAILURE;  // should not reach
}
