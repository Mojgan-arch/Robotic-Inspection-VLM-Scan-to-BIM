set -eu
cd "$(dirname "$0")"
shopt -s nullglob
files=(../03_1_realism/Realism_*/Hall_Go2_Realism.blend)
if [[ -n "${HALL_REALISM:-}" ]]; then files=("$HALL_REALISM"); fi
if (( ${#files[@]} == 0 )); then echo 'Missing Stage 3.1 file. Set HALL_REALISM.'; exit 1; fi
src="${files[0]}"
for file in "${files[@]}"; do
  if [[ "$file" -nt "$src" ]]; then src="$file"; fi
done
echo "Source $src"
blender -b --factory-startup --python-exit-code 1 -P "$PWD/animate.py" -- "$src"
