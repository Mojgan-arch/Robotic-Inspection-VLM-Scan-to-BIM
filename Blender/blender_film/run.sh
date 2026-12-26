set -eu
cd "$(dirname "$0")"
mode=${1:-preview}
if [[ "$mode" != preview && "$mode" != final ]]; then exit 2; fi
command -v blender
if ! compgen -G '../06_evidence/Replay_*/Rear_VLM.blend' >/dev/null; then
    echo "Expected Stage 6 in ../06_evidence/Replay_*/"
    exit 1
fi
if ! compgen -G '../07_scan_to_bim/BIM_*/P01_Reconstruction.blend' >/dev/null; then
    echo "Preparing missing Stage 7 from bundled reconstruction"
    mkdir -p ../07_scan_to_bim
    work=$(mktemp -d)
    unzip -q Go2_BIM_07.zip -d "$work"
    bash "$work/run.sh"
    dest=$(mktemp -d ../07_scan_to_bim/BIM_XXXXXXXX)
    cp "$work"/BIM_*/* "$dest/"
fi
python3 -B film.py "$mode"
