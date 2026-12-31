#!/bin/sh
# the tools (Embree finds what rays meet, Open Image Denoise removes the grain; both free, Apache 2.0), the sculptures, and the painter
set -e
cd "$(dirname "$0")"; mkdir -p build data
python3 -c "import numpy,scipy,cv2,PIL" 2>/dev/null || pip install --break-system-packages -q numpy scipy opencv-python-headless pillow
[ -e build/embree/lib ] || { mkdir -p build/embree; curl -sL https://github.com/RenderKit/embree/releases/download/v4.3.3/embree-4.3.3.x86_64.linux.tar.gz | tar xz -C build/embree; }
[ -e build/oidn/lib ] || { mkdir -p build/oidn; curl -sL https://github.com/RenderKit/oidn/releases/download/v2.3.3/oidn-2.3.3.x86_64.linux.tar.gz | tar xz -C build/oidn --strip-components=1; }
rm -f build/hill.so.new
g++ -O3 -march=native -ffast-math -fno-finite-math-only -shared -fPIC -pthread -w -Ibuild/embree/include -Ibuild/oidn/include -o build/hill.so.new engine/hill.cpp -Lbuild/embree/lib -Lbuild/oidn/lib -lembree4 -lOpenImageDenoise -Wl,-rpath,'$ORIGIN/embree/lib:$ORIGIN/oidn/lib'
mv -f build/hill.so.new build/hill.so
[ -e data/valley.bin ] || node export_valley.js >/dev/null
[ -e data/sculpt/mill.json ] || python3 sculpt/mill.py
[ -e data/sculpt/rocks.json ] || python3 sculpt/rocks.py
echo "The hilltop is ready."
