#!/usr/bin/env bash
# Render the day 6 explainer (day06/video.py) with ManimGX into day06/out.local.d/
#
#   ./day06/render.sh            unfold.mp4    720p 30 fps
#   ./day06/render.sh preview    preview-<input>-<from>-<until>.mp4, 360p 12 fps, keeps its storyboard
#   ./day06/render.sh inspect    storyboard only, no video (fast)
#
# Pick what to render with the env knobs documented in video.py, e.g.
#   DAY06_INPUT=7 DAY06_FROM=align DAY06_UNTIL=align ./day06/render.sh preview
#
# WSL has no GPU wgpu can use and the system lavapipe is too old, so point
# Vulkan at the lavapipe that ships inside the manimgx wheel.
set -euo pipefail
cd "$(dirname "$0")/.."

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lvp=$(uv run python -c "import manimgx, pathlib; print(pathlib.Path(manimgx.__file__).parent / 'lavapipe/libvulkan_lvp.so')")
printf '{"file_format_version":"1.0.0","ICD":{"library_path":"%s","api_version":"1.3.0"}}\n' "$lvp" >"$tmp/icd.json"
export VK_ICD_FILENAMES="$tmp/icd.json"

out=day06/out.local.d
mkdir -p "$out"
mode=${1:-full}
[ $# -gt 0 ] && shift

case "$mode" in
full)
  uv run manimgx render day06/video.py -o "$out/unfold.mp4" -r 1280x720 --fps 30 "$@"
  rm -f "$out"/unfold.storyboard*.png
  ;;
preview)
  name="preview-${DAY06_INPUT:-real}-${DAY06_FROM:-intro}-${DAY06_UNTIL:-center}"
  rm -f "$out/$name".storyboard*.png
  uv run manimgx render day06/video.py -o "$out/$name.mp4" -r 640x360 --fps 12 --preset ultrafast "$@"
  ;;
inspect)
  rm -f "$out"/inspect*.png
  uv run manimgx inspect day06/video.py -o "$out/inspect.png" "$@"
  ;;
*) echo "usage: $0 [full|preview|inspect] [manimgx args...]" >&2 && exit 2 ;;
esac
