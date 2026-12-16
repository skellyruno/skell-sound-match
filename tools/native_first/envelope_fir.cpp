#include <algorithm>
#include <cmath>
#if defined(_WIN32)
#define API __declspec(dllexport)
#else
#define API
#endif
// Linked envelope detector, soft saturation, then a stereo FIR with explicit lookahead.
extern "C" API void reconstruct(const float* x, float* y, int n,
    const float* taps, int count, int lead, float attack, float release, float power, float drive) {
    float env=0;
    for (int i=0; i<n; ++i) {
        float level=std::abs(x[i]);
        env += (level-env)*(level>env ? attack : release);
        float z=x[i]*std::pow(0.04f+env,-power);
        if (drive>0) z=std::tanh(drive*z)/drive;
        if (!taps) { y[i]=z; continue; }
        int first=std::max(0,lead-i), last=std::min(count,n+lead-i);
        for (int j=2*first; j<2*last; ++j)
            y[2*(i-lead)+j] += taps[j]*z;
    }
}
