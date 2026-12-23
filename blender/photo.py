"""Clean the desk photo for the site's opening: our own pictures on both screens, no picture on the mug, camera level.
Runs on Blender's own Python (it has numpy), no Blender needed.  usage: python photo.py desk.jpg out.webp monitor.png"""
import sys, os, subprocess, numpy as np; here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import layout as L
from math import atan2, sin, cos, radians

def load(p):
    w, h = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", p], text=True).strip().split(",")[:2])
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]), np.uint8).reshape(h, w, 3).astype(np.float32) / 255

def sample(img, x, y):
    """Smooth lookup at fractional pixels."""
    h, w = img.shape[:2]; x = np.clip(x, 0, w - 1.001); y = np.clip(y, 0, h - 1.001); i, j = x.astype(int), y.astype(int); a, b = (x - i)[..., None], (y - j)[..., None]
    return (img[j, i] * (1 - a) + img[j, i + 1] * a) * (1 - b) + (img[j + 1, i] * (1 - a) + img[j + 1, i + 1] * a) * b

R, C = np.array(L.CAMERA["R"]), np.array(L.CAMERA["at"])
def project(p, s):
    q = R.T @ (np.array(p) - C); return (L.PHOTO[0] / 2 + L.FOCAL_PX * q[0] / q[1]) * s, (L.PHOTO[1] / 2 - L.FOCAL_PX * q[2] / q[1]) * s

def corners(m, up, s):
    """Pixel corners of a screen (top left, top right, bottom right, bottom left) from its measured place."""
    a, t = radians(m["yaw"]), radians(m["tilt"]); w, h = m["screen"]; out = []
    for x, z in ((-w / 2, up + h / 2), (w / 2, up + h / 2), (w / 2, up - h / 2), (-w / 2, up - h / 2)):
        y, z2 = -z * sin(t), z * cos(t); out.append(project((m["at"][0] + x * cos(a) - y * sin(a), m["at"][1] + x * sin(a) + y * cos(a), m["at"][2] + z2), s))
    return np.array(out)

def paste(photo, pic, quad, gain):
    """Lay a picture into four corners, soft at the edge, with the photo's own grain and glow."""
    h, w = pic.shape[:2]; src = np.array(((0, 0), (w, 0), (w, h), (0, h)), float); A = []
    for (x, y), (u, v) in zip(quad, src): A += [[x, y, 1, 0, 0, 0, -u * x, -u * y, u], [0, 0, 0, x, y, 1, -v * x, -v * y, v]]
    A = np.array(A); H = np.append(np.linalg.solve(A[:, :8], A[:, 8]), 1).reshape(3, 3)
    x0, y0 = np.floor(quad.min(0)).astype(int) - 2; x1, y1 = np.ceil(quad.max(0)).astype(int) + 2; Y, X = np.mgrid[max(y0, 0):min(y1, photo.shape[0]), max(x0, 0):min(x1, photo.shape[1])]
    p = H @ np.stack([X.ravel(), Y.ravel(), np.ones(X.size)]); u, v = (p[0] / p[2]).reshape(X.shape), (p[1] / p[2]).reshape(X.shape); k = w / (quad[1, 0] - quad[0, 0])
    m = np.clip(np.minimum.reduce([u, w - u, v, h - v]) / k + 0.5, 0, 1)[..., None]; n = max(1, round(k)); o = (np.arange(n) - (n - 1) / 2) * k / n; c = sum(sample(pic, u + a, v + b) for a in o for b in o) / n ** 2
    rng = np.random.default_rng(1); c = np.clip(c * gain + rng.normal(0, 0.012, c.shape), 0, 1); r = photo[Y[0, 0]:Y[-1, 0] + 1, X[0, 0]:X[0, -1] + 1]; r[:] = r * (1 - m) + c * m

ASUS_SEEN = np.array(((1391, 88), (1937, 57), (1815, 994), (1302, 917)), float)  # read off the photo (2000 wide); up to 9 px from the measured place
mug_left = lambda y: 1810 - 20 * np.clip((y - 935) / 180, 0, 1)  # the mug's outline on that side

def bare_mug(photo):
    """Fill the mug's picture from the plain glaze above it and to its right."""
    f = lambda u: np.sqrt(np.clip(1 - (1 - u) ** 2, 0, 1)); new = photo.copy(); rng = np.random.default_rng(2)
    top, low = (lambda u: 953 + 24 * f(u)), (lambda u: 1112 + 43 * f(u)); right = lambda y: 1889 - 21 * (y - 980) / 172
    Y, X = np.mgrid[950:1162, 1784:1900].astype(float); a = mug_left(Y); u = np.clip((X - a) / (right(Y) - a), 0, 1); v = np.clip((Y - top(u)) / (low(u) - top(u)), 0, 1)
    px = lambda u, y: mug_left(y) + np.clip(u, 0.06, 1) * (right(y) - mug_left(y))
    mean = lambda x, y, dx, dy: np.mean([sample(photo, x + i, y + j) for i in dx for j in dy], 0)
    above = mean(px(u, top(u) - 4), top(u) - 4, (-4, -2, 0, 2, 4), (-2, 0, 2)); one = np.ones_like(u)
    side = lambda v: mean(right(980 + 172 * v) + 16, top(one) + (low(one) - top(one)) * v, range(-7, 8, 2), range(-4, 5, 2))
    fill = above * side(v) / side(0 * v) + rng.normal(0, 0.016, u.shape)[..., None]
    m = (np.clip(X - a + 0.5, 0, 1) * np.clip((right(Y) + 5 - X) / 5, 0, 1) * np.clip((Y - top(u) + 4) / 4, 0, 1) * np.clip((low(u) + 5 - Y) / 5, 0, 1))[..., None]
    new[950:1162, 1784:1900] = photo[950:1162, 1784:1900] * (1 - m) + fill * m; return new

ZOOM = 1.01  # hides the corners the levelling turns in
def level(photo, w, h):
    """Turn the photo so the camera that took it stands upright, which is how the site's camera stands."""
    r = np.arcsin(R[2, 0] / np.hypot(R[2, 0], R[2, 2])); k = photo.shape[1] / w / ZOOM; Y, X = np.mgrid[0:h, 0:w]; a, b = (X - w / 2 + 0.5) * k, (h / 2 - Y - 0.5) * k
    return sample(photo, photo.shape[1] / 2 + a * cos(r) + b * sin(r), photo.shape[0] / 2 - (b * cos(r) - a * sin(r)))

if __name__ == "__main__":
    photo = load(sys.argv[1]).copy(); s = photo.shape[1] / L.PHOTO[0]; assert photo.shape[1] == 2000, "the mug and ASUS numbers are for the 2000 px wide photo"
    mug = photo[900:1000, 1780:1850].copy(); paste(photo, load(f"{here}/textures/asus.jpg"), ASUS_SEEN, np.array((0.80, 0.82, 0.88)))
    Y, X = np.mgrid[900:1000, 1780:1850]; keep = (np.clip(X - mug_left(Y) + 1, 0, 1) * np.clip(Y - 916 - 12 * np.clip((1845 - X) / 36, 0, 1) ** 2, 0, 1))[..., None]; photo[900:1000, 1780:1850] = photo[900:1000, 1780:1850] * (1 - keep) + mug * keep  # the mug stands in front of that screen
    paste(photo, load(sys.argv[3]), corners(L.AOC, L.AOC["h"] - 6 - L.AOC["screen"][1] / 2, s) + ((-5, -1), (0, -1), (0, 0), (-4, 0)), np.array((0.86, 0.87, 0.92)))
    out = (level(bare_mug(photo), 1920, 1440) * 255).round().astype(np.uint8)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1440", "-i", "-", "-c:v", "libwebp", "-quality", "82", "-compression_level", "6", sys.argv[2]], input=out.tobytes(), check=True)
    f = R[:, 1]; c = C / 1000; print("INFO: for PHOTO in CameraRig.ts: position", (c[0], round(c[2] + 0.763, 4), -c[1]), "forward", (f[0], f[2], -f[1]), "focal length / height", round(L.FOCAL_PX / L.PHOTO[1] * ZOOM, 4))
