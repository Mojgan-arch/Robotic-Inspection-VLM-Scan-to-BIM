set -eu
cd "$(dirname "$0")"
shopt -s nullglob
files=(../05_walk/Walk_*/Hall_Go2_Walk.blend)
if [[ -n "${WALK_SOURCE:-}" ]]; then files=("$WALK_SOURCE"); fi
if (( ${#files[@]} == 0 )); then echo 'Missing Stage 5 file'; exit 1; fi
src="${files[0]}"
for file in "${files[@]}"; do
  if [[ "$file" -nt "$src" ]]; then src="$file"; fi
done
echo "Source $src"
blender -b --factory-startup --python-exit-code 1 -P "$PWD/views.py" -- "$src"
