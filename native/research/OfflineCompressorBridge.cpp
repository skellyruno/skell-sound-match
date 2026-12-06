#include "StreamingCompressor.h"
#include <algorithm>
#include <cmath>

#if defined(_WIN32)
#define SKELL_EXPORT __declspec(dllexport)
#else
#define SKELL_EXPORT __attribute__((visibility("default")))
#endif

// Offline planar buffer entry point. Initialize once per take, across all blocks.
extern "C" SKELL_EXPORT int skell_compress_take_v2(
    float* left, float* right, int frames, int rate, int block,
    double attackMs, double releaseMs, double thresholdDb, double slope,
    double kneeDb, double peakMix, double wet, double makeup) noexcept {
    if (!left || !right || frames < 1 || block < 1 || block > 8192)
        return 0;
    skelly::research::CompressorSettings settings;
    settings.fastMs = attackMs;
    settings.slowMs = releaseMs;
    settings.threshold = thresholdDb;
    settings.slope = slope;
    settings.knee = kneeDb;
    settings.peakMix = peakMix;
    settings.wet = wet;
    settings.makeup = makeup;
    skelly::research::StreamingCompressor comp;
    if (!comp.prepare(rate, settings))
        return 0;
    for (int i = 0; i < frames; ++i)
        if (!std::isfinite(left[i]) || !std::isfinite(right[i]))
            return 0;
    for (int i = 0; i < frames;) {
        const int count = std::min(block, frames - i);
        comp.process(left + i, right + i, count);
        i += count;
    }
    return 1;
}

extern "C" SKELL_EXPORT int skell_compress_take(
    float* left, float* right, int frames, int rate, int block,
    double attackMs, double releaseMs, double thresholdDb, double slope) noexcept {
    return skell_compress_take_v2(left, right, frames, rate, block,
        attackMs, releaseMs, thresholdDb, slope, 6.0, 0.0, 1.0, 1.0);
}

// Causal peaking biquad used by the eight-band tone fit. No state crosses takes.
extern "C" SKELL_EXPORT int skell_bell_take(
    float* left, float* right, int frames, int rate, double frequency,
    double q, double gainDb) noexcept {
    if (!left || !right || frames < 1 || rate < 32000 || rate > 192000 ||
        !(frequency >= 20 && frequency < rate * .49) || !(q >= .2 && q <= 12) ||
        !(gainDb >= -18 && gainDb <= 18))
        return 0;
    const double w = 2.0 * std::acos(-1.0) * frequency / rate;
    const double a = std::pow(10.0, gainDb / 40.0);
    const double alpha = std::sin(w) / (2 * q);
    const double norm = 1.0 / (1.0 + alpha / a);
    const double b0 = (1.0 + alpha * a) * norm, b1 = -2 * std::cos(w) * norm;
    const double b2 = (1.0 - alpha * a) * norm, a2 = (1.0 - alpha / a) * norm;
    for (auto* channel : {left, right}) {
        double s1 = 0, s2 = 0;
        for (int i = 0; i < frames; ++i) {
            const double x = channel[i], y = b0 * x + s1;
            s1 = b1 * (x - y) + s2;
            s2 = b2 * x - a2 * y;
            channel[i] = static_cast<float>(y);
        }
    }
    return 1;
}
