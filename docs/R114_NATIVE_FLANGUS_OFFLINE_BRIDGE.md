# Opt-in native Flangus offline bridge (R114)

The Python matcher can explicitly load the external owner-approved Flangus adapter, without embedding proprietary sources or silently substituting a chorus approximation. This does not change any default matching route, factory preset, plugin state or host automation ID.

Build the external bridge on Linux, with the checksum-verified owner source directory supplied separately:

    g++ -std=c++17 -O2 -Wall -Wextra -Werror -shared -fPIC -I "$FLANGUS_SOURCE" native/research/FlangusOfflineBridge.cpp "$FLANGUS_SOURCE/Flangus.cpp" -o libskell_match_flangus.so

Use NativeFlangusRenderer with an explicit path to the trusted library and eight native raw integer controls. Input is nonempty finite stereo PCM, 32–192 kHz, block size 1–512. There is no implicit output gain, mixer routing, or default replacement. The caller must provide a separate headroom policy. The frozen-state offline renderer opts into sample-clock gain slew, allocates at preparation, and is not itself a real-time callback API.

    SKELL_MATCH_FLANGUS_LIBRARY="$PWD/libskell_match_flangus.so" python -m pytest -q tests/test_native_flangus.py

Local verification: 19 tests passed with the real library; exact frozen-output parity with the recovered reference renderer on three private recordings, 441000 frames each. Native engine source/adapter/header blob identities were checked against Skell Flang draft head a5e5d9e3ba411c28229824bfd19e3e9362f2cf61. Private audio, models and source archives are excluded from this commit. The native dependency is optional; tests requiring it skip when no explicit library path is supplied.

Independent real-world blind matching, exact commercial effect parity, JUCE wrapper/Windows VST3 integration, FL Studio host recall and interactive listening lab verification remain open. Native effect characterization is not equivalent to exact state identification. Keep the existing integration PR draft.
