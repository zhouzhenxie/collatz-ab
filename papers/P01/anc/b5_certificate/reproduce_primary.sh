#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
build_dir=$(mktemp -d)
trap 'rm -rf -- "$build_dir"' EXIT
g++ -std=c++17 -O3 -UNDEBUG -fno-fast-math -ffp-contract=off -Wall \
    $(python3-config --includes) verify_primary.cpp \
    $(python3-config --embed --ldflags) -o "$build_dir/verify_primary"
for weight in 1 2 3 4 5; do
    "$build_dir/verify_primary" "$weight" 0 1
done
