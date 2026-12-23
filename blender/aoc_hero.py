"""The AOC switched on in the evening room.  usage: aoc_hero.py screen.jpg out.png"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from aoc import *
img, out = sys.argv[-2:]; reset(); e = build(image=img, strength=0.62); arm(e, (287, 105), (150, 190), -110, 279)
slab("desk", 1500, 640, 32, 3, 1, beech(), place((300, -75, -142))); slab("wall", 4000, 20, 2600, 1, .5, plastic("wall", "#75808f", 0.85, 0.5, 6), place((0, 275, -900)))
area("bar", (0, -40, 372), (0, -110, -110), (330, 12), 1.1, (1, 0.96, 0.9)); area("wash", (-120, 60, 420), (-160, 275, 330), (420, 40), 4.2, (0.72, 0.78, 1.0)); area("room", (-900, -900, 900), (0, 0, 80), (900, 900), 2.2, (0.62, 0.72, 1.0)); world((0.35, 0.42, 0.6), 0.03)
c = camera("hero", (-400, -860, 300), (18, 0, 128), lens=41); c.data.dof.use_dof = True; c.data.dof.focus_distance = 0.93; c.data.dof.aperture_fstop = 9
render(out, 1600, 1000, 220, exposure=0.9)
