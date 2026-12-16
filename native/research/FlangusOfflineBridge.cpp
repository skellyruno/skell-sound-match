// Optional offline native renderer. The owner-approved engine is an external dependency.
#include "SkellFlangusAdapter.h"
#include <array>
#include <algorithm>
#include <cmath>
#include <cstdint>
#if defined(_WIN32)
#define SKELL_EXPORT __declspec(dllexport)
#else
#define SKELL_EXPORT __attribute__((visibility("default")))
#endif
extern "C" SKELL_EXPORT int skell_match_flangus_abi() noexcept { return 1; }
// Interleaved stereo PCM, eight native raw controls, explicit block size.
// This is an offline fitting API, NOT a real-time callback API.
extern "C" SKELL_EXPORT int skell_match_flangus_render(
    const float* input, float* output, int frames, int rate,
    const std::int32_t* raw, int block) noexcept {
    if (!input || !output || !raw || frames <= 0 || rate < 32000 || rate > 192000 || block < 1 || block > 512)
        return 0;
    using Adapter = skell::private_research::FlangusAdapter;
    Adapter::State state{};
    for (std::size_t i = 0; i < state.size(); ++i) state[i] = raw[i];
    if (!Adapter::valid(state)) return 0;
    for (std::size_t i = 0; i < 2 * static_cast<std::size_t>(frames); ++i)
        if (!std::isfinite(input[i])) return 0;
    try {
        Adapter adapter;
        if (!adapter.prepare(rate, state, true)) return 0;
        std::array<float, 512> left{}, right{};
        for (int offset = 0; offset < frames;) {
            const int count = std::min(block, frames - offset);
            for (int i = 0; i < count; ++i) {
                const auto j = 2 * (static_cast<std::size_t>(offset) + i);
                left[i] = input[j]; right[i] = input[j+1];
            }
            if (!adapter.process(left.data(), right.data(), count)) return 0;
            for (int i = 0; i < count; ++i) {
                const auto j = 2 * (static_cast<std::size_t>(offset) + i);
                output[j] = left[i]; output[j+1] = right[i];
            }
            offset += count;
        }
        return 1;
    } catch (...) { return 0; }
}
