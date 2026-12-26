set -eu
cd "$(dirname "$0")"
blender -b --factory-startup --python-exit-code 1 -P "$PWD/scene.py"
