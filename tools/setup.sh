#!/bin/sh
# The tools the build and the tests use, cloned into tools/ext:
#   xdt99         xga99, the GPL cross-assembler (build, reference in tests)
#   ti99-headless a TI-99/4A without a window (js99er in Node.js), for tests
set -e
cd "$(dirname "$0")"
mkdir -p ext
[ -d ext/xdt99 ] || git clone --depth 1 https://github.com/endlos99/xdt99 ext/xdt99
[ -d ext/ti99-headless ] || git clone --depth 1 https://github.com/fablug-wq/ti99-headless ext/ti99-headless
(cd ext/ti99-headless && python3 -m ti99headless setup)
