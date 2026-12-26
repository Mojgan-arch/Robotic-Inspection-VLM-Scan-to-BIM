set -eu
cd "$(dirname "$0")"
shopt -s nullglob
files=(../02_go2/Rig_*/Hall_Go2.blend)
if [[ -n "${HALL_GO2:-}" ]]; then files=("$HALL_GO2"); fi
if (( ${#files[@]} != 1 )); then
  printf 'Expected one Stage 2 file. Set HALL_GO2 to the desired path. Found %s\n' "${files[@]}"
  exit 1
fi
echo "Source: ${files[0]}"
blender -b --factory-startup --python-exit-code 1 -P "$PWD/lighting.py" -- "${files[0]}" "$@"
