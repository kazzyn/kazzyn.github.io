"""Where everything sits on the real desk, in mm, solved from the desk photo (see README.md).
World: x right, y into the wall, z up; origin on the desk mat at the front edge, under the camera."""
from math import degrees as d

FOCAL_PX, PHOTO = 1518.0, (2016, 1512)  # iPhone XR main lens at half resolution
CAMERA = dict(at=(0, -526.1, 353.1), R=((0.999816, 0.018970, -0.002832), (-0.017680, 0.968753, 0.247398), (0.007437, -0.247302, 0.968910)))

AOC = dict(at=(-74.4, 395.4, 109.6), yaw=d(0.00702), tilt=d(-0.15325), w=539.05, h=322.1, screen=(527.04, 296.46))  # 24G2 family; `at` is the bottom edge of the front
ASUS = dict(at=(339.0, 297.8, 271.7), yaw=d(-0.41095), tilt=d(-0.15891), w=308, h=512, screen=(267.9, 476.6))  # 21.5-inch turned to portrait; `at` is the middle
KEYBOARD = dict(at=(-74.3, 131.3, 0), yaw=d(-0.07844), w=293.7, d=104)  # `at` is the front of the keys
MOUSE = dict(at=(181, 172, 0), yaw=-4, w=64, d=104, h=30)
SPEAKERS = dict(at=((-311.7, 368.7), (160.2, 376.7)), w=70, d=70, h=111)  # Genius SP-U115
TABLET = dict(at=(-339, 126, 0), yaw=9.3, w=135, d=198, h=9)
PHONE = dict(at=(306, 150, 0), yaw=-9)  # not in the photo (it took it); sits where the earphones were
MUG = dict(at=(437, 122, 0), r=42, h=96)
LAPTOP = dict(at=(-79, 393, 48), w=314, d=225, h=17)
COOLER = dict(at=(-76, 366, 0), w=407, d=300)
LIGHTBAR = dict(at=(-76, 428, 432), w=337, h=16)
DESK = dict(x=(-420, 760), y=(0, 640), lip=32, drawer=(-377, 378))
WALL_Y, CORNER_X = 660, -550
