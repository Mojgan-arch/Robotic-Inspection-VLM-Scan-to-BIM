set -eu
cd "$(dirname "$0")"
archive=/media/tidop/Data/Robotic_VLM/Final_Lab_Backup/Go2_Final_Lab_Backup_20261225_183116.zip
hall="${1:-../01_industrial_hall/Hall_86pjihn7/Hall.blend}"
for file in "$archive" "$hall"; do
  if [ ! -r "$file" ]; then echo "Missing input $file"; exit 1; fi
done
blender -b --factory-startup --python-exit-code 1 -P "$PWD/rig.py" -- "$archive" "$hall"
