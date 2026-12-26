set -eu
cd "$(dirname "$0")"
shopt -s nullglob
files=(../03_lighting/Light_*/Hall_Go2_Lit.blend)
if [[ -n "${HALL_LIT:-}" ]]; then files=("$HALL_LIT"); fi
if (( ${#files[@]} == 0 )); then echo 'Missing Stage 3 file. Set HALL_LIT.'; exit 1; fi
src="${files[0]}"
for file in "${files[@]}"; do
  if [[ "$file" -nt "$src" ]]; then src="$file"; fi
done
echo "Source $src"
blender -b --factory-startup --python-exit-code 1 -P "$PWD/realism.py" -- "$src" "$@"
