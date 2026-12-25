import time

from PIL import Image

from materialshapes import MaterialShapes
from materialshapes.morph import Morph
from materialshapes.raster import BACKENDS, get_backend
from materialshapes.utils import path_from_morph, path_from_rounded_polygon

SIZE = (400, 400)
OFFSET = (25, 25)
SCALE = 350
DURATION = 5.0


def bench_all_shapes(backend, shapes):
    start = time.perf_counter()
    for shape in shapes.values():
        backend.mask(
            lambda ctx, s=shape: path_from_rounded_polygon(ctx, s),
            SIZE,
            OFFSET,
            SCALE,
        )
    elapsed = time.perf_counter() - start
    return elapsed, (elapsed / len(shapes)) * 1000


def bench_morph(backend, shapes, duration=DURATION):
    morph = Morph(shapes["circle"], shapes["heart"])
    frames = 0
    start = time.perf_counter()
    while (elapsed := time.perf_counter() - start) < duration:
        progress = (elapsed % 1.0)
        backend.mask(
            lambda ctx, p=progress: path_from_morph(ctx, morph, p),
            SIZE,
            OFFSET,
            SCALE,
        )
        frames += 1
    return frames / elapsed


def bench_rotation(backend, shapes, duration=DURATION):
    shape = shapes["cookie7Sided"]
    frames = 0
    start = time.perf_counter()
    while (elapsed := time.perf_counter() - start) < duration:
        angle = (elapsed * 45) % 360
        mask = backend.mask(
            lambda ctx: path_from_rounded_polygon(ctx, shape),
            SIZE,
            OFFSET,
            SCALE,
        )
        mask.rotate(-angle, resample=Image.BICUBIC)
        frames += 1
    return frames / elapsed


def main():
    shapes = dict(MaterialShapes().all)  # Builds all shapes before the timing
    results = []

    for name in BACKENDS:
        try:
            backend = get_backend(name)
        except (ImportError, OSError) as e:
            print(f"Skipping {name}: {e}")
            continue

        print(f"Benchmarking {name}...")
        total_s, avg_ms = bench_all_shapes(backend, shapes)
        morph_fps = bench_morph(backend, shapes)
        rot_fps = bench_rotation(backend, shapes)
        score = morph_fps + rot_fps + (1000 / avg_ms)
        results.append((name, total_s, avg_ms, morph_fps, rot_fps, score))

    print("\n" + "=" * 74)
    print(
        f"{'Backend':<10} {'All 35 (s)':>10} {'Avg (ms)':>10} "
        f"{'Morph FPS':>11} {'Rot FPS':>10} {'Score':>10}"
    )
    print("-" * 74)
    for name, total_s, avg_ms, morph_fps, rot_fps, score in sorted(
        results, key=lambda r: r[5], reverse=True
    ):
        print(
            f"{name:<10} {total_s:>10.3f} {avg_ms:>10.2f} "
            f"{morph_fps:>11.1f} {rot_fps:>10.1f} {score:>10.1f}"
        )
    print("=" * 74)


if __name__ == "__main__":
    main()
