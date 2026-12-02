#!/bin/bash
# si.sh <ch> <asset-path> <name> : save infographic into src/figNN/<name>.jpg (resized, jpeg)
mkdir -p /workspace/books/trustworthy-llms/src/fig$(printf %02d $1)
python3 -c "
from PIL import Image; import sys
im=Image.open('$2').convert('RGB'); im.thumbnail((1600,1600)); im.save('/workspace/books/trustworthy-llms/src/fig$(printf %02d $1)/$3.jpg',quality=88)"
echo saved $3
