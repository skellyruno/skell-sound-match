#!/usr/bin/env bash
# Build the actual recovered R133 native chain from an authorized private restoration.
# Keep all private source and compiled output outside public Git.
set -euo pipefail
if [[ $# != 2 ]]; then
  echo 'Usage: bash build_restored_native_style_linux.sh RESTORED_ROOT OUTPUT.so' >&2
  exit 2
fi
root=$(realpath "$1")
output=$(realpath -m "$2")
if [[ -e "$output" ]]; then
  echo 'Refusing to overwrite an existing output' >&2
  exit 2
fi
recovery="$root/r123/private_workspace/recovery"
bridge="$recovery/R133/native_chain_bridge.cpp"
consumer="$root/preset-integration/Source/chain"
core="$root/core-integration/SkellCore/include"
flangus="$root/r123/private_workspace/native-flangus"
room="$recovery/R127/gridline/src/engine"
for path in "$bridge" "$consumer/NativeMatchedVocalDSP.cpp" "$core/SkellCore/backends/vocal/NativeVocalStyleChain.h" "$flangus/SkellFlangusAdapter.h" "$room/FullReverbRef.h" "$recovery/R133/Flangus-portable.cpp"; do
  if [[ ! -f "$path" ]]; then
    printf 'Missing restored dependency: %s\n' "$path" >&2
    exit 3
  fi
done
mkdir -p "$(dirname "$output")"
tmp=$(mktemp "${output}.XXXXXX")
trap 'rm -f -- "$tmp"' EXIT
"${CXX:-g++}" -O3 -std=c++17 -fPIC -shared -ffp-contract=off '-D__declspec(x)=' \
  -I"$core" -I"$consumer" -I"$flangus" -I"$room" \
  "$bridge" "$consumer/NativeMatchedVocalDSP.cpp" "$recovery/R133/Flangus-portable.cpp" -o "$tmp"
# Atomic no-overwrite publication, including races with another build.
ln -- "$tmp" "$output"
sha256sum -- "$output"
