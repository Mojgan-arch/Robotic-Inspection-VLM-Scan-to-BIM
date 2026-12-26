set -eu
cd "$(dirname "$0")"
shopt -s nullglob
files=(../04_trajectory/Path_*/Hall_Go2_Path.blend)
if [[ -n "${HALL_PATH:-}" ]]; then files=("$HALL_PATH"); fi
if (( ${#files[@]} == 0 )); then echo 'Missing Stage 4 file'; exit 1; fi
src="${files[0]}"
for file in "${files[@]}"; do
  if [[ "$file" -nt "$src" ]]; then src="$file"; fi
done
echo "Source $src"
blender -b --factory-startup --python-exit-code 1 -P "$PWD/animate_walk.py" -- "$src"
