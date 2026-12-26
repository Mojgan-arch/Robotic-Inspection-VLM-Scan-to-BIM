set -eu
cd "$(dirname "$0")"
shopt -s nullglob
src=""
for file in ../05_1_forward/Views_*/Rear.blend; do
  if [[ -f "${file%/*}/WholeHall.blend" && ( -z "$src" || "$file" -nt "$src" ) ]]; then src="$file"; fi
done
folder="${VIEWS_DIR:-${src%/*}}"
if [[ -z "$folder" || ! -f "$folder/Rear.blend" || ! -f "$folder/WholeHall.blend" ]]; then
  echo 'Missing Stage 5.1 pair. Set VIEWS_DIR to the Views_ folder.'
  exit 1
fi
echo "Source $folder"
blender -b --factory-startup --python-exit-code 1 -P "$PWD/replay.py" -- "$folder"
