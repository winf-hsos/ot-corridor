"""Turn the raw Blender bakes in out/ into web textures (needs numpy and opencv).

Applies exposure with a soft shoulder, removes the remaining render noise and writes
JPEG files. The panorama is stored square-root encoded so that the lamps keep their
brightness: linear = (value / 255) ** 2 * PANORAMA_RANGE.
"""
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2
import numpy as np

out = Path(__file__).resolve().parent / "out"
raw = Path(os.environ.get("BAKE_RAW", out))   # same variable as in corridor.py
PANORAMA_RANGE = 16
TARGET = .50        # linear brightness of a well lit white wall
BALANCE = np.array([1, .975, .94])   # slightly warm, as in the video
NAMES = [p.stem.removeprefix("light-") for p in sorted(raw.glob("light-*.npy"))]
TINT = {"yard": np.array([1.9, 1.6, 1.35], np.float32)}   # the sky is brighter than the lamps suggest
STRENGTH = {"shell": 9, "units": 7, "rooms": 7, "doors": 7, "pictures": 7}   # filter radius in texels


def smooth(light, strength):
    """Edge-preserving filter on the logarithm of the light, so dark corners are treated alike."""
    a = np.log(np.maximum(light, 1e-4)).astype(np.float32)
    a = cv2.medianBlur(a, 3)
    for sigma in (.5, .25):
        a = cv2.bilateralFilter(a, 2 * strength + 1, sigma, strength / 1.8)
    # Hardly lit rooms are noisy and have no fine shadows: filter them much more strongly.
    wide = a
    for _ in range(2):
        wide = cv2.bilateralFilter(wide, 25, 1.3, 9)
    dark = np.clip((np.log(.06) - cv2.GaussianBlur(a.max(2), (0, 0), 4)) / 1.0, 0, 1)[..., None]
    return np.exp(a + (wide - a) * dark)


def tone(x):   # linear up to .7, then a shoulder that ends at 1
    return np.where(x < .7, x, .7 + .3 * (1 - np.exp(-(x - .7) / .3)))


# Exposure from the corridor walls; one value for all atlases, so that they match.
shell = np.load(raw / "light-shell.npy")[::4, ::4].astype(np.float32) * np.load(raw / "color-shell.npy")[::4, ::4].astype(np.float32)
lit = shell.max(2)
wall = np.median(shell[lit > np.percentile(lit[lit > .05], 60)], axis=0)
exposure = (TARGET / float(np.percentile(lit[lit > .05], 75)) * BALANCE * wall.max() / wall).astype(np.float32)
print("exposure", exposure.round(3))


def convert(name):
    light = smooth(np.load(raw / f"light-{name}.npy").astype(np.float32), STRENGTH.get(name, 5)) * exposure * TINT.get(name, 1)
    a = light * .6 if name == "pictures" else tone(light * np.load(raw / f"color-{name}.npy").astype(np.float32))
    a = np.minimum(a, 1)[..., ::-1]
    s = np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055)
    file = out / f"bake-{name}.jpg"
    cv2.imwrite(str(file), np.clip(s * 255, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 86])
    return f"{name} {round(file.stat().st_size / 1e6, 2)} MB"


with ThreadPoolExecutor(4) as pool:
    for line in pool.map(convert, NAMES):
        print(line)
for name in ("kitchen", "corridor"):
    p = (np.load(raw / f"panorama-{name}.npy") * exposure)[..., ::-1]
    cv2.imwrite(str(out / f"panorama-{name}.jpg"), np.clip(np.sqrt(np.clip(p, 0, PANORAMA_RANGE) / PANORAMA_RANGE) * 255, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
