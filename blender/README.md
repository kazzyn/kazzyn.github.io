# The desk in Blender

Everything is built from code, at real size (mm in the scripts, metres in the scene). No downloaded models or textures.

- `layout.py` – where each object sits. Solved from the desk photo: iPhone XR lens, 19.05 mm key pitch and maker's sizes as rulers.
- `blockout.py` – grey rough shapes from the photo's camera.
- `aoc.py` – the AOC 24-inch monitor and its arm. `aoc_check.py` renders it from three video frames (`video_cams.json`), `aoc_hero.py` renders it switched on.
- `objects.py` – everything else: keyboard, mouse, ASUS, speakers, light bar, laptop, stand, tablet, mug, phone.
- `desk.py` – the desk, room and evening light, and the camera views. `desk.py photo out.png 2016 1512 200` also saves `desk.blend`.
- `web.py`, `web.sh` – turns the desk into `public/desk/` for the site. Bakes in small squares, one Blender at a time: more than that runs a 16 GB machine out of memory.
- `photo.py` – cleans the desk photo for the site's opening and prints the camera it was taken with. Needs no Blender, only its Python.
- `textures/` – our own pictures: the site for the AOC and phone, this code for the ASUS, the key letters.
- `common.py`, `materials.py` – shared helpers.

Run: `LD_LIBRARY_PATH=~/.local/opt/blender-5.3.1/nvidia-libs ~/.local/opt/blender-5.3.1/blender-5.3.1-linux-x64/blender -b --factory-startup -P blender/aoc_hero.py -- screen.jpg out.png`
(the library path lets Blender use the NVIDIA card from inside the toolbox)
