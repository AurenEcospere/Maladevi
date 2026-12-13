"""
Generate 2K mipmap-ready seamless PBR rock, rocky hillside ground, and quarried sandstone-block
textures from the 8K CC0 Poly Haven source maps already stored under
output/blender-reconstruction/assets/ (surface finish maps only, never claimed as Maladevi scans).
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None

REPO = Path(__file__).resolve().parents[3]
MAT_DIR = REPO / "output" / "blender-reconstruction" / "assets" / "materials"
D51_DIR = REPO / "output" / "blender-reconstruction" / "assets" / "detail51" / "source"
OUT_DIR = REPO / "sites" / "maladevi-research-xr" / "public" / "assets" / "textures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

SIZE = 2048


def load_height_2k(path: Path) -> np.ndarray:
    im = Image.open(path)
    if im.mode == "I;16":
        arr = np.asarray(im, dtype=np.float32) / 65535.0
        # Box-downsample 8192 -> 2048 in float32 to preserve full 16-bit precision!
        h, w = arr.shape
        f = h // SIZE
        if f > 1 and h == SIZE * f and w == SIZE * f:
            arr = arr.reshape(SIZE, f, SIZE, f).mean(axis=(1, 3))
        else:
            arr = np.asarray(Image.fromarray((arr * 255).astype(np.uint8)).resize((SIZE, SIZE), Image.LANCZOS), dtype=np.float32) / 255.0
        return arr
    im_l = im.convert("L").resize((SIZE, SIZE), Image.LANCZOS)
    return np.asarray(im_l, dtype=np.float32) / 255.0


def height_to_normal_and_ao(h: np.ndarray, strength: float = 7.5):
    # Seamless wrap-around Scharr gradients for crisp rock cracks & micro-grain
    hp_x = np.roll(h, -1, axis=1)
    hm_x = np.roll(h, 1, axis=1)
    hp_y = np.roll(h, -1, axis=0)
    hm_y = np.roll(h, 1, axis=0)

    # Diagonal taps for Scharr kernel
    hpp = np.roll(hp_y, -1, axis=1)
    hpm = np.roll(hp_y, 1, axis=1)
    hmp = np.roll(hm_y, -1, axis=1)
    hmm = np.roll(hm_y, 1, axis=1)

    dx = (3.0 * (hpp - hpm) + 10.0 * (hp_x - hm_x) + 3.0 * (hmp - hmm)) / 32.0
    dy = (3.0 * (hpp - hmp) + 10.0 * (hp_y - hm_y) + 3.0 * (hpm - hmm)) / 32.0

    # OpenGL tangent space: +X right, +Y up (invert image row dy), +Z outward
    nx = -dx * strength
    ny = dy * strength
    nz = np.ones_like(h, dtype=np.float32)
    inv_l = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-12)
    nx *= inv_l
    ny *= inv_l
    nz *= inv_l

    nor = np.stack([nx * 0.5 + 0.5, ny * 0.5 + 0.5, nz * 0.5 + 0.5], axis=-1)
    nor_u8 = np.clip(nor * 255.0, 0, 255).astype(np.uint8)

    # Multi-scale cavity AO: deep crevices below neighborhood average get dark occlusion
    h_u8 = np.clip(h * 255.0, 0, 255).astype(np.uint8)
    blur_small = np.asarray(Image.fromarray(h_u8).filter(ImageFilter.GaussianBlur(radius=6)), dtype=np.float32) / 255.0
    blur_large = np.asarray(Image.fromarray(h_u8).filter(ImageFilter.GaussianBlur(radius=28)), dtype=np.float32) / 255.0
    cavity_s = np.clip((blur_small - h) * 4.5, 0.0, 1.0)
    cavity_l = np.clip((blur_large - h) * 2.8, 0.0, 1.0)
    # Also darken absolute deepest valleys of heightmap
    valley = np.clip((0.46 - h) * 1.4, 0.0, 0.45)
    ao = np.clip(1.0 - (cavity_s * 0.52 + cavity_l * 0.45 + valley * 0.42), 0.14, 1.0)
    return nor_u8, ao


def build_rock_face():
    print("Building 2K Vindhyan rock_face PBR maps...")
    diff = Image.open(MAT_DIR / "rock_face_diff_8k.jpg").convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)
    d = np.asarray(diff, dtype=np.float32) / 255.0
    # Subtle warm Gyaraspur Vindhyan ochre-iron sandstone grading (matching IMG009 & Target 1)
    lum = 0.299 * d[..., 0] + 0.587 * d[..., 1] + 0.114 * d[..., 2]
    d[..., 0] = np.clip(d[..., 0] * 1.14 + lum * 0.04, 0, 1)
    d[..., 1] = np.clip(d[..., 1] * 0.99, 0, 1)
    d[..., 2] = np.clip(d[..., 2] * 0.80, 0, 1)
    Image.fromarray(np.clip(d * 255.0, 0, 255).astype(np.uint8)).save(
        OUT_DIR / "rock-face-diff-2k.jpg", quality=90, optimize=True
    )

    h = load_height_2k(MAT_DIR / "rock_face_disp_8k.png")
    nor_u8, ao = height_to_normal_and_ao(h, strength=10.5)
    Image.fromarray(nor_u8).save(OUT_DIR / "rock-face-nor-2k.jpg", quality=92, optimize=True)

    rough = np.asarray(
        Image.open(MAT_DIR / "rock_face_rough_8k.jpg").convert("L").resize((SIZE, SIZE), Image.LANCZOS),
        dtype=np.float32,
    ) / 255.0
    packed = np.stack([rough, ao, h], axis=-1)
    Image.fromarray(np.clip(packed * 255.0, 0, 255).astype(np.uint8)).save(
        OUT_DIR / "rock-face-rough-ao-2k.jpg", quality=90, optimize=True
    )
    print("  Saved rock-face-diff/nor/rough-ao-2k.jpg")


def build_ground_rocks():
    print("Building 2K rocky hillside ground PBR maps...")
    diff = Image.open(MAT_DIR / "dry_ground_rocks_diff_8k.jpg").convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)
    d = np.asarray(diff, dtype=np.float32) / 255.0
    d[..., 0] = np.clip(d[..., 0] * 1.08, 0, 1)
    d[..., 1] = np.clip(d[..., 1] * 0.99, 0, 1)
    d[..., 2] = np.clip(d[..., 2] * 0.84, 0, 1)
    Image.fromarray(np.clip(d * 255.0, 0, 255).astype(np.uint8)).save(
        OUT_DIR / "ground-rocks-diff-2k.jpg", quality=90, optimize=True
    )

    h = load_height_2k(MAT_DIR / "dry_ground_rocks_disp_8k.png")
    nor_u8, ao = height_to_normal_and_ao(h, strength=9.5)
    Image.fromarray(nor_u8).save(OUT_DIR / "ground-rocks-nor-2k.jpg", quality=92, optimize=True)

    rough = np.asarray(
        Image.open(MAT_DIR / "dry_ground_rocks_rough_8k.jpg").convert("L").resize((SIZE, SIZE), Image.LANCZOS),
        dtype=np.float32,
    ) / 255.0
    packed = np.stack([rough, ao, h], axis=-1)
    Image.fromarray(np.clip(packed * 255.0, 0, 255).astype(np.uint8)).save(
        OUT_DIR / "ground-rocks-rough-ao-2k.jpg", quality=90, optimize=True
    )
    print("  Saved ground-rocks-diff/nor/rough-ao-2k.jpg")


def build_sandstone_blocks():
    print("Building 2K quarried sandstone_blocks PBR maps...")
    Image.open(D51_DIR / "sandstone_blocks_08_diff_8k.jpg").convert("RGB").resize((SIZE, SIZE), Image.LANCZOS).save(
        OUT_DIR / "sandstone-blocks-diff-2k.jpg", quality=90, optimize=True
    )
    Image.open(D51_DIR / "sandstone_blocks_08_nor_gl_8k.jpg").convert("RGB").resize((SIZE, SIZE), Image.LANCZOS).save(
        OUT_DIR / "sandstone-blocks-nor-2k.jpg", quality=92, optimize=True
    )
    Image.open(D51_DIR / "sandstone_blocks_08_rough_8k.jpg").convert("L").resize((SIZE, SIZE), Image.LANCZOS).save(
        OUT_DIR / "sandstone-blocks-rough-2k.jpg", quality=88, optimize=True
    )
    print("  Saved sandstone-blocks-diff/nor/rough-2k.jpg")


if __name__ == "__main__":
    build_rock_face()
    build_ground_rocks()
    build_sandstone_blocks()
    for p in sorted(OUT_DIR.glob("*.jpg")):
        print(f"  {p.name}: {p.stat().st_size/1e6:.2f} MB")
