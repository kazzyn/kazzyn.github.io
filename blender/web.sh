#!/bin/bash
# Rebuild public/desk/ from the Blender desk. About 8 minutes. usage: web.sh WORKDIR [prep|bake|pack]...
# Strictly one Blender at a time: two or three at once run a 16 GB machine out of memory.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); work=${1:?working folder}; shift; out=$here/../public/desk; root=${BLENDER_ROOT:-$HOME/.local/opt/blender-5.3.1}
echo 1000 > /proc/self/oom_score_adj  # if memory still runs short, stop this and not the user's apps
b() {
  local free; free=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo); [ "$free" -ge 2800 ] || { echo "only $free MB of memory free, 2800 needed"; exit 4; }
  LD_LIBRARY_PATH=$root/nvidia-libs "$root"/blender-*/blender -b --factory-startup --python-exit-code 1 -P "$here/web.py" -- "$@" 2>&1 | { grep -E "^INFO:|Error|Traceback|line [0-9]+" || true; }
}
webp() { ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s "$2x$2" -i "$work/$1.rgb" -vf "scale=$3:$3:flags=area" -c:v libwebp -quality "$4" -compression_level 6 "$out/$5.webp"; }
mkdir -p "$work" "$out"
for step in "${@:-prep bake pack}"; do for s in $step; do case $s in
  prep) b prep "$work" ;;
  bake) for l in on off; do b bake "$work" room $l 3072 64; b bake "$work" things $l 3072 64; b bake "$work" phone $l 512 64; b bake "$work" tablet $l 512 64; done ;;
  pack)
    b export "$work" "$out/desk.glb"
    # The light-off pictures are dark and soft, so half size is enough; -half is for phones.
    webp room_on 3072 3072 93 room-on; webp room_on 3072 1536 90 room-on-half; webp room_off 3072 1536 90 room-off
    webp things_on 3072 3072 92 things-on; webp things_on 3072 1536 90 things-on-half; webp things_off 3072 1536 90 things-off
    webp phone_on 512 512 90 phone-on; webp phone_off 512 256 90 phone-off
    webp tablet_on 512 512 90 tablet-on; webp tablet_off 512 256 90 tablet-off
    ffmpeg -v error -y -i "$here/textures/asus.jpg" -c:v libwebp -quality 82 "$out/asus.webp"; ffmpeg -v error -y -i "$here/textures/keys.png" -c:v libwebp -quality 90 "$out/keys.webp"
    du -cb "$out"/* | awk '{printf "%7.0f KB  %s\n", $1/1024, $2}' ;;
  *) echo "unknown step $s"; exit 2 ;;
esac; done; done
