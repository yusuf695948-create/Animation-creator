#!/bin/bash
# Installs everything needed to render videos (run once per new session)
set -e
pip install -q pycairo kokoro-onnx soundfile numpy fonttools brotli
command -v espeak-ng >/dev/null || (apt-get update -q && apt-get install -y -q espeak-ng)
mkdir -p models && cd models
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -f $f ] || curl -sL -o $f https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f
done
cd ..
# Fredoka font (cartoon style)
if ! fc-list | grep -qi fredoka; then
  mkdir -p /tmp/fnt ~/.fonts && (cd /tmp/fnt && npm pack @fontsource/fredoka@5.0.13 -q >/dev/null && tar xzf fontsource-fredoka-*.tgz)
  python3 -c "
from fontTools.ttLib import TTFont
for w in ('600','700'):
    f=TTFont('/tmp/fnt/package/files/fredoka-latin-%s-normal.woff'%w); f.flavor=None; f.save('$HOME/.fonts/Fredoka-%s.ttf'%w)"
  fc-cache -f
fi
echo "Setup done"
