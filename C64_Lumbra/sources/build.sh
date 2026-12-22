#!/bin/bash
# =====================================================================
#  LUMBRA - build script
#  Converts the pictures, generates the levels and the music, assembles
#  the engine and creates the disk image build/release/lumbra.d64
#  Requirements: python3 with NumPy, SciPy and Pillow, 64tass, TSCrunch
#  (set TSCRUNCH=/path/to/tscrunch if it is not in your PATH)
# =====================================================================
set -e
cd "$(dirname "$0")"
export TSCRUNCH=${TSCRUNCH:-tscrunch}
mkdir -p build/release
python3 tools/build.py
cp build/lumbra.d64 build/release/
ls -l build/release
