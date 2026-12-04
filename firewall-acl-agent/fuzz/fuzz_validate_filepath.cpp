#include <cstdint>
#include <string>
#include "argus/safe_exec.hpp"   // [SAFE-EXEC-COMMON-D346]

extern "C" int LLVMFuzzerTestOneInput(const uint8_t* data, size_t size) {
    std::string input(reinterpret_cast<const char*>(data), size);
    (void)validate_filepath(input);
    (void)is_safe_for_exec(input);
    return 0;
}
