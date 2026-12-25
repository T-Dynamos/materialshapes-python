# materialshapes-python
<p align="center">
  <img src="https://firebasestorage.googleapis.com/v0/b/design-spec/o/projects%2Fgoogle-material-3%2Fimages%2Fm0c35amt-1.png?alt=media&token=ab563092-217d-4d71-986d-1b4d87b5ba3e" width="50%">
</p>

A complete Python port of the official Material Design 3 shape system from Android. It includes rounded polygon generation, shape morphing, and smooth transitions based on Google's original Java source.

Uses ThorVG, Cairo or Pillow for 2D graphics rendering, whichever is installed. Can be used with Python GUI libraries. A Kivy widget is already included.

[Material Design Shape System](https://m3.material.io/styles/shape/overview-principles)

## Shapes

| | | | | |
| :---: | :---: | :---: | :---: | :---: |
| <img src="shapes_png/arch.png" width="64"><br>`arch` | <img src="shapes_png/arrow.png" width="64"><br>`arrow` | <img src="shapes_png/boom.png" width="64"><br>`boom` | <img src="shapes_png/bun.png" width="64"><br>`bun` | <img src="shapes_png/burst.png" width="64"><br>`burst` |
| <img src="shapes_png/circle.png" width="64"><br>`circle` | <img src="shapes_png/clamShell.png" width="64"><br>`clamShell` | <img src="shapes_png/clover4Leaf.png" width="64"><br>`clover4Leaf` | <img src="shapes_png/clover8Leaf.png" width="64"><br>`clover8Leaf` | <img src="shapes_png/cookie12Sided.png" width="64"><br>`cookie12Sided` |
| <img src="shapes_png/cookie4Sided.png" width="64"><br>`cookie4Sided` | <img src="shapes_png/cookie6Sided.png" width="64"><br>`cookie6Sided` | <img src="shapes_png/cookie7Sided.png" width="64"><br>`cookie7Sided` | <img src="shapes_png/cookie9Sided.png" width="64"><br>`cookie9Sided` | <img src="shapes_png/diamond.png" width="64"><br>`diamond` |
| <img src="shapes_png/fan.png" width="64"><br>`fan` | <img src="shapes_png/flower.png" width="64"><br>`flower` | <img src="shapes_png/gem.png" width="64"><br>`gem` | <img src="shapes_png/ghostish.png" width="64"><br>`ghostish` | <img src="shapes_png/heart.png" width="64"><br>`heart` |
| <img src="shapes_png/oval.png" width="64"><br>`oval` | <img src="shapes_png/pentagon.png" width="64"><br>`pentagon` | <img src="shapes_png/pill.png" width="64"><br>`pill` | <img src="shapes_png/pixelCircle.png" width="64"><br>`pixelCircle` | <img src="shapes_png/pixelTriangle.png" width="64"><br>`pixelTriangle` |
| <img src="shapes_png/puffy.png" width="64"><br>`puffy` | <img src="shapes_png/puffyDiamond.png" width="64"><br>`puffyDiamond` | <img src="shapes_png/semiCircle.png" width="64"><br>`semiCircle` | <img src="shapes_png/slanted.png" width="64"><br>`slanted` | <img src="shapes_png/softBoom.png" width="64"><br>`softBoom` |
| <img src="shapes_png/softBurst.png" width="64"><br>`softBurst` | <img src="shapes_png/square.png" width="64"><br>`square` | <img src="shapes_png/sunny.png" width="64"><br>`sunny` | <img src="shapes_png/triangle.png" width="64"><br>`triangle` | <img src="shapes_png/verySunny.png" width="64"><br>`verySunny` |

## Docs

There is no separate documentation yet.

The examples serve as the documentation and cover all major features.
Check them out to understand usage and integration.

## Install

You can easily install it from pip by executing:
```console
pip3 install materialshapes --upgrade
```

This draws with Pillow. ThorVG and Cairo are faster at large sizes and have smoother edges. To use one of them, install it as an extra:
```console
pip3 install "materialshapes[thorvg]" --upgrade
pip3 install "materialshapes[cairo]" --upgrade
```

`thorvg-python` has wheels for Windows, macOS and Linux. `pycairo` only has them for Windows, everywhere else it needs the Cairo library. On Android, add `thorvg-python` or `pycairo` to the `requirements` in your `buildozer.spec`.

The best one that is installed is used automatically: Cairo, then Pillow, then ThorVG. You can also choose one via the `MATERIALSHAPES_BACKEND` environment variable (`cairo`, `pillow`, or `thorvg`), or in Python:
```python
from materialshapes.kivy_widget import MaterialShape
from materialshapes.raster import get_backend

MaterialShape.raster_backend = get_backend("cairo")
```

ThorVG draws without worker threads by default, because that is faster for a single shape. Set `MATERIALSHAPES_THORVG_THREADS` to use them.

### Benchmark

Run `python3 -m examples.benchmark` (400×400px, 5s per test):

| Backend | All 35 Shapes | Avg per Shape | Morph FPS | Rotation FPS | Score |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `cairo` | 0.004 s | 0.11 ms | 4776.8 | 249.3 | 13807.1 |
| `thorvg` | 0.021 s | 0.60 ms | 1272.5 | 181.6 | 3116.8 |
| `pillow` | 0.031 s | 0.87 ms | 1347.5 | 219.2 | 2713.2 |

## Examples


File: `kivy.py`

Run using:
```
python3 -m examples.kivy
```

https://github.com/user-attachments/assets/31c2ae03-9be8-4a34-b95d-b7e7219773b1


File: `loading_indicator.py`

Run using:
```
python3 -m examples.loading_indicator
```


https://github.com/user-attachments/assets/c52553f1-c4f0-4af1-8360-f72acfd78949


File: `kivy_rotation.py` — Real-time shape mask rotation while keeping the inner image upright.

Run using:
```
python3 -m examples.kivy_rotation
```


File: `image_gen.py` — Generates transparent PNGs for all shapes in `shapes_png/`.

Run using:
```
python3 -m examples.image_gen
```


File: `benchmark.py` — Benchmarks all installed raster backends (`cairo`, `pillow`, `thorvg`).

Run using:
```
python3 -m examples.benchmark
```
